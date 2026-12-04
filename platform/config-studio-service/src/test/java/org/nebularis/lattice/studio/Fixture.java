// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio;

import java.io.IOException;
import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;
import org.apache.jena.rdf.model.Model;
import org.apache.jena.rdf.model.ModelFactory;
import org.apache.jena.riot.Lang;
import org.apache.jena.riot.RDFDataMgr;
import org.nebularis.lattice.studio.api.ApiRequest;
import org.nebularis.lattice.studio.api.ApiResponse;
import org.nebularis.lattice.studio.api.StudioApi;
import org.nebularis.lattice.studio.jobs.JobBus;
import org.nebularis.lattice.studio.jobs.RecordingJobBus;
import org.nebularis.lattice.studio.store.StudioOperations;
import org.nebularis.lattice.studio.store.StudioStore;
import org.nebularis.lattice.studio.writes.DirectWrites;
import org.nebularis.lattice.studio.writes.Writer;

/** An in-memory store, a recording bus, a fixed clock and counting ids. */
final class Fixture {
    static final String PREFIXES = "@prefix cst: <https://www.nebularis.org/neuro-semantic/lattice/config-studio#> .\n"
        + "@prefix ex: <https://example.org/> .\n";
    static final String TURTLE = "text/turtle; charset=utf-8";

    /** How many queries the store has been asked, which a test reads to say how many reads a request made. */
    static final java.util.concurrent.atomic.AtomicInteger QUERIES = new java.util.concurrent.atomic.AtomicInteger();

    /** The connection under the store, which a test wraps to stand a second writer on the same dataset. */
    final org.apache.jena.rdfconnection.RDFConnection raw = org.apache.jena.rdfconnection.RDFConnection.connect(
        org.apache.jena.query.DatasetFactory.createTxnMem());
    final StudioStore store = textual(raw);
    /** The operations the stage tool wrote, loaded once. */
    static final StudioOperations OPS = StudioOperations.load(Path.of(System.getProperty("studio.assets"), "persistence"), 1L);
    static final org.nebularis.lattice.studio.store.Maintenance MAINTENANCE = org.nebularis.lattice.studio.store.Maintenance.load(Path.of(System.getProperty("studio.assets"), "maintenance"));
    /** Every completion event the writer published, and a listener a test may set to hear the next ones (PM3). */
    final java.util.List<org.nebularis.lattice.outbox.CloudEvent> events = new java.util.concurrent.CopyOnWriteArrayList<>();
    volatile java.util.function.Consumer<org.nebularis.lattice.outbox.CloudEvent> listener = e -> { };
    final DirectWrites writes;
    final RecordingJobBus bus = new RecordingJobBus();
    /** Stands in for the worker's rebuild jobs, which every bus the api is given hands to it. */
    final RebuildWorker rebuildWorker;
    final Path assets;
    final StudioApi api;
    private final AtomicLong counter = new AtomicLong();

    Fixture(Path assets) {
        this(assets, null);
    }

    Fixture(Path assets, JobBus busOverride) {
        this(assets, busOverride, java.util.Set.of());
    }

    Fixture(Path assets, JobBus busOverride, java.util.Set<String> features) {
        this(assets, busOverride, features, Clock.fixed(Instant.parse("2026-10-27T10:00:00Z"), ZoneOffset.UTC));
    }

    /** With the clock the service reads, which a test may move. */
    Fixture(Path assets, JobBus busOverride, java.util.Set<String> features, Clock clock) {
        this(assets, busOverride, features, clock, MAINTENANCE);
    }

