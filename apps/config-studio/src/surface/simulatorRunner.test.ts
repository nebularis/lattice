// SPDX-License-Identifier: MPL-2.0
// What sends the surface simulator's runs (SVA-S3, SVA-Q64 (c) and SVA-Q67 (a)): the switch that stops the sending, the compile job each result records, the projection run sent only where the
// job holds a compiled projection, a run that fails leaving the other whole, and a step that goes while its runs are in flight. The controllers are fakes that answer when told to.

import { beforeEach, describe, expect, it } from "vitest";
import type { RunController, RunPart, RunRequest, RunState } from "../runs";
import { applyHandEdit, forgetSims, getSim, setSim, stepBack } from "../persistence/simulatorStore";
import { forgetAuto, readAuto, writeAuto } from "./simulatorPrefs";
import { createLane, createRunner, slotOfEnd } from "./simulatorRunner";
import type { SurfaceLoad } from "./compilation";
import { surfaceStepBody, stepOfTrig, type RunName } from "./simulator";
import { readFileSync } from "node:fs";

const JOB = "urn:lattice:studio:job:11111111-1111-1111-1111-111111111111";
const JOB2 = "urn:lattice:studio:job:22222222-2222-2222-2222-222222222222";
const W = "w";

const outcome = (contracts: unknown[]): RunPart => ({ index: 0, role: "outcome", mediaType: "application/json", text: JSON.stringify({ engine: "e", sources: [], reached: [], contracts }) });

/** A controller that holds each request until the test lets it end, as the worker does. */
class Fake implements RunController {
  requests: RunRequest[] = [];
  state: RunState = { phase: "idle" };
  listeners = new Set<() => void>();
  start(request: RunRequest) {
    this.requests.push(request);
    this.state = { phase: "running", number: this.requests.length, job: request.job, parts: [], received: 0 };
    this.listeners.forEach((l) => l());
  }
  end(next: RunState) {
    this.state = next;
    this.listeners.forEach((l) => l());
  }
  getState = () => this.state;
  subscribe(l: () => void) {
    this.listeners.add(l);
    return () => this.listeners.delete(l);
  }
  dispose() {}
}

const tick = () => new Promise((r) => setTimeout(r, 0));
const complete = (c: Fake, parts: RunPart[]) => c.end({ phase: "complete", number: c.requests.length, job: c.requests[c.requests.length - 1].job, parts });

function ready(projections: boolean, job = JOB): SurfaceLoad {
  return { state: "ready", job: { iri: job } as never, projections: { schemes: projections ? [{ key: "k" } as never] : [] } };
}

