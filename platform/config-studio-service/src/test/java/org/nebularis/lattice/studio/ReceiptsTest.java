// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.atomic.AtomicReference;
import org.apache.jena.query.DatasetFactory;
import org.apache.jena.rdf.model.Model;
import org.apache.jena.rdf.model.ModelFactory;
import org.apache.jena.rdf.model.Resource;
import org.apache.jena.rdfconnection.RDFConnection;
import org.apache.jena.vocabulary.RDF;
import org.junit.jupiter.api.Test;
import org.nebularis.lattice.studio.model.Workspace;
import org.nebularis.lattice.studio.store.Cst;
import org.nebularis.lattice.studio.store.Graphs;
import org.nebularis.lattice.studio.store.StudioStore;
import org.nebularis.lattice.studio.writes.Codec;
import org.nebularis.lattice.studio.writes.Command;
import org.nebularis.lattice.studio.writes.Reply;
import org.nebularis.lattice.studio.writes.Writer;

/** Receipts, a redelivered command, a batch, and the revision guard inside the update. */
class ReceiptsTest {
    private static final String WS = Fixture.id(1);
    private static final Instant AT = Instant.parse("2026-10-28T09:00:00Z");
    private static final Clock CLOCK = Clock.fixed(Instant.parse("2026-10-28T09:00:01Z"), ZoneOffset.UTC);

    /** Runs {@code before} against the store just before each update request the writer sends, as another writer might. */
    private static StudioStore interfered(RDFConnection real, AtomicReference<Runnable> before) {
        RDFConnection proxy = (RDFConnection) Proxy.newProxyInstance(RDFConnection.class.getClassLoader(),
            new Class<?>[] {RDFConnection.class}, (self, method, args) -> {
                if (method.getName().equals("update") && before.get() != null) {
                    Runnable r = before.getAndSet(null);
                    r.run();
                }
                try {
                    return method.invoke(real, args);
                } catch (InvocationTargetException e) {
                    throw e.getCause();
                }
            });
        return Fixture.textual(proxy);
    }

    private static Model surface(String value) {
        return Fixture.model(Fixture.PREFIXES + "ex:cfg <https://www.nebularis.org/neuro-semantic/lattice/surface#label> \"" + value + "\" .");
    }

    private static long revision(StudioStore store) {
        return Fixture.OPS.workspace(store, WS).revision("surface");
    }

    private static Writer created(StudioStore store) {
        Writer writer = new Writer(store, Fixture.OPS, Fixture.MAINTENANCE, CLOCK);
        assertEquals(200, writer.apply(Command.create(WS, "Plan", AT, null, ModelFactory.createDefaultModel())).status());
        return writer;
    }