    /** With the promotions the writer keeps, which a test may replace with others. */
    Fixture(Path assets, JobBus busOverride, java.util.Set<String> features, Clock clock, org.nebularis.lattice.studio.store.Maintenance maintenance) {
        this.assets = assets;
        this.writes = new DirectWrites(new Writer(store, OPS, maintenance, java.time.Clock.fixed(java.time.Instant.parse("2026-10-27T10:00:00Z"), java.time.ZoneOffset.UTC),
            e -> {
                events.add(e);
                listener.accept(e);
            }));
        this.rebuildWorker = new RebuildWorker(store, writes);
        bus.runWith(rebuildWorker::handle);
        JobBus given = busOverride == null ? bus : new JobBus() {
            @Override
            public void publish(String jobIri) throws Exception {
                if (!rebuildWorker.handle(jobIri)) {
                    busOverride.publish(jobIri);
                }
            }

            @Override
            public byte[] transform(String id, String jobIri, String mediaType, byte[] sample, java.time.Duration timeout) throws Exception {
                return busOverride.transform(id, jobIri, mediaType, sample, timeout);
            }

            @Override
            public void publishRun(org.nebularis.lattice.studio.jobs.RunMessage message) throws Exception {
                busOverride.publishRun(message);
            }

            @Override
            public int consumers(String queue) throws Exception {
                return busOverride.consumers(queue);
            }
        };
        this.api = new StudioApi(store, OPS, writes, given, clock, () -> new UUID(0, counter.incrementAndGet()), assets, features);
    }

    /**
     * A store over {@code real} that sends every update and query as text and parses it back, as Fuseki does, so a request
     * Jena builds but cannot write as valid SPARQL fails here rather than only against a live store.
     */
    static StudioStore textual(org.apache.jena.rdfconnection.RDFConnection real) {
        return new StudioStore((org.apache.jena.rdfconnection.RDFConnection) java.lang.reflect.Proxy.newProxyInstance(
            org.apache.jena.rdfconnection.RDFConnection.class.getClassLoader(),
            new Class<?>[] {org.apache.jena.rdfconnection.RDFConnection.class}, (self, method, args) -> {
                if (method.getName().startsWith("query")) {
                    QUERIES.incrementAndGet();
                }
                Object[] reparsed = args == null ? null : args.clone();
                for (int i = 0; reparsed != null && i < reparsed.length; i++) {
                    if (reparsed[i] instanceof org.apache.jena.update.UpdateRequest u) {
                        reparsed[i] = org.apache.jena.update.UpdateFactory.create(u.toString());
                    } else if (reparsed[i] instanceof org.apache.jena.query.Query q) {
                        reparsed[i] = org.apache.jena.query.QueryFactory.create(q.toString());
                    }
                }
                try {
                    return method.invoke(real, reparsed);
                } catch (java.lang.reflect.InvocationTargetException e) {
                    throw e.getCause();
                }
            }));
    }

    /**
     * A finished fence job of {@code ws} as the worker leaves it, in {@code store}: its digest, and the N-Triples of {@code content} as
     * its import.nt. {@code digest} is as given, so a test may name one the content does not have, since the writer does not recompute it.
     */
    static void fenceJob(StudioStore store, String ws, String job, String digest, Model content) {
        fenceJob(store, ws, job, digest, nTriples(content));
    }

    static org.apache.jena.query.Dataset dataset(Model defaultGraph) {
        org.apache.jena.query.Dataset d = org.apache.jena.query.DatasetFactory.create();
        d.getDefaultModel().add(defaultGraph);
        return d;
    }

    static String nTriples(Model content) {
        java.io.StringWriter nt = new java.io.StringWriter();
        RDFDataMgr.write(nt, content, Lang.NTRIPLES);
        return nt.toString();
    }

