// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import org.apache.jena.query.Dataset;
import org.apache.jena.query.DatasetFactory;
import org.apache.jena.rdf.model.Model;
import org.apache.jena.rdf.model.ModelFactory;
import org.apache.jena.rdf.model.Resource;
import org.apache.jena.riot.Lang;
import org.apache.jena.riot.RDFDataMgr;
import org.apache.jena.vocabulary.RDF;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.nebularis.lattice.studio.api.ApiResponse;
import org.nebularis.lattice.studio.store.Cst;
import org.nebularis.lattice.studio.store.Graphs;
import org.nebularis.lattice.studio.writes.Command;
import org.nebularis.lattice.studio.writes.Reply;

/** A workspace's dependencies on published units, and the jobs that read them (ADR-A149 decision 5). */
class DependenciesTest {
    private static final String WS = Fixture.id(1);
    private static final String BASE = "/api/workspaces/" + WS;
    private static final String CONFIG = Fixture.PREFIXES
        + "ex:cfg <https://www.nebularis.org/neuro-semantic/lattice/surface#label> \"one\" .";
    private static final String UNIT = "https://example.org/unit/scheme";
    private static final String D1 = "0123456789abcdef";
    private static final String D2 = "fedcba9876543210";

    @TempDir Path dir;
    Fixture f;

    @BeforeEach
    void setUp() throws IOException {
        f = new Fixture(Fixture.assetsDir(dir));
        assertEquals(201, f.createWorkspace("Plan").status());
        assertEquals(204, f.put(BASE + "/graphs/surface", "\"0\"", CONFIG).status());
    }

    private static String version(String digest) {
        return UNIT + "/rev/1-" + digest;
    }

    private static Model content(String digest) {
        Model m = ModelFactory.createDefaultModel();
        m.createResource(version(digest)).addProperty(Cst.Fnd.hasIdentity, m.createResource(UNIT))
            .addProperty(m.createProperty("https://example.org/p"), digest);
        return m;
    }

    /** Publishes {@code digest} straight through the writer, as a finished publish job would. */
    private void published(String digest) {
        assertEquals(200, f.writes.send(Command.publish(WS, UNIT, version(digest), content(digest))).status());
    }

    private ApiResponse depend(String principal, String... iris) {
        StringBuilder ttl = new StringBuilder(Fixture.PREFIXES);
        for (String iri : iris) {
            ttl.append("<").append(Graphs.workspace(WS)).append("> cst:dependsOn <").append(iri).append("> .\n");
        }
        return dependBody(principal, ttl.toString());
    }

    private ApiResponse dependBody(String principal, String body) {
        Map<String, String> headers = new HashMap<>(Map.of("content-type", Fixture.TURTLE));
        if (principal != null) {
            headers.put("x-lattice-principal", principal);
        }
        return f.send("PUT", BASE + "/dependencies", null, headers, body.getBytes(StandardCharsets.UTF_8));
    }

    private Set<String> dependencies(ApiResponse r) {
        Model m = Fixture.model(r);
        return m.listObjectsOfProperty(m.createResource(Graphs.workspace(WS)), Cst.dependsOn).toList().stream()
            .map(o -> o.asResource().getURI()).collect(Collectors.toSet());
    }

    /** The context graphs of a job of {@code kind} that the workspace submits now. */
    private Set<String> contexts(String kind) {
        Map<String, String> headers = Map.of("content-type", Fixture.TURTLE);
        String query = "kind=" + kind + "&target=surface" + (kind.equals("publish") ? "&unit=" + UNIT : "");
        ApiResponse r = f.send("POST", BASE + "/jobs", query, headers, CONFIG.getBytes(StandardCharsets.UTF_8));
        assertEquals(202, r.status());
        String job = Graphs.job(r.headers().get("Location").substring("/api/jobs/".length()));
        Model m = f.store.graph(job);
        return m.listObjectsOfProperty(m.createResource(job), Cst.contextGraph).toList().stream()
            .map(o -> o.asResource().getURI()).collect(Collectors.toSet());
    }

