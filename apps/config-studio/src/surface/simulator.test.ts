// SPDX-License-Identifier: MPL-2.0
// The surface simulator's pure part (SVA-S3). The bodies it builds are held against the contract's own step samples, the rows it reads against parts shaped as the contract states them,
// the world file against the rules of a request, and what stepping back removes against the store both panes read.

import { readdirSync, readFileSync } from "node:fs";
import { Parser } from "n3";
import { beforeEach, describe, expect, it } from "vitest";
import { readLanding } from "../persistence/landing";
import { REQUEST_LIMIT_BYTES, STEP_GRAPH, graphsOf, initialWorld, ntTerm, readDelta, type World } from "../persistence/simulator";
import { applyHandEdit, forgetSims, getSim, loadWorld, pickedStep, setSim, setStepResults, stepBack } from "../persistence/simulatorStore";
import {
  applyEdit, canonicalEdit, compilationMark, contractsOfResults, editGraph, editOfDelta, findingsOfReport, handEdit, planSend, readRun, rowOf, rowsOfTrig, stepOfTrig, surfaceStepBody, targetRows,
  touchedKeys, worldOfTrig, type ContractResult, type Slot, type StepResults,
} from "./simulator";
import type { RunPart } from "../runs";

const samples = new URL("../../../../contracts/config-studio/samples/", import.meta.url);
const sample = (name: string) => readFileSync(new URL(name, samples), "utf-8");
const fixture = (name: string) => readFileSync(new URL(`../../e2e/fixtures/${name}`, import.meta.url), "utf-8");
const EX = "https://example.org/lending#";
const CST = "https://www.nebularis.org/neuro-semantic/lattice/config-studio#";
const TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type";

/** Every quad of a TriG as a line that names its graph, so two bodies compare by what they say and never by how they are written. */
function quadSet(trig: string): string[] {
  return new Parser({ format: "application/trig" })
    .parse(trig)
    .map((q) => `${q.graph.value} ${[q.subject, q.predicate, q.object].map((t) => (t.termType === "BlankNode" ? "_:b" : ntTerm(t))).join(" ")}`)
    .sort();
}

const stepSamples = readdirSync(samples).filter((n) => /^facility-surface-step-.*\.trig$/.test(n)).sort();

