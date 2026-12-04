// SPDX-License-Identifier: MPL-2.0
// The surface simulator's pane (SVA-S3, sketch section 9, SVA-Q64 to SVA-Q69). It is the dock's Simulator tab of the surface view, beside the persistence simulator's, on the one
// sample world the tab holds, which both read and move. It lists the steps of that world and shows the two runs of the one picked, the last by default, as one list by contract.
// The runs are sent for each applied persistence step as soon as it applies, while a finished surface compilation exists (the Workspace holds what sends them, so that a step
// made in the persistence view is sent whichever pane is open), and a switch here stops and restarts that. The author can also run either run again, give a hand edit that is
// applied to the world as a step, and load a TriG file as the starting world. The browser judges nothing of a write. Every number and every row shown is a worker's.

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { Hammer, Play, RotateCcw, Undo2, Upload } from "lucide-react";
import { Graph, PREFIXES } from "@lattice/authoring-domain";
import { api, awaitJob, jobId } from "../api";
import { connected, onRunFrame, tabId } from "../events";
import { createRunController, pageClock, pageTimers } from "../runs";
import { PARTS } from "../state";
import { fingerprint, readCompiled, writeCompiled } from "../persistence/landing";
import { noteCompiled, read as readPersistence, useCompilationEpoch } from "../persistence/compilation";
import { initialWorld, runnableTargets, worldSize, REQUEST_LIMIT_BYTES, type StepRecord, type World } from "../persistence/simulator";
import { applyHandEdit, loadWorld, pickedStep, setSim, stepBack, useSim } from "../persistence/simulatorStore";
import { localName } from "../persistence/landing";
import { readSurface, type SurfaceLoad } from "../surface/compilation";
import { createLane, createRunner, type Runner } from "../surface/simulatorRunner";
import { readAuto, useAuto, writeAuto } from "../surface/simulatorPrefs";
import {
  compilationMark, contractsOfResults, handEdit, planSend, readsProjection, targetRows, worldOfTrig,
  type ContractResult, type Row, type Slot, type StepResults,
} from "../surface/simulator";
import { OutputExplorer } from "./OutputExplorer";
import { Modal, Spinner, ago, go, readFiles } from "./kit";
import { useStudio } from "./Workspace";

// --- what sends the runs ----------------------------------------------------------------------------------------------------------

/** The workspace's runner, which sends the surface and projection runs of each step. Undefined until the workspace has made it. */
export const SurfaceRunnerContext = createContext<Runner | undefined>(undefined);

/** One runner a workspace, made when it opens and ended when it closes, over the studio's own service. */
export function useSurfaceRunnerSession(workspace: string): Runner | undefined {
  const [runner, setRunner] = useState<Runner>();
  useEffect(() => {
    const deps = { api, events: { connected, onRunFrame, tabId }, clock: pageClock, timers: pageTimers };
    const surface = createRunController(deps);
    const projection = createRunController(deps);
    setRunner(createRunner({ workspace, lanes: { surface: createLane(surface), projection: createLane(projection) }, readCompilation: () => readSurface(workspace), auto: () => readAuto(workspace) }));
    return () => {
      surface.dispose();
      projection.dispose();
    };
  }, [workspace]);
  return runner;
}

// --- loading a world --------------------------------------------------------------------------------------------------------------

const kib = (n: number) => (n < 1024 ? `${n} bytes` : n < 1024 * 1024 ? `${(n / 1024).toFixed(1)} KiB` : `${(n / 1024 / 1024).toFixed(2)} MiB`);