    @Test
    void dependenciesOnALineageAndOnAVersionAreStoredAndReturned() {
        published(D1);
        ApiResponse r = depend(null, UNIT, version(D1));
        assertEquals(200, r.status());
        assertEquals(Set.of(UNIT, version(D1)), dependencies(r));
        assertEquals(Set.of(UNIT, version(D1)), dependencies(f.get(BASE)));
        assertEquals(200, dependBody(null, Fixture.PREFIXES).status(), "an empty body clears them");
        assertTrue(dependencies(f.get(BASE)).isEmpty());
    }

    @Test
    void anIriTheRegistryDoesNotHoldIs422() {
        published(D1);
        assertEquals(422, depend(null, "https://example.org/never").status());
        assertEquals(422, depend(null, version(D2)).status());
        assertTrue(dependencies(f.get(BASE)).isEmpty());
    }

    @Test
    void aBodyWithAnotherTripleOrABadIriIsRefused() {
        published(D1);
        assertEquals(400, dependBody(null, Fixture.PREFIXES + "<" + Graphs.workspace(WS) + "> cst:dependsOn <" + UNIT
            + "> ; cst:mode cst:Locked .").status());
        assertEquals(400, depend(null, "urn:lattice:studio:ws:x").status());
        assertEquals(400, dependBody(null, Fixture.PREFIXES + "<" + Graphs.workspace(WS) + "> cst:dependsOn \"" + UNIT + "\" .").status());
        assertTrue(dependencies(f.get(BASE)).isEmpty());
    }

    @Test
    void aReaderOfAReadOnlyWorkspaceMayNotSetThem() {
        published(D1);
        assertEquals(200, f.send("POST", BASE + "/access", "mode=read-only", Map.of(), new byte[0]).status());
        assertEquals(403, depend("reviewer", UNIT).status());
        assertEquals(200, depend(null, UNIT).status());
    }

    @Test
    void jobsNameTheCurrentVersionOfAFollowedLineageAndThePinnedVersionOfAPinnedOne() {
        published(D1);
        assertEquals(200, depend(null, UNIT).status());
        String first = Graphs.version(UNIT, D1);
        String second = Graphs.version(UNIT, D2);
        for (String kind : List.of("validate", "publish")) {
            assertTrue(contexts(kind).contains(first), kind);
        }
        assertTrue(contexts("publish").contains(Graphs.config(WS, "mapping")), "a publish job reads the other parts too");
        assertFalse(contexts("publish").contains(Graphs.config(WS, "surface")), "but not its own, which is its input");
        published(D2);
        for (String kind : List.of("validate", "publish")) {
            Set<String> c = contexts(kind);
            assertTrue(c.contains(second), kind);
            assertFalse(c.contains(first), kind);
        }
        assertEquals(200, depend(null, version(D1)).status());
        Set<String> pinned = contexts("validate");
        assertTrue(pinned.contains(first));
        assertFalse(pinned.contains(second));
    }

    private static String unit(int i) {
        return "https://example.org/unit/chain/" + i;
    }

    private static String digest(int i) {
        return String.format("%016x", i + 1);
    }

    private static String chainVersion(int i) {
        return unit(i) + "/rev/1-" + digest(i);
    }

    /** Publishes unit {@code i}'s only version through the writer, pinning each of the versions {@code pinned} names. */
    private void publishPinning(int i, int... pinned) {
        Model m = ModelFactory.createDefaultModel();
        Resource v = m.createResource(chainVersion(i));
        v.addProperty(Cst.Fnd.hasIdentity, m.createResource(unit(i)));
        for (int p : pinned) {
            v.addProperty(Cst.pins, m.createResource(chainVersion(p)));
        }
        assertEquals(200, f.writes.send(Command.publish(WS, unit(i), chainVersion(i), m)).status());
    }

