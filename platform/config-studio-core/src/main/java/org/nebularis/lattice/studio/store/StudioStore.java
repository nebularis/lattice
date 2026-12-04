// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio.store;

import java.net.Authenticator;
import java.net.PasswordAuthentication;
import java.net.http.HttpClient;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.apache.jena.query.DatasetFactory;
import org.apache.jena.query.ParameterizedSparqlString;
import org.apache.jena.query.Query;
import org.apache.jena.rdf.model.Model;
import org.apache.jena.rdf.model.ModelFactory;
import org.apache.jena.rdfconnection.RDFConnection;
import org.apache.jena.rdfconnection.RDFConnectionFuseki;
import org.apache.jena.sparql.core.Quad;
import org.apache.jena.sparql.modify.request.UpdateDrop;
import org.apache.jena.sparql.modify.request.UpdateModify;
import org.apache.jena.sparql.syntax.ElementGroup;
import org.apache.jena.update.Update;
import org.apache.jena.update.UpdateRequest;

/**
 * The studio's dataset behind Jena's {@link RDFConnection}, in memory or on Fuseki through the same code.
 * Reads are constant CONSTRUCT queries with typed bindings and writes are {@link UpdateRequest}s built
 * from the typed API, never strings (PRI-55).
 */
public final class StudioStore implements AutoCloseable {
    private static final String PREFIXES = "PREFIX cst: <" + Cst.NS + ">\n";
    private static final String GRAPH_QUERY = "CONSTRUCT { ?s ?p ?o } WHERE { GRAPH ?g { ?s ?p ?o } }";
    private static final String PROMOTION_PREFIXES = PREFIXES + "PREFIX prm: <" + Promotions.NS + ">\n";
    /** The registry promotion, read as the lineage graphs hold it: {@code ?lineage cst:current ?version}. */
    private static final String REGISTRY_QUERY = PROMOTION_PREFIXES
        + "CONSTRUCT { ?lineage cst:current ?version } WHERE { GRAPH ?g { ?lineage prm:current ?version } }";
    private static final String HOLDERS_QUERY = PROMOTION_PREFIXES + """
        CONSTRUCT { ?w ?edge ?held } WHERE {
          GRAPH ?g {
            { ?w prm:dependsOn ?held . FILTER (?held = ?iri || STRSTARTS(STR(?held), CONCAT(STR(?iri), "/rev/"))) BIND (cst:dependsOn AS ?edge) }
            UNION
            { ?w prm:holdsImport ?held . FILTER (?held = ?iri) BIND (cst:holdsImport AS ?edge) }
          }
        }""";
    private static final String TERMS_QUERY = PROMOTION_PREFIXES + """
        SELECT ?concept ?label ?version WHERE {
          GRAPH ?g {
            ?concept prm:prefLabel ?label .
            OPTIONAL { ?concept prm:inScheme ?version }
            FILTER (CONTAINS(LCASE(STR(?label)), LCASE(?q)))
          }
        } ORDER BY ?label ?concept ?version LIMIT 50""";
    private static final String COMPILE_JOBS_QUERY = PREFIXES + """
        CONSTRUCT {
          ?job a cst:Job ; cst:kind cst:Compile ; cst:target ?target ; cst:status ?status ;
               cst:submittedAt ?submitted ; cst:startedAt ?started ; cst:finishedAt ?finished .
        } WHERE {
          GRAPH ?job {
            ?job a cst:Job ; cst:workspace ?ws ; cst:kind cst:Compile ; cst:target ?target ;
                 cst:status ?status ; cst:submittedAt ?submitted .
            OPTIONAL { ?job cst:startedAt ?started }
            OPTIONAL { ?job cst:finishedAt ?finished }
          }
        }""";

    private static final String UNFINISHED_JOBS_QUERY = PREFIXES + """
        CONSTRUCT {
          ?job a cst:Job ; cst:kind ?kind ; cst:target ?target ; cst:status ?status ; cst:submittedAt ?submitted ; cst:startedAt ?started ;
               cst:unit ?unit .
        } WHERE {
          GRAPH ?job {
            ?job a cst:Job ; cst:workspace ?ws ; cst:kind ?kind ; cst:status ?status ; cst:submittedAt ?submitted .
            OPTIONAL { ?job cst:target ?target }
            OPTIONAL { ?job cst:unit ?unit }
            OPTIONAL { ?job cst:startedAt ?started }
            FILTER (?status IN (cst:Queued, cst:Running))
          }
        }""";