describe("the body of a step", () => {
  it("is each of the contract's step samples, built again from the world and the edit it holds", () => {
    expect(stepSamples).toHaveLength(8);
    for (const name of stepSamples) {
      const text = sample(name);
      const read = stepOfTrig(text);
      if ("problem" in read) throw new Error(`${name}: ${read.problem}`);
      const built = surfaceStepBody({ world: read.world, edit: read.edit, time: read.time });
      if ("problem" in built) throw new Error(`${name}: ${built.problem}`);
      expect(quadSet(built.trig), name).toEqual(quadSet(text));
    }
  });

  it("is the same text for the same world, edit and time, whatever order the edit is given in", () => {
    const read = stepOfTrig(sample("facility-surface-step-projection.trig"));
    if ("problem" in read) throw new Error(read.problem);
    const a = surfaceStepBody({ world: read.world, edit: read.edit, time: read.time });
    const b = surfaceStepBody({ world: read.world, edit: [...read.edit].reverse().map((g) => ({ ...g, added: [...g.added].reverse(), removed: [...g.removed].reverse() })), time: read.time });
    expect(a).toEqual(b);
  });

  it("names the quads added and removed in a graph by the graph's IRI percent-encoded, and in the default graph by the bare names", () => {
    expect(editGraph("added", "urn:g:facilities")).toBe("urn:lattice:studio:step/added/urn%3Ag%3Afacilities");
    expect(editGraph("removed", null)).toBe("urn:lattice:studio:step/removed");
    expect(editGraph("added", `${EX}a b`)).toBe(`urn:lattice:studio:step/added/${encodeURIComponent(`${EX}a b`).replace(/[!'()*]/g, (c) => `%${c.charCodeAt(0).toString(16).toUpperCase()}`)}`);
  });

  it("is refused for a quad both added and removed, a graph the request reserves and a time with no zone, as the contract refuses them", () => {
    const world: World = { graphs: { "urn:g:a": [`<${EX}s> <${EX}p> "1" .`] } };
    const quad = `<${EX}s> <${EX}p> "2" .`;
    expect(surfaceStepBody({ world, edit: [{ graph: "urn:g:a", added: [quad], removed: [quad] }], time: "2026-01-15T09:00:00Z" })).toEqual({ problem: expect.stringContaining("adds and removes one quad") });
    expect(surfaceStepBody({ world, edit: [{ graph: `${STEP_GRAPH}/payload`, added: [quad], removed: [] }], time: "2026-01-15T09:00:00Z" })).toEqual({ problem: expect.stringContaining("reserves") });
    expect(surfaceStepBody({ world: { graphs: { "urn:lattice:studio:promoted:x": [quad] } }, edit: [], time: "2026-01-15T09:00:00Z" })).toEqual({ problem: expect.stringContaining("reserves") });
    expect(surfaceStepBody({ world, edit: [], time: "2026-01-15" })).toEqual({ problem: expect.stringContaining("xsd:dateTime") });
  });

  it("is built from a persistence step's delta as the quads that step added and removed in every graph it changed, the log graphs included", () => {
    const journey = JSON.parse(fixture("simulator-facility-journey.json")) as { steps: { label: string; frames: { part?: { role: string }; text?: string }[] }[] };
    const frames = journey.steps[1].frames;
    const delta = readDelta(
      frames
        .reduce<{ role?: string; text: string }[]>((parts, f) => (f.part ? [...parts, { role: f.part.role, text: f.text ?? "" }] : [...parts.slice(0, -1), { ...parts[parts.length - 1], text: parts[parts.length - 1].text + (f.text ?? "") }]), [])
        .find((p) => p.role === "delta")?.text,
    );
    expect(delta).toBeDefined();
    const edit = editOfDelta(delta!);
    const graphs = edit.map((g) => g.graph);
    expect(graphs).toEqual([...graphs].sort());
    expect(graphs).toContain("urn:g:facilities");
    expect(graphs).toContain("urn:g:meta/6");
    const world: World = { graphs: { "urn:g:facilities": [`<${EX}facility-1> <${EX}margin> "3.25"^^<http://www.w3.org/2001/XMLSchema#decimal> .`] } };
    const built = surfaceStepBody({ world, edit, time: "2026-01-15T09:00:00Z" });
    if ("problem" in built) throw new Error(built.problem);
    const read = stepOfTrig(built.trig);
    if ("problem" in read) throw new Error(read.problem);
    expect(read.world).toEqual(world);
    expect(read.edit).toEqual(edit);
    // The world after the edit is the world before it, less the quads removed and with the quads added.
    const after = applyEdit(world, edit);
    for (const g of edit) for (const line of g.added) expect(after.graphs[g.graph ?? ""]).toContain(line);
    for (const g of edit) for (const line of g.removed) expect(after.graphs[g.graph ?? ""] ?? []).not.toContain(line);
  });

  it("is built from a hand edit as the same edit the vocabulary sample states", () => {
    const read = stepOfTrig(sample("facility-surface-step-vocabulary.trig"));
    if ("problem" in read) throw new Error(read.problem);
    const made = handEdit({ graph: "urn:g:vocabulary", add: "ex:RevolvingDrawdown rdfs:subClassOf ex:Drawdown .", remove: "", prefixes: { ex: EX } });
    if ("problem" in made) throw new Error(made.problem);
    expect(made.edit).toEqual(read.edit);
    const built = surfaceStepBody({ world: read.world, edit: made.edit, time: read.time });
    if ("problem" in built) throw new Error(built.problem);
    expect(quadSet(built.trig)).toEqual(quadSet(sample("facility-surface-step-vocabulary.trig")));
  });
});