    private Model submitted(String kind) {
        Map<String, String> headers = Map.of("content-type", Fixture.TURTLE);
        // A mapping's dry run reads its sample source from one document.
        boolean dryRun = kind.equals("dry-run");
        String query = "kind=" + kind + "&target=" + (dryRun ? "mapping" : "surface") + (kind.equals("publish") ? "&unit=" + UNIT : "");
        String body = dryRun ? CONFIG + "<urn:x:doc> a cst:ImportDocument ; cst:documentContent \"<urn:a> <urn:b> <urn:c> .\" ; cst:documentMediaType \"text/turtle\" .\n" : CONFIG;
        ApiResponse r = f.send("POST", BASE + "/jobs", query, headers, body.getBytes(StandardCharsets.UTF_8));
        assertEquals(202, r.status());
        return f.store.graph(Graphs.job(r.headers().get("Location").substring("/api/jobs/".length())));
    }

    private static Set<String> contextsOf(Model job) {
        return job.listObjectsOfProperty(Cst.contextGraph).toList().stream().map(o -> o.asResource().getURI())
            .filter(g -> g.startsWith(Graphs.VERSION_PREFIX)).collect(Collectors.toSet());
    }

    @Test
    void aJobReadsEachVersionAFollowedLineagePinsAsWellAsTheLineagesOwn() {
        // The second library reads the first, so its version pins the first's, and the workspace depends on the second alone.
        publishPinning(0);
        publishPinning(1, 0);
        publishPinning(2, 1, 0);
        assertEquals(200, depend(null, unit(1)).status());
        Set<String> chain = Set.of(Graphs.version(unit(1), digest(1)), Graphs.version(unit(0), digest(0)));
        for (String kind : List.of("validate", "compile", "dry-run", "publish")) {
            assertEquals(chain, contextsOf(submitted(kind)), kind);
        }
        // A dependency on a version reads its pins too, and a version two others pin is read once.
        assertEquals(200, depend(null, chainVersion(2), unit(1)).status());
        assertEquals(Set.of(Graphs.version(unit(2), digest(2)), Graphs.version(unit(1), digest(1)), Graphs.version(unit(0), digest(0))),
            contextsOf(submitted("compile")));
        // A pin the registry does not hold names no graph, and a job that reads nothing is unaffected.
        publishPinning(3, 9);
        assertEquals(200, depend(null, unit(3)).status());
        assertEquals(Set.of(Graphs.version(unit(3), digest(3))), contextsOf(submitted("validate")));
    }

    @Test
    void aMappingProposalReadsTheLibrariesOfTheDependenciesAsACompileDoesAndNoOtherProposerDoes() {
        publishPinning(0);
        publishPinning(1, 0);
        assertEquals(200, depend(null, unit(1)).status());
        String document = CONFIG + "<urn:x:doc> a cst:ImportDocument ; cst:documentRole cst:SourceVocabulary ; cst:documentContent \"<urn:a> <urn:b> <urn:c> .\" ; cst:documentMediaType \"text/turtle\" .\n";
        ApiResponse proposal = f.send("POST", BASE + "/jobs", "kind=propose&target=mapping-language-model", Map.of("content-type", Fixture.TURTLE), document.getBytes(StandardCharsets.UTF_8));
        assertEquals(202, proposal.status());
        Model job = f.store.graph(Graphs.job(proposal.headers().get("Location").substring("/api/jobs/".length())));
        Set<String> chain = Set.of(Graphs.version(unit(1), digest(1)), Graphs.version(unit(0), digest(0)));
        assertEquals(chain, contextsOf(job));
        assertEquals(chain, job.listObjectsOfProperty(Cst.contextGraph).toList().stream().map(o -> o.asResource().getURI()).collect(Collectors.toSet()),
            "the proposal reads the versions and nothing else, its input being the mapping part");
        ApiResponse rml = f.send("POST", BASE + "/jobs", "kind=propose&target=sentence-forms", Map.of("content-type", Fixture.TURTLE), CONFIG.getBytes(StandardCharsets.UTF_8));
        assertEquals(202, rml.status());
        assertEquals(Set.of(), contextsOf(f.store.graph(Graphs.job(rml.headers().get("Location").substring("/api/jobs/".length())))));
    }

