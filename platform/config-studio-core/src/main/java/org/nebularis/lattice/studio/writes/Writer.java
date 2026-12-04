// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio.writes;

import java.time.Clock;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Supplier;
import java.util.regex.Pattern;
import org.apache.jena.datatypes.xsd.XSDDatatype;
import org.apache.jena.graph.Node;
import org.apache.jena.graph.NodeFactory;
import org.apache.jena.graph.Triple;
import org.apache.jena.rdf.model.Model;
import org.apache.jena.rdf.model.ModelFactory;
import org.apache.jena.rdf.model.Property;
import org.apache.jena.rdf.model.RDFNode;
import org.apache.jena.rdf.model.Resource;
import org.apache.jena.rdf.model.ResourceFactory;
import org.apache.jena.rdf.model.Statement;
import org.apache.jena.sparql.core.Quad;
import org.apache.jena.sparql.core.Var;
import org.apache.jena.sparql.expr.E_NotExists;
import org.apache.jena.sparql.modify.request.UpdateModify;
import org.apache.jena.sparql.syntax.Element;
import org.apache.jena.sparql.syntax.ElementFilter;
import org.apache.jena.sparql.syntax.ElementGroup;
import org.apache.jena.sparql.syntax.ElementNamedGraph;
import org.apache.jena.sparql.syntax.ElementPathBlock;
import org.apache.jena.update.Update;
import org.apache.jena.update.UpdateRequest;
import org.apache.jena.vocabulary.RDF;
import org.apache.jena.vocabulary.RDFS;
import org.nebularis.lattice.studio.model.Parts;
import org.nebularis.lattice.studio.model.Workspace;
import org.nebularis.lattice.studio.store.Cst;
import org.nebularis.lattice.studio.store.Graphs;
import org.nebularis.lattice.studio.store.Skolem;
import org.nebularis.lattice.studio.store.StudioOperations;
import org.nebularis.lattice.studio.store.StudioOperations.Family;
import org.nebularis.lattice.studio.store.StudioStore;

/**
 * Applies {@link Command}s to the store, a batch in one SPARQL Update request, so the batch costs one commit (TSD-44).
 * The writer of a partition is the only code that writes the graphs of the workspaces routed to it, and it checks every
 * command it receives, whatever its sender checked (STD-298).
 *
 * <p>A command on the workspace's aggregates, its description, parts and documents, or on the registry's lineage and version, runs one generated operation for
 * each aggregate through {@link StudioOperations}, each guarded by the aggregate's version row and in a transaction of its
 * own, {@code urn:txn:{command id}/{n}}. Its {@code cst:Receipt}, with its cause, sender and transaction time (PRI-54), is
 * the last operation, guarded on the claim of the command's last operation, so a guard that fails part way leaves no
 * receipt and the order of the operations leaves nothing a reader acts on (ADR-A149 decision 13). A command on a job
 * inserts its receipt first, only where its precondition holds, and its other operations are conditional on that
 * receipt. After the commit the receipts present are exactly the commands applied. A command whose receipt already exists
 * was applied before, and is answered from the receipt rather than applied again.
 */
public final class Writer {
    private static final Pattern SAMPLE_ID = Pattern.compile("[a-z0-9][a-z0-9-]*");
    private static final int MAX_LABEL = 500;
    private static final int MAX_TITLE = 200;
    private static final int MAX_DEPENDENCIES = 200;
    /** What a job update may change. Anything else on the job node is the service's and must stay as it wrote it. */
    private static final Set<Property> WORKER_PREDICATES = Set.of(
        Cst.status, Cst.startedAt, Cst.finishedAt, Cst.failureMessage, p("conforms"), p("report"), p("artefact"),
        Cst.lineage, Cst.version, Cst.digest, Cst.unitKind, p("pins"), Cst.declaresOntology, Cst.declaresVersion,
        p("gap"), p("resolution"), p("expansion"), p("testResult"));
    private static final List<String> CONFIGS = Workspace.CONFIGS;
    private static final Var S = Var.alloc("s");
    private static final Var P = Var.alloc("p");
    private static final Var O = Var.alloc("o");

    private static final Node CLAIM = NodeFactory.createURI(org.nebularis.lattice.persistence.Namespaces.PAT + "rev");

    private final StudioStore store;
    private final StudioOperations ops;
    private final org.nebularis.lattice.studio.store.Maintenance maintenance;
    private final Clock clock;
    private final java.util.function.Consumer<org.nebularis.lattice.outbox.CloudEvent> events;

    /** {@code maintenance} keeps the promotions of each source a command writes, in the command's request (PM2). */
    public Writer(StudioStore store, StudioOperations ops, org.nebularis.lattice.studio.store.Maintenance maintenance, Clock clock) {
        this(store, ops, maintenance, clock, e -> { });
    }

    /**
     * {@code events} is given each completion event once the request that applied its write has committed (PM3). A failure to publish
     * one is logged and never fails the write, since a subscriber that misses it still reads the job.
     */
    public Writer(StudioStore store, StudioOperations ops, org.nebularis.lattice.studio.store.Maintenance maintenance, Clock clock,
                  java.util.function.Consumer<org.nebularis.lattice.outbox.CloudEvent> events) {
        this.store = store;
        this.ops = ops;
        this.maintenance = maintenance;
        this.clock = clock;
        this.events = events;
    }

    public Reply apply(Command c) {
        return apply(List.of(c)).get(0);
    }

    /** One reply per command, in order. The commands that pass their checks are applied in one request. */
    public List<Reply> apply(List<Command> batch) {
        Reply[] replies = new Reply[batch.size()];
        Set<String> ids = new HashSet<>();
        for (Command c : batch) {
            if (c != null && Graphs.isId(c.id())) {
                ids.add(c.id());
            }
        }
        Map<String, Long> done = store.receipts(ids);
        Map<String, String> digests = done.isEmpty() ? Map.of() : store.receiptDigests(done.keySet());
        Batch b = new Batch();
        List<Command> resent = new ArrayList<>();
        for (int i = 0; i < batch.size(); i++) {
            Command c = batch.get(i);
            Reply refused = check(c);
            if (refused != null) {
                replies[i] = refused;
            } else if (done.containsKey(c.id())) {
                // A resend is answered from its receipt. An id the receipt holds for another request is refused (MSAI11-02).
                String held = digests.get(c.id());
                boolean same = held == null || held.equals(Codec.digest(c));
                replies[i] = same ? Reply.ok(done.get(c.id()))
                    : Reply.refused("the command id " + c.id() + " was applied before for another request, so this one is refused");
                if (same && (c.type() == Command.Type.DELETE_DOCUMENT || c.type() == Command.Type.DELETE_WORKSPACE)) {
                    resent.add(c);
                }
            } else {
                replies[i] = b.plan(i, c);
            }
        }
        Map<String, Long> applied = Map.of();
        List<Retired> pending = new ArrayList<>();
        if (!b.planned.isEmpty()) {
            b.fanOut();
            store.update(b.request);
            Map<String, Long> receipted = store.receipts(b.planned.keySet());
            b.planned.forEach((id, plan) -> replies[plan.index] = receipted.containsKey(id) ? plan.reply : plan.unapplied.get());
            b.retired.forEach((id, planned) -> {
                if (receipted.containsKey(id)) {
                    pending.addAll(planned);
                }
            });
            applied = receipted;
        }
        // A deletion answered from its receipt may follow a batch whose update committed and whose next step failed, so the
        // rows its tombstones lost are removed here too (MSAF7-01).
        pending.addAll(retiredBy(resent));
        finish(pending);
        for (Plan plan : b.planned.values()) {
            if (applied.containsKey(batch.get(plan.index).id())) {
                publish(batch.get(plan.index));
            }
        }
        return List.of(replies);
    }

    private void publish(Command c) {
        org.nebularis.lattice.outbox.CloudEvent event = StudioEvents.of(c, clock.instant());
        if (event == null) {
            return;
        }
        try {
            events.accept(event);
        } catch (RuntimeException e) {
            org.slf4j.LoggerFactory.getLogger(Writer.class).warn("the event for {} was not published: {}", event.subject(), e.getMessage());
        }
    }

    private static Reply check(Command c) {
        // A rebuild job names no workspace, so its submission, updates and deletion name the job alone.
        boolean rebuild = c != null && c.workspace() == null && c.job() != null
            && (c.type() == Command.Type.SUBMIT_JOB || c.type() == Command.Type.JOB_UPDATE || c.type() == Command.Type.DELETE_JOB);
        if (c == null || c.type() == null || (!rebuild && !Graphs.isId(c.workspace()))) {
            return Reply.refused("a write names a workspace by its id");
        }
        if (!Graphs.isId(c.id())) {
            return Reply.refused("a write carries its own id");
        }
        if (c.job() != null && !Graphs.isId(c.job())) {
            return Reply.refused("a write names a job by its id");
        }
        return null;
    }

    /** A command's place in the batch, the reply when its receipt is present after the commit, and the one when not. */
    private record Plan(int index, Reply reply, Supplier<Reply> unapplied) {
    }

    /** A tombstone a deletion planned, in transaction {@code txn}, with the cause and actor it records. */
    private record Retired(Family family, String root, String txn, String cause, String actor) {
        Retired again(int round) {
            return new Retired(family, root, txn + "-again-" + round, cause, actor);
        }
    }

    /** How many more times a deletion's lost tombstone is planned, each time at the revision the row then has. */
    private static final int TOMBSTONE_ROUNDS = 3;