describe("a hand edit", () => {
  const prefixes = { ex: EX };

  it("gives the quads to add and to remove in the graph the author names, and nothing when there are none", () => {
    expect(handEdit({ graph: "urn:g:facilities", add: 'ex:facility-1 ex:margin 3.5 .', remove: 'ex:facility-1 ex:margin 3.25 .', prefixes })).toEqual({
      edit: [{ graph: "urn:g:facilities", added: [`<${EX}facility-1> <${EX}margin> "3.5"^^<http://www.w3.org/2001/XMLSchema#decimal> .`], removed: [`<${EX}facility-1> <${EX}margin> "3.25"^^<http://www.w3.org/2001/XMLSchema#decimal> .`] }],
    });
    expect(handEdit({ graph: "urn:g:facilities", add: "", remove: "  ", prefixes })).toEqual({ problem: expect.stringContaining("nothing to add") });
  });

  it("is refused for a graph that is not an IRI or that a request reserves, Turtle that does not parse, a blank node and a quad in both lists", () => {
    expect(handEdit({ graph: "facilities", add: "ex:a ex:b ex:c .", remove: "", prefixes })).toEqual({ problem: expect.stringContaining("not an IRI") });
    expect(handEdit({ graph: `${STEP_GRAPH}/added`, add: "ex:a ex:b ex:c .", remove: "", prefixes })).toEqual({ problem: expect.stringContaining("reserves") });
    expect(handEdit({ graph: "urn:lattice:studio:promoted:x", add: "ex:a ex:b ex:c .", remove: "", prefixes })).toEqual({ problem: expect.stringContaining("keeps its rows") });
    expect(handEdit({ graph: "urn:g:a", add: "ex:a ex:b", remove: "", prefixes })).toEqual({ problem: expect.stringContaining("not Turtle") });
    expect(handEdit({ graph: "urn:g:a", add: "[] ex:b ex:c .", remove: "", prefixes })).toEqual({ problem: expect.stringContaining("blank node") });
    expect(handEdit({ graph: "urn:g:a", add: "ex:a ex:b ex:c .", remove: "ex:a ex:b ex:c .", prefixes })).toEqual({ problem: expect.stringContaining("both added and removed") });
  });

  it("reads the standard prefixes without a declaration, and a prefix the author declares", () => {
    const made = handEdit({ graph: "urn:g:v", add: "@prefix my: <urn:my:> . my:A rdfs:subClassOf my:B ; a owl:Class .", remove: "" });
    expect(made).toEqual({ edit: [{ graph: "urn:g:v", added: expect.arrayContaining(["<urn:my:A> <http://www.w3.org/2000/01/rdf-schema#subClassOf> <urn:my:B> ."]), removed: [] }] });
  });
});

