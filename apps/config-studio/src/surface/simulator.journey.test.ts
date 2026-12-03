// SPDX-License-Identifier: MPL-2.0
// The surface simulator's journeys (SVA-S3): the requests the browser builds for the moves of e2e/surfaceJourney.ts, held against the fixture the Playwright journeys' fake service answers
// them from. The fixture holds each request's body and the frames a worker gave for it. The run worker's test, SurfaceSimulatorJourneyTest, runs each persistence and surface body and
// the studio worker's test, test_config_studio_surface_simulator_journey.py, each projection body, and each fails when the frames differ, so a fixture that is current here and there is
// what the workers do with what the browser sends. To rewrite it after a change, run this test with UPDATE_JOURNEY=1, then the two worker tests with -Djourney.update=true and
// LATTICE_WRITE_JOURNEY_FIXTURE=1, and repeat until none changes a file, at most once for each persistence move. Frames are never written by hand.

import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { BRANCH_ROOT, CHAINS, DRAWDOWN, FIXTURE, WORLD_FILE, type Entry, type Move, type Recorded } from "../../e2e/surfaceJourney";
import { EX, ROOT } from "../../e2e/journey";
import { assemble } from "../runs";
import { readLanding } from "../persistence/landing";
import { turtleTriples } from "../persistence/objectForm";
import { applyDelta, buildStep, operationsFor, readDelta, readOutcome, type World } from "../persistence/simulator";
import { DEFAULT_TIME } from "../persistence/simulatorStore";
import { applyEdit, contractsOfRuns, editOfDelta, handEdit, readRun, surfaceStepBody, targetRows, worldOfTrig, type RunReading } from "./simulator";

const file = new URL(`../../e2e/${FIXTURE}`, import.meta.url);
const profile = readFileSync(new URL("../../e2e/fixtures/compiled-profile-facility.ttl", import.meta.url), "utf-8");
const reading = readLanding(profile);
if (reading.state !== "ready") throw new Error("predates");
const target = (id: string) => reading.doc.targets.find((t) => t.id === id)!;
const START: World = (() => {
  const loaded = worldOfTrig(readFileSync(new URL(WORLD_FILE, new URL("../../e2e/", import.meta.url)), "utf-8"));
  if ("problem" in loaded) throw new Error(loaded.problem);
  return loaded.world;
})();

const recorded = (): Recorded => (existsSync(file) ? (JSON.parse(readFileSync(file, "utf-8")) as Recorded) : { steps: [] });

interface Draft {
  label: string;
  run: Entry["run"];
  outcome?: string;
  body: string;
}

const partsOf = (frames: unknown[]) => {
  const run = assemble(frames);
  if (run.state !== "complete") throw new Error("the frames are not a complete run");
  return run.parts;
};