    /**
     * The tombstones of deletions applied, whose row is still live because a write of the same part or document moved its
     * revision first, planned again at the revision that write left, so the deletion wins while the row is live (MSAF6-01).
     * The description no longer names the row, so no reader acts on it meanwhile. Each round reads the rows in one query and
     * is one request, and each tombstone in it is guarded as before. A row still live after the last round is logged and left.
     */
    private void finish(List<Retired> pending) {
        for (int round = 1; !pending.isEmpty(); round++) {
            Map<String, Family> roots = new HashMap<>();
            pending.forEach(r -> roots.put(r.root(), r.family()));
            Map<String, Long> rows = ops.seqs(store, roots);
            UpdateRequest request = new UpdateRequest();
            List<Retired> next = new ArrayList<>();
            for (Retired r : pending) {
                Long live = rows.get(r.root());
                if (live == null) {
                    continue;
                }
                if (round > TOMBSTONE_ROUNDS) {
                    org.slf4j.LoggerFactory.getLogger(Writer.class).warn("{} is still live at revision {} after its deletion, and is left", r.root(), live);
                    continue;
                }
                Retired again = r.again(round);
                ops.tombstone(r.family(), r.root(), live, again.txn(), r.cause(), r.actor()).forEach(request::add);
                logDrops(r.family(), r.root(), live).forEach(request::add);
                next.add(again);
            }
            if (next.isEmpty()) {
                return;
            }
            store.update(request);
            pending.clear();
            pending.addAll(next);
        }
    }

    /**
     * The rows that deletions answered from their receipts retire, which no plan in this batch holds: each part's and
     * document's graph its receipt says it wrote. A deleted workspace's description is tombstoned, so the receipt is what
     * still names its documents. A deleted id is never used again (MSA-F9, MSA-F15), so a row among them still live is one its
     * tombstone lost.
     */
    private List<Retired> retiredBy(List<Command> resent) {
        if (resent.isEmpty()) {
            return List.of();
        }
        Map<String, Set<String>> wrote = store.receiptWrote(resent.stream().map(Command::id).toList());
        List<Retired> out = new ArrayList<>();
        for (Command c : resent) {
            String ws = c.workspace();
            java.util.SortedMap<String, Family> roots = new java.util.TreeMap<>();
            for (String graph : wrote.getOrDefault(c.id(), Set.of())) {
                for (String name : Workspace.GRAPHS) {
                    if (graph.equals(Graphs.config(ws, name))) {
                        roots.put(Graphs.partRoot(ws, name), Family.PART);
                    }
                }
                String doc = Graphs.documentIdOfGraph(ws, graph);
                if (doc != null) {
                    roots.put(Graphs.document(ws, doc), Family.DOCUMENT);
                }
            }
            int k = 0;
            for (Map.Entry<String, Family> root : roots.entrySet()) {
                out.add(new Retired(root.getValue(), root.getKey(), "urn:txn:" + c.id() + "/resent/" + (++k), Graphs.receipt(c.id()), actor(c)));
            }
        }
        return out;
    }

    /** Drops the patch log of {@code root} up to the revision its tombstone at {@code revision} mints. */
    private List<Update> logDrops(Family f, String root, long revision) {
        List<Update> drops = new ArrayList<>();
        for (long k = 1; k <= revision + 1; k++) {
            drops.add(StudioStore.drop(ops.revision(f, root, k) + "/add"));
            drops.add(StudioStore.drop(ops.revision(f, root, k) + "/del"));
        }
        return drops;
    }

    /** The commands of one request, and what the writer knows of each workspace and job as the batch would leave them. */
    private final class Batch {
        final UpdateRequest request = new UpdateRequest();
        final Map<String, Plan> planned = new LinkedHashMap<>();
        final Map<String, Optional<Workspace>> workspaces = new HashMap<>();
        final Map<String, Optional<Model>> jobs = new HashMap<>();
        /** The registry graphs of lineages, as the batch would leave them, so two publishes of one lineage see each other. */
        final Map<String, Model> lineages = new HashMap<>();
        /** The sequence of the descriptions the batch has moved, by root, so two commands on one workspace see each other. */
        final Map<String, Long> seqs = new HashMap<>();
        /** The parts and documents as stored, skolemised, as the batch would leave them, the base of the next delta. */
        final Map<String, Model> rawGraphs = new HashMap<>();
        /** The tombstones each deletion planned, by command id, which {@link #finish} plans again where a write moved the row first. */
        final Map<String, List<Retired>> retired = new HashMap<>();
        /** The triples the batch adds and removes, collected only where some promotion reads across graphs, since only then can a write reach another source (PM-2). */
        final List<org.apache.jena.graph.Triple> delta = new ArrayList<>();

        /**
         * A graph the batch leaves as {@code after}, so what it adds and removes is what the promotions that read across graphs name their other
         * sources from. Nothing is read or kept where no promotion does, which is every promotion of the studio's own.
         */
        void changed(String graph, Model after) {
            if (!maintenance.reaches()) {
                return;
            }
            Model before = rawGraphs.computeIfAbsent(graph, store::rawGraph);
            before.difference(after).getGraph().find().forEachRemaining(delta::add);
            after.difference(before).getGraph().find().forEachRemaining(delta::add);
            rawGraphs.put(graph, after);
        }

        /** A graph the batch empties. */
        void cleared(String graph) {
            changed(graph, ModelFactory.createDefaultModel());
        }

        /** What a delta replace asserted and retracted. */
        void changed(Model asserted, Model retracted) {
            if (maintenance.reaches()) {
                asserted.getGraph().find().forEachRemaining(delta::add);
                retracted.getGraph().find().forEachRemaining(delta::add);
            }
        }

        /**
         * Keeps the rows of every other source the batch reaches, last in the request so they read the world the whole batch leaves. A
         * promotion that reads across graphs names them with its reach query, run over the store as it is before the request, which is
         * exact for the triples the batch changes (see {@code Maintenance.reach}). One writer applies a workspace's writes in order, so the
         * work is added to the write and contends with no other writer.
         */
        void fanOut() {
            if (delta.isEmpty()) {
                return;
            }
            for (String family : maintenance.reachingFamilies()) {
                Set<String> reached = new java.util.TreeSet<>();
                for (org.apache.jena.query.Query query : maintenance.reach(family, delta)) {
                    reached.addAll(store.sources(query));
                }
                reached.stream().filter(g -> family.equals(Graphs.familyOf(g))).forEach(g -> maintenance.keep(family, g).forEach(request::add));
            }
        }

        Optional<Workspace> workspace(String id) {
            return workspaces.computeIfAbsent(id, k -> Optional.ofNullable(ops.workspace(store, k)));
        }

        long seq(Family f, String root) {
            return seqs.computeIfAbsent(root, r -> ops.seq(store, f, r).orElse(0L));
        }

        /** Whether {@code root} has a version row in the store, live or tombstoned, or is tombstoned by a deletion earlier in this batch. */
        boolean hasRow(Family f, String root) {
            return retired.values().stream().flatMap(List::stream).anyMatch(r -> r.root().equals(root)) || ops.hasRow(store, f, root);
        }

        /** The operations of one command in order, each in a transaction of its own (PB-D10), and its receipt after them. */
        final class Steps {
            final Command c;
            final List<Update> updates = new ArrayList<>();
            final List<String> wrote = new ArrayList<>();
            String first;
            String last;
            private int n;

            Steps(Command c) {
                this.c = c;
            }

            /** Adds what {@code build} makes of the next transaction id, which writes {@code graph}. */
            void op(String graph, java.util.function.Function<String, List<Update>> build) {
                String txn = "urn:txn:" + c.id() + "/" + (++n);
                updates.addAll(build.apply(txn));
                wrote.add(graph);
                first = first == null ? txn : first;
                last = txn;
            }

            void raw(Update u) {
                updates.add(u);
            }

            /** Adds the operations, then the receipt, guarded on the claim of the last operation. */
            void commit(String receipts, Long revision) {
                commit(receipts, last, revision);
            }

            void commit(String receipts, String claim, Long revision) {
                updates.forEach(request::add);
                keep(wrote);
                Node claimed = iri(claim);
                receipt(c, receipts, quad(ops.txnGraph(), claimed, CLAIM, Var.alloc("claimed")), wrote, revision);
            }
        }

        /** The promotions of each source among {@code graphs}, kept in the request after their writes (PM2). */
        void keep(java.util.Collection<String> graphs) {
            new java.util.LinkedHashSet<>(graphs).forEach(g -> {
                String family = Graphs.familyOf(g);
                if (family != null) {
                    maintenance.keep(family, g).forEach(request::add);
                }
            });
        }

        Optional<Model> job(String id) {
            return jobs.computeIfAbsent(id, k -> {
                Model m = store.graph(Graphs.job(k));
                return m.isEmpty() ? Optional.empty() : Optional.of(m);
            });
        }