describe("the world file", () => {
  const file = sample("facility-world.trig");
  const read = worldOfTrig(file);
  if ("problem" in read) throw new Error(read.problem);
  const world = read.world;
  const profile = readLanding(fixture("compiled-profile-facility.ttl"));
  if (profile.state !== "ready") throw new Error("predates");
  const target = (id: string) => profile.doc.targets.find((t) => t.id === id)!;

  it("holds the dataset's epoch, the vocabulary graph, two borrowers and two branches, and no graph a request reserves", () => {
    const names = Object.keys(world.graphs);
    expect(names.filter((n) => n.startsWith("urn:g:borrower/"))).toHaveLength(2);
    expect(names.filter((n) => n.startsWith("urn:g:branch/"))).toHaveLength(2);
    expect(names).toEqual(expect.arrayContaining(["urn:g:dataset", "urn:g:vocabulary"]));
    expect(names.some((n) => n === STEP_GRAPH || n.startsWith(`${STEP_GRAPH}/`) || n.startsWith("urn:lattice:studio:promoted:"))).toBe(false);
    expect(world.graphs[""]).toBeUndefined();
  });

  it("starts the world as the persistence simulator starts one, the dataset's epoch at 1 in the graph the facility's operations bind", () => {
    const start = initialWorld(target("Facility"));
    expect(world.graphs["urn:g:dataset"]).toEqual(start.graphs["urn:g:dataset"]);
  });

  it("holds each borrower and branch in the data graph its target places it in, and its version row in the graph its target places that in", () => {
    for (const [id, root, cls] of [["Borrower", `${EX}acme-foods`, "Borrower"], ["Borrower", `${EX}fjord-retail`, "Borrower"], ["Branch", `${EX}branch-london`, "Branch"], ["Branch", `${EX}branch-frankfurt`, "Branch"]] as const) {
      const places = graphsOf(target(id), root);
      expect(world.graphs[places.data!], `${root} in ${places.data}`).toContain(`<${root}> <${TYPE}> <${EX}${cls}> .`);
      expect(world.graphs[places.meta!], `${root} in ${places.meta}`).toContain(`<${root}> <https://www.nebularis.org/neuro-semantic/lattice/persistence-store#seq> "1"^^<http://www.w3.org/2001/XMLSchema#long> .`);
    }
  });

  it("holds what the six projections and the two contracts read of their second carriers and the end of a path", () => {
    const all = Object.values(world.graphs).flat();
    expect(all).toContain(`<${EX}branch-london> <${EX}branchCode> "LDN" .`);
    expect(all).toContain(`<${EX}branch-frankfurt> <${EX}branchCode> "FRA" .`);
    expect(all).toContain(`<${EX}acme-foods> <${EX}borrowerSector> <${EX}FoodProcessing> .`);
    expect(all.some((l) => l.startsWith(`<${EX}FoodProcessing> <http://www.w3.org/2004/02/skos/core#broader>`))).toBe(true);
  });

  it("is within the request limit the persistence pane checks, with room for a step", () => {
    expect(Buffer.byteLength(file)).toBeLessThan(REQUEST_LIMIT_BYTES / 100);
  });

  it("is refused where it is not TriG, holds a reserved graph, a graph named by a blank node or no quad, or is over the request limit", () => {
    expect(worldOfTrig("this is { not trig")).toEqual({ problem: expect.stringContaining("not TriG") });
    expect(worldOfTrig(`<${STEP_GRAPH}> { <urn:a> <urn:b> <urn:c> . }`)).toEqual({ problem: expect.stringContaining("reserves") });
    expect(worldOfTrig(`<${STEP_GRAPH}/added> { <urn:a> <urn:b> <urn:c> . }`)).toEqual({ problem: expect.stringContaining("reserves") });
    expect(worldOfTrig(`<urn:lattice:studio:promoted:x> { <urn:a> <urn:b> <urn:c> . }`)).toEqual({ problem: expect.stringContaining("reserves") });
    expect(worldOfTrig(`_:g { <urn:a> <urn:b> <urn:c> . }`)).toEqual({ problem: expect.stringContaining("blank node") });
    expect(worldOfTrig("@prefix ex: <urn:x:> .")).toEqual({ problem: "The file holds no quad." });
    const big = `<urn:g:big> {\n${Array.from({ length: 62_000 }, (_, i) => `<urn:s:${i}> <urn:p> "${"x".repeat(80)}" .`).join("\n")}\n}`;
    expect(Buffer.byteLength(big)).toBeGreaterThan(REQUEST_LIMIT_BYTES);
    expect(worldOfTrig(big)).toEqual({ problem: expect.stringContaining("over the request limit") });
  });

  it("is the world of the projection sample where the two overlap, the vocabulary and the branch and borrower triples", () => {
    const step = stepOfTrig(sample("facility-surface-step-projection.trig"));
    if ("problem" in step) throw new Error(step.problem);
    const vocabulary = step.world.graphs["urn:g:vocabulary"];
    expect(world.graphs["urn:g:vocabulary"]).toEqual(vocabulary);
    const branches = new Set(step.world.graphs["urn:g:branches"]);
    expect(Object.entries(world.graphs).filter(([g]) => g.startsWith("urn:g:branch/")).flatMap(([, l]) => l).sort()).toEqual([...branches].sort());
    const borrowers = [...step.world.graphs["urn:g:borrower/acme-foods"], ...step.world.graphs["urn:g:borrower/fjord-retail"]].sort();
    expect(Object.entries(world.graphs).filter(([g]) => g.startsWith("urn:g:borrower/")).flatMap(([, l]) => l).sort()).toEqual(borrowers);
  });
});

// --- reading the runs --------------------------------------------------------------------------------------------------------

const part = (role: RunPart["role"], text: string, extra: Partial<RunPart> = {}, index = 0): RunPart => ({ index, role, mediaType: role === "artefact" ? "application/trig" : role === "report" ? "text/turtle" : "application/json", text, ...extra });
const nt = (s: string, p: string, o: string) => `<${s}> <${p}> ${o} .`;
const SECTOR = "https://example.org/lending/exec#drawdownSector";
const FP = "https://example.org/lending#FoodProcessing";