/** Loads a TriG file as the starting world of the tab, after a confirmation, in either simulator's pane (SVA-Q66 (a)). It replaces the shared world and the steps it holds. */
export function LoadWorld({ workspace, steps }: { workspace: string; steps: number }) {
  const [held, setHeld] = useState<{ name: string; world: World }>();
  const [problem, setProblem] = useState<string>();
  const choose = async (files: FileList | null) => {
    if (!files?.length) return;
    const { name, text } = (await readFiles(files))[0];
    const read = worldOfTrig(text);
    if ("problem" in read) {
      setHeld(undefined);
      setProblem(`${name}. ${read.problem}`);
    } else {
      setProblem(undefined);
      setHeld({ name, world: read.world });
    }
  };
  const size = held ? worldSize(held.world) : undefined;
  return (
    <>
      <label className="btn sm" title="Replace the sample world, and the steps it holds, with the quads of a TriG file">
        <Upload size={13} /> Load a world from TriG
        <input
          type="file" accept=".trig,application/trig" hidden aria-label="World file"
          onChange={(e) => {
            void choose(e.target.files);
            e.target.value = "";
          }}
        />
      </label>
      {problem && <p className="small run-problem" role="alert">{problem}</p>}
      {held && size && (
        <Modal
          title="Replace the sample world" onClose={() => setHeld(undefined)}
          subtitle={`${held.name} holds ${size.quads} ${size.quads === 1 ? "quad" : "quads"}, ${kib(size.bytes)} as TriG, ${(size.fraction * 100).toFixed(1)}% of the ${kib(REQUEST_LIMIT_BYTES)} request limit.`}
          footer={
            <>
              <button className="btn" onClick={() => setHeld(undefined)}>Keep the world</button>
              <button className="btn primary" onClick={() => { loadWorld(workspace, held.world); setHeld(undefined); }}>Replace the world</button>
            </>
          }
        >
          <p>The file replaces the sample world both simulators share{steps > 0 ? `, and the ${steps} ${steps === 1 ? "step" : "steps"} it holds with their results go with it` : ""}. Nothing is saved, since the world is this tab's alone.</p>
        </Modal>
      )}
    </>
  );
}

// --- the displays -----------------------------------------------------------------------------------------------------------------

const KIND_WORDS: Record<string, string> = { promotion: "Promotion", index: "Index" };
const kindWords = (kind: string) => KIND_WORDS[kind] ?? (kind === "" ? "Projection" : `Projection, ${localName(kind).replace(/Projection$/, "").replace(/([a-z])([A-Z])/g, "$1 $2").toLowerCase()}`);

const key = (r: Row) => `${r.graph ?? ""}\n${r.line}`;

/** The rows of a contract or a target with each one marked, asserted `+`, retracted `-` and the ones the step left alone with a space. */
export function RowList({ after, asserted, retracted, label }: { after: Row[]; asserted: Row[]; retracted: Row[]; label: string }) {
  const added = new Set(asserted.map(key));
  const marked = [
    ...retracted.map((r) => ({ row: r, mark: "-" as const })),
    ...after.map((r) => ({ row: r, mark: added.has(key(r)) ? ("+" as const) : (" " as const) })),
  ];
  if (marked.length === 0) return <p className="small muted">No row.</p>;
  const graphs = [...new Set(marked.map((m) => m.row.graph ?? ""))].sort();
  return (
    <div className="sim-rows" aria-label={label}>
      {graphs.map((g) => (
        <div key={g}>
          {g !== "" && <div className="mono small sim-graph">{g}</div>}
          <pre className="run-part-text sim-lines" data-graph={g}>
            {marked
              .filter((m) => (m.row.graph ?? "") === g)
              .map((m, i) => (
                <span key={i} className={m.mark === "+" ? "row-added" : m.mark === "-" ? "row-removed" : undefined} data-mark={m.mark === " " ? "same" : m.mark === "+" ? "asserted" : "retracted"}>
                  {`${m.mark} ${m.row.line}\n`}
                </span>
              ))}
          </pre>
        </div>
      ))}
    </div>
  );
}

