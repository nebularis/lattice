// SPDX-License-Identifier: MPL-2.0
package org.nebularis.lattice.studio.transforms;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.nebularis.lattice.studio.transforms.StepTrig.EX;
import static org.nebularis.lattice.studio.transforms.StepTrig.PAT;
import static org.nebularis.lattice.studio.transforms.StepTrig.iri;
import static org.nebularis.lattice.studio.transforms.StepTrig.line;
import static org.nebularis.lattice.studio.transforms.StepTrig.typed;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;
import org.apache.jena.atlas.json.JSON;
import org.apache.jena.atlas.json.JsonObject;
import org.junit.jupiter.api.Test;

/**
 * A create of a branch, the third target of the facility sample (SVA-S3). A branch is built as a borrower is, a named-graph aggregate with a graph of its own, and is guarded by the dataset's
 * epoch as the facility is, so a create writes its data graph, its version row in the graph its target places that in, the transaction claim and the log graph of the month, and no key claim
 * and no patch log.
 */
class BranchStepTest {
    private static final String CLASS = EX + "Branch";
    private static final String ROOT = EX + "branch-hamburg";
    private static final String GRAPH = "urn:g:branch/https%3A%2F%2Fexample.org%2Flending%23branch-hamburg";
    private static final String META = "urn:g:meta/1";
    private static final String TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type";

    private static StepTrig create() {
        StepTrig t = new StepTrig();
        t.targetClass = CLASS;
        t.graph("urn:g:dataset", line("urn:g:dataset", PAT + "epoch", typed("1", "long")));
        t.operation("create-if-absent").param("root", ROOT).param("epoch", "1").param("newRev", "urn:rev:branch-hamburg/1").param("txnId", "urn:txn:branch-hamburg-1");
        t.payload("", line(ROOT, TYPE, iri(CLASS)), line(ROOT, EX + "branchCode", "\"HAM\""));
        return t;
    }

    @Test
    void aCreateWritesTheBranchToAGraphOfItsOwnAndItsVersionRowAndTheClaimAndNothingElse() throws IOException {
        PersistenceStep.Result r = PersistenceStep.execute(FacilityJob.job(), Examples.JOB, create().text(), 20_000);
        assertNull(r.failure(), r.failure());
        JsonObject delta = JSON.parse(r.parts().stream().filter(p -> p.role().equals("delta")).findFirst().orElseThrow().text());
        List<String> graphs = new ArrayList<>();
        delta.get("places").getAsArray().forEach(p -> p.getAsObject().get("graphs").getAsArray().forEach(g -> graphs.add(g.getAsObject().get("graph").getAsString().value())));
        assertEquals(new TreeSet<>(List.of(GRAPH, META, "urn:g:txn", "urn:g:txlog/2026-03")), new TreeSet<>(graphs));
        assertEquals(0, delta.get("unplaced").getAsArray().size(), "every graph the create wrote is one a landing place states");
        JsonObject outcome = JSON.parse(r.parts().stream().filter(p -> p.role().equals("outcome")).findFirst().orElseThrow().text());
        assertEquals("applied", outcome.get("outcome").getAsString().value());
        assertTrue(r.parts().stream().filter(p -> p.role().equals("request")).findFirst().orElseThrow().text().contains("urn:g:branch/"));
    }
}