        /** Null when the command is planned, otherwise the reply it gets without being applied. */
        Reply plan(int index, Command c) {
            Reply denied = access(c);
            if (denied != null) {
                return denied;
            }
            return switch (c.type()) {
                case CREATE -> create(index, c);
                case SAVE -> save(index, c);
                case PATCH -> patch(index, c);
                case IMPORT -> importing(index, c);
                case SAVE_DOCUMENT -> saveDocument(index, c);
                case DELETE_DOCUMENT -> deleteDocument(index, c);
                case DELETE_WORKSPACE -> deleteWorkspace(index, c);
                case SUBMIT_JOB -> submitJob(index, c);
                case JOB_UPDATE -> jobUpdate(index, c);
                case DELETE_JOB -> deleteJob(index, c);
                case SET_ACCESS -> setAccess(index, c);
                case PUBLISH -> publish(index, c);
                case SET_DEPENDENCIES -> setDependencies(index, c);
                case FENCE -> fence(index, c);
                case RELEASE -> release(index, c);
            };
        }

        /**
         * Null when the command's principal may make it, else the refusal (ADR-A149 decision 9). A command with no
         * principal is the worker's, for a job it was given. A workspace a principal may not read is not found by them.
         */
        private Reply access(Command c) {
            if (c.principal() == null || c.workspace() == null || c.type() == Command.Type.CREATE || c.type() == Command.Type.IMPORT) {
                return null;
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return null;
            }
            Workspace ws = found.get();
            if (!ws.readableBy(c.principal(), c.admin())) {
                return Reply.notFound();
            }
            boolean allowed = switch (c.type()) {
                case SAVE, PATCH, SAVE_DOCUMENT, DELETE_DOCUMENT, PUBLISH, SET_DEPENDENCIES, FENCE, RELEASE -> ws.writableBy(c.principal(), c.admin());
                case DELETE_WORKSPACE, SET_ACCESS -> ws.managedBy(c.principal(), c.admin());
                default -> true;
            };
            return allowed ? null : Reply.forbidden(c.principal() + " may not " + c.type().wire + " in this workspace, which is " + ws.mode());
        }