const surfaceParts: RunPart[] = [
  part("artefact", `<urn:lattice:studio:promoted:urn:g:facilities> {\n${nt(`${EX}drawdown-1`, SECTOR, `<${FP}>`)}\n${nt(`${EX}drawdown-2`, SECTOR, `<${FP}>`)}\n}\n`, { group: "drawdown-sector", path: "drawdown-sector/rows-after.trig" }),
  part("delta", JSON.stringify({ contracts: [{ contract: `${EX}drawdown-sector-promotion`, key: "drawdown-sector", graphs: [{ graph: "urn:lattice:studio:promoted:urn:g:facilities", asserted: [nt(`${EX}drawdown-2`, SECTOR, `<${FP}>`)], retracted: [nt(`${EX}drawdown-2`, SECTOR, `<${EX}Retail>`)] }] }, { contract: `${EX}borrower-sector-index`, key: "borrower-sector", graphs: [] }] }), {}, 1),
  part("outcome", JSON.stringify({
    engine: "Apache Jena", sources: ["urn:g:facilities"], reached: [],
    contracts: [
      { contract: `${EX}borrower-sector-index`, key: "borrower-sector", kind: "index", kept: false, reason: "An index is not kept by the write.", readSetTouched: false, asserted: 0, retracted: 0 },
      { contract: `${EX}drawdown-sector-promotion`, key: "drawdown-sector", kind: "promotion", kept: true, readSetTouched: true, asserted: 1, retracted: 1 },
    ],
  }), {}, 2),
];

const REPORT = `@prefix sh: <http://www.w3.org/ns/shacl#> . @prefix cst: <${CST}> .
[] a sh:ValidationReport ; sh:conforms false ;
  sh:result [ sh:resultSeverity sh:Warning ; cst:code "MappingReview" ; sh:focusNode <${EX}facility-branch-projection> ; sh:resultMessage "facility-branch: the join found no branch for facility-2." ] ,
            [ sh:resultSeverity sh:Info ; cst:code "DerivationReview" ; sh:focusNode <${EX}facility-margin-projection> ; sh:resultMessage "facility-margin: a derivation is read by the reviewer." ] .
`;
const BOOKED = `${EX}bookedAt`;
const projectionParts: RunPart[] = [
  part("artefact", `${nt(`${EX}facility-1`, BOOKED, `<${EX}branch-london>`)}\n`, { group: "facility-branch", path: "facility-branch/rows-after.trig" }),
  part("report", REPORT, {}, 1),
  part("delta", JSON.stringify({ contracts: [{ contract: `${EX}facility-branch-projection`, key: "facility-branch", graphs: [{ graph: null, asserted: [nt(`${EX}facility-1`, BOOKED, `<${EX}branch-london>`)], retracted: [] }] }, { contract: `${EX}facility-margin-projection`, key: "facility-margin", graphs: [] }] }), {}, 2),
  part("outcome", JSON.stringify({
    engine: "mork_rdf on Oxigraph 0.5", sources: ["urn:g:facilities"],
    contracts: [
      { contract: `${EX}facility-branch-projection`, key: "facility-branch", kind: "JoinProjection", scheme: "urn:s:b", asserted: 1, retracted: 0 },
      { contract: `${EX}facility-margin-projection`, key: "facility-margin", kind: "DerivationProjection", scheme: "urn:s:m", asserted: 0, retracted: 0 },
    ],
  }), {}, 3),
];