    /** The jobs promotion, read as the job graphs hold it: {@code ?job cst:workspace ?ws}. */
    private static final String JOBS_OF_QUERY = PROMOTION_PREFIXES
        + "CONSTRUCT { ?job cst:workspace ?ws } WHERE { GRAPH ?g { ?job prm:workspace ?ws } }";
    /** The jobs of a workspace as their graphs hold them, which the writer deletes with it and so cannot take from a promotion that lags. */
    private static final String JOB_GRAPHS_OF_QUERY = PREFIXES
        + "CONSTRUCT { ?job cst:workspace ?ws } WHERE { GRAPH ?job { ?job a cst:Job ; cst:workspace ?ws } }";
    private static final String EXPIRED_JOBS_QUERY = PREFIXES + """
        CONSTRUCT { ?job cst:workspace ?ws } WHERE {
          GRAPH ?job { ?job a cst:Job ; cst:workspace ?ws ; cst:finishedAt ?finished }
          FILTER (?finished < ?cutoff)
        }""";

    private static final String VERSION_ROW_QUERY = "PREFIX pat: <" + org.nebularis.lattice.persistence.Namespaces.PAT + ">\n"
        + "SELECT ?seq ?deleted WHERE { GRAPH ?meta { ?root pat:seq ?seq OPTIONAL { ?root pat:deleted ?deleted } } }";
    /** The rows of given roots, which {@link #versionRows} binds by an inline VALUES ahead of the pattern, so each is an index lookup. */
    private static final String VERSION_ROWS_QUERY = "PREFIX pat: <" + org.nebularis.lattice.persistence.Namespaces.PAT + ">\n"
        + "SELECT ?root ?seq ?deleted WHERE { GRAPH ?meta { ?root pat:seq ?seq OPTIONAL { ?root pat:deleted ?deleted } } }";
    private static final String CLAIM_QUERY = "PREFIX pat: <" + org.nebularis.lattice.persistence.Namespaces.PAT + ">\n"
        + "SELECT ?rev WHERE { GRAPH ?txn { ?claim pat:rev ?rev } }";

    private static final String RECEIPTS_QUERY = PREFIXES
        + "SELECT ?id ?revision WHERE { GRAPH ?g { ?r cst:commandId ?id OPTIONAL { ?r cst:receiptRevision ?revision } } }";
    private static final String RECEIPT_DIGESTS_QUERY = PREFIXES
        + "SELECT ?id ?digest WHERE { GRAPH ?g { ?r cst:commandId ?id ; cst:requestDigest ?digest } }";
    private static final String RECEIPT_WROTE_QUERY = PREFIXES
        + "SELECT ?id ?wrote WHERE { GRAPH ?g { ?r cst:commandId ?id ; cst:wrote ?wrote } }";

    private static final String GRAPH_NAMES_QUERY = "SELECT DISTINCT ?g WHERE { GRAPH ?g { ?s ?p ?o } }";

    private final RDFConnection connection;

    public StudioStore(RDFConnection connection) {
        this.connection = connection;
    }

    public static StudioStore inMemory() {
        return new StudioStore(RDFConnection.connect(DatasetFactory.createTxnMem()));
    }

    public static StudioStore fuseki(String url, String dataset, String user, String password) {
        String base = url.endsWith("/") ? url.substring(0, url.length() - 1) : url;
        HttpClient.Builder client = HttpClient.newBuilder();
        if (user != null && password != null) {
            client.authenticator(new Authenticator() {
                @Override
                protected PasswordAuthentication getPasswordAuthentication() {
                    return new PasswordAuthentication(user, password.toCharArray());
                }
            });
        }
        return new StudioStore(RDFConnectionFuseki.create()
            .destination(base + "/" + dataset).httpClient(client.build()).build());
    }