    @Test
    void everyWriteLeavesAReceiptWithItsCauseSenderAndTimes() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        Command save = Command.save(WS, "surface", 0, AT, surface("one"));
        assertEquals(Reply.ok(1), writer.apply(save));
        Model receipts = store.graph(Graphs.receipts(WS));
        Resource r = receipts.createResource(Graphs.receipt(save.id()));
        assertTrue(receipts.contains(r, RDF.type, Cst.Receipt));
        assertEquals("save", r.getProperty(Cst.command).getString());
        assertEquals("service", r.getProperty(Cst.sender).getString());
        assertEquals(AT.toString(), r.getProperty(Cst.requestedAt).getString());
        assertEquals("2026-10-28T09:00:01Z", r.getProperty(Cst.committedAt).getString());
        assertEquals(1, r.getProperty(Cst.receiptRevision).getLong());
        assertTrue(receipts.contains(r, Cst.wrote, receipts.createResource(Graphs.config(WS, "surface"))));
        assertEquals(2, receipts.listSubjectsWithProperty(RDF.type, Cst.Receipt).toList().size(), "the creation's and the save's");
    }

    @Test
    void aSaveThatChangesNothingIsAnsweredWithTheRevisionItHasAndWritesNothing() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        assertEquals(Reply.ok(1), writer.apply(Command.save(WS, "surface", 0, AT, surface("one"))));
        int receipts = store.graph(Graphs.receipts(WS)).listSubjectsWithProperty(RDF.type, Cst.Receipt).toList().size();
        assertEquals(Reply.ok(1), writer.apply(Command.save(WS, "surface", 1, AT, surface("one"))), "a delta that changes nothing is never sent (STD-309)");
        assertEquals(1, revision(store));
        assertEquals(receipts, store.graph(Graphs.receipts(WS)).listSubjectsWithProperty(RDF.type, Cst.Receipt).toList().size());
        assertEquals(Reply.ok(2), writer.apply(Command.save(WS, "surface", 1, AT, surface("two"))), "and a change is written as before");
    }

    @Test
    void aRedeliveredCommandIsAnsweredFromItsReceiptAndAppliedOnce() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        Command save = Command.save(WS, "surface", 0, AT, surface("one"));
        assertEquals(Reply.ok(1), writer.apply(save));
        assertEquals(Reply.ok(1), writer.apply(save), "the same command again, as after a lost acknowledgement");
        assertEquals(1, revision(store));
    }

    /** MSA-F3, MSAI11-02. An id names one request. Sent again with another body, it is refused and changes nothing. */
    @Test
    void aCommandIdResentWithAnotherRequestIsRefusedAndChangesNothing() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        Command save = Command.save(WS, "surface", 0, AT, surface("one"));
        assertEquals(Reply.ok(1), writer.apply(save));
        Command two = Command.save(WS, "surface", 0, AT, surface("two"));
        Command reused = new Command(save.id(), two.sender(), two.type(), two.workspace(), two.job(), two.part(), two.expect(),
            two.at(), two.label(), two.sample(), two.body(), two.principal(), two.admin());
        Reply reply = writer.apply(reused);
        assertEquals(400, reply.status(), reply.message());
        assertEquals(1, revision(store));
        assertTrue(surface("one").isIsomorphicWith(store.graph(Graphs.config(WS, "surface"))));
        assertEquals(Reply.ok(1), writer.apply(save), "the request the id names is still answered from its receipt");
    }

    /** MSA-F3. A resend through the wire relabels blank nodes, and is still the same request. */
    @Test
    void aResendThroughTheWireIsTheSameRequest() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        Command save = Command.save(WS, "surface", 0, AT,
            Fixture.model(Fixture.PREFIXES + "ex:cfg <https://www.nebularis.org/neuro-semantic/lattice/surface#part> [ a ex:Part ] ."));
        assertEquals(Reply.ok(1), writer.apply(save));
        Command again = Codec.decode(Codec.headers(save), Codec.body(save));
        assertEquals(Reply.ok(1), writer.apply(again));
        assertEquals(1, revision(store));
    }

    /** MSA-F14, TD-165. A body whose blank nodes connect otherwise is another request, though its lines read alike with one label. */
    @Test
    void anIdResentWithABodyWhoseBlankNodesConnectOtherwiseIsRefused() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        String part = "<https://www.nebularis.org/neuro-semantic/lattice/surface#part>";
        Command save = Command.save(WS, "surface", 0, AT, Fixture.model(Fixture.PREFIXES + "ex:a " + part + " _:x . ex:b " + part + " _:x ."));
        assertEquals(Reply.ok(1), writer.apply(save));
        Command two = Command.save(WS, "surface", 0, AT, Fixture.model(Fixture.PREFIXES + "ex:a " + part + " _:x . ex:b " + part + " _:y ."));
        Command reused = new Command(save.id(), two.sender(), two.type(), two.workspace(), two.job(), two.part(), two.expect(),
            two.at(), two.label(), two.sample(), two.body(), two.principal(), two.admin());
        Reply reply = writer.apply(reused);
        assertEquals(400, reply.status(), reply.message());
        assertEquals(1, revision(store));
    }

    @Test
    void aBatchAppliesInOrderInOneRequest() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        List<Reply> replies = writer.apply(List.of(
            Command.save(WS, "surface", 0, AT, surface("one")),
            Command.save(WS, "surface", 1, AT, surface("two")),
            Command.save(WS, "surface", 0, AT, surface("stale")),
            Command.save("not-an-id", "surface", 0, AT, surface("bad"))));
        assertEquals(List.of(Reply.ok(1), Reply.ok(2), Reply.stale(2), replies.get(3)), replies);
        assertEquals(400, replies.get(3).status());
        assertEquals(2, revision(store));
        assertTrue(surface("two").isIsomorphicWith(store.graph(Graphs.config(WS, "surface"))));
    }

    @Test
    void theRevisionGuardInsideTheUpdateStopsAWriteAnotherWriterOvertook() {
        RDFConnection real = RDFConnection.connect(DatasetFactory.createTxnMem());
        AtomicReference<Runnable> before = new AtomicReference<>();
        StudioStore store = interfered(real, before);
        Writer writer = created(store);
        Writer other = new Writer(Fixture.textual(real), Fixture.OPS, Fixture.MAINTENANCE, CLOCK);
        // Between this writer's read of the revision and its update, another writer saves revision 1.
        before.set(() -> assertEquals(Reply.ok(1), other.apply(Command.save(WS, "surface", 0, AT, surface("theirs")))));
        Reply mine = writer.apply(Command.save(WS, "surface", 0, AT, surface("mine")));
        assertEquals(Reply.stale(1), mine);
        assertEquals(1, revision(store));
        assertTrue(surface("theirs").isIsomorphicWith(store.graph(Graphs.config(WS, "surface"))), "nothing of the overtaken write");
        assertEquals(2, store.graph(Graphs.receipts(WS)).listSubjectsWithProperty(RDF.type, Cst.Receipt).toList().size(),
            "the creation's and the other writer's, none for the overtaken write");
    }

    @Test
    void aCommandsReceiptIsAbsentWhenItsLastOperationsGuardFailedAndARetryAppliesIt() {
        RDFConnection real = RDFConnection.connect(DatasetFactory.createTxnMem());
        AtomicReference<Runnable> before = new AtomicReference<>();
        StudioStore store = interfered(real, before);
        Writer writer = created(store);
        Writer other = new Writer(Fixture.textual(real), Fixture.OPS, Fixture.MAINTENANCE, CLOCK);
        Model content = Fixture.model(Fixture.PREFIXES + "ex:term a ex:Term .");
        Fixture.fenceJob(store, WS, Fixture.id(501), "e".repeat(64), content);
        // Between this writer's read of the description's sequence and its update, another writer replaces the description.
        before.set(() -> assertEquals(Reply.ok(), other.apply(Command.setAccess(WS, "shared", null))));
        Command fence = Command.fence(WS, List.of(new Command.Fenced("e".repeat(64), "Reference", Fixture.id(501))));
        Reply mine = writer.apply(fence);
        assertEquals(400, mine.status(), mine.message());
        assertTrue(store.graph(Graphs.receipts(WS)).contains(null, Cst.commandId, fence.id()) == false, "no receipt for the command");
        assertTrue(Fixture.OPS.workspace(store, WS).imports().isEmpty(), "the description does not hold the import");
        assertTrue(content.isIsomorphicWith(store.graph(Graphs.importedGraph("e".repeat(64)))), "the first operation applied, which reads as nothing");

        assertEquals(Reply.ok(), writer.apply(fence), "the same command again completes it");
        assertEquals(Set.of(Graphs.importGraph("e".repeat(64))), Fixture.OPS.workspace(store, WS).imports().keySet());
        assertTrue(store.graph(Graphs.receipts(WS)).contains(null, Cst.commandId, fence.id()));
        assertTrue(content.isIsomorphicWith(store.graph(Graphs.importedGraph("e".repeat(64)))));
    }

    @Test
    void aFenceOfSeveralImportsWhoseDescriptionGuardFailedLeavesNoImportNamedAndARetryHoldsAllOfThem() {
        RDFConnection real = RDFConnection.connect(DatasetFactory.createTxnMem());
        AtomicReference<Runnable> before = new AtomicReference<>();
        StudioStore store = interfered(real, before);
        Writer writer = created(store);
        Writer other = new Writer(Fixture.textual(real), Fixture.OPS, Fixture.MAINTENANCE, CLOCK);
        List<Command.Fenced> imports = new java.util.ArrayList<>();
        Map<String, Model> contents = new java.util.HashMap<>();
        for (int n = 1; n <= 3; n++) {
            String digest = String.format("%064x", n);
            String job = Fixture.id(500 + n);
            Model m = ModelFactory.createDefaultModel();
            Resource node = m.createResource(Graphs.job(job));
            node.addProperty(RDF.type, Cst.Job);
            node.addProperty(Cst.workspace, m.createResource(Graphs.workspace(WS)));
            node.addProperty(Cst.kind, Cst.Fence);
            node.addProperty(Cst.status, Cst.Succeeded);
            node.addProperty(Cst.digest, digest);
            node.addProperty(Cst.declaresOntology, m.createResource("https://example.org/onto/" + n));
            Model graph = Fixture.model(Fixture.PREFIXES + "ex:term" + n + " a ex:Term .");
            node.addProperty(Cst.artefact, m.createResource(Graphs.job(job) + "#artefact-1").addProperty(Cst.path, "import.nt")
                .addProperty(Cst.mediaType, "application/n-triples").addProperty(Cst.content, Fixture.nTriples(graph)));
            store.write(List.of(), Map.of(Graphs.job(job), m));
            imports.add(new Command.Fenced(digest, "Import " + n, job));
            contents.put(digest, graph);
        }
        // Between this writer's read of the description's sequence and its update, another writer replaces the description.
        before.set(() -> assertEquals(Reply.ok(), other.apply(Command.setAccess(WS, "shared", null))));
        Command fence = Command.fence(WS, imports);
        Reply mine = writer.apply(fence);
        assertEquals(400, mine.status(), mine.message());
        assertTrue(store.graph(Graphs.receipts(WS)).contains(null, Cst.commandId, fence.id()) == false, "no receipt for the command");
        assertTrue(Fixture.OPS.workspace(store, WS).imports().isEmpty(), "no description names any import");
        assertTrue(Fixture.OPS.workspace(store, WS).declared().isEmpty());
        for (Command.Fenced held : imports) {
            assertTrue(contents.get(held.digest()).isIsomorphicWith(store.graph(Graphs.importedGraph(held.digest()))), "the imports applied first, which read as nothing");
        }

        assertEquals(Reply.ok(), writer.apply(fence), "the same command again completes it");
        Workspace held = Fixture.OPS.workspace(store, WS);
        assertEquals(3, held.imports().size());
        assertEquals(3, held.declared().size());
        assertTrue(store.graph(Graphs.receipts(WS)).contains(null, Cst.commandId, fence.id()));
    }

    @Test
    void deletingAWorkspaceKeepsTheReceiptOfTheDeletion() {
        StudioStore store = Fixture.textual(RDFConnection.connect(DatasetFactory.createTxnMem()));
        Writer writer = created(store);
        Command delete = Command.deleteWorkspace(WS);
        assertEquals(Reply.ok(), writer.apply(delete));
        assertTrue(store.graph(Graphs.receipts(WS)).isEmpty());
        assertTrue(store.graph(Graphs.description(WS)).isEmpty());
        Model kept = store.graph(Graphs.STORE_RECEIPTS);
        assertEquals("delete-workspace", kept.createResource(Graphs.receipt(delete.id())).getProperty(Cst.command).getString());
    }
}