/** The requests the journeys send, each built from the frames of the move before it. A persistence move whose frames are not recorded for its body ends its chain. */
function replay(known: Recorded): { drafts: Draft[]; ended: string[] } {
  const drafts: Draft[] = [];
  const ended: string[] = [];
  for (const chain of CHAINS) {
    let world: World = START;
    let taken = 0;
    for (const move of chain.moves) {
      const label = `${chain.id}: ${move.label}`;
      const time = DEFAULT_TIME;
      if (move.kind === "hand") {
        const made = handEdit({ graph: move.graph, add: move.add, remove: move.remove, prefixes: { ex: EX } });
        if ("problem" in made) throw new Error(`${label}: ${made.problem}`);
        for (const run of ["surface", "projection"] as const) {
          const body = surfaceStepBody({ world, edit: made.edit, time });
          if ("problem" in body) throw new Error(`${label}: ${body.problem}`);
          drafts.push({ label: `${label} (${run})`, run, body: body.trig });
        }
        world = applyEdit(world, made.edit);
        taken++;
        continue;
      }
      const t = target(move.target);
      const object = turtleTriples(move.turtle, move.root);
      if (!("lines" in object)) throw new Error(`${label}: ${object.problem}`);
      const built = buildStep({ target: t, operation: operationsFor(t, "create")[0], root: move.root, object: object.lines, world, steps: taken, time });
      if ("problem" in built) throw new Error(`${label}: ${built.problem}`);
      drafts.push({ label: `${label} (persistence)`, run: "persistence", outcome: "applied", body: built.trig });
      const entry = known.steps.find((s) => s.run === "persistence" && s.body === built.trig);
      if (!entry || entry.frames.length === 0) {
        ended.push(label);
        break;
      }
      const parts = partsOf(entry.frames);
      const delta = readDelta(parts.find((p) => p.role === "delta")?.text);
      if (readOutcome(parts.find((p) => p.role === "outcome")?.text)?.outcome !== "applied" || !delta) throw new Error(`${label}: the step did not apply`);
      const edit = editOfDelta(delta);
      for (const run of ["surface", "projection"] as const) {
        const body = surfaceStepBody({ world, edit, time });
        if ("problem" in body) throw new Error(`${label}: ${body.problem}`);
        drafts.push({ label: `${label} (${run})`, run, body: body.trig });
      }
      world = applyDelta(world, delta);
      taken++;
    }
  }
  return { drafts, ended };
}

/** Whether every request of the journeys has the frames a worker gave for it, which the tests of what the frames say wait on. */
const current = () => {
  const known = recorded();
  return known.steps.length > 0 && known.steps.every((s) => s.frames.length > 0);
};

const framesFor = (known: Recorded, d: Draft) => known.steps.find((s) => s.run === d.run && s.body === d.body)?.frames ?? [];

