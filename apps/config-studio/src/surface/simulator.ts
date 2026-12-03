// SPDX-License-Identifier: MPL-2.0
// The surface simulator's pure part (SVA-S3, sketch sections 8.2 and 9, SVA-Q64 to SVA-Q69). The sample world is the persistence simulator's, a set of quads kept as lines of
// N-Triples in each graph, so the step a surface or a projection run takes is built from the world before an edit and the edit, as the contract's section "A surface step"
// states it. The two runs take one body. The browser builds the body and reads the parts of each run into one list by contract, and judges nothing of a write. The rows, the
// numbers asserted and retracted and whether an edit touched a contract's read set are the workers'. Every function here is a pure function of its arguments and reads no clock.

import { Parser, type Quad } from "n3";
import {
  REQUEST_LIMIT_BYTES, STEP_GRAPH, TIME, applyDelta, encodeForUri, normaliseLine, ntTerm, sortedLines, worldQuadCount, worldTrig,
  type DeltaGraph, type World,
} from "../persistence/simulator";
import type { RunPart } from "../runs";
import type { Projections } from "./scheme";
import { freshness, type Freshness } from "../persistence/landing";

const CST = "https://www.nebularis.org/neuro-semantic/lattice/config-studio#";
const XSD = "http://www.w3.org/2001/XMLSchema#";
const RDF_TYPE = "http://www.w3.org/1999/02/22-rdf-syntax-ns#type";
const SH = "http://www.w3.org/ns/shacl#";

/** The graphs a request reserves for the edit, and the prefix of the rows a source keeps, which no edit and no world holds. */
export const ADDED = `${STEP_GRAPH}/added`;
export const REMOVED = `${STEP_GRAPH}/removed`;
export const PROMOTED_PREFIX = "urn:lattice:studio:promoted:";

const compare = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

// --- the edit ---------------------------------------------------------------------------------------------------------------------

/** The quads an edit added and removed, each graph once, as lines of N-Triples. The default graph is `graph` null. */
export type Edit = DeltaGraph[];

export const reservedGraph = (graph: string | null): boolean => graph !== null && (graph === STEP_GRAPH || graph.startsWith(`${STEP_GRAPH}/`) || graph.startsWith(PROMOTED_PREFIX));

/** An edit's graphs in the order of their IRIs, each with its lines normalised and sorted and none twice, and a graph that changes nothing left out. */
export function canonicalEdit(edit: readonly DeltaGraph[]): Edit {
  const byGraph = new Map<string, { graph: string | null; added: Set<string>; removed: Set<string> }>();
  for (const g of edit) {
    const key = g.graph ?? "";
    const held = byGraph.get(key) ?? { graph: g.graph, added: new Set<string>(), removed: new Set<string>() };
    g.added.forEach((l) => held.added.add(normaliseLine(l)));
    g.removed.forEach((l) => held.removed.add(normaliseLine(l)));
    byGraph.set(key, held);
  }
  return [...byGraph.values()]
    .filter((g) => g.added.size + g.removed.size > 0)
    .sort((a, b) => compare(a.graph ?? "", b.graph ?? ""))
    .map((g) => ({ graph: g.graph, added: sortedLines(g.added), removed: sortedLines(g.removed) }));
}

/** The edit a persistence step made, the quads its delta added and removed in every graph it changed, whichever place the profile gives the graph. */
export function editOfDelta(delta: { places: { graphs: DeltaGraph[] }[]; unplaced: DeltaGraph[] }): Edit {
  return canonicalEdit([...delta.places.flatMap((p) => p.graphs), ...delta.unplaced]);
}

/** The world after an edit, the removed lines taken out of each graph and the added ones put in. */
export function applyEdit(world: World, edit: readonly DeltaGraph[]): World {
  return applyDelta(world, { places: [], unplaced: [...edit] });
}