function ContractRow({ c }: { c: ContractResult }) {
  return (
    <li className="sim-contract" data-key={c.key} data-touched={String(c.touched)}>
      <details>
        <summary aria-label={`Contract ${c.key}`}>
          <strong>{c.key}</strong> <span className="chip surface">{kindWords(c.kind)}</span>{" "}
          <span className={`chip ${c.touched ? "ok" : ""}`} title={c.basis === "read-set" ? "Whether the edit touched the contract's read set" : "The projection run says nothing of a read set, so a projection is touched where its rows changed"}>
            {c.touched ? "touched" : "not touched"}
          </span>{" "}
          {c.kept ? (
            <span className="small" aria-label={`Counts of ${c.key}`}>
              <span className="count-added">+{c.asserted.length}</span> <span className="count-removed">-{c.retracted.length}</span>
            </span>
          ) : (
            <span className="small muted">not kept</span>
          )}
          {c.findings.length > 0 && <span className="chip warn" title={c.findings.map((f) => f.message).join("\n")}>{c.findings.length} {c.findings.length === 1 ? "finding" : "findings"}</span>}
        </summary>
        {!c.kept && <p className="small muted">{c.reason ?? "The write does not keep this contract."}</p>}
        {c.findings.length > 0 && (
          <ul className="sim-list" aria-label={`Findings of ${c.key}`}>
            {c.findings.map((f, i) => (
              <li key={i} className="small">
                <span className={`chip ${f.severity === "Violation" ? "bad" : "warn"}`}>{f.severity}</span> <span className="mono">{f.code}</span> {f.message}
              </li>
            ))}
          </ul>
        )}
        {c.kept && <RowList after={c.after} asserted={c.asserted} retracted={c.retracted} label={`Rows of ${c.key}`} />}
      </details>
    </li>
  );
}

function SlotLine({ name, slot }: { name: string; slot: Slot }) {
  const text =
    slot.phase === "queued" ? "waiting to be sent"
    : slot.phase === "running" ? "running"
    : slot.phase === "complete" ? `complete, ${slot.parts.length} ${slot.parts.length === 1 ? "part" : "parts"}${slot.reading?.engine ? `, ${slot.reading.engine}` : ""}`
    : slot.phase === "failed" ? `failed. ${slot.message}`
    : `not sent. ${slot.reason}`;
  return (
    <div className={`small sim-slot ${slot.phase}`} role="status" aria-label={`${name} run`} data-phase={slot.phase} data-job={slot.job}>
      {(slot.phase === "queued" || slot.phase === "running") && <Spinner size={11} />} <strong>{name}</strong> {text}
      <div className="muted">Compile job <span className="mono">{jobId(slot.job).slice(0, 8)}</span></div>
    </div>
  );
}

function PartsOf({ name, slot }: { name: string; slot: Slot }) {
  const parts = slot.phase === "complete" || slot.phase === "failed" ? slot.parts : [];
  if (parts.length === 0) return null;
  return (
    <details className="sim-raw" aria-label={`The ${name} run's parts`}>
      <summary className="small muted">The {name} run's parts, {parts.length}</summary>
      <div className="run-parts" role="list">
        {parts.map((p) => (
          <div role="listitem" key={p.index}>
            <section className="run-part" aria-label={`${name} part ${p.index + 1}, ${p.role}`}>
              <div className="run-part-head">
                <strong>{p.role}</strong>
                {(p.path || p.group) && <div className="small run-part-where">{[p.path, p.group && p.group !== p.path ? p.group : undefined].filter(Boolean).join(" in ")}</div>}
                <div className="small muted">{p.mediaType}</div>
              </div>
              <OutputExplorer part={p} />
            </section>
          </div>
        ))}
      </div>
    </details>
  );
}

const stepLabel = (s: StepRecord) => (s.hand ? `edit by hand of ${s.root}` : `${s.operation} on ${localName(s.root)}`);

function resultWord(r: StepResults | undefined): string {
  if (!r) return "no result";
  const slots = [r.surface, r.projection];
  if (slots.some((s) => s.phase === "queued" || s.phase === "running")) return "running";
  if (slots.some((s) => s.phase === "failed")) return "a run failed";
  return "result held";
}

// --- the pane ---------------------------------------------------------------------------------------------------------------------