    /** The triples of one named graph, empty when the graph does not exist, with each skolem IRI read as a blank node. */
    public Model graph(String graphIri) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(GRAPH_QUERY);
        query.setIri("g", graphIri);
        return Skolem.unskolemise(connection.queryConstruct(query.asQuery()));
    }

    /** As {@link #graph}, with each skolem IRI kept, which is how the graph is stored and what a delta is computed against. */
    public Model rawGraph(String graphIri) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(GRAPH_QUERY);
        query.setIri("g", graphIri);
        return connection.queryConstruct(query.asQuery());
    }

    /** The name of every named graph that holds a triple. */
    public java.util.SortedSet<String> graphNames() {
        java.util.SortedSet<String> out = new java.util.TreeSet<>();
        connection.querySelect(constant(GRAPH_NAMES_QUERY), row -> out.add(row.getResource("g").getURI()));
        return out;
    }

    /**
     * A copy of every named graph as stored, for a backup, each read by a query, since Fuseki's update service serves no
     * read of the whole dataset. The studio writes no triple to the default graph.
     */
    public org.apache.jena.query.Dataset snapshot() {
        org.apache.jena.query.Dataset copy = DatasetFactory.create();
        for (String name : graphNames()) {
            copy.addNamedModel(name, rawGraph(name));
        }
        return copy;
    }

    /** The {@code pat:seq} of {@code root}'s version row in {@code metaGraph}, empty when it has no row or the row is tombstoned. */
    public java.util.Optional<Long> versionSeq(String metaGraph, String root) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(VERSION_ROW_QUERY);
        query.setIri("meta", metaGraph);
        query.setIri("root", root);
        List<Long> out = new ArrayList<>();
        connection.querySelect(query.asQuery(), row -> {
            if (!(row.contains("deleted") && "true".equals(row.getLiteral("deleted").getLexicalForm()))) {
                out.add(row.getLiteral("seq").getLong());
            }
        });
        return out.stream().findFirst();
    }

    /** Whether {@code root} has a version row in {@code metaGraph} that is tombstoned, which no create can bring back. */
    public boolean tombstoned(String metaGraph, String root) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(VERSION_ROW_QUERY);
        query.setIri("meta", metaGraph);
        query.setIri("root", root);
        boolean[] out = {false};
        connection.querySelect(query.asQuery(), row -> {
            out[0] |= row.contains("deleted") && "true".equals(row.getLiteral("deleted").getLexicalForm());
        });
        return out[0];
    }

    /** Whether {@code root} has a version row in {@code metaGraph}, live or tombstoned. */
    public boolean hasVersionRow(String metaGraph, String root) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(VERSION_ROW_QUERY);
        query.setIri("meta", metaGraph);
        query.setIri("root", root);
        boolean[] out = {false};
        connection.querySelect(query.asQuery(), row -> out[0] = true);
        return out[0];
    }

    /**
     * The {@code pat:seq} of each live row among {@code roots}, by root, each root read in the meta graph it is keyed to, in one query.
     * Its cost is one lookup a root, however many rows the meta graphs hold.
     */
    public java.util.Map<String, Long> versionRows(Map<String, String> roots) {
        java.util.Map<String, Long> out = new java.util.HashMap<>();
        if (roots.isEmpty()) {
            return out;
        }
        Query query = constant(VERSION_ROWS_QUERY);
        org.apache.jena.sparql.core.Var meta = org.apache.jena.sparql.core.Var.alloc("meta");
        org.apache.jena.sparql.core.Var root = org.apache.jena.sparql.core.Var.alloc("root");
        org.apache.jena.sparql.syntax.ElementData values = new org.apache.jena.sparql.syntax.ElementData();
        values.add(meta);
        values.add(root);
        roots.forEach((r, g) -> values.add(org.apache.jena.sparql.engine.binding.BindingFactory.binding(
            meta, org.apache.jena.graph.NodeFactory.createURI(g), root, org.apache.jena.graph.NodeFactory.createURI(r))));
        ((ElementGroup) query.getQueryPattern()).getElements().add(0, values);
        connection.querySelect(query, row -> {
            if (!(row.contains("deleted") && "true".equals(row.getLiteral("deleted").getLexicalForm()))) {
                out.put(row.getResource("root").getURI(), row.getLiteral("seq").getLong());
            }
        });
        return out;
    }

    /** The {@code pat:rev} that transaction {@code txnId} claimed in {@code txnGraph}, empty when it has not claimed one. */
    public java.util.Optional<String> claimRev(String txnGraph, String txnId) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(CLAIM_QUERY);
        query.setIri("txn", txnGraph);
        query.setIri("claim", txnId);
        List<String> out = new ArrayList<>();
        connection.querySelect(query.asQuery(), row -> out.add(row.getResource("rev").getURI()));
        return out.stream().findFirst();
    }

    /**
     * Every published lineage with its current version (ADR-A149), from the promoted partitions of the lineages, which the write of
     * each lineage keeps (PM2). A promoted property appears in promoted partitions alone, so the read names no graph.
     */
    public Model registry() {
        return connection.queryConstruct(new ParameterizedSparqlString(REGISTRY_QUERY).asQuery());
    }

    /**
     * Each workspace's label, owner, mode, time and the sequence of each part and document, by {@code query}, the staged
     * {@code workspace-summaries.rq}, evaluated as it is read (PM2), since a summary joins a workspace to its parts' version rows.
     */
    public Model summaries(String query) {
        return connection.queryConstruct(new ParameterizedSparqlString(query).asQuery());
    }

    /** The workspaces that follow, pin or hold {@code iri}, as {@code ?w cst:dependsOn ?held} and {@code ?w cst:holdsImport ?held}. */
    public Model holders(String iri) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(HOLDERS_QUERY);
        query.setIri("iri", iri);
        return connection.queryConstruct(query.asQuery());
    }

    /** The concepts whose label contains {@code text}, in any case, at most 50, as {@code skos:prefLabel} and {@code skos:inScheme}. */
    public Model terms(String text) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(TERMS_QUERY);
        query.setLiteral("q", text);
        Model out = ModelFactory.createDefaultModel();
        connection.querySelect(query.asQuery(), row -> {
            var concept = out.createResource(row.getResource("concept").getURI());
            concept.addProperty(SKOS_LABEL, row.getLiteral("label"));
            if (row.contains("version")) {
                concept.addProperty(SKOS_IN_SCHEME, row.getResource("version"));
            }
        });
        return out;
    }

    private static final org.apache.jena.rdf.model.Property SKOS_LABEL =
        ModelFactory.createDefaultModel().createProperty("http://www.w3.org/2004/02/skos/core#prefLabel");
    private static final org.apache.jena.rdf.model.Property SKOS_IN_SCHEME =
        ModelFactory.createDefaultModel().createProperty("http://www.w3.org/2004/02/skos/core#inScheme");

    /** The compile jobs of one workspace, without their reports and artefacts: its jobs from their promoted partitions, each then read from its graph. */
    public Model compileJobs(String workspaceIri) {
        Model out = ModelFactory.createDefaultModel();
        jobsOf(workspaceIri).listSubjects().forEachRemaining(job -> {
            ParameterizedSparqlString query = new ParameterizedSparqlString(COMPILE_JOBS_QUERY);
            query.setIri("ws", workspaceIri);
            query.setIri("job", job.getURI());
            out.add(connection.queryConstruct(query.asQuery()));
        });
        return out;
    }

    /**
     * The jobs of one workspace that are queued or running, of every kind, without their inputs: what a view that opens reads to find
     * the job it started before it was closed (plan studio-worker-liveness, WL-Q5).
     */
    public Model unfinishedJobs(String workspaceIri) {
        Model out = ModelFactory.createDefaultModel();
        jobsOf(workspaceIri).listSubjects().forEachRemaining(job -> {
            ParameterizedSparqlString query = new ParameterizedSparqlString(UNFINISHED_JOBS_QUERY);
            query.setIri("ws", workspaceIri);
            query.setIri("job", job.getURI());
            out.add(connection.queryConstruct(query.asQuery()));
        });
        return out;
    }

    /** The jobs of one workspace, as {@code ?job cst:workspace ?ws}, from the promoted partitions of the jobs, kept by each job's write. */
    public Model jobsOf(String workspaceIri) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(JOBS_OF_QUERY);
        query.setIri("ws", workspaceIri);
        return connection.queryConstruct(query.asQuery());
    }

    /** The jobs of one workspace as their graphs hold them, which are the store's own answer and never lag. */
    public Model jobGraphsOf(String workspaceIri) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(JOB_GRAPHS_OF_QUERY);
        query.setIri("ws", workspaceIri);
        return connection.queryConstruct(query.asQuery());
    }

    /** The jobs that finished before {@code cutoff}, as {@code ?job cst:workspace ?ws}. */
    public Model expiredJobs(java.time.Instant cutoff) {
        ParameterizedSparqlString query = new ParameterizedSparqlString(EXPIRED_JOBS_QUERY);
        query.setLiteral("cutoff", cutoff.toString(), org.apache.jena.datatypes.xsd.XSDDatatype.XSDdateTime);
        return connection.queryConstruct(query.asQuery());
    }

    /** The graphs a query names as {@code ?src}, each once, which a promotion's reach query gives for the triples a write changes. */
    public java.util.SortedSet<String> sources(Query query) {
        java.util.SortedSet<String> out = new java.util.TreeSet<>();
        connection.querySelect(query, row -> out.add(row.getResource("src").getURI()));
        return out;
    }

    /** Applies one update request, which the store runs as one transaction. */
    public void update(UpdateRequest request) {
        connection.update(request);
    }

    /** For each command id with a receipt in the store, its receipt's revision, or 0 for a receipt without one. */
    public Map<String, Long> receipts(java.util.Collection<String> ids) {
        Map<String, Long> out = new java.util.HashMap<>();
        if (ids.isEmpty()) {
            return out;
        }
        Query query = constant(RECEIPTS_QUERY);
        org.apache.jena.sparql.core.Var id = org.apache.jena.sparql.core.Var.alloc("id");
        query.setValuesDataBlock(List.of(id), ids.stream().map(v -> org.apache.jena.sparql.engine.binding.BindingFactory
            .binding(id, org.apache.jena.graph.NodeFactory.createLiteralString(v))).toList());
        connection.querySelect(query, row -> out.put(row.getLiteral("id").getString(),
            row.contains("revision") ? row.getLiteral("revision").getLong() : 0L));
        return out;
    }

    /** For each command id whose receipt holds the digest of its request, that digest. A receipt from before digests has none. */
    public Map<String, String> receiptDigests(java.util.Collection<String> ids) {
        Map<String, String> out = new java.util.HashMap<>();
        if (ids.isEmpty()) {
            return out;
        }
        Query query = constant(RECEIPT_DIGESTS_QUERY);
        org.apache.jena.sparql.core.Var id = org.apache.jena.sparql.core.Var.alloc("id");
        query.setValuesDataBlock(List.of(id), ids.stream().map(v -> org.apache.jena.sparql.engine.binding.BindingFactory
            .binding(id, org.apache.jena.graph.NodeFactory.createLiteralString(v))).toList());
        connection.querySelect(query, row -> out.put(row.getLiteral("id").getString(), row.getLiteral("digest").getString()));
        return out;
    }

    /** For each command id with a receipt in the store, the graphs its receipt says the command wrote. */
    public Map<String, java.util.Set<String>> receiptWrote(java.util.Collection<String> ids) {
        Map<String, java.util.Set<String>> out = new java.util.HashMap<>();
        if (ids.isEmpty()) {
            return out;
        }
        Query query = constant(RECEIPT_WROTE_QUERY);
        org.apache.jena.sparql.core.Var id = org.apache.jena.sparql.core.Var.alloc("id");
        query.setValuesDataBlock(List.of(id), ids.stream().map(v -> org.apache.jena.sparql.engine.binding.BindingFactory
            .binding(id, org.apache.jena.graph.NodeFactory.createLiteralString(v))).toList());
        connection.querySelect(query, row -> {
            if (row.get("wrote").isURIResource()) {
                out.computeIfAbsent(row.getLiteral("id").getString(), k -> new java.util.HashSet<>()).add(row.getResource("wrote").getURI());
            }
        });
        return out;
    }

    /** Drops the graphs in {@code drops}, then replaces each graph in {@code replacements}, in one request. */
    public void write(List<String> drops, Map<String, Model> replacements) {
        UpdateRequest request = new UpdateRequest();
        for (String graph : drops) {
            request.add(drop(graph));
        }
        for (Map.Entry<String, Model> entry : replacements.entrySet()) {
            request.add(drop(entry.getKey()));
            if (!entry.getValue().isEmpty()) {
                request.add(insert(entry.getKey(), entry.getValue()));
            }
        }
        connection.update(request);
    }

    public void drop(List<String> graphs) {
        write(graphs, Map.of());
    }

    private static Query constant(String text) {
        return new ParameterizedSparqlString(text).asQuery();
    }

    /** {@code DROP SILENT GRAPH}, built from the typed API. */
    public static Update drop(String graphIri) {
        return new UpdateDrop(org.apache.jena.graph.NodeFactory.createURI(graphIri), true);
    }

    /**
     * INSERT with an empty pattern rather than INSERT DATA, which Fuseki refuses when the graph holds
     * blank nodes. The template's blank nodes are minted once, so the graph keeps its structure.
     */
    private static Update insert(String graphIri, Model model) {
        var graphNode = org.apache.jena.graph.NodeFactory.createURI(graphIri);
        UpdateModify update = new UpdateModify();
        List<Quad> quads = new ArrayList<>();
        model.getGraph().find().forEachRemaining(t -> quads.add(Quad.create(graphNode, t)));
        quads.forEach(q -> update.getInsertAcc().addQuad(q));
        update.setElement(new ElementGroup());
        return update;
    }

    public static Model emptyModel() {
        return ModelFactory.createDefaultModel();
    }

    @Override
    public void close() {
        connection.close();
    }
}