        /** A workspace's mode in {@code part}, and its owner in {@code label}, which only an administrator moves. */
        private Reply setAccess(int index, Command c) {
            if (!Workspace.MODES.contains(c.part()) || named(c).hasNext() || !c.body().getDefaultModel().isEmpty()) {
                return Reply.refused("a change of access names one of " + Workspace.MODES + " and carries no graph");
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Workspace ws = found.get();
            String owner = c.label() == null ? ws.owner() : c.label();
            if (!java.util.Objects.equals(owner, ws.owner()) && !c.admin()) {
                return Reply.forbidden("only an administrator gives a workspace another owner");
            }
            if (owner == null && !Workspace.SHARED.equals(c.part())) {
                return Reply.refused("a workspace with no owner stays shared");
            }
            return describeOnly(index, c, ws.withAccess(owner, c.part()));
        }

        /** A workspace's dependencies, replaced by the {@code cst:dependsOn} triples of the body. */
        private Reply setDependencies(int index, Command c) {
            Model body = c.body().getDefaultModel();
            Resource node = body.createResource(Graphs.workspace(c.workspace()));
            Set<String> iris = new java.util.TreeSet<>();
            boolean clean = named(c).hasNext() == false && body.size() == body.listStatements(node, Cst.dependsOn, (RDFNode) null).toList().size();
            for (Statement st : body.listStatements(node, Cst.dependsOn, (RDFNode) null).toList()) {
                clean &= st.getObject().isURIResource();
                if (clean) {
                    iris.add(st.getResource().getURI());
                }
            }
            if (!clean || iris.size() > MAX_DEPENDENCIES) {
                return Reply.refused("a change of dependencies is at most " + MAX_DEPENDENCIES + " cst:dependsOn triples of the workspace");
            }
            for (String iri : iris) {
                if (!Graphs.isUnitIri(iri) && !isVersionOfUnit(iri)) {
                    return Reply.refused("a dependency is a published unit or one of its versions: " + iri);
                }
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            return describeOnly(index, c, found.get().withDependencies(iris));
        }

        /**
         * Imported RDF into the import of each digest, which is stored once since the same digest is the same content (a create
         * over an existing import writes nothing), and then the workspace's holding of all of them with their labels and what their
         * documents declare, in one replacement of the description. The imports come first, so a guard that fails part way leaves no
         * import named by a description that was not written. What a document declares is read from its fence job in the store.
         */
        private Reply fence(int index, Command c) {
            List<Command.Fenced> imports;
            List<Model> contents = new ArrayList<>();
            try {
                imports = fenced(c);
                for (Command.Fenced held : imports) {
                    contents.add(Skolem.skolemise(content(held)));
                }
            } catch (IllegalArgumentException e) {
                return Reply.refused(e.getMessage());
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Workspace updated = found.get();
            Steps s = new Steps(c);
            for (int i = 0; i < imports.size(); i++) {
                Command.Fenced held = imports.get(i);
                Model content = contents.get(i);
                String root = Graphs.importGraph(held.digest());
                updated = updated.withImport(root, held.label(), declared(held.job()));
                changed(Graphs.importedGraph(held.digest()), content);
                s.op(Graphs.importedGraph(held.digest()), txn -> ops.create(Family.IMPORT, root, content, txn));
            }
            describe(s, updated, false);
            s.commit(Graphs.receipts(updated.id()), null);
            Workspace result = updated;
            workspaces.put(result.id(), Optional.of(result));
            return planned(index, c, Reply.ok(), () -> changed(result.id()));
        }

        /**
         * The imports a fence command holds, or an {@link IllegalArgumentException} saying why it is not one. A fence carries no part and no
         * named graph, and names each import by its root with its label and its fence job in the default graph. Every job must be a finished
         * fence job of this workspace that digested that import, and the import's content is the job's {@code import.nt} read from the store,
         * never anything the command carries (PRI-75).
         */
        private List<Command.Fenced> fenced(Command c) {
            if (c.part() != null || named(c).hasNext()) {
                throw new IllegalArgumentException("a fence names its imports by their fence jobs and carries no part and no graph");
            }
            Model entries = c.body().getDefaultModel();
            Set<String> roots = new java.util.TreeSet<>();
            for (Statement st : entries.listStatements().toList()) {
                boolean known = (st.getPredicate().equals(RDFS.label) && st.getObject().isLiteral()) || (st.getPredicate().equals(Cst.job) && st.getObject().isURIResource());
                if (!known || !st.getSubject().isURIResource() || !Graphs.isImportGraph(st.getSubject().getURI())) {
                    throw new IllegalArgumentException("a fence names each import by its root, with its label and its fence job and nothing else");
                }
                roots.add(st.getSubject().getURI());
            }
            if (roots.isEmpty() || roots.size() > Command.MAX_FENCED) {
                throw new IllegalArgumentException("a fence holds 1 to " + Command.MAX_FENCED + " imports");
            }
            List<Command.Fenced> out = new ArrayList<>();
            for (String root : roots) {
                String digest = root.substring(Graphs.IMPORT_PREFIX.length());
                Resource node = entries.createResource(root);
                List<RDFNode> labels = entries.listObjectsOfProperty(node, RDFS.label).toList();
                List<RDFNode> jobs = entries.listObjectsOfProperty(node, Cst.job).toList();
                if (labels.size() != 1 || jobs.size() != 1) {
                    throw new IllegalArgumentException("an import of a fence has one label and one fence job: " + root);
                }
                String job = jobs.get(0).asResource().getURI();
                String id = job.startsWith(Graphs.job("")) ? job.substring(Graphs.job("").length()) : null;
                if (!Graphs.isId(id)) {
                    throw new IllegalArgumentException("a fence job is named by its id: " + job);
                }
                Optional<Model> held = job(id);
                Resource jobNode = ResourceFactory.createResource(job);
                if (held.isEmpty() || !held.get().contains(jobNode, Cst.workspace, ResourceFactory.createResource(Graphs.workspace(c.workspace())))
                    || !held.get().contains(jobNode, Cst.kind, Cst.Fence) || !held.get().contains(jobNode, Cst.status, Cst.Succeeded)
                    || !held.get().contains(jobNode, Cst.digest, digest)) {
                    throw new IllegalArgumentException("an import of a fence comes from a finished fence job of this workspace that digested it: " + root);
                }
                out.add(new Command.Fenced(digest, labelOf(labels.get(0).asLiteral().getLexicalForm()), id));
            }
            return out;
        }

        /**
         * The graph fence job {@code held.job()} digested, read from the job's one {@code import.nt} artefact in the store. The artefact must be
         * present, be the only one of its path, parse as N-Triples and hold a triple, or the command is refused.
         */
        private Model content(Command.Fenced held) {
            Model m = job(held.job()).orElseThrow();
            Resource node = m.createResource(Graphs.job(held.job()));
            List<String> texts = new ArrayList<>();
            for (RDFNode o : m.listObjectsOfProperty(node, Cst.artefact).toList()) {
                if (o.isResource() && o.asResource().hasLiteral(Cst.path, "import.nt")) {
                    List<RDFNode> values = m.listObjectsOfProperty(o.asResource(), Cst.content).toList();
                    texts.add(values.size() == 1 && values.get(0).isLiteral() ? values.get(0).asLiteral().getLexicalForm() : null);
                }
            }
            if (texts.size() != 1 || texts.get(0) == null) {
                throw new IllegalArgumentException("the fence job of an import has exactly one import.nt with its content: " + Graphs.importGraph(held.digest()));
            }
            Model content = ModelFactory.createDefaultModel();
            try {
                org.apache.jena.riot.RDFParser.create().source(new java.io.ByteArrayInputStream(texts.get(0).getBytes(java.nio.charset.StandardCharsets.UTF_8)))
                    .lang(org.apache.jena.riot.Lang.NTRIPLES).base("urn:lattice:studio:input:").strict(true).parse(content);
            } catch (org.apache.jena.riot.RiotException e) {
                throw new IllegalArgumentException("the import.nt of a fence job does not parse as N-Triples: " + Graphs.importGraph(held.digest()));
            }
            if (content.isEmpty()) {
                throw new IllegalArgumentException("the import.nt of a fence job holds no triple: " + Graphs.importGraph(held.digest()));
            }
            return content;
        }

        private String labelOf(String label) {
            if (label.length() > MAX_TITLE) {
                throw new IllegalArgumentException("an import's label is at most " + MAX_TITLE + " characters");
            }
            return label;
        }

        /**
         * What the document of fence job {@code id} declares, as the job's graph in the store says it, or null when it says none. The
         * ontology IRI and the version IRI each count when the job gives exactly one IRI, and the version only with its ontology.
         */
        private Workspace.Declared declared(String id) {
            Model m = job(id).orElseThrow();
            Resource node = m.createResource(Graphs.job(id));
            String ontology = singleIri(m, node, Cst.declaresOntology);
            return ontology == null ? null : new Workspace.Declared(ontology, singleIri(m, node, Cst.declaresVersion));
        }

        private String singleIri(Model m, Resource node, Property p) {
            List<RDFNode> values = m.listObjectsOfProperty(node, p).toList();
            return values.size() == 1 && values.get(0).isURIResource() ? values.get(0).asResource().getURI() : null;
        }

        /** The workspace stops holding an import. The import stays, since other workspaces may hold it and it is never tombstoned. */
        private Reply release(int index, Command c) {
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty() || !Graphs.isDigest(c.part()) || !found.get().imports().containsKey(Graphs.importGraph(c.part()))) {
                return Reply.notFound();
            }
            return describeOnly(index, c, found.get().withImport(Graphs.importGraph(c.part()), null));
        }

        /** A command that only changes the description. */
        private Reply describeOnly(int index, Command c, Workspace updated) {
            Steps s = new Steps(c);
            describe(s, updated, false);
            s.commit(Graphs.receipts(updated.id()), null);
            workspaces.put(updated.id(), Optional.of(updated));
            return planned(index, c, Reply.ok(), () -> changed(updated.id()));
        }

        /** The reply for a command whose receipt is absent although its precondition held when it was read, since another writer moved the workspace. */
        private Reply changed(String id) {
            return ops.workspace(store, id) == null ? Reply.notFound() : Reply.refused("the workspace changed while the command was applied, so send it again");
        }

        private boolean isVersionOfUnit(String iri) {
            int at = iri.lastIndexOf("/rev/1-");
            return at > 0 && Graphs.isUnitIri(iri.substring(0, at)) && iri.substring(at + 7).matches("[0-9a-f]{16}");
        }

        /** The description first created or replaced, as the last step of a command that writes one. */
        private void describe(Steps s, Workspace updated, boolean create) {
            String root = Graphs.workspace(updated.id());
            Model body = Skolem.skolemise(updated.stored());
            changed(Graphs.description(updated.id()), body);
            if (create) {
                s.op(Graphs.description(updated.id()), txn -> ops.create(Family.DESCRIPTION, root, body, txn));
                seqs.put(root, 1L);
            } else {
                long seq = seq(Family.DESCRIPTION, root);
                s.op(Graphs.description(updated.id()), txn -> ops.replace(Family.DESCRIPTION, root, seq, body, null, null, txn));
                seqs.put(root, seq + 1);
            }
        }

        /** Part or document {@code root} created when {@code expect} is 0, otherwise replaced by its delta from what the batch leaves it as, so only what changed is written. */
        /** Whether {@code body} is what part or document {@code root} already holds, so a save of it changes nothing (STD-309). */
        private boolean unchanged(Family f, String root, Model body) {
            Model next = Skolem.skolemise(body);
            Model old = rawGraphs.computeIfAbsent(ops.graph(f, root), store::rawGraph);
            return next.difference(old).isEmpty() && old.difference(next).isEmpty();
        }

        private void write(Steps s, Family f, String root, long expect, Model body) {
            String graph = ops.graph(f, root);
            Model next = Skolem.skolemise(body);
            if (expect == 0) {
                changed(next, ModelFactory.createDefaultModel());
                s.op(graph, txn -> ops.create(f, root, next, txn));
            } else {
                Model old = rawGraphs.computeIfAbsent(graph, store::rawGraph);
                Model asserted = next.difference(old);
                Model retracted = old.difference(next);
                changed(asserted, retracted);
                if (asserted.isEmpty() && retracted.isEmpty()) {
                    // A delta that changes nothing is never sent (STD-309). A row that must still move, a document whose description
                    // changed, takes the whole replace.
                    s.op(graph, txn -> ops.replace(f, root, expect, next, null, null, txn));
                } else {
                    s.op(graph, txn -> ops.replaceDelta(f, root, expect, next, asserted, retracted, txn));
                }
            }
            rawGraphs.put(graph, next);
        }

        private Reply create(int index, Command c) {
            if (c.label() == null || c.label().isBlank() || c.label().length() > MAX_LABEL || c.at() == null) {
                return Reply.refused("a creation carries a label of at most " + MAX_LABEL + " characters and a time");
            }
            if (c.sample() != null && !SAMPLE_ID.matcher(c.sample()).matches()) {
                return Reply.refused("a sample id is lower-case letters, digits and hyphens");
            }
            if (named(c).hasNext()) {
                return Reply.refused("a creation carries the baseline alone, in the default graph");
            }
            Model baseline = c.body().getDefaultModel();
            List<String> strangers = Parts.strangers(baseline, "baseline", 5);
            if (!strangers.isEmpty()) {
                return Reply.refused("the baseline holds terms of another part: " + String.join(", ", strangers));
            }
            if (workspace(c.workspace()).isPresent()) {
                return Reply.refused("the workspace exists");
            }
            Workspace ws = Workspace.created(c.workspace(), c.label(), c.at(), c.sample(), c.principal());
            Steps s = new Steps(c);
            write(s, Family.PART, Graphs.partRoot(ws.id(), "baseline"), 0, baseline);
            describe(s, ws, true);
            s.commit(Graphs.receipts(ws.id()), 1L);
            workspaces.put(ws.id(), Optional.of(ws));
            return planned(index, c, Reply.ok(1), () -> Reply.refused("the workspace exists"));
        }

        /**
         * A part changed by a patch, what is added and what is removed against the revision the browser read (DR-Q5 (c)). The next state
         * is the stored part with the removed triples taken out and the added ones put in, and it is written by its delta as a save is, so
         * it passes the same checks. A patch cannot name a stored blank node, so one holding a blank node is refused, and the browser
         * sends the whole part instead. Removing a triple the part does not hold, or adding one it holds, changes nothing. A dataset keeps
         * no empty graph, so a side that is absent is empty.
         */
        private Reply patch(int index, Command c) {
            String part = c.part();
            Model added = c.body().containsNamedModel(Command.PATCH_ADD) ? c.body().getNamedModel(Command.PATCH_ADD) : ModelFactory.createDefaultModel();
            Model removed = c.body().containsNamedModel(Command.PATCH_DEL) ? c.body().getNamedModel(Command.PATCH_DEL) : ModelFactory.createDefaultModel();
            boolean alone = true;
            for (Iterator<Resource> names = c.body().listModelNames(); names.hasNext(); ) {
                String name = names.next().getURI();
                alone &= Command.PATCH_ADD.equals(name) || Command.PATCH_DEL.equals(name);
            }
            if (part == null || !Workspace.GRAPHS.contains(part) || c.expect() == null || c.at() == null || !alone
                || !c.body().getDefaultModel().isEmpty()) {
                return Reply.refused("a patch names a part, the revision it expects and a time, and carries an add graph and a del graph alone");
            }
            if (Skolem.hasBlank(added) || Skolem.hasBlank(removed)) {
                return Reply.refused("a patch names no blank node, so a part holding one is saved whole");
            }
            List<String> strangers = Parts.strangers(added, part, 5);
            if (!strangers.isEmpty()) {
                return Reply.refused("the patch adds terms of another part: " + String.join(", ", strangers));
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Workspace ws = found.get();
            if (ws.revision(part) != c.expect() || c.expect() == 0) {
                return Reply.stale(ws.revision(part));
            }
            String root = Graphs.partRoot(ws.id(), part);
            String graph = ops.graph(Family.PART, root);
            Model old = rawGraphs.computeIfAbsent(graph, store::rawGraph);
            Model next = ModelFactory.createDefaultModel().add(old).remove(removed).add(added);
            if (unchanged(Family.PART, root, next)) {
                return Reply.ok(c.expect());
            }
            long revision = ws.revision(part) + 1;
            Steps s = new Steps(c);
            write(s, Family.PART, root, c.expect(), next);
            s.commit(Graphs.receipts(ws.id()), revision);
            workspaces.put(ws.id(), Optional.of(ws.revised(part, revision)));
            String id = ws.id();
            return planned(index, c, Reply.ok(revision), () -> {
                Workspace now = ops.workspace(store, id);
                return now == null ? Reply.notFound() : Reply.stale(now.revision(part));
            });
        }

        /** A part is created or replaced, and its version row moves with it. The description is not written, so saves of two parts never contend. */
        private Reply save(int index, Command c) {
            String part = c.part();
            if (part == null || !Workspace.GRAPHS.contains(part) || c.expect() == null || c.at() == null || named(c).hasNext()) {
                return Reply.refused("a save names a graph of the workspace, the revision it expects and a time, and carries the graph alone");
            }
            Model graph = c.body().getDefaultModel();
            List<String> strangers = Parts.strangers(graph, part, 5);
            if (!strangers.isEmpty()) {
                return Reply.refused("the graph holds terms of another part: " + String.join(", ", strangers));
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Workspace ws = found.get();
            if (ws.revision(part) != c.expect()) {
                return Reply.stale(ws.revision(part));
            }
            if (c.expect() != 0 && unchanged(Family.PART, Graphs.partRoot(ws.id(), part), graph)) {
                return Reply.ok(c.expect());
            }
            long next = ws.revision(part) + 1;
            Steps s = new Steps(c);
            write(s, Family.PART, Graphs.partRoot(ws.id(), part), c.expect(), graph);
            s.commit(Graphs.receipts(ws.id()), next);
            workspaces.put(ws.id(), Optional.of(ws.revised(part, next)));
            String id = ws.id();
            return planned(index, c, Reply.ok(next), () -> {
                Workspace now = ops.workspace(store, id);
                return now == null ? Reply.notFound() : Reply.stale(now.revision(part));
            });
        }

        /** A document's graph, and its node in the description when it is new or its title or template changed. */
        private Reply saveDocument(int index, Command c) {
            String doc = c.part();
            if (!Graphs.isId(doc) || c.expect() == null || c.at() == null || c.label() == null || c.label().isBlank()
                || c.label().length() > MAX_TITLE || c.sample() == null || !SAMPLE_ID.matcher(c.sample()).matches() || named(c).hasNext()) {
                return Reply.refused("a document's save names the document, the revision it expects, a time, its title and its template, and carries its graph alone");
            }
            Model graph = c.body().getDefaultModel();
            String problem = documentProblem(graph, doc);
            if (problem != null) {
                return Reply.refused(problem);
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Workspace ws = found.get();
            if (ws.documentRevision(doc) != c.expect()) {
                return Reply.stale(ws.documentRevision(doc));
            }
            long next = c.expect() + 1;
            Workspace.Document held = ws.documents().get(doc);
            String root = Graphs.document(ws.id(), doc);
            // A create over a version row writes nothing, so an id that has one is refused before the description could list the
            // document. A deleted document's row stays tombstoned (MSA-F9), and one whose tombstone lost stays live and unlisted
            // until the deletion removes it (MSA-F15). A row this command's own create wrote, the command's first step, on a
            // delivery whose description step lost, is the command's, and its resend completes it (MSAF6-02).
            if (held == null && c.expect() == 0 && hasRow(Family.DOCUMENT, root) && ops.claimed(store, "urn:txn:" + c.id() + "/1").isEmpty()) {
                return Reply.refused("the document was deleted, so its id cannot be used again");
            }
            boolean described = held != null && held.title().equals(c.label()) && held.template().equals(c.sample());
            if (described && c.expect() != 0 && unchanged(Family.DOCUMENT, Graphs.document(ws.id(), doc), graph)) {
                return Reply.ok(c.expect());
            }
            Workspace updated = described ? ws.documentRevised(doc, next)
                : ws.withDocument(doc, new Workspace.Document(c.label(), c.sample(), next, c.at()), c.at());
            Steps s = new Steps(c);
            write(s, Family.DOCUMENT, Graphs.document(ws.id(), doc), c.expect(), graph);
            if (!described) {
                describe(s, updated, false);
            }
            s.commit(Graphs.receipts(ws.id()), next);
            workspaces.put(ws.id(), Optional.of(updated));
            String id = ws.id();
            return planned(index, c, Reply.ok(next), () -> {
                Workspace now = ops.workspace(store, id);
                if (now == null) {
                    return Reply.notFound();
                }
                if (now.documentRevision(doc) != c.expect()) {
                    return Reply.stale(now.documentRevision(doc));
                }
                // The document's own row says which it was: tombstoned, the id was deleted meanwhile, and otherwise another
                // command moved the description the save was guarded on, and a resend completes it (MSAF6-02).
                return ops.tombstoned(store, Family.DOCUMENT, root) ? Reply.refused("the document was deleted, so its id cannot be used again")
                    : changed(id);
            });
        }

        /**
         * The description without the document, then the document tombstoned and its patch log dropped. The receipt is guarded on
         * the description's step, since once the description no longer lists the document no reader finds it, and a tombstone
         * that a save of the document beat is planned again after the commit (MSAF6-01).
         */
        private Reply deleteDocument(int index, Command c) {
            String doc = c.part();
            if (!Graphs.isId(doc) || named(c).hasNext() || !c.body().getDefaultModel().isEmpty()) {
                return Reply.refused("a document's deletion names the document and carries no graph");
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty() || !found.get().documents().containsKey(doc)) {
                return Reply.notFound();
            }
            Workspace ws = found.get();
            Steps s = new Steps(c);
            describe(s, ws.withDocument(doc, null, ws.modifiedAt()), false);
            retire(s, c, Family.DOCUMENT, Graphs.document(ws.id(), doc), ws.documentRevision(doc), Graphs.documentGraph(ws.id(), doc));
            s.commit(Graphs.receipts(ws.id()), s.first, null);
            workspaces.put(ws.id(), Optional.of(ws.withDocument(doc, null, ws.modifiedAt())));
            return planned(index, c, Reply.ok(), () -> changed(ws.id()));
        }

        /** Tombstones a part or document that has a version row, at {@code revision}, then drops its patch log graphs, up to the tombstone's. */
        private void retire(Steps s, Command c, Family f, String root, long revision, String graph) {
            if (revision == 0) {
                return;
            }
            cleared(graph);
            s.op(graph, txn -> ops.tombstone(f, root, revision, txn, Graphs.receipt(c.id()), actor(c)));
            retired.computeIfAbsent(c.id(), k -> new ArrayList<>()).add(new Retired(f, root, s.last, Graphs.receipt(c.id()), actor(c)));
            retireLog(s, f, root, revision);
        }

        private void retireLog(Steps s, Family f, String root, long revision) {
            logDrops(f, root, revision).forEach(s::raw);
        }

        /** An import's graphs are named by their roots, under the new workspace's id, which {@code ImportedWorkspace} gave them. */
        private Reply importing(int index, Command c) {
            String id = c.workspace();
            if (c.at() == null || c.label() == null || c.label().isBlank() || c.label().length() > MAX_LABEL
                || !c.body().getDefaultModel().isEmpty()) {
                return Reply.refused("an import carries a label, a time and named graphs only");
            }
            if (workspace(id).isPresent()) {
                return Reply.refused("the workspace exists");
            }
            Workspace ws = Workspace.from(id, c.body().getNamedModel(Graphs.workspace(id)));
            if (ws == null) {
                return Reply.refused("the import holds no workspace description");
            }
            Map<String, Model> parts = new LinkedHashMap<>();
            Map<String, Model> documents = new LinkedHashMap<>();
            for (Iterator<Resource> it = named(c); it.hasNext(); ) {
                String name = it.next().getURI();
                String part = partOf(id, name, ws);
                if (part == null) {
                    return Reply.refused("the import holds a graph that is not one of its workspace's: " + name);
                }
                Model graph = c.body().getNamedModel(name);
                if (part.equals("document")) {
                    String problem = documentProblem(graph, Graphs.documentId(id, name));
                    if (problem != null) {
                        return Reply.refused(problem);
                    }
                    documents.put(Graphs.documentId(id, name), graph);
                } else if (!part.equals("workspace")) {
                    List<String> strangers = Parts.strangers(graph, part, 5);
                    if (!strangers.isEmpty()) {
                        return Reply.refused("the " + part + " graph holds terms of another part: " + String.join(", ", strangers));
                    }
                    parts.put(part, graph);
                }
            }
            // An export leaves out a graph with no triple, and a workspace always has its baseline.
            parts.putIfAbsent("baseline", ModelFactory.createDefaultModel());
            Steps s = new Steps(c);
            Map<String, Long> partRevisions = new HashMap<>();
            Map<String, Long> documentRevisions = new HashMap<>();
            for (String name : Workspace.GRAPHS) {
                if (parts.containsKey(name)) {
                    write(s, Family.PART, Graphs.partRoot(id, name), 0, parts.get(name));
                    partRevisions.put(name, 1L);
                }
            }
            documents.forEach((doc, graph) -> {
                write(s, Family.DOCUMENT, Graphs.document(id, doc), 0, graph);
                documentRevisions.put(doc, 1L);
            });
            Workspace stamped = ws.as(id, c.label(), c.at(), c.principal());
            describe(s, stamped, true);
            s.commit(Graphs.receipts(id), null);
            workspaces.put(id, Optional.of(stamped.withRevisions(partRevisions, documentRevisions)));
            return planned(index, c, Reply.ok(), () -> Reply.refused("the workspace exists"));
        }

        /**
         * The description is tombstoned first, so the receipt, which is guarded on its claim, says the workspace is gone. Then each part
         * and document with a version row is tombstoned and its patch log dropped, and the jobs and the workspace's receipts are
         * cleared. The receipt is kept in the store's own receipt graph. A tombstone that a save of its part or document beat is
         * planned again after the commit (MSAF6-01).
         */
        private Reply deleteWorkspace(int index, Command c) {
            String id = c.workspace();
            Optional<Workspace> found = workspace(id);
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Workspace ws = found.get();
            Steps s = new Steps(c);
            String root = Graphs.workspace(id);
            long described = seq(Family.DESCRIPTION, root);
            cleared(Graphs.description(id));
            s.op(Graphs.description(id), txn -> ops.tombstone(Family.DESCRIPTION, root, described, txn, Graphs.receipt(c.id()), actor(c)));
            retireLog(s, Family.DESCRIPTION, root, described);
            for (String name : Workspace.GRAPHS) {
                retire(s, c, Family.PART, Graphs.partRoot(id, name), ws.revision(name), Graphs.config(id, name));
            }
            ws.documents().forEach((doc, d) -> retire(s, c, Family.DOCUMENT, Graphs.document(id, doc), d.revision(), Graphs.documentGraph(id, doc)));
            List<String> cleared = new ArrayList<>();
            store.jobGraphsOf(Graphs.workspace(id)).listSubjects().forEachRemaining(job -> {
                String jobId = job.getURI().substring(Graphs.JOB_PREFIX.length());
                cleared.add(Graphs.job(jobId));
                cleared.add(Graphs.jobInput(jobId));
                cleared.add(Graphs.jobRecord(jobId));
                cleared.add(Graphs.jobReceipts(jobId));
                jobs.put(jobId, Optional.empty());
            });
            cleared.add(Graphs.receipts(id));
            s.wrote.addAll(cleared);
            cleared.forEach(this::cleared);
            s.commit(Graphs.STORE_RECEIPTS, s.first, null);
            cleared.forEach(g -> request.add(clear(g, mine(c, Graphs.STORE_RECEIPTS))));
            keep(cleared);
            workspaces.put(id, Optional.empty());
            seqs.remove(root);
            return planned(index, c, Reply.ok(), () -> changed(id));
        }

        /** A rebuild job names no workspace, target or input, and its graph is the only one it carries. */
        private Reply submitRebuild(int index, Command c) {
            String jobIri = Graphs.job(c.job());
            if (!names(c).equals(Set.of(jobIri)) || !c.body().getDefaultModel().isEmpty()) {
                return Reply.refused("a rebuild job's submission carries its job graph only");
            }
            Model description = c.body().getNamedModel(jobIri);
            Resource job = description.createResource(jobIri);
            if (!description.contains(job, RDF.type, Cst.Job) || !description.contains(job, Cst.kind, Cst.Rebuild)
                || !description.contains(job, Cst.status, Cst.Queued) || description.contains(job, Cst.workspace)
                || description.contains(job, Cst.target) || description.contains(job, Cst.configGraph)) {
                return Reply.refused("a rebuild job is a cst:Job of kind cst:Rebuild with the status Queued, and names no workspace, target or input");
            }
            if (job(c.job()).isPresent()) {
                return Reply.refused("the job exists");
            }
            String receipts = Graphs.jobReceipts(c.job());
            receipt(c, receipts, group(notExists(quad(jobIri, iri(jobIri), RDF.type.asNode(), Cst.Job.asNode()))), List.of(jobIri), null);
            changed(jobIri, description);
            request.add(insert(jobIri, description, mine(c, receipts)));
            jobs.put(c.job(), Optional.of(description));
            return planned(index, c, Reply.ok(), () -> Reply.refused("the job exists"));
        }

        private Reply submitJob(int index, Command c) {
            if (c.workspace() == null) {
                return submitRebuild(index, c);
            }
            String jobIri = Graphs.job(c.job());
            String input = Graphs.jobInput(c.job());
            if (!names(c).equals(Set.of(jobIri, input)) || !c.body().getDefaultModel().isEmpty()) {
                return Reply.refused("a job's submission carries its job graph and its input graph only");
            }
            Optional<Workspace> found = workspace(c.workspace());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Workspace ws = found.get();
            Model description = c.body().getNamedModel(jobIri);
            Resource job = description.createResource(jobIri);
            if (!description.contains(job, RDF.type, Cst.Job)
                || !description.contains(job, Cst.workspace, description.createResource(Graphs.workspace(ws.id())))
                || !description.contains(job, Cst.configGraph, description.createResource(input))
                || !description.contains(job, Cst.baselineGraph, description.createResource(ws.baselineGraph()))
                || !description.contains(job, Cst.status, Cst.Queued)) {
                return Reply.refused("a job names its workspace, its own input, the workspace's baseline and the status Queued");
            }
            Set<RDFNode> contexts = Set.copyOf(description.listObjectsOfProperty(job, Cst.contextGraph).toList());
            Set<RDFNode> parts = CONFIGS.stream().map(part -> (RDFNode) description.createResource(Graphs.config(ws.id(), part))).collect(java.util.stream.Collectors.toSet());
            Set<String> held = ws.imports().keySet().stream().map(Graphs::importedGraphOf).collect(java.util.stream.Collectors.toSet());
            if (!contexts.stream().allMatch(g -> parts.contains(g) || (g.isURIResource() && Graphs.isVersionGraph(g.asResource().getURI()))
                || (g.isURIResource() && held.contains(g.asResource().getURI())))) {
                return Reply.refused("a job's context graphs are configuration parts of its workspace, versions in the registry, or imports the workspace holds");
            }
            if (job(c.job()).isPresent()) {
                return Reply.refused("the job exists");
            }
            String receipts = Graphs.jobReceipts(c.job());
            Element guard = group(exists(ws.id()), notExists(quad(jobIri, iri(jobIri), RDF.type.asNode(), Cst.Job.asNode())));
            receipt(c, receipts, guard, List.of(jobIri, input), null);
            changed(jobIri, description);
            changed(input, c.body().getNamedModel(input));
            request.add(insert(jobIri, description, mine(c, receipts)));
            request.add(insert(input, c.body().getNamedModel(input), mine(c, receipts)));
            keep(List.of(jobIri));
            jobs.put(c.job(), Optional.of(description));
            return planned(index, c, Reply.ok(), () -> Reply.refused("the workspace is gone, or the job exists"));
        }

        /**
         * A job's status and results, from the worker or from the service when the job could not be handed over. A job
         * deleted meanwhile stays deleted. Everything on the job node but what {@link #WORKER_PREDICATES} names must be as
         * the service wrote it, so an update cannot move a job to another workspace or point it at another graph. A job that
         * succeeded keeps its status and results: a second worker that took the job for lost may write {@code Failed} after the
         * first has finished, and the update is dropped, with no receipt and no event. The rule is checked from the job as read,
         * for the reply, and again in the guard of the update's receipt, so a second writer that applied the job's success
         * after that read still finds the update dropped (TD-181).
         */
        private Reply jobUpdate(int index, Command c) {
            String jobIri = Graphs.job(c.job());
            String recordIri = Graphs.jobRecord(c.job());
            Set<String> names = names(c);
            boolean rebuild = c.workspace() == null;
            // A rebuild job's update may carry promoted partitions beside its own graph, and no other job's update may carry one.
            boolean carries = rebuild ? names.contains(jobIri) && names.stream().allMatch(n -> n.equals(jobIri) || Graphs.isPromoted(n) || n.equals(Graphs.PROMOTED_RECORD))
                : names.equals(Set.of(jobIri)) || names.equals(Set.of(jobIri, recordIri));
            if (!carries || !c.body().getDefaultModel().isEmpty()) {
                return Reply.refused("a job's update carries its job graph, an assemble job's its record graph, and a rebuild job's promoted partitions, only");
            }
            Optional<Model> found = job(c.job());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Model existing = found.get();
            if (!ownsJob(existing, jobIri, c)) {
                return Reply.refused(rebuild ? "the job is not a rebuild job" : "the job is not this workspace's");
            }
            Model update = c.body().getNamedModel(jobIri);
            if (!sameValues(serviceTriples(existing, jobIri), serviceTriples(update, jobIri))) {
                return Reply.refused("a job's update may change only its status and results");
            }
            Resource node = existing.createResource(jobIri);
            if (existing.contains(node, Cst.status, Cst.Succeeded) && !update.contains(node, Cst.status, Cst.Succeeded)) {
                return Reply.ok();
            }
            for (String name : names) {
                if (Graphs.isPromoted(name) && c.body().getNamedModel(name).listStatements().toList().stream()
                    .anyMatch(st -> st.getSubject().isAnon() || st.getObject().isAnon())) {
                    return Reply.refused("a promoted partition holds IRIs and literals only: " + name);
                }
            }
            Model record = names.contains(recordIri) ? c.body().getNamedModel(recordIri) : null;
            if (record != null) {
                if (!existing.contains(existing.createResource(jobIri), Cst.kind, Cst.Assemble)) {
                    return Reply.refused("only an assemble job's update carries a record graph");
                }
                String term = foreignTerm(record);
                if (term != null) {
                    return Reply.refused("a record graph holds a term that is not Wording's, PROV's or Foundation's: " + term);
                }
            }
            String receipts = Graphs.jobReceipts(c.job());
            // The rule the read above applied, in the request's guard, so it holds whatever another writer applied since that read.
            boolean succeeds = update.contains(update.createResource(jobIri), Cst.status, Cst.Succeeded);
            Element guard = succeeds ? ownerGuard(c, jobIri)
                : group(ownerGuard(c, jobIri), notExists(quad(jobIri, iri(jobIri), Cst.status.asNode(), Cst.Succeeded.asNode())));
            receipt(c, receipts, guard, names.stream().sorted().toList(), null);
            changed(jobIri, update);
            request.add(clear(jobIri, mine(c, receipts)));
            request.add(insert(jobIri, update, mine(c, receipts)));
            for (String name : names) {
                if (Graphs.isPromoted(name) || name.equals(Graphs.PROMOTED_RECORD)) {
                    request.add(clear(name, mine(c, receipts)));
                    request.add(insert(name, c.body().getNamedModel(name), mine(c, receipts)));
                }
            }
            if (record != null) {
                changed(recordIri, record);
                request.add(clear(recordIri, mine(c, receipts)));
                request.add(insert(recordIri, record, mine(c, receipts)));
            }
            if (rebuild && update.contains(update.createResource(jobIri), Cst.status, Cst.Succeeded)) {
                // A rebuild that succeeded has nothing left to read, so the update that writes its promotions deletes the job
                // and its receipts too, last, which saves the service a request and the store a commit for every rebuild.
                List<String> graphs = List.of(jobIri, Graphs.jobInput(c.job()), Graphs.jobRecord(c.job()), receipts);
                graphs.forEach(this::cleared);
                graphs.forEach(g -> request.add(clear(g, mine(c, receipts))));
                jobs.put(c.job(), Optional.empty());
                return planned(index, c, Reply.ok(), () -> store.graph(jobIri).isEmpty() ? Reply.ok() : Reply.notFound());
            }
            jobs.put(c.job(), Optional.of(update));
            // A request the guard refused found the job gone, or found that it had succeeded, where the update is dropped as above.
            return planned(index, c, Reply.ok(), () -> succeeded(store.graph(jobIri), jobIri) ? Reply.ok() : Reply.notFound());
        }

        /**
         * One version of a lineage into the registry, as two generated operations and the receipt (ADR-A149 decision 13). The
         * version's graph is created first and is immutable, so one that exists is reused. The lineage's graph holds its identity,
         * its versions, the current one and the chain of publication events, and is created or replaced at the sequence the writer
         * read, so a publication that lost a race gets no receipt and the chain never forks. A version that is already current
         * changes nothing and answers "current".
         */
        private Reply publish(int index, Command c) {
            String lineage = c.part();
            String version = c.label();
            if (!Graphs.isUnitIri(lineage) || version == null || named(c).hasNext()) {
                return Reply.refused("a publication names a lineage that is an absolute http, https or urn IRI the studio did not mint, a version, and carries the version's graph alone");
            }
            if (!version.matches(Pattern.quote(lineage) + "/rev/1-[0-9a-f]{16}")) {
                return Reply.refused("a version is its lineage's IRI, /rev/1- and 16 lower-case hexadecimal digits");
            }
            Model content = c.body().getDefaultModel();
            if (!content.contains(content.createResource(version), Cst.Fnd.hasIdentity, content.createResource(lineage))) {
                return Reply.refused("a version's graph states that the version has the lineage as its identity");
            }
            if (workspace(c.workspace()).isEmpty()) {
                return Reply.notFound();
            }
            String lineageGraph = Graphs.lineage(lineage);
            // The row is read before the graph, so a lineage replaced between the two reads fails the replace's guard
            // and is never overwritten from a graph older than the row.
            long rowSeq = seq(Family.LINEAGE, lineage);
            Model registry = lineages.computeIfAbsent(lineage, k -> store.graph(lineageGraph));
            Resource unit = registry.createResource(lineage);
            Resource previous = registry.listObjectsOfProperty(unit, Cst.current).toList().stream()
                .filter(RDFNode::isURIResource).map(RDFNode::asResource).findFirst().orElse(null);
            long last = 0;
            Resource lastEvent = null;
            for (Statement s : registry.listStatements(null, Cst.sequence, (RDFNode) null).toList()) {
                if (s.getObject().isLiteral() && s.getObject().asLiteral().getLong() > last) {
                    last = s.getObject().asLiteral().getLong();
                    lastEvent = s.getSubject();
                }
            }
            if (previous != null && previous.getURI().equals(version)) {
                return new Reply(200, last, "current");
            }
            long next = last + 1;
            String digest = version.substring(version.length() - 16);
            String versionGraph = Graphs.version(lineage, digest);
            String event = lineage + "/evt/e1/" + String.format("%06d", next);
            Model add = ModelFactory.createDefaultModel();
            add.createResource(lineage).addProperty(RDF.type, Cst.Fnd.PersistentIdentity)
                .addProperty(Cst.Fnd.hasVersion, add.createResource(version)).addProperty(Cst.current, add.createResource(version));
            Resource e = add.createResource(event).addProperty(RDF.type, Cst.Publication).addProperty(RDF.type, Cst.Prov.Activity)
                .addLiteral(Cst.sequence, add.createTypedLiteral(next))
                .addProperty(Cst.Prov.generated, add.createResource(version))
                .addProperty(Cst.fromWorkspace, add.createResource(Graphs.workspace(c.workspace())))
                .addProperty(Cst.publishedAt, add.createTypedLiteral(clock.instant().toString(), XSDDatatype.XSDdateTime));
            if (c.principal() != null) {
                e.addProperty(Cst.principal, c.principal());
            }
            if (lastEvent != null) {
                e.addProperty(Cst.previousPublication, add.createResource(lastEvent.getURI()));
            }
            if (previous != null) {
                add.createResource(previous.getURI()).addProperty(Cst.Fnd.supersededBy, add.createResource(version));
            }
            // A version published again after being superseded is no longer superseded.
            registry.removeAll(unit, Cst.current, null);
            registry.removeAll(registry.createResource(version), Cst.Fnd.supersededBy, null);
            registry.add(add);
            Model body = Skolem.skolemise(registry);
            Steps s = new Steps(c);
            // The same digest is the same content, so a version whose row exists is left as it is and an orphan is reused.
            changed(versionGraph, Skolem.skolemise(content));
            changed(lineageGraph, body);
            s.op(versionGraph, txn -> ops.create(Family.VERSION, version, Skolem.skolemise(content), txn));
            s.op(lineageGraph, txn -> rowSeq == 0
                ? ops.create(Family.LINEAGE, lineage, body, txn)
                : ops.replace(Family.LINEAGE, lineage, rowSeq, body, null, null, txn));
            s.commit(Graphs.receipts(c.workspace()), next);
            seqs.put(lineage, rowSeq + 1);
            return planned(index, c, Reply.ok(next), () -> {
                lineages.remove(lineage);
                seqs.remove(lineage);
                return Reply.refused("the lineage was published meanwhile, so publish again");
            });
        }

        private Reply deleteJob(int index, Command c) {
            String jobIri = Graphs.job(c.job());
            Optional<Model> found = job(c.job());
            if (found.isEmpty()) {
                return Reply.notFound();
            }
            Model existing = found.get();
            boolean rebuild = c.workspace() == null;
            if (!ownsJob(existing, jobIri, c)) {
                return Reply.refused(rebuild ? "the job is not a rebuild job" : "the job is not this workspace's");
            }
            List<String> graphs = List.of(jobIri, Graphs.jobInput(c.job()), Graphs.jobRecord(c.job()), Graphs.jobReceipts(c.job()));
            // A rebuild job belongs to no workspace, so its receipts are its own and go with it, and its deletion leaves none.
            String receipts = rebuild ? Graphs.jobReceipts(c.job()) : Graphs.receipts(c.workspace());
            receipt(c, receipts, ownerGuard(c, jobIri), graphs, null);
            graphs.forEach(this::cleared);
            graphs.forEach(g -> request.add(clear(g, mine(c, receipts))));
            keep(graphs);
            jobs.put(c.job(), Optional.empty());
            return planned(index, c, Reply.ok(), rebuild ? () -> store.graph(jobIri).isEmpty() ? Reply.ok() : Reply.notFound() : Reply::notFound);
        }

        /** Whether the job is the command's workspace's, or a rebuild job when the command names no workspace. */
        private boolean ownsJob(Model existing, String jobIri, Command c) {
            Resource job = existing.createResource(jobIri);
            return c.workspace() == null ? existing.contains(job, Cst.kind, Cst.Rebuild)
                : existing.contains(job, Cst.workspace, existing.createResource(Graphs.workspace(c.workspace())));
        }

        private static boolean succeeded(Model job, String jobIri) {
            return job.contains(job.createResource(jobIri), Cst.status, Cst.Succeeded);
        }

        private Element ownerGuard(Command c, String jobIri) {
            return c.workspace() == null ? quad(jobIri, iri(jobIri), Cst.kind.asNode(), Cst.Rebuild.asNode())
                : quad(jobIri, iri(jobIri), Cst.workspace.asNode(), iri(Graphs.workspace(c.workspace())));
        }

        private Reply planned(int index, Command c, Reply reply, Supplier<Reply> unapplied) {
            planned.put(c.id(), new Plan(index, reply, unapplied));
            return null;
        }

        /** Inserts the command's receipt where {@code guard} holds. Every other operation of the command needs it. */
        private void receipt(Command c, String graph, Element guard, Iterable<String> wrote, Long revision) {
            Node g = iri(graph);
            Node r = iri(Graphs.receipt(c.id()));
            UpdateModify u = new UpdateModify();
            add(u, g, r, RDF.type.asNode(), Cst.Receipt.asNode());
            add(u, g, r, Cst.commandId.asNode(), NodeFactory.createLiteralString(c.id()));
            add(u, g, r, Cst.command.asNode(), NodeFactory.createLiteralString(c.type().wire));
            if (c.workspace() != null) {
                add(u, g, r, Cst.workspace.asNode(), iri(Graphs.workspace(c.workspace())));
            }
            if (c.job() != null) {
                add(u, g, r, Cst.job.asNode(), iri(Graphs.job(c.job())));
            }
            if (c.sender() != null) {
                add(u, g, r, Cst.sender.asNode(), NodeFactory.createLiteralString(c.sender()));
            }
            if (c.principal() != null) {
                add(u, g, r, Cst.principal.asNode(), NodeFactory.createLiteralString(c.principal()));
            }
            if (c.at() != null) {
                add(u, g, r, Cst.requestedAt.asNode(), NodeFactory.createLiteralDT(c.at().toString(), XSDDatatype.XSDdateTime));
            }
            add(u, g, r, Cst.committedAt.asNode(), NodeFactory.createLiteralDT(clock.instant().toString(), XSDDatatype.XSDdateTime));
            add(u, g, r, Cst.requestDigest.asNode(), NodeFactory.createLiteralString(Codec.digest(c)));
            for (String w : wrote) {
                add(u, g, r, Cst.wrote.asNode(), iri(w));
            }
            if (revision != null) {
                add(u, g, r, Cst.receiptRevision.asNode(), NodeFactory.createLiteralDT(Long.toString(revision), XSDDatatype.XSDinteger));
            }
            u.setHasInsertClause(true);
            u.setElement(guard);
            request.add(u);
        }
    }

    // --- the operations, built with Jena's typed API, never from strings (PRI-55) -----------------------------------

    /** The command's own receipt, which every operation after its first requires. */
    private static Element mine(Command c, String receipts) {
        return quad(receipts, iri(Graphs.receipt(c.id())), Cst.commandId.asNode(), NodeFactory.createLiteralString(c.id()));
    }

    private static Element exists(String ws) {
        return quad(Graphs.description(ws), iri(Graphs.workspace(ws)), RDF.type.asNode(), Cst.Workspace.asNode());
    }

    /** Who asked, as an IRI, for a tombstone's actor. */
    private static String actor(Command c) {
        return c.principal() != null ? "urn:lattice:studio:principal:" + Graphs.encodeForUri(c.principal())
            : "urn:lattice:studio:sender:" + Graphs.encodeForUri(c.sender() == null ? "unknown" : c.sender());
    }

    /** INSERT where {@code when} holds. Its one solution mints each blank node of the graph once. */
    private static UpdateModify insert(String graph, Model m, Element when) {
        UpdateModify u = new UpdateModify();
        Node g = iri(graph);
        m.getGraph().find().forEachRemaining(t -> u.getInsertAcc().addQuad(Quad.create(g, t)));
        u.setHasInsertClause(true);
        u.setElement(when);
        return u;
    }

    /** Deletes every triple of a graph, where {@code when} holds. */
    private static UpdateModify clear(String graph, Element when) {
        UpdateModify u = new UpdateModify();
        u.getDeleteAcc().addQuad(Quad.create(iri(graph), S, P, O));
        u.setHasDeleteClause(true);
        u.setElement(group(when, quad(graph, S, P, O)));
        return u;
    }

    /** Replaces a graph that holds no blank node, where {@code when} holds: one solution per old triple, one template. */
    private static UpdateModify replace(String graph, Model m, Element when) {
        UpdateModify u = clear(graph, when);
        Node g = iri(graph);
        m.getGraph().find().forEachRemaining(t -> u.getInsertAcc().addQuad(Quad.create(g, t)));
        u.setHasInsertClause(true);
        return u;
    }

    private static void add(UpdateModify u, Node g, Node s, Node p, Node o) {
        u.getInsertAcc().addQuad(Quad.create(g, s, p, o));
    }

    private static Element quad(String graph, Node s, Node p, Node o) {
        ElementPathBlock block = new ElementPathBlock();
        block.addTriple(Triple.create(s, p, o));
        return new ElementNamedGraph(iri(graph), block);
    }

    private static Element group(Element... elements) {
        ElementGroup group = new ElementGroup();
        for (Element e : elements) {
            group.addElement(e);
        }
        return group;
    }

    /** Wrapped in a group, since Jena writes a bare {@code GRAPH} inside {@code NOT EXISTS} without the braces SPARQL needs. */
    private static Element notExists(Element e) {
        return new ElementFilter(new E_NotExists(e instanceof ElementGroup ? e : group(e)));
    }

    private static Node iri(String iri) {
        return NodeFactory.createURI(iri);
    }

    // --- checks ------------------------------------------------------------------------------------------------------

    /** "workspace", a part's name or "document" for a graph, named by its root, of workspace {@code id}, or null. */
    private static String partOf(String id, String graph, Workspace ws) {
        if (graph.equals(Graphs.workspace(id))) {
            return "workspace";
        }
        for (String name : Workspace.GRAPHS) {
            if (graph.equals(Graphs.partRoot(id, name))) {
                return name;
            }
        }
        String doc = Graphs.documentId(id, graph);
        return doc != null && ws.documents().containsKey(doc) ? "document" : null;
    }

    private static final Set<String> RECORD_NAMESPACES = Set.of(
        "https://www.nebularis.org/neuro-semantic/lattice/wording#", "https://www.nebularis.org/neuro-semantic/lattice/foundation#",
        "http://www.w3.org/ns/prov#", RDF.getURI(), RDFS.getURI());

    /** A predicate, or a type, of {@code record} outside Wording, Foundation, PROV, RDF and RDFS, or null. */
    private static String foreignTerm(Model record) {
        for (Statement s : record.listStatements().toList()) {
            String p = s.getPredicate().getURI();
            if (RECORD_NAMESPACES.stream().noneMatch(p::startsWith)) {
                return p;
            }
            if (s.getPredicate().equals(RDF.type) && s.getObject().isURIResource()
                && RECORD_NAMESPACES.stream().noneMatch(s.getObject().asResource().getURI()::startsWith)) {
                return s.getObject().asResource().getURI();
            }
        }
        return null;
    }

    private static final Set<String> DOCUMENT_NAMESPACES = Set.of(
        "https://www.nebularis.org/neuro-semantic/lattice/wording#",
        "https://www.nebularis.org/neuro-semantic/lattice/poc/word-authoring#",
        "http://purl.org/dc/terms/", RDF.getURI(), RDFS.getURI());

    /**
     * Why a document's graph is not one, or null: every subject is a named node under the document's own IRIs, every
     * predicate and type is Wording's, the authoring vocabulary's, Dublin Core's, RDF's or RDFS's, and the document's
     * node holds its markup once, as {@code cst:markup}.
     */
    static String documentProblem(Model graph, String doc) {
        if (doc == null) {
            return "a document's graph is named by its document's id";
        }
        String own = Graphs.documentNode(doc);
        for (Statement s : graph.listStatements().toList()) {
            if (!s.getSubject().isURIResource() || !s.getSubject().getURI().startsWith(own)) {
                return "a document's graph describes its own nodes only, under " + own;
            }
            if (s.getPredicate().equals(Cst.markup)) {
                continue;
            }
            if (DOCUMENT_NAMESPACES.stream().noneMatch(ns -> s.getPredicate().getURI().startsWith(ns))
                || (s.getPredicate().equals(RDF.type) && (!s.getObject().isURIResource()
                    || DOCUMENT_NAMESPACES.stream().noneMatch(ns -> s.getObject().asResource().getURI().startsWith(ns))))) {
                return "a document's graph holds a term that is not Wording's: " + s.getPredicate().getURI();
            }
        }
        List<Statement> markup = graph.listStatements(graph.createResource(own), Cst.markup, (RDFNode) null).toList();
        if (markup.size() != 1 || !markup.get(0).getObject().isLiteral() || graph.listStatements(null, Cst.markup, (RDFNode) null).toList().size() != 1) {
            return "a document's node holds its markup once, as cst:markup";
        }
        return null;
    }

    private static Model serviceTriples(Model m, String jobIri) {
        Model out = ModelFactory.createDefaultModel();
        m.listStatements(m.createResource(jobIri), null, (RDFNode) null).forEachRemaining((Statement s) -> {
            if (!WORKER_PREDICATES.contains(s.getPredicate())) {
                out.add(s);
            }
        });
        return out;
    }

    /**
     * The job node's own statements, compared by value: rdflib writes an {@code xsd:dateTime} that Jena wrote with
     * {@code Z} back with {@code +00:00}, which is the same value under another lexical form (TSD-63).
     */
    private static boolean sameValues(Model a, Model b) {
        if (a.size() != b.size()) {
            return false;
        }
        for (Statement s : a.listStatements().toList()) {
            boolean found = false;
            for (Statement o : b.listStatements(s.getSubject(), s.getPredicate(), (RDFNode) null).toList()) {
                found |= o.getObject().asNode().sameValueAs(s.getObject().asNode());
            }
            if (!found) {
                return false;
            }
        }
        return true;
    }

    private static Iterator<Resource> named(Command c) {
        return c.body().listModelNames();
    }

    private static Set<String> names(Command c) {
        Set<String> out = new HashSet<>();
        named(c).forEachRemaining(r -> out.add(r.getURI()));
        return out;
    }

    private static Property p(String name) {
        return org.apache.jena.rdf.model.ResourceFactory.createProperty(Cst.NS + name);
    }
}