/** The dock's Simulator tab for the surface view. */
export function SurfaceSimulatorPane() {
  const studio = useStudio();
  const { id: workspace, model } = studio;
  const sim = useSim(workspace);
  const runner = useContext(SurfaceRunnerContext);
  const auto = useAuto(workspace);
  const compiledElsewhere = useCompilationEpoch();
  const [load, setLoad] = useState<SurfaceLoad>({ state: "loading" });
  const [compiling, setCompiling] = useState(false);
  const [problem, setProblem] = useState<string>();
  const [draft, setDraft] = useState({ graph: "", add: "", remove: "" });
  const [handProblem, setHandProblem] = useState<string>();
  const [again, setAgain] = useState<string>();

  useEffect(() => {
    let live = true;
    readSurface(workspace).then(
      (next) => live && setLoad(next),
      (e: unknown) => live && setLoad({ state: "error", message: e instanceof Error ? e.message : String(e) }),
    );
    return () => {
      live = false;
    };
  }, [workspace, compiledElsewhere]);

  // The world starts when a target of the persistence compilation first gives it its dataset, as the persistence pane starts it, so that a hand edit made here first has a world to edit.
  useEffect(() => {
    if (sim.world) return;
    let live = true;
    readPersistence(workspace).then((next) => {
      if (!live || next.state !== "ready") return;
      const target = runnableTargets(next.doc)[0];
      if (target) setSim(workspace, (s) => (s.world ? {} : { world: initialWorld(target) }));
    }, () => undefined);
    return () => {
      live = false;
    };
  }, [workspace, sim.world, compiledElsewhere]);

  const surfaceGraph = model.state.configs.surface!.current;
  const now = useMemo(() => fingerprint(surfaceGraph.toTurtle(), model.state.baseline?.revision), [surfaceGraph, model.state.baseline?.revision]);
  const mark = compilationMark(load, readCompiled(workspace), now);
  const stale = mark.state === "ready" && mark.freshness === "out-of-date";
  const latestJob = load.state === "ready" || load.state === "refused" ? load.job : undefined;

  const picked = pickedStep(sim);
  const results = picked ? sim.surface.results[picked.number] : undefined;
  const contracts = useMemo(() => contractsOfResults(results), [results]);
  const target = sim.surface.target;
  const rows = useMemo(() => (target ? targetRows(contracts, target) : undefined), [target, contracts]);
  const prefixes = useMemo(() => ({ ...PREFIXES, ...model.state.baseline?.graph.prefixes, ...surfaceGraph.prefixes }), [model.state.baseline?.graph, surfaceGraph]);
  const size = sim.world ? worldSize(sim.world) : undefined;
  const hasProjection = load.state === "ready" && readsProjection(load.projections);

  const compile = async () => {
    setProblem(undefined);
    setCompiling(true);
    try {
      let body = Graph.empty();
      for (const p of PARTS) body = body.merge(model.state.configs[p]!.current);
      const job = await api.submit(workspace, "compile", "surface", body);
      writeCompiled(workspace, `urn:lattice:studio:job:${job}`, now);
      await awaitJob(job);
      noteCompiled();
    } catch (e) {
      setProblem(e instanceof Error ? e.message : String(e));
    } finally {
      setCompiling(false);
    }
  };

  const rerun = async (only?: "surface" | "projection") => {
    if (!picked || !runner) return;
    const sent = await runner.send({ step: picked, source: "again", ...(only ? { only } : {}) });
    setAgain(sent.sent ? undefined : sent.reason);
  };

  const apply = useCallback(() => {
    if (!sim.world) return setHandProblem("The sample world has not started. Open the persistence view once, or load a world from TriG.");
    const made = handEdit({ graph: draft.graph, add: draft.add, remove: draft.remove, prefixes });
    if ("problem" in made) return setHandProblem(made.problem);
    setHandProblem(undefined);
    const step = applyHandEdit(workspace, made.edit, sim.time);
    setDraft({ ...draft, add: "", remove: "" });
    if (step && runner) void runner.send({ step, source: "hand" }).then((sent) => setAgain(sent.sent ? undefined : sent.reason));
  }, [sim.world, sim.time, draft, prefixes, workspace, runner]);

  const whyNone = (() => {
    if (!picked) return "The sample world has no step yet. Create or change an object in the persistence simulator, or give a hand edit here.";
    if (results) return undefined;
    const plan = planSend({ source: "persistence", auto, mark, projection: hasProjection });
    return plan.send ? "The runs were not sent for this step. Run it here." : plan.reason;
  })();

  const controls = (
    <>
      <div className="sim-world" role="group" aria-label="Surface compilation">
        <div className="small muted">Compilation</div>
        {mark.state === "ready" && latestJob && (
          <div className="small">
            Job <span className="mono">{jobId(latestJob.iri).slice(0, 8)}</span>, {ago(latestJob.finishedAt ?? latestJob.submittedAt)}
            {stale && <span className="chip warn surface-stale" role="status" aria-label="Out of date"> out of date</span>}
          </div>
        )}
        {mark.state === "ready" && stale && <p className="small muted">The surface part or the baseline changed after it. Compile to run against what the workspace holds now.</p>}
        {mark.state === "ready" && mark.freshness === "unknown" && <p className="small muted">That compilation was started elsewhere, so the pane cannot tell whether the surface part has changed since.</p>}
        {mark.state === "none" && <p className="small">There is no surface compilation yet. The runs use the latest one, so compile the surface part.</p>}
        {mark.state === "refused" && <p className="small">The latest compilation was refused. Compile again once its findings are resolved.</p>}
        {load.state === "loading" && <p className="small muted">Reading the latest compilation.</p>}
        {load.state === "error" && <p className="small run-problem">{load.message}</p>}
        {mark.state === "ready" && !hasProjection && <p className="small muted">The compilation holds no compiled projection, so only the surface run is sent.</p>}
        <button className="btn sm" disabled={compiling || !surfaceGraph.size} onClick={() => void compile()}>
          {compiling ? <Spinner size={12} /> : <Hammer size={13} />} Compile
        </button>
        {problem && <p className="small run-problem" role="alert">{problem}</p>}
      </div>

      <label className="row small" style={{ gap: 6 }} title="Send the surface and projection runs for each persistence step as soon as it applies, while a finished surface compilation exists">
        <input type="checkbox" aria-label="Send each persistence step" checked={auto} onChange={(e) => writeAuto(workspace, e.target.checked)} />
        Send each persistence step to the runs
      </label>

      <div className="sim-world" role="group" aria-label="Sample world">
        <div className="small muted">Sample world</div>
        {size ? (
          <div className="small" aria-label="Size of the sample world">
            {size.quads} {size.quads === 1 ? "quad" : "quads"}, {kib(size.bytes)} as TriG, {(size.fraction * 100).toFixed(size.fraction < 0.001 ? 3 : 1)}% of the {kib(REQUEST_LIMIT_BYTES)} request limit
          </div>
        ) : (
          <div className="small muted">The world has not started.</div>
        )}
        <div className="small" aria-label="Steps in the sample world">{sim.steps.length} {sim.steps.length === 1 ? "step" : "steps"}</div>
        <LoadWorld workspace={workspace} steps={sim.steps.length} />
        {sim.steps.length > 0 && (
          <ol className="sim-steps small" aria-label="Steps of the sample world">
            {sim.steps.map((s) => (
              <li key={s.number} data-step={s.number} aria-current={picked?.number === s.number}>
                <button className="btn sm ghost sim-pick" aria-pressed={picked?.number === s.number} onClick={() => setSim(workspace, (cur) => ({ surface: { ...cur.surface, picked: s.number } }))}>
                  {s.number}. {stepLabel(s)}
                </button>
                {s.hand && <span className="chip warn"> by hand</span>}
                <span className="muted"> {resultWord(sim.surface.results[s.number])}</span>
              </li>
            ))}
          </ol>
        )}
        <button className="btn sm" disabled={sim.steps.length === 0} onClick={() => stepBack(workspace)}>
          <Undo2 size={13} /> Step back
        </button>
      </div>

      <div className="sim-op" role="group" aria-label="Run again">
        <div className="small muted">Run the picked step</div>
        <div className="row" style={{ gap: 6, flexWrap: "wrap" }}>
          <button className="btn sm" disabled={!picked || !runner} onClick={() => void rerun("surface")}><Play size={13} /> Surface again</button>
          <button className="btn sm" disabled={!picked || !runner || !hasProjection} title={hasProjection ? undefined : "The latest compilation holds no compiled projection"} onClick={() => void rerun("projection")}><Play size={13} /> Projection again</button>
          <button className="btn sm ghost" disabled={!picked || !runner} onClick={() => void rerun()}><RotateCcw size={13} /> Both</button>
        </div>
        {again && <p className="small run-problem" role="status">{again}</p>}
      </div>

      <fieldset className="sim-object" aria-label="Hand edit">
        <legend className="small muted">Hand edit</legend>
        <label className="sim-field">
          <span className="small">graph</span>
          <input className="input mono" aria-label="Edit graph" placeholder="urn:g:vocabulary" value={draft.graph} onChange={(e) => setDraft({ ...draft, graph: e.target.value })} />
        </label>
        <label className="sim-field">
          <span className="small">quads to add, as Turtle</span>
          <textarea className="input mono" rows={3} aria-label="Quads to add" placeholder="ex:RevolvingDrawdown rdfs:subClassOf ex:Drawdown ." value={draft.add} onChange={(e) => setDraft({ ...draft, add: e.target.value })} />
        </label>
        <label className="sim-field">
          <span className="small">quads to remove, as Turtle</span>
          <textarea className="input mono" rows={3} aria-label="Quads to remove" value={draft.remove} onChange={(e) => setDraft({ ...draft, remove: e.target.value })} />
        </label>
        {handProblem && <p className="small run-problem" role="alert">{handProblem}</p>}
        <button className="btn primary sm" onClick={apply}><Play size={13} /> Apply the edit</button>
      </fieldset>
    </>
  );

  return (
    <section className="run-pane simulator surface-simulator" aria-label="Surface simulator">
      <div className="run-controls" role="group" aria-label="Surface simulator controls">{controls}</div>
      <div className="run-display">
        {picked ? (
          <div className="small" aria-label="The picked step">
            Step {picked.number}, {stepLabel(picked)}{picked.hand ? <span className="chip warn"> by hand</span> : null}
          </div>
        ) : null}
        {results && (
          <div className="sim-slots">
            <SlotLine name="Surface" slot={results.surface} />
            <SlotLine name="Projection" slot={results.projection} />
          </div>
        )}
        {whyNone && <p className="small" role="status" aria-label="No result">{whyNone}</p>}
        {results && contracts.length > 0 && (
          <section aria-label="Contracts">
            <div className="run-part-head"><strong>The contracts</strong></div>
            <ul className="sim-list sim-contracts">
              {contracts.map((c) => <ContractRow key={`${c.run}|${c.key}`} c={c} />)}
            </ul>
          </section>
        )}
        {results && contracts.length === 0 && (results.surface.phase === "complete" || results.projection.phase === "complete") && <p className="small muted">The runs name no contract.</p>}
        {target && rows && results && (
          <section className="sim-target" aria-label={`Rows of ${localName(target.iri)}`}>
            <div className="run-part-head">
              <strong>{localName(target.iri)}</strong> <span className="chip surface">{target.kind}</span> <span className="small mono">{target.iri}</span>
              <div className="small">{rows.rows.length} {rows.rows.length === 1 ? "row" : "rows"} after the step, <span className="count-added">+{rows.asserted.length}</span> <span className="count-removed">-{rows.retracted.length}</span></div>
              <div className="row" style={{ gap: 6 }}>
                <button className="btn sm ghost" onClick={() => go("w", workspace, "baseline", target.iri)}>Open in the baseline</button>
                <button className="btn sm ghost" onClick={() => setSim(workspace, (cur) => ({ surface: { ...cur.surface, target: undefined } }))}>Close</button>
              </div>
            </div>
            <RowList after={rows.rows} asserted={rows.asserted} retracted={rows.retracted} label={`Rows of the target ${localName(target.iri)}`} />
          </section>
        )}
        {results && (
          <div className="sim-parts">
            <PartsOf name="surface" slot={results.surface} />
            <PartsOf name="projection" slot={results.projection} />
          </div>
        )}
      </div>
    </section>
  );
}