    static void fenceJob(StudioStore store, String ws, String job, String digest, String importNt) {
        String iri = org.nebularis.lattice.studio.store.Graphs.job(job);
        Model m = ModelFactory.createDefaultModel();
        org.apache.jena.rdf.model.Resource node = m.createResource(iri);
        node.addProperty(org.apache.jena.vocabulary.RDF.type, org.nebularis.lattice.studio.store.Cst.Job);
        node.addProperty(org.nebularis.lattice.studio.store.Cst.workspace, m.createResource(org.nebularis.lattice.studio.store.Graphs.workspace(ws)));
        node.addProperty(org.nebularis.lattice.studio.store.Cst.kind, org.nebularis.lattice.studio.store.Cst.Fence);
        node.addProperty(org.nebularis.lattice.studio.store.Cst.status, org.nebularis.lattice.studio.store.Cst.Succeeded);
        node.addProperty(org.nebularis.lattice.studio.store.Cst.digest, digest);
        if (importNt != null) {
            node.addProperty(org.nebularis.lattice.studio.store.Cst.artefact, m.createResource(iri + "#artefact-1")
                .addProperty(org.nebularis.lattice.studio.store.Cst.path, "import.nt").addProperty(org.nebularis.lattice.studio.store.Cst.mediaType, "application/n-triples")
                .addProperty(org.nebularis.lattice.studio.store.Cst.content, importNt));
        }
        store.write(java.util.List.of(), Map.of(iri, m));
    }

    static String id(long n) {
        return new UUID(0, n).toString();
    }

    ApiResponse send(String method, String path, Map<String, String> headers, String body) {
        return send(method, path, null, headers, body == null ? new byte[0] : body.getBytes(StandardCharsets.UTF_8));
    }

    ApiResponse send(String method, String path, String query, Map<String, String> headers, byte[] body) {
        ApiResponse response = api.handle(new ApiRequest(method, path, query, headers, body));
        return response;
    }

    ApiResponse get(String path) {
        return send("GET", path, Map.of(), null);
    }

    ApiResponse post(String path, String query, String body) {
        return send("POST", path, query, Map.of("content-type", TURTLE), body.getBytes(StandardCharsets.UTF_8));
    }

    /** Creates workspace 1 from a one-triple baseline. */
    ApiResponse createWorkspace(String slug) {
        Map<String, String> headers = new HashMap<>(Map.of("content-type", TURTLE));
        if (slug != null) {
            headers.put("slug", slug);
        }
        return send("POST", "/api/workspaces", null, headers, (PREFIXES + "ex:a ex:p ex:b .").getBytes(StandardCharsets.UTF_8));
    }

    ApiResponse put(String path, String ifMatch, String body) {
        Map<String, String> headers = new HashMap<>(Map.of("content-type", TURTLE));
        if (ifMatch != null) {
            headers.put("if-match", ifMatch);
        }
        return send("PUT", path, null, headers, body.getBytes(StandardCharsets.UTF_8));
    }

    static Model model(ApiResponse r) {
        return model(new String(r.body(), StandardCharsets.UTF_8));
    }

    static Model model(String turtle) {
        Model m = ModelFactory.createDefaultModel();
        RDFDataMgr.read(m, new StringReader(turtle), "urn:test:", Lang.TURTLE);
        return m;
    }

    static Path assetsDir(Path dir) throws IOException {
        Files.createDirectories(dir.resolve("samples"));
        Files.writeString(dir.resolve("vocabulary.ttl"), "@prefix ex: <https://example.org/> .\nex:v ex:p ex:o .\n");
        Files.writeString(dir.resolve("samples.ttl"), PREFIXES
            + "<urn:lattice:studio:sample:lending> a cst:Sample ; <http://www.w3.org/2000/01/rdf-schema#label> \"Lending\" .\n");
        Files.writeString(dir.resolve("samples/lending.ttl"), "@prefix ex: <https://example.org/> .\nex:loan ex:p ex:o .\n");
        // the summaries are a query read as they are listed (PM2), the staged one
        Files.createDirectories(dir.resolve("promotions"));
        Path staged = Path.of(System.getProperty("studio.assets"), "promotions");
        for (String name : new String[] {"workspace-summaries.rq", "promotions.ttl"}) {
            Files.copy(staged.resolve(name), dir.resolve("promotions").resolve(name), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        }
        return dir;
    }
}