const IRI_TEXT = /^[A-Za-z][A-Za-z0-9+.\-]*:[^\s<>"{}|\\^`]*$/;

const STANDARD_PREFIXES: Record<string, string> = {
  rdf: "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
  rdfs: "http://www.w3.org/2000/01/rdf-schema#",
  owl: "http://www.w3.org/2002/07/owl#",
  xsd: XSD,
  skos: "http://www.w3.org/2004/02/skos/core#",
};

function quadLines(text: string, prefixes: Record<string, string>, which: string): { lines: string[] } | { problem: string } {
  if (text.trim() === "") return { lines: [] };
  const declared = Object.entries({ ...STANDARD_PREFIXES, ...prefixes }).map(([p, iri]) => `@prefix ${p}: <${iri}> .`).join("\n");
  try {
    const lines: string[] = [];
    for (const q of new Parser({ format: "text/turtle" }).parse(`${declared}\n${text}`)) {
      if (q.subject.termType === "BlankNode" || q.object.termType === "BlankNode") return { problem: `The quads to ${which} hold a blank node, which a removal could never match. Give it an IRI.` };
      lines.push(`${ntTerm(q.subject)} ${ntTerm(q.predicate)} ${ntTerm(q.object)} .`);
    }
    return { lines };
  } catch (e) {
    return { problem: `The quads to ${which} are not Turtle. ${e instanceof Error ? e.message : String(e)}` };
  }
}

/**
 * A hand edit (SVA-Q65 (b)), the quads to add and the quads to remove in a graph the author names, given in Turtle with the prefixes the workspace states beside the
 * standard ones. It is an edit as a persistence step's delta is, so it is sent as a step's edit and applied to the sample world as a step.
 */
export function handEdit(input: { graph: string; add: string; remove: string; prefixes?: Record<string, string> }): { edit: Edit } | { problem: string } {
  const graph = input.graph.trim();
  if (!IRI_TEXT.test(graph)) return { problem: "The graph is not an IRI, for example urn:g:vocabulary." };
  if (reservedGraph(graph)) return { problem: "The graph is one a request reserves for the step or a source keeps its rows in, and no edit changes it." };
  const added = quadLines(input.add, input.prefixes ?? {}, "add");
  if ("problem" in added) return added;
  const removed = quadLines(input.remove, input.prefixes ?? {}, "remove");
  if ("problem" in removed) return removed;
  const both = added.lines.map(normaliseLine).filter((l) => removed.lines.map(normaliseLine).includes(l));
  if (both.length > 0) return { problem: `A quad is both added and removed, and the request refuses it. Take it out of one list. ${both[0]}` };
  const edit = canonicalEdit([{ graph, added: added.lines, removed: removed.lines }]);
  if (edit.length === 0) return { problem: "There is nothing to add or remove. Give at least one quad." };
  return { edit };
}

// --- the step body --------------------------------------------------------------------------------------------------------------

export type Body = { trig: string; bytes: number } | { problem: string };

const bytesOf = (text: string) => new TextEncoder().encode(text).length;

function block(graph: string, lines: readonly string[]): string {
  return `GRAPH <${graph}> {\n${lines.join("\n")}\n}`;
}

/** The graph an edit's added or removed quads of `graph` are in, the percent-encoding of the graph's IRI as `ENCODE_FOR_URI` does, and the bare name for the default graph. */
export const editGraph = (side: "added" | "removed", graph: string | null): string => (graph === null ? `${STEP_GRAPH}/${side}` : `${STEP_GRAPH}/${side}/${encodeForUri(graph)}`);

/**
 * The body of a `simulate` run of target `surface`, and the same body is the one of target `projection` (the contract's sections "A surface step" and "A projection step").
 * The graphs are the sample world as it was before the edit, then the step's own graph, then the edit, the quads added and the quads removed in each graph in the order of
 * the graphs' IRIs. One world, edit and time give one body.
 */
export function surfaceStepBody(input: { world: World; edit: readonly DeltaGraph[]; time: string }): Body {
  if (!TIME.test(input.time)) return { problem: "The transaction time is not an xsd:dateTime with a time zone, for example 2026-01-15T09:00:00Z." };
  for (const name of Object.keys(input.world.graphs)) if (reservedGraph(name)) return { problem: `The sample world holds the graph ${name}, which a request reserves.` };
  const edit = canonicalEdit(input.edit);
  for (const g of edit) {
    if (reservedGraph(g.graph)) return { problem: `The edit changes the graph ${g.graph}, which a request reserves.` };
    const removed = new Set(g.removed);
    const both = g.added.find((l) => removed.has(l));
    if (both) return { problem: `The edit adds and removes one quad in ${g.graph ?? "the default graph"}, and the request refuses it. ${both}` };
  }
  const step = [
    `<${STEP_GRAPH}> a cst:SimulationStepRequest ;`,
    `    cst:forPart cst:Surface ;`,
    `    cst:transactionTime "${input.time}"^^xsd:dateTime .`,
  ];
  const blocks: string[] = [`@prefix cst: <${CST}> .\n@prefix xsd: <${XSD}> .`];
  const held = worldTrig(input.world);
  if (held) blocks.push(held);
  blocks.push(block(STEP_GRAPH, step));
  for (const side of ["added", "removed"] as const) {
    for (const g of edit) {
      const lines = g[side];
      if (lines.length > 0) blocks.push(block(editGraph(side, g.graph), lines));
    }
  }
  const trig = `${blocks.join("\n")}\n`;
  const size = bytesOf(trig);
  if (size > REQUEST_LIMIT_BYTES) return { problem: "The request is over the limit the service takes. Step back to make the sample world smaller." };
  return { trig, bytes: size };
}

// --- reading a TriG file ---------------------------------------------------------------------------------------------------------

function graphOf(q: Quad): string | null | undefined {
  return q.graph.termType === "DefaultGraph" ? null : q.graph.termType === "NamedNode" ? q.graph.value : undefined;
}

const lineOf = (q: Quad) => `${ntTerm(q.subject)} ${ntTerm(q.predicate)} ${ntTerm(q.object)} .`;

/** The world a TriG file holds, each graph with its triples as sorted lines of N-Triples. A graph a request reserves, a graph that is a blank node and a file over the request limit are refused. */
export function worldOfTrig(text: string): { world: World } | { problem: string } {
  let quads: Quad[];
  try {
    quads = new Parser({ format: "application/trig" }).parse(text);
  } catch (e) {
    return { problem: `The file is not TriG. ${e instanceof Error ? e.message : String(e)}` };
  }
  const graphs: Record<string, Set<string>> = {};
  for (const q of quads) {
    const graph = graphOf(q);
    if (graph === undefined) return { problem: "The file names a graph with a blank node, and a graph is named by an IRI." };
    if (reservedGraph(graph)) return { problem: `The file holds the graph ${graph}, which a request reserves for the step or a source keeps its rows in. Leave it out.` };
    (graphs[graph ?? ""] ??= new Set()).add(lineOf(q));
  }
  const world: World = { graphs: Object.fromEntries(Object.entries(graphs).map(([g, lines]) => [g, sortedLines(lines)])) };
  if (worldQuadCount(world) === 0) return { problem: "The file holds no quad." };
  if (bytesOf(worldTrig(world)) > REQUEST_LIMIT_BYTES) return { problem: "The file is over the request limit the persistence pane checks, so the service would refuse each step. Load a smaller world." };
  return { world };
}

/** A step's TriG read back into the world before the edit and the edit, as the contract's samples are, for a test to build the same body from them. */
export function stepOfTrig(text: string): { world: World; edit: Edit; time: string } | { problem: string } {
  let quads: Quad[];
  try {
    quads = new Parser({ format: "application/trig" }).parse(text);
  } catch (e) {
    return { problem: `The step is not TriG. ${e instanceof Error ? e.message : String(e)}` };
  }
  const world: Record<string, Set<string>> = {};
  const sides: Record<"added" | "removed", Record<string, Set<string>>> = { added: {}, removed: {} };
  let time = "";
  for (const q of quads) {
    const graph = q.graph.termType === "NamedNode" ? q.graph.value : "";
    if (graph === STEP_GRAPH) {
      if (q.predicate.value === `${CST}transactionTime`) time = q.object.value;
      continue;
    }
    const side = (["added", "removed"] as const).find((s) => graph === `${STEP_GRAPH}/${s}` || graph.startsWith(`${STEP_GRAPH}/${s}/`));
    if (side) {
      const name = graph === `${STEP_GRAPH}/${side}` ? "" : decodeURIComponent(graph.slice(`${STEP_GRAPH}/${side}/`.length));
      (sides[side][name] ??= new Set()).add(lineOf(q));
    } else (world[graph] ??= new Set()).add(lineOf(q));
  }
  const names = new Set([...Object.keys(sides.added), ...Object.keys(sides.removed)]);
  const edit = canonicalEdit([...names].map((n) => ({ graph: n === "" ? null : n, added: [...(sides.added[n] ?? [])], removed: [...(sides.removed[n] ?? [])] })));
  return { world: { graphs: Object.fromEntries(Object.entries(world).map(([g, lines]) => [g, sortedLines(lines)])) }, edit, time };
}

// --- what a run gave -----------------------------------------------------------------------------------------------------------

/** One row of a contract, a triple in the graph it is kept in. A projection's rows are in the default graph, `graph` null. */
export interface Row {
  graph: string | null;
  line: string;
  s: string;
  p: string;
  o: string;
}

const LINE = /^(<[^>]*>|_:\S+) <([^>]*)> (.*) \.$/s;

export function rowOf(graph: string | null, line: string): Row {
  const m = LINE.exec(line);
  return { graph, line, s: m?.[1] ?? "", p: m?.[2] ?? "", o: m?.[3] ?? "" };
}

const rowKey = (r: Row) => `${r.graph ?? ""}\n${r.line}`;

export interface Finding {
  severity: string;
  code: string;
  focus: string;
  message: string;
}

export type RunName = "surface" | "projection";

/** What the edit did to one contract, as one run gave it. */
export interface ContractResult {
  key: string;
  contract: string;
  /** A promotion or an index from the surface run, and the kind of the projection from the projection run. */
  kind: string;
  run: RunName;
  /** A contract the write does not keep has no rows, and a reason. */
  kept: boolean;
  reason?: string;
  /** Whether the edit touched the contract's read set, which the surface run says, and for a projection, which the run does not say a read set of, whether its rows changed. */
  touched: boolean;
  basis: "read-set" | "rows";
  /** The rows after the edit, those the edit asserted and those it retracted. */
  after: Row[];
  asserted: Row[];
  retracted: Row[];
  /** The projection run's findings of the contract. */
  findings: Finding[];
}

export interface RunReading {
  run: RunName;
  engine?: string;
  contracts: ContractResult[];
  /** The graphs the edit changed, and the sources it reached. */
  sources: string[];
  reached: string[];
}

function parseObject(text: string | undefined): Record<string, unknown> | undefined {
  if (text === undefined) return undefined;
  try {
    const value: unknown = JSON.parse(text);
    return typeof value === "object" && value !== null && !Array.isArray(value) ? (value as Record<string, unknown>) : undefined;
  } catch {
    return undefined;
  }
}

const strings = (v: unknown): string[] => (Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : []);
const objects = (v: unknown): Record<string, unknown>[] => (Array.isArray(v) ? v.filter((x): x is Record<string, unknown> => typeof x === "object" && x !== null && !Array.isArray(x)) : []);

/** The rows a part of media type TriG holds, each in its graph. A part that is not TriG has none. */
export function rowsOfTrig(text: string): Row[] {
  if (text.trim() === "") return [];
  try {
    const out: Row[] = [];
    for (const q of new Parser({ format: "application/trig" }).parse(text)) out.push(rowOf(graphOf(q) ?? null, lineOf(q)));
    return out;
  } catch {
    return [];
  }
}

/** The findings of a projection run's report, an `sh:ValidationReport` in Turtle. */
export function findingsOfReport(text: string | undefined): Finding[] {
  if (!text || text.trim() === "") return [];
  try {
    const quads = new Parser({ format: "text/turtle" }).parse(text);
    const of = (node: string, predicate: string) => quads.find((q) => q.subject.value === node && q.predicate.value === predicate)?.object.value ?? "";
    return quads
      .filter((q) => q.predicate.value === `${SH}result`)
      .map((q) => ({ severity: of(q.object.value, `${SH}resultSeverity`).split("#").pop() ?? "", code: of(q.object.value, `${CST}code`), focus: of(q.object.value, `${SH}focusNode`), message: of(q.object.value, `${SH}resultMessage`) }))
      .sort((a, b) => compare(a.focus, b.focus) || compare(a.code, b.code) || compare(a.message, b.message));
  } catch {
    return [];
  }
}

/** The findings of a report that are a contract's, by the key its message begins with. A message that begins with more than one key is the longest one's. */
export function findingsOf(findings: readonly Finding[], key: string, keys: readonly string[]): Finding[] {
  return findings.filter((f) => {
    const own = keys.filter((k) => f.message.startsWith(k)).sort((a, b) => b.length - a.length)[0];
    return own === key;
  });
}

function deltaRows(delta: Record<string, unknown> | undefined): Map<string, { asserted: Row[]; retracted: Row[] }> {
  const out = new Map<string, { asserted: Row[]; retracted: Row[] }>();
  for (const c of objects(delta?.contracts)) {
    const key = typeof c.key === "string" ? c.key : undefined;
    if (!key) continue;
    const held = { asserted: [] as Row[], retracted: [] as Row[] };
    for (const g of objects(c.graphs)) {
      const graph = typeof g.graph === "string" ? g.graph : null;
      held.asserted.push(...strings(g.asserted).map((l) => rowOf(graph, l)));
      held.retracted.push(...strings(g.retracted).map((l) => rowOf(graph, l)));
    }
    out.set(key, held);
  }
  return out;
}

/**
 * What a run's parts say, whichever run it was. The `outcome` names each contract of the job with its kind, the numbers asserted and retracted and for the surface run whether
 * the edit touched its read set. The `delta` has the rows themselves, and the `artefact` parts of path `{key}/rows-after.trig` hold what each contract holds after the edit.
 * A run whose outcome is missing or is not what the contract says is `undefined`, since nothing of it can be read.
 */
export function readRun(run: RunName, parts: readonly RunPart[]): RunReading | undefined {
  const outcome = parseObject(parts.find((p) => p.role === "outcome")?.text);
  if (!outcome || !Array.isArray(outcome.contracts)) return undefined;
  const delta = deltaRows(parseObject(parts.find((p) => p.role === "delta")?.text));
  const after = new Map<string, Row[]>();
  for (const p of parts) if (p.role === "artefact" && p.group && p.path?.endsWith("rows-after.trig")) after.set(p.group, rowsOfTrig(p.text));
  const report = findingsOfReport(parts.find((p) => p.role === "report")?.text);
  const keys = objects(outcome.contracts).flatMap((c) => (typeof c.key === "string" ? [c.key] : []));
  const contracts: ContractResult[] = objects(outcome.contracts).flatMap((c) => {
    if (typeof c.key !== "string" || typeof c.contract !== "string") return [];
    const rows = delta.get(c.key) ?? { asserted: [], retracted: [] };
    const changed = rows.asserted.length + rows.retracted.length > 0;
    const surface = run === "surface";
    return [{
      key: c.key, contract: c.contract, kind: typeof c.kind === "string" ? c.kind : "", run,
      kept: surface ? c.kept === true : true,
      ...(typeof c.reason === "string" ? { reason: c.reason } : {}),
      touched: surface ? c.readSetTouched === true : changed, basis: surface ? "read-set" as const : "rows" as const,
      after: after.get(c.key) ?? [], asserted: rows.asserted, retracted: rows.retracted,
      findings: findingsOf(report, c.key, keys),
    }];
  });
  return { run, ...(typeof outcome.engine === "string" ? { engine: outcome.engine } : {}), contracts, sources: strings(outcome.sources), reached: strings(outcome.reached) };
}

/** Every contract of the two runs in one list, ordered by key and then by the run that gave it. */
export function contractsOfRuns(...readings: (RunReading | undefined)[]): ContractResult[] {
  return readings.flatMap((r) => r?.contracts ?? []).sort((a, b) => compare(a.key, b.key) || compare(a.run, b.run));
}

// --- the targets as instances (SVA-Q69) ------------------------------------------------------------------------------------------

/** A target the canvas draws, the property or class a contract writes. */
export interface TargetRef {
  kind: "property" | "class";
  iri: string;
}

export interface TargetRows {
  /** The rows the contracts hold of the target after the step, once each, and those the step asserted and retracted. */
  rows: Row[];
  asserted: Row[];
  retracted: Row[];
}

const written = (target: TargetRef, row: Row) => (target.kind === "property" ? row.p === target.iri : row.p === RDF_TYPE && row.o === `<${target.iri}>`);

function distinct(rows: Iterable<Row>): Row[] {
  const seen = new Map<string, Row>();
  for (const r of rows) seen.set(rowKey(r), r);
  return [...seen.values()].sort((a, b) => compare(a.graph ?? "", b.graph ?? "") || compare(a.line, b.line));
}

/** The rows of a target after a step. A property is held by the rows whose predicate it is and a class by the rows that type a node with it. */
export function targetRows(contracts: readonly ContractResult[], target: TargetRef): TargetRows {
  const pick = (rows: Row[]) => rows.filter((r) => written(target, r));
  return {
    rows: distinct(contracts.flatMap((c) => pick(c.after))),
    asserted: distinct(contracts.flatMap((c) => pick(c.asserted))),
    retracted: distinct(contracts.flatMap((c) => pick(c.retracted))),
  };
}

// --- the compilation a step runs (SVA-Q67) -----------------------------------------------------------------------------------------

/** Whether a finished compilation holds a compiled projection, which a projection run needs and a run over a job with none fails. */
export function readsProjection(projections: Projections | undefined): boolean {
  return (projections?.schemes.length ?? 0) > 0;
}

export type CompilationMark = { state: "none" } | { state: "refused" } | { state: "loading" } | { state: "ready"; job: string; freshness: Freshness };

/** The compilation the pane runs and whether it is stale, as the canvas marks its scheme box, from what this browser sent with that job and what the workspace holds now. */
export function compilationMark(load: { state: string; job?: { iri: string } }, sent: Record<string, string>, now: string): CompilationMark {
  if (load.state === "none") return { state: "none" };
  if (load.state === "refused") return { state: "refused" };
  if (load.state !== "ready" || !load.job) return { state: "loading" };
  return { state: "ready", job: load.job.iri, freshness: freshness(sent[load.job.iri], now) };
}

/** What sends the runs for a step. A persistence step sends only while the switch is on, a hand edit is sent by the author's own action, and both need a finished compilation. */
export type Plan = { send: false; reason: string } | { send: true; job: string; projection: boolean };

export function planSend(input: { source: "persistence" | "hand" | "again"; auto: boolean; mark: CompilationMark; projection: boolean }): Plan {
  if (input.source === "persistence" && !input.auto) return { send: false, reason: "The switch that sends each persistence step's delta is off." };
  if (input.mark.state === "none") return { send: false, reason: "There is no surface compilation yet. Compile the surface part." };
  if (input.mark.state === "refused") return { send: false, reason: "The latest surface compilation was refused. Compile again once its findings are resolved." };
  if (input.mark.state === "loading") return { send: false, reason: "The latest surface compilation is being read." };
  return { send: true, job: input.mark.job, projection: input.projection };
}

/** Where one run of a step stands and what it gave, with the compile job it ran on, which a result keeps so that a step can be run again after compiling (SVA-Q67). */
export type Slot =
  | { phase: "queued"; job: string }
  | { phase: "running"; job: string }
  | { phase: "complete"; job: string; parts: RunPart[]; reading?: RunReading }
  | { phase: "failed"; job: string; message: string; parts: RunPart[] }
  | { phase: "skipped"; job: string; reason: string };

/** The two runs of one step of the sample world. */
export interface StepResults {
  number: number;
  surface: Slot;
  projection: Slot;
}

export const settled = (slot: Slot): boolean => slot.phase === "complete" || slot.phase === "failed" || slot.phase === "skipped";

/** The contracts of a step's results, from each run that completed. A run that failed leaves the other's contracts whole. */
export function contractsOfResults(results: StepResults | undefined): ContractResult[] {
  if (!results) return [];
  return contractsOfRuns(results.surface.phase === "complete" ? results.surface.reading : undefined, results.projection.phase === "complete" ? results.projection.reading : undefined);
}

/** The contracts a step touched, by key, which the canvas lights. */
export function touchedKeys(results: StepResults | undefined): Set<string> {
  return new Set(contractsOfResults(results).filter((c) => c.touched).map((c) => c.key));
}