describe("reading both runs' parts into one list by contract", () => {
  const surface = readRun("surface", surfaceParts)!;
  const projection = readRun("projection", projectionParts)!;
  const list = contractsOfResults({ number: 1, surface: { phase: "complete", job: "j", parts: surfaceParts, reading: surface }, projection: { phase: "complete", job: "j", parts: projectionParts, reading: projection } });

  it("lists every contract once, promotions, indexes and projections together, in the order of their keys", () => {
    expect(list.map((c) => [c.key, c.run])).toEqual([["borrower-sector", "surface"], ["drawdown-sector", "surface"], ["facility-branch", "projection"], ["facility-margin", "projection"]]);
  });

  it("gives each contract its kind, whether the edit touched it and the numbers of rows asserted and retracted", () => {
    const by = Object.fromEntries(list.map((c) => [c.key, c]));
    expect([by["drawdown-sector"].kind, by["drawdown-sector"].touched, by["drawdown-sector"].asserted.length, by["drawdown-sector"].retracted.length]).toEqual(["promotion", true, 1, 1]);
    expect([by["borrower-sector"].kind, by["borrower-sector"].touched, by["borrower-sector"].kept, by["borrower-sector"].reason]).toEqual(["index", false, false, "An index is not kept by the write."]);
    expect([by["facility-branch"].kind, by["facility-branch"].touched, by["facility-branch"].basis, by["facility-branch"].asserted.length]).toEqual(["JoinProjection", true, "rows", 1]);
    expect([by["facility-margin"].touched, by["facility-margin"].asserted.length]).toEqual([false, 0]);
    expect(by["drawdown-sector"].basis).toBe("read-set");
  });

  it("opens a contract to the rows it holds after the edit and those asserted and retracted, each in its graph", () => {
    const sector = list.find((c) => c.key === "drawdown-sector")!;
    expect(sector.after.map((r) => r.graph)).toEqual(Array(2).fill("urn:lattice:studio:promoted:urn:g:facilities"));
    expect(sector.after.map((r) => r.s)).toEqual([`<${EX}drawdown-1>`, `<${EX}drawdown-2>`]);
    expect(sector.asserted[0]).toMatchObject({ graph: "urn:lattice:studio:promoted:urn:g:facilities", s: `<${EX}drawdown-2>`, p: SECTOR, o: `<${FP}>` });
    expect(sector.retracted[0].o).toBe(`<${EX}Retail>`);
    const branch = list.find((c) => c.key === "facility-branch")!;
    expect(branch.after[0].graph).toBeNull();
  });

  it("gives a projection's findings beside its contract, by the key their message begins with, and the engine each run names", () => {
    const by = Object.fromEntries(list.map((c) => [c.key, c]));
    expect(by["facility-branch"].findings).toEqual([{ severity: "Warning", code: "MappingReview", focus: `${EX}facility-branch-projection`, message: "facility-branch: the join found no branch for facility-2." }]);
    expect(by["facility-margin"].findings.map((f) => f.code)).toEqual(["DerivationReview"]);
    expect(by["drawdown-sector"].findings).toEqual([]);
    expect([surface.engine, projection.engine]).toEqual(["Apache Jena", "mork_rdf on Oxigraph 0.5"]);
    expect(surface.sources).toEqual(["urn:g:facilities"]);
  });

  it("gives a finding to the longest key its message begins with", () => {
    const found = findingsOfReport(REPORT.replace("facility-margin:", "facility-branch-extra:"));
    expect(found).toHaveLength(2);
  });

  it("reads nothing of a run whose outcome is missing or is not what the contract states, and leaves the other run whole", () => {
    expect(readRun("surface", surfaceParts.filter((p) => p.role !== "outcome"))).toBeUndefined();
    expect(readRun("surface", [part("outcome", "not json")])).toBeUndefined();
    const failed: StepResults = { number: 1, surface: { phase: "failed", job: "j", parts: [], message: "The job holds no manifest." }, projection: { phase: "complete", job: "j", parts: projectionParts, reading: projection } };
    expect(contractsOfResults(failed).map((c) => c.key)).toEqual(["facility-branch", "facility-margin"]);
    expect([...touchedKeys(failed)]).toEqual(["facility-branch"]);
    expect(contractsOfResults(undefined)).toEqual([]);
  });

  it("reads the rows of a TriG part and none from text that is not one", () => {
    expect(rowsOfTrig("")).toEqual([]);
    expect(rowsOfTrig("not trig {")).toEqual([]);
    expect(rowOf("g", `<a> <b> "c d"@en .`)).toEqual({ graph: "g", line: `<a> <b> "c d"@en .`, s: "<a>", p: "b", o: `"c d"@en` });
  });
});