describe("the surface simulator journeys' requests", () => {
  it("are the bodies of the fixture the fake service answers from, each with the frames a worker gave for it", () => {
    const known = recorded();
    const { drafts, ended } = replay(known);
    if (process.env.UPDATE_JOURNEY) {
      const next: Recorded = { steps: drafts.map((d) => ({ label: d.label, run: d.run, ...(d.outcome ? { outcome: d.outcome } : {}), body: d.body, frames: framesFor(known, d) })) };
      writeFileSync(file, `${JSON.stringify(next, null, 2)}\n`);
      return;
    }
    expect(ended, `the fixture has no current frames for the move "${ended[0]}". Run SurfaceSimulatorJourneyTest with -Djourney.update=true`).toEqual([]);
    expect(known.steps.map((s) => [s.label, s.run, s.body])).toEqual(drafts.map((d) => [d.label, d.run, d.body]));
    for (const s of known.steps) expect(s.frames.length, `${s.label} has frames`).toBeGreaterThan(0);
    expect(known.steps.filter((s) => s.run === "persistence").map((s) => s.outcome)).toEqual(["applied", "applied", "applied"]);
  });

  const stepRun = (label: string, run: "surface" | "projection"): RunReading => {
    const entry = recorded().steps.find((s) => s.label === label && s.run === run);
    if (!entry || entry.frames.length === 0) throw new Error(`no frames for ${label}`);
    const read = readRun(run, partsOf(entry.frames));
    if (!read) throw new Error(`${label} is not a run the contract states`);
    return read;
  };

  it("give, for the facility created over the world file, the rows each contract asserted in one list by contract", () => {
    if (!current()) return;
    const label = "acceptance: create the facility";
    const list = contractsOfRuns(stepRun(`${label} (surface)`, "surface"), stepRun(`${label} (projection)`, "projection"));
    const by = Object.fromEntries(list.map((c) => [c.key, c]));
    expect(list.map((c) => c.key)).toEqual(["borrower-exposure", "borrower-sector", "drawdown-schedule", "drawdown-sector", "facility-branch", "facility-covenant-test", "facility-margin", "facility-refinancing"]);
    // The promotion restates the sector of the drawdown's borrower, which the world file holds, on the drawdown the step created, in the partition of each source the step wrote it in,
    // the facilities graph and the patch log's add graph.
    expect(by["drawdown-sector"]).toMatchObject({ kind: "promotion", run: "surface", kept: true, touched: true });
    expect(by["drawdown-sector"].asserted.map((r) => [r.graph, r.s, r.o])).toEqual([
      ["urn:lattice:studio:promoted:urn:g:facilities", `<${DRAWDOWN}>`, `<${EX}FoodProcessing>`],
      ["urn:lattice:studio:promoted:urn:rev:facility-1/1/add", `<${DRAWDOWN}>`, `<${EX}FoodProcessing>`],
    ]);
    expect(by["drawdown-sector"].retracted).toEqual([]);
    expect(by["borrower-sector"]).toMatchObject({ kind: "index", kept: false });
    expect(by["facility-margin"]).toMatchObject({ run: "projection", touched: true, basis: "rows" });
    expect(by["facility-margin"].asserted.length).toBeGreaterThan(0);
    // The facility is booked at LDN, a branch the world holds, so the join links it to that branch.
    expect(by["facility-branch"].asserted.map((r) => [r.s, r.o])).toEqual([[`<${ROOT}>`, `<${EX}branch-london>`]]);
  });

  it("give a target the rows its contracts hold after the step, and the number asserted", () => {
    if (!current()) return;
    const label = "acceptance: create the facility";
    const list = contractsOfRuns(stepRun(`${label} (surface)`, "surface"), stepRun(`${label} (projection)`, "projection"));
    const sector = targetRows(list, { kind: "property", iri: "https://example.org/lending/exec#drawdownSector" });
    expect(sector.rows).toHaveLength(2);
    expect([sector.asserted.length, sector.retracted.length]).toEqual([2, 0]);
  });

  it("retype a drawdown by hand and the contracts that read drawdowns retract their rows, and the vocabulary that says it is still a drawdown asserts them again", () => {
    if (!current()) return;
    const retype = contractsOfRuns(stepRun("acceptance: retype the first drawdown (surface)", "surface"), stepRun("acceptance: retype the first drawdown (projection)", "projection"));
    // The edit is of the facilities graph, so the row of its partition goes and the patch log's add graph, which still types the drawdown, keeps its own.
    expect(retype.find((c) => c.key === "drawdown-sector")!.retracted.map((r) => r.graph)).toEqual(["urn:lattice:studio:promoted:urn:g:facilities"]);
    expect(retype.find((c) => c.key === "drawdown-sector")!.asserted).toEqual([]);
    // A projection reads the graphs of the world merged, where the patch log's add graph still types the drawdown, so the retype changes none of its rows.
    expect(retype.find((c) => c.key === "drawdown-schedule")!).toMatchObject({ run: "projection", touched: false, retracted: [] });
    const vocabulary = contractsOfRuns(stepRun("acceptance: say a revolving drawdown is a drawdown (surface)", "surface"), stepRun("acceptance: say a revolving drawdown is a drawdown (projection)", "projection"));
    expect(vocabulary.find((c) => c.key === "drawdown-sector")!.asserted.map((r) => r.graph)).toEqual(["urn:lattice:studio:promoted:urn:g:facilities"]);
  });

  it("link the facility to the branch the join finds once the branch is created, and not before", () => {
    if (!current()) return;
    const before = contractsOfRuns(stepRun("branch: create the facility booked at HAM (surface)", "surface"), stepRun("branch: create the facility booked at HAM (projection)", "projection"));
    const after = contractsOfRuns(stepRun("branch: create the branch HAM (surface)", "surface"), stepRun("branch: create the branch HAM (projection)", "projection"));
    expect(before.find((c) => c.key === "facility-branch")!.after).toEqual([]);
    const join = after.find((c) => c.key === "facility-branch")!;
    expect(join.asserted.map((r) => [r.s, r.o])).toEqual([[`<${ROOT}>`, `<${BRANCH_ROOT}>`]]);
    expect(join.touched).toBe(true);
  });
});

export type { Move };