    @Test
    void aCompileOfAVersionReadsWhatItPinsAndNothingOfTheWorkspace() {
        // The scheme's version pins the second library's, which pins the first's. The workspace follows another lineage and holds parts.
        publishPinning(0);
        publishPinning(1, 0);
        publishPinning(2, 1);
        publishPinning(5);
        assertEquals(200, depend(null, unit(5)).status());
        ApiResponse r = f.send("POST", BASE + "/jobs", "kind=compile&target=surface&version=" + chainVersion(2),
            Map.of("content-type", Fixture.TURTLE), new byte[0]);
        assertEquals(202, r.status());
        String job = Graphs.job(r.headers().get("Location").substring("/api/jobs/".length()));
        Model m = f.store.graph(job);
        Set<String> contexts = m.listObjectsOfProperty(m.createResource(job), Cst.contextGraph).toList().stream()
            .map(o -> o.asResource().getURI()).collect(Collectors.toSet());
        // Its pins and what they pin, and not itself, which is the job's input, the workspace's dependency, its parts or its imports.
        assertEquals(Set.of(Graphs.version(unit(1), digest(1)), Graphs.version(unit(0), digest(0))), contexts);
        assertTrue(m.contains(m.createResource(job), Cst.fromVersion, m.createResource(chainVersion(2))));
        // A draft's compile in the same workspace still reads the workspace's dependency.
        assertEquals(Set.of(Graphs.version(unit(5), digest(5))), contextsOf(submitted("compile")));
    }

    @Test
    void aCycleOfPinsEndsWhereItCloses() {
        publishPinning(0, 1);
        publishPinning(1, 0);
        assertEquals(200, depend(null, unit(0)).status());
        Model job = submitted("compile");
        assertEquals(Set.of(Graphs.version(unit(0), digest(0)), Graphs.version(unit(1), digest(1))), contextsOf(job));
        assertTrue(job.contains(job.createResource(job.listSubjectsWithProperty(RDF.type, Cst.Job).next().getURI()), Cst.status, Cst.Queued));
    }

    @Test
    void aLongChainOfPinsIsReadWhole() {
        int depth = 40;
        for (int i = depth - 1; i >= 0; i--) {
            if (i == depth - 1) {
                publishPinning(i);
            } else {
                publishPinning(i, i + 1);
            }
        }
        assertEquals(200, depend(null, unit(0)).status());
        Model job = submitted("validate");
        Resource node = job.listSubjectsWithProperty(RDF.type, Cst.Job).next();
        assertTrue(job.contains(node, Cst.status, Cst.Queued));
        assertEquals(depth, contextsOf(job).size());
    }

    @Test
    void theWriterAcceptsAVersionGraphAsContextAndRefusesAMalformedOne() {
        String good = Graphs.version(UNIT, D1);
        Reply ok = submitWith(good);
        assertEquals(200, ok.status(), ok.message());
        assertEquals(400, submitWith(Graphs.lineage(UNIT)).status(), "a lineage graph is not a version graph");
        assertEquals(400, submitWith(good + "0").status());
        assertEquals(400, submitWith(Graphs.VERSION_PREFIX + "ABC%2Frev%2F1-" + D1.toUpperCase()).status());
        assertEquals(400, submitWith(Graphs.workspace(Fixture.id(2)) + ":surface").status());
    }

    private Reply submitWith(String contextGraph) {
        String id = java.util.UUID.randomUUID().toString();
        String iri = Graphs.job(id);
        String input = Graphs.jobInput(id);
        Model job = ModelFactory.createDefaultModel();
        Resource node = job.createResource(iri);
        node.addProperty(RDF.type, Cst.Job);
        node.addProperty(Cst.workspace, job.createResource(Graphs.workspace(WS)));
        node.addProperty(Cst.configGraph, job.createResource(input));
        node.addProperty(Cst.baselineGraph, job.createResource(Graphs.baseline(WS)));
        node.addProperty(Cst.status, Cst.Queued);
        node.addProperty(Cst.contextGraph, job.createResource(contextGraph));
        Dataset d = DatasetFactory.create();
        d.addNamedModel(iri, job);
        d.addNamedModel(input, content(D1));
        return f.writes.send(Command.submitJob(WS, id, d));
    }
}