describe("the rows of a target after a step", () => {
  const surface = readRun("surface", surfaceParts)!;
  const projection = readRun("projection", projectionParts)!;
  const all = [...surface.contracts, ...projection.contracts];

  it("hold, for a property, each row that writes it, with those the step asserted and retracted", () => {
    const rows = targetRows(all, { kind: "property", iri: SECTOR });
    expect(rows.rows.map((r) => r.s)).toEqual([`<${EX}drawdown-1>`, `<${EX}drawdown-2>`]);
    expect([rows.asserted.length, rows.retracted.length]).toEqual([1, 1]);
    expect(targetRows(all, { kind: "property", iri: BOOKED }).rows).toHaveLength(1);
    expect(targetRows(all, { kind: "property", iri: BOOKED }).rows[0].graph).toBeNull();
  });

  it("hold, for a class, each row that types a node with it", () => {
    const typed: ContractResult = { ...all[0], after: [rowOf("g", nt(`${EX}n1`, TYPE, `<${EX}Node>`)), rowOf("g", nt(`${EX}n2`, TYPE, `<${EX}Node>`)), rowOf("g", nt(`${EX}n2`, `${EX}p`, `<${EX}Node>`))], asserted: [rowOf("g", nt(`${EX}n2`, TYPE, `<${EX}Node>`))], retracted: [] };
    const rows = targetRows([typed, typed], { kind: "class", iri: `${EX}Node` });
    expect(rows.rows).toHaveLength(2);
    expect(rows.asserted).toHaveLength(1);
    expect(targetRows([typed], { kind: "class", iri: `${EX}Other` })).toEqual({ rows: [], asserted: [], retracted: [] });
  });

  it("hold nothing where no contract writes it", () => {
    expect(targetRows([], { kind: "property", iri: SECTOR }).rows).toEqual([]);
  });
});

// --- the compilation a step runs --------------------------------------------------------------------------------------------------

describe("the compilation, its stale mark and the job a result ran on", () => {
  const load = { state: "ready", job: { iri: "urn:lattice:studio:job:11111111-1111-1111-1111-111111111111" } };

  it("marks the latest finished compilation stale where the surface part or the baseline changed after it, as the canvas marks its scheme box", () => {
    expect(compilationMark(load, { [load.job.iri]: "fp-1" }, "fp-1")).toEqual({ state: "ready", job: load.job.iri, freshness: "current" });
    expect(compilationMark(load, { [load.job.iri]: "fp-1" }, "fp-2")).toEqual({ state: "ready", job: load.job.iri, freshness: "out-of-date" });
    expect(compilationMark(load, {}, "fp-2")).toEqual({ state: "ready", job: load.job.iri, freshness: "unknown" });
    expect(compilationMark({ state: "none" }, {}, "x")).toEqual({ state: "none" });
    expect(compilationMark({ state: "refused", job: load.job }, {}, "x")).toEqual({ state: "refused" });
    expect(compilationMark({ state: "loading" }, {}, "x")).toEqual({ state: "loading" });
  });

  it("is run when it is finished, whether or not it is stale, and the run is sent only with a switch on where a persistence step sends it", () => {
    const mark = compilationMark(load, { [load.job.iri]: "fp-1" }, "fp-2");
    expect(planSend({ source: "persistence", auto: true, mark, projection: true })).toEqual({ send: true, job: load.job.iri, projection: true });
    expect(planSend({ source: "persistence", auto: true, mark, projection: false })).toEqual({ send: true, job: load.job.iri, projection: false });
    expect(planSend({ source: "persistence", auto: false, mark, projection: true })).toEqual({ send: false, reason: expect.stringContaining("switch") });
    // The author's own press of Run again, and a hand edit applied in the surface pane, do not wait on the switch.
    expect(planSend({ source: "again", auto: false, mark, projection: true }).send).toBe(true);
    expect(planSend({ source: "hand", auto: false, mark, projection: true }).send).toBe(true);
    for (const state of [{ state: "none" }, { state: "refused" }, { state: "loading" }] as const) expect(planSend({ source: "hand", auto: true, mark: state, projection: true }).send).toBe(false);
  });
});

// --- stepping back across both panes -----------------------------------------------------------------------------------------------

