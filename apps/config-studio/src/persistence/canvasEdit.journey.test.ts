// SPDX-License-Identifier: MPL-2.0
// The edits of the persistence canvas that the journeys and the workers share (SVA-P2): the configuration each gesture writes, and the body the browser submits to compile it, held against
// the fixture the Playwright journeys' fake service answers from. The fixture also holds each compilation, which the Python worker's test writes and keeps current with the real compiler,
// so a fixture that is current here and there is what the compiler does with what the browser sends. To write it again after a change, run this test with UPDATE_CANVAS_EDITS=1, then
// test_config_studio_canvas_edits.py with LATTICE_WRITE_CANVAS_EDITS=1, and repeat until neither changes a file. A compilation is never written by hand.

import { existsSync, writeFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { EDITS, type Base, type Compiled, type Edit, type Recorded } from "../../e2e/canvasEdits";
import { applyStep, bodyOf, docOf, facilityProfile, fixtureFile, persistenceOf, recorded } from "./canvasEdit.fixture";

const NONE: Compiled = { conforms: true, findings: [], places: {}, profile: null };
const known = (): Recorded => (existsSync(fixtureFile) ? recorded() : { bases: [], edits: [] });

/** What the fixture holds, from the browser's own functions, with each compilation carried over where the body it was given is the one now. */
function built(old: Recorded): Recorded {
  const bases = (["facility", "shared"] as const).map((id): Base => {
    const persistence = persistenceOf(id);
    const compileBody = bodyOf(persistence);
    const before = old.bases.find((b) => b.id === id);
    const carried = before?.compileBody === compileBody ? { conforms: before.conforms, findings: before.findings, places: before.places, profile: before.profile } : NONE;
    // The facility sample's own compiled profile is the one the canvas fixture holds, which test_config_studio_compiled_fixture.py keeps current.
    return { id, persistence: persistence.toTurtle(), compileBody, ...carried, ...(id === "facility" ? { profile: facilityProfile } : {}) };
  });
  const edits = EDITS.map((spec): Edit => {
    const base = bases.find((b) => b.id === spec.base)!;
    const before = old.edits.find((e) => e.id === spec.id);
    if (!base.profile) return { id: spec.id, base: spec.base, label: spec.label, persistence: "", compileBody: "", ...NONE };
    const gesture = applyStep(persistenceOf(spec.base), docOf(base.profile), spec.step);
    const compileBody = bodyOf(gesture.graph);
    const carried = before?.compileBody === compileBody ? { conforms: before.conforms, findings: before.findings, places: before.places, profile: before.profile } : NONE;
    return { id: spec.id, base: spec.base, label: spec.label, persistence: gesture.graph.toTurtle(), compileBody, ...(gesture.refused ? { refused: gesture.refused } : {}), ...carried };
  });
  return { bases, edits };
}

describe("the canvas edits of the journeys", () => {
  it("are the configurations and bodies of the fixture the fake service answers from", () => {
    const old = known();
    const now = built(old);
    if (process.env.UPDATE_CANVAS_EDITS) {
      writeFileSync(fixtureFile, `${JSON.stringify(now, null, 2)}\n`);
      return;
    }
    const stale = "Run this test with UPDATE_CANVAS_EDITS=1, then test_config_studio_canvas_edits.py with LATTICE_WRITE_CANVAS_EDITS=1";
    expect(old.bases.map((b) => [b.id, b.persistence, b.compileBody]), stale).toEqual(now.bases.map((b) => [b.id, b.persistence, b.compileBody]));
    expect(old.edits.map((e) => [e.id, e.base, e.label, e.persistence, e.compileBody, e.refused]), stale).toEqual(now.edits.map((e) => [e.id, e.base, e.label, e.persistence, e.compileBody, e.refused]));
  });

  it("each hold the compilation the real compiler gave for the body, and one for each journey's compiled profile", () => {
    const held = recorded();
    for (const b of held.bases) expect(b.profile, `the compiled profile of the base ${b.id}`).not.toBeNull();
    for (const e of held.edits) {
      // A compilation the compiler refuses gives no profile and so no place, and says why.
      expect(Object.keys(e.places).length > 0 || e.findings.length > 0, `the compilation of ${e.id}`).toBe(true);
      if (EDITS.find((s) => s.id === e.id)!.served) expect(e.profile, `the compiled profile of ${e.id}`).not.toBeNull();
    }
  });
});