describe("what sends the runs", () => {
  let surface: Fake;
  let projection: Fake;
  let load: SurfaceLoad;
  let auto: boolean;
  const runner = () => createRunner({ workspace: W, lanes: { surface: createLane(surface), projection: createLane(projection) }, readCompilation: async () => load, auto: () => auto });
  const step = () => applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "2" .`], removed: [] }], "2026-01-15T09:00:00Z")!;

  beforeEach(() => {
    forgetSims();
    setSim(W, { world: { graphs: { "urn:g:a": [`<urn:s> <urn:p> "1" .`] } } });
    surface = new Fake();
    projection = new Fake();
    load = ready(true);
    auto = true;
  });

  it("sends the surface run and the projection run of a step with the one body the contract states, over the latest finished compilation", async () => {
    const s = step();
    const sent = runner().send({ step: s, source: "persistence" });
    await tick();
    const body = surfaceStepBody({ world: s.before, edit: s.edit!, time: s.time });
    if ("problem" in body) throw new Error(body.problem);
    expect(surface.requests).toEqual([{ workspace: W, kind: "simulate", target: "surface", job: "11111111-1111-1111-1111-111111111111", body: body.trig, mediaType: "application/trig" }]);
    expect(projection.requests).toEqual([{ ...surface.requests[0], target: "projection" }]);
    expect(getSim(W).surface.results[1]).toMatchObject({ surface: { phase: "running", job: JOB }, projection: { phase: "running", job: JOB } });
    complete(surface, [outcome([])]);
    complete(projection, [outcome([])]);
    expect(await sent).toEqual({ sent: true });
    expect(getSim(W).surface.results[1]).toMatchObject({ surface: { phase: "complete", job: JOB }, projection: { phase: "complete", job: JOB } });
  });

  it("sends nothing for a persistence step while the switch is off, and sends it again for a step the author runs again", async () => {
    auto = false;
    const s = step();
    expect(await runner().send({ step: s, source: "persistence" })).toEqual({ sent: false, reason: expect.stringContaining("switch") });
    expect(surface.requests).toEqual([]);
    expect(projection.requests).toEqual([]);
    expect(getSim(W).surface.results).toEqual({});
    const again = runner().send({ step: s, source: "again" });
    await tick();
    expect(surface.requests).toHaveLength(1);
    complete(surface, [outcome([])]);
    complete(projection, [outcome([])]);
    await again;
  });

  it("remembers the switch for the workspace and stops and restarts the sending", () => {
    const kept = new Map<string, string>();
    const store = { getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => void kept.set(k, v) };
    forgetAuto();
    expect(readAuto("a", store)).toBe(true);
    writeAuto("a", false, store);
    expect(readAuto("a", store)).toBe(false);
    expect(readAuto("b", store)).toBe(true);
    forgetAuto();
    expect(readAuto("a", store)).toBe(false);
    writeAuto("a", true, store);
    forgetAuto();
    expect(readAuto("a", store)).toBe(true);
    // A browser that keeps nothing still has the switch for the visit.
    const broken = { getItem: () => { throw new Error("blocked"); }, setItem: () => { throw new Error("blocked"); } };
    forgetAuto();
    expect(readAuto("c", broken)).toBe(true);
    writeAuto("c", false, broken);
    expect(readAuto("c", broken)).toBe(false);
    forgetAuto();
  });

  it("sends the projection run only where the job holds a compiled projection, and says the other was not sent", async () => {
    load = ready(false);
    const s = step();
    const sent = runner().send({ step: s, source: "persistence" });
    await tick();
    expect(projection.requests).toEqual([]);
    expect(getSim(W).surface.results[1].projection).toEqual({ phase: "skipped", job: JOB, reason: expect.stringContaining("no compiled projection") });
    complete(surface, [outcome([])]);
    await sent;
    expect(getSim(W).surface.results[1].surface.phase).toBe("complete");
  });

  it("sends nothing without a finished compilation, or one that was refused", async () => {
    const s = step();
    load = { state: "none" };
    expect(await runner().send({ step: s, source: "hand" })).toMatchObject({ sent: false, reason: expect.stringContaining("no surface compilation") });
    load = { state: "refused", job: { iri: JOB } as never };
    expect(await runner().send({ step: s, source: "hand" })).toMatchObject({ sent: false, reason: expect.stringContaining("refused") });
    expect(surface.requests).toEqual([]);
  });

  it("records the job each result ran on, and a step run again after compiling records the new job beside the old one's other run", async () => {
    const s = step();
    const first = runner().send({ step: s, source: "persistence" });
    await tick();
    complete(surface, [outcome([])]);
    complete(projection, [outcome([])]);
    await first;
    load = ready(true, JOB2);
    const again = runner().send({ step: s, source: "again", only: "surface" });
    await tick();
    expect(surface.requests).toHaveLength(2);
    expect(projection.requests).toHaveLength(1);
    complete(surface, [outcome([])]);
    await again;
    const results = getSim(W).surface.results[1];
    expect([results.surface.job, results.projection.job]).toEqual([JOB2, JOB]);
  });

  it("leaves the other run's result whole where one run fails, and shows the failure's message", async () => {
    const s = step();
    const sent = runner().send({ step: s, source: "persistence" });
    await tick();
    surface.end({ phase: "failed", number: 1, job: "x", parts: [], message: "The job lacks its manifest." });
    complete(projection, [outcome([{ contract: "urn:c", key: "c", kind: "JoinProjection", asserted: 0, retracted: 0 }])]);
    await sent;
    const results = getSim(W).surface.results[1];
    expect(results.surface).toEqual({ phase: "failed", job: JOB, parts: [], message: "The job lacks its manifest." });
    expect(results.projection).toMatchObject({ phase: "complete", reading: { contracts: [{ key: "c" }] } });
  });

  it("fails a run whose outcome cannot be read, an incomplete run and a refused one, each with its message", () => {
    expect(slotOfEnd("surface", JOB, { phase: "complete", number: 1, job: "x", parts: [] })).toMatchObject({ phase: "failed", message: expect.stringContaining("outcome part is missing") });
    expect(slotOfEnd("surface", JOB, { phase: "incomplete", number: 1, job: "x", parts: [], received: 3, missing: [2], next: 2, message: "late" })).toMatchObject({ phase: "failed", message: expect.stringContaining("3 frames arrived") });
    expect(slotOfEnd("projection", JOB, { phase: "refused", number: 1, job: "x", status: 429, message: "busy" })).toMatchObject({ phase: "failed", message: "Refused (429). busy" });
  });

  it("keeps the runs of a lane in order, one at a time, so a step never loses another's run", async () => {
    const a = step();
    const b = step();
    const both = runner();
    const ra = both.send({ step: a, source: "persistence" });
    const rb = both.send({ step: b, source: "persistence" });
    await tick();
    expect(surface.requests).toHaveLength(1);
    complete(surface, [outcome([])]);
    await tick();
    expect(surface.requests).toHaveLength(2);
    expect(surface.requests[0].body).not.toBe(surface.requests[1].body);
    complete(surface, [outcome([])]);
    complete(projection, [outcome([])]);
    await tick();
    complete(projection, [outcome([])]);
    await Promise.all([ra, rb]);
    expect(Object.keys(getSim(W).surface.results)).toEqual(["1", "2"]);
  });

  it("never writes the result for a step stepped back while its run was in flight, and never sends a run that waited behind it", async () => {
    const a = step();
    const b = step();
    const both = runner();
    const ra = both.send({ step: a, source: "persistence" });
    const rb = both.send({ step: b, source: "persistence" });
    await tick();
    stepBack(W);
    stepBack(W);
    complete(surface, [outcome([])]);
    complete(projection, [outcome([])]);
    await tick();
    await Promise.all([ra, rb]);
    expect(surface.requests).toHaveLength(1);
    expect(getSim(W).surface.results).toEqual({});
  });

  it("builds the body of a step from the world before it, so the same step sent twice is the same", async () => {
    const text = readFileSync(new URL("../../../../contracts/config-studio/samples/facility-surface-step-projection.trig", import.meta.url), "utf-8");
    const read = stepOfTrig(text);
    if ("problem" in read) throw new Error(read.problem);
    setSim(W, { world: read.world });
    const s = applyHandEdit(W, read.edit, read.time)!;
    const names: RunName[] = ["surface", "projection"];
    for (let i = 0; i < 2; i++) {
      const sent = runner().send({ step: s, source: "again" });
      await tick();
      for (const n of names) complete(n === "surface" ? surface : projection, [outcome([])]);
      await sent;
    }
    expect(surface.requests[0].body).toBe(surface.requests[1].body);
    expect(surface.requests[0].body).toBe(projection.requests[0].body);
  });
});