describe("the steps of the world, which both panes read and either can step back", () => {
  const W = "w";
  const done = (job: string): Slot => ({ phase: "complete", job, parts: [], reading: { run: "surface", contracts: [], sources: [], reached: [] } });
  const results = (n: number): (c: StepResults | undefined) => StepResults => () => ({ number: n, surface: done("urn:j:1"), projection: { phase: "skipped", job: "urn:j:1", reason: "none" } });
  const start: World = { graphs: { "urn:g:a": [`<urn:s> <urn:p> "1" .`] } };

  beforeEach(() => {
    forgetSims();
    setSim(W, { world: start });
  });

  it("applies a hand edit to the world as a step both panes list, marked as an edit by hand", () => {
    const made = handEdit({ graph: "urn:g:a", add: `<urn:s> <urn:p> "2" .`, remove: `<urn:s> <urn:p> "1" .` });
    if ("problem" in made) throw new Error(made.problem);
    const step = applyHandEdit(W, made.edit, "2026-01-15T09:00:00Z")!;
    const sim = getSim(W);
    expect(sim.steps).toHaveLength(1);
    expect(sim.steps[0]).toMatchObject({ number: 1, hand: true, operation: "hand edit", root: "urn:g:a", before: start });
    expect(sim.world!.graphs["urn:g:a"]).toEqual([`<urn:s> <urn:p> "2" .`]);
    expect(step.edit).toEqual(made.edit);
  });

  it("removes the step with its surface result where either pane steps back, and the world is the one before it", () => {
    const step = applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "2" .`], removed: [] }], "2026-01-15T09:00:00Z")!;
    setStepResults(W, step, results(1));
    const step2 = applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "3" .`], removed: [] }], "2026-01-15T09:00:00Z")!;
    setStepResults(W, step2, results(2));
    setSim(W, (s) => ({ surface: { ...s.surface, picked: 2, target: { kind: "property", iri: "urn:p" } } }));
    expect(Object.keys(getSim(W).surface.results)).toEqual(["1", "2"]);
    stepBack(W);
    const sim = getSim(W);
    expect(sim.steps.map((s) => s.number)).toEqual([1]);
    expect(Object.keys(sim.surface.results)).toEqual(["1"]);
    expect(sim.surface.picked).toBeUndefined();
    expect(pickedStep(sim)!.number).toBe(1);
    expect(sim.world!.graphs["urn:g:a"]).toEqual([`<urn:s> <urn:p> "1" .`, `<urn:s> <urn:p> "2" .`].sort());
    stepBack(W);
    expect(getSim(W).steps).toEqual([]);
    expect(getSim(W).surface.results).toEqual({});
    expect(getSim(W).world).toEqual(start);
    // A step stepped back and made again has none of the result the one before it had.
    const again = applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "9" .`], removed: [] }], "2026-01-15T09:00:00Z")!;
    expect(getSim(W).surface.results[again.number]).toBeUndefined();
  });

  it("does not write the result of a run for a step that was stepped back while the run was in flight", () => {
    const step = applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "2" .`], removed: [] }], "2026-01-15T09:00:00Z")!;
    stepBack(W);
    setStepResults(W, step, results(1));
    expect(getSim(W).surface.results).toEqual({});
    // Nor for the step that replaced it, which has another world before it.
    applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "7" .`], removed: [] }], "2026-01-15T09:00:00Z");
    setStepResults(W, step, results(1));
    expect(getSim(W).surface.results).toEqual({});
  });

  it("replaces the world and drops its steps and every result where a world is loaded", () => {
    const step = applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "2" .`], removed: [] }], "2026-01-15T09:00:00Z")!;
    setStepResults(W, step, results(1));
    const loaded = worldOfTrig(sample("facility-world.trig"));
    if ("problem" in loaded) throw new Error(loaded.problem);
    loadWorld(W, loaded.world);
    const sim = getSim(W);
    expect(sim.steps).toEqual([]);
    expect(sim.surface.results).toEqual({});
    expect(sim.world).toBe(loaded.world);
    expect(sim.lit).toEqual([]);
  });

  it("applies no hand edit before the world has started", () => {
    forgetSims();
    expect(applyHandEdit(W, [{ graph: "urn:g:a", added: [`<urn:s> <urn:p> "2" .`], removed: [] }], "2026-01-15T09:00:00Z")).toBeUndefined();
    expect(getSim(W).steps).toEqual([]);
  });

  it("keeps an edit's quads in the order of the graphs' IRIs, each line once", () => {
    expect(canonicalEdit([{ graph: "urn:g:b", added: ["<a> <b> <c> .", "<a> <b> <c> ."], removed: [] }, { graph: "urn:g:a", added: [], removed: ["<a> <b> <d> ."] }, { graph: "urn:g:z", added: [], removed: [] }])).toEqual([
      { graph: "urn:g:a", added: [], removed: ["<a> <b> <d> ."] },
      { graph: "urn:g:b", added: ["<a> <b> <c> ."], removed: [] },
    ]);
  });
});
