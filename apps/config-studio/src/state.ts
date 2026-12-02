// SPDX-License-Identifier: MPL-2.0
// A workspace's state in the browser: the baseline, and per configuration the saved graph, the
// edited graph with its undo history, its revision and its latest validation. Edits never reach
// the service until saved. Validation runs on the edited graph, 600 ms after the last edit, with
// at most one job in flight per configuration, and a result for an older graph is discarded. The
// baseline is validated by the same machinery, again when the set of held imports changes.

import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";
import { ApiError, Conflict, api, awaitJob, type WorkspaceSummary } from "./api";
import { Baseline } from "./rdf/baseline";
import { checkReferences } from "./rdf/editors";
import { CST, Graph } from "@lattice/authoring-domain";
import { bySeverity, type Issue, type Job } from "./rdf/report";
import { CONFIG_PARTS, type ConfigPart } from "./rdf/split";
import type { Vocabulary } from "./rdf/vocabulary";

export type Part = ConfigPart;
export const PARTS: Part[] = CONFIG_PARTS;

/** The parts whose edits change what a part's validation finds: eligibility decides over the
 * vocabulary's schemes and the quantification's ranges, and a surface population names a scheme
 * contract. */
const DEPENDS: Record<Part, Part[]> = {
  // A form's variables name a scheme contract and a value space, and its conditions are eligibility's.
  library: ["vocabulary", "quantification", "eligibility"],
  assembly: ["library"],
  // Instrument's shapes read the clauses, the roles and the concepts a template names.
  meaning: ["library", "vocabulary"],
  review: [],
  mapping: [],
  vocabulary: [],
  quantification: [],
  eligibility: ["vocabulary", "quantification"],
  persistence: [],
  surface: ["vocabulary"],
};

/** What is validated live: a configuration part, or the baseline, whose findings are the imports no held document declares. */
export type Validated = Part | "baseline";

export interface Validation {
  state: "idle" | "running" | "done" | "failed";
  issues: Issue[];
  /** The graph the issues are for. */
  of?: Graph;
  message?: string;
  /** The finished job, for what a layer's engine adds: resolutions, expansions and tests. */
  job?: Job;
}

export interface Config {
  saved: Graph;
  current: Graph;
  revision: string;
  past: Graph[];
  future: Graph[];
  validation: Validation;
  saving: boolean;
}

export interface Conflicted {
  part: Part;
  theirs: Graph;
  revision: string;
}

export interface State {
  summary?: WorkspaceSummary;
  baseline?: { graph: Graph; index: Baseline; revision: string };
  /** The baseline's latest validation, in the way a part's is kept on its configuration. */
  baselineValidation?: Validation;
  configs: Partial<Record<Part, Config>>;
  conflict?: Conflicted;
  error?: string;
}

type Action =
  | { type: "loaded"; summary: WorkspaceSummary; baseline: Graph; baselineRevision: string; configs: Record<Part, { graph: Graph; revision: string }> }
  | { type: "edit"; part: Part; graph: Graph }
  | { type: "undo" | "redo"; part: Part }
  | { type: "validation"; part: Validated; validation: Validation }
  | { type: "saving"; part: Part; saving: boolean }
  | { type: "saved"; part: Part; graph: Graph; revision: string }
  | { type: "conflict"; conflict?: Conflicted }
  | { type: "baseline"; graph: Graph; revision: string }
  | { type: "summary"; summary: WorkspaceSummary }
  | { type: "error"; error?: string };

const HISTORY = 200;

function update(state: State, part: Part, change: (c: Config) => Config): State {
  const c = state.configs[part];
  return c ? { ...state, configs: { ...state.configs, [part]: change(c) } } : state;
}

export function reducer(state: State, action: Action): State {
  switch (action.type) {
    case "summary":
      return { ...state, summary: action.summary };
    case "loaded": {
      const configs: State["configs"] = {};
      for (const part of PARTS) {
        const { graph, revision } = action.configs[part];
        configs[part] = { saved: graph, current: graph, revision, past: [], future: [], validation: { state: "idle", issues: [] }, saving: false };
      }
      return {
        summary: action.summary,
        baseline: { graph: action.baseline, index: new Baseline(action.baseline), revision: action.baselineRevision },
        configs,
      };
    }
    case "edit":
      return update(state, action.part, (c) =>
        c.current === action.graph ? c : { ...c, current: action.graph, past: [...c.past, c.current].slice(-HISTORY), future: [] },
      );
    case "undo":
      return update(state, action.part, (c) =>
        c.past.length ? { ...c, current: c.past[c.past.length - 1], past: c.past.slice(0, -1), future: [c.current, ...c.future] } : c,
      );
    case "redo":
      return update(state, action.part, (c) =>
        c.future.length ? { ...c, current: c.future[0], future: c.future.slice(1), past: [...c.past, c.current] } : c,
      );
    case "validation":
      if (action.part === "baseline") return { ...state, baselineValidation: action.validation };
      return update(state, action.part, (c) => ({ ...c, validation: action.validation }));
    case "saving":
      return update(state, action.part, (c) => ({ ...c, saving: action.saving }));
    case "saved":
      return update(state, action.part, (c) => ({ ...c, saved: action.graph, revision: action.revision, saving: false }));
    case "conflict":
      return { ...state, conflict: action.conflict };
    case "baseline":
      return { ...state, baseline: { graph: action.graph, index: new Baseline(action.graph), revision: action.revision } };
    case "error":
      return { ...state, error: action.error };
  }
}

/** What the state pill reports of the validations in flight: whether any is running, and the first that could not run, a part's or the baseline's alike. */
export function validationSummary(state: Pick<State, "configs" | "baselineValidation">): { running: boolean; failed?: Validation } {
  const all = [...PARTS.map((p) => state.configs[p]?.validation), state.baselineValidation].filter((v): v is Validation => v !== undefined);
  return { running: all.some((v) => v.state === "running"), failed: all.find((v) => v.state === "failed") };
}

export function isDirty(c?: Config): boolean {
  return !!c && c.current !== c.saved && c.current.toTurtle() !== c.saved.toTurtle();
}

/** What the baseline's validation depends on besides the baseline: the digests of the imports the workspace holds, in a fixed order. */
export function heldImportsKey(imports: { digest: string }[] | undefined): string {
  return (imports ?? []).map((i) => i.digest).sort().join(" ");
}

export function useWorkspace(id: string, vocab: Vocabulary) {
  const [state, dispatch] = useReducer(reducer, { configs: {} });
  const latest = useRef(state);
  latest.current = state;

  const load = useCallback(async () => {
    try {
      const [summary, baseline, ...graphs] = await Promise.all([api.workspace(id), api.graph(id, "baseline"), ...PARTS.map((p) => api.graph(id, p))]);
      const configs = Object.fromEntries(PARTS.map((p, i) => [p, graphs[i]])) as Record<Part, { graph: Graph; revision: string }>;
      dispatch({ type: "loaded", summary, baseline: baseline.graph, baselineRevision: baseline.revision, configs });
    } catch (error) {
      dispatch({ type: "error", error: error instanceof Error ? error.message : String(error) });
    }
  }, [id]);

  useEffect(() => {
    void load();
  }, [load]);

  const edit = useCallback((part: Part, change: (g: Graph) => Graph) => {
    const c = latest.current.configs[part];
    if (c) dispatch({ type: "edit", part, graph: change(c.current) });
  }, []);

  const save = useCallback(
    async (part: Part, force?: { revision: string }) => {
      const c = latest.current.configs[part];
      if (!c) return;
      dispatch({ type: "saving", part, saving: true });
      const graph = c.current;
      try {
        // a forced save writes over another revision than the one this graph was read at, so it is sent whole
        const revision = await api.save(id, part, graph, force?.revision ?? c.revision, force ? undefined : c.saved);
        dispatch({ type: "saved", part, graph, revision });
      } catch (error) {
        dispatch({ type: "saving", part, saving: false });
        if (error instanceof Conflict) {
          const theirs = await api.graph(id, part);
          dispatch({ type: "conflict", conflict: { part, theirs: theirs.graph, revision: theirs.revision } });
        } else {
          dispatch({ type: "error", error: error instanceof ApiError ? `Saving failed: ${error.message}` : String(error) });
        }
      }
    },
    [id],
  );

  /** Settle a conflict: keep mine overwrites theirs, take theirs drops my unsaved edits. */
  const resolve = useCallback(
    async (keep: "mine" | "theirs") => {
      const conflict = latest.current.conflict;
      if (!conflict) return;
      dispatch({ type: "conflict" });
      if (keep === "mine") {
        await save(conflict.part, { revision: conflict.revision });
      } else {
        dispatch({ type: "edit", part: conflict.part, graph: conflict.theirs });
        dispatch({ type: "saved", part: conflict.part, graph: conflict.theirs, revision: conflict.revision });
      }
    },
    [save],
  );

  const replaceBaseline = useCallback(
    async (graph: Graph) => {
      const b = latest.current.baseline;
      if (!b) return;
      const revision = await api.save(id, "baseline", graph, b.revision);
      dispatch({ type: "baseline", graph, revision });
    },
    [id],
  );

  // A fixed number of calls in a fixed order, as the rules of hooks require.
  for (const part of PARTS) useValidation(id, part, state, dispatch); // eslint-disable-line react-hooks/rules-of-hooks
  useValidation(id, "baseline", state, dispatch);

  // What the workspace depends on and imports, read only (ADR-A149 decisions 6 and 7). A followed lineage is read under
  // the lineage's IRI, which a draft names, and a pinned version under its own.
  // Each dependency's graph and each held import's graph are kept apart as well as merged, so a view that draws them reads them here
  // and never fetches them again. A dependency is keyed by the IRI the workspace names, a held import by its digest.
  const [loaded, setLoaded] = useState<{ context: Graph; dependencies: Record<string, Graph>; versions: Record<string, string>; imports: Record<string, Graph> }>({ context: Graph.empty(), dependencies: {}, versions: {}, imports: {} });
  const context = loaded.context;
  const dependsOn = state.summary?.dependsOn.join(" ") ?? "";
  const imports = state.summary?.imports.map((i) => i.digest).join(" ") ?? "";
  useEffect(() => {
    let stale = false;
    void (async () => {
      let g = Graph.empty();
      const dependencies: Record<string, Graph> = {};
      const versions: Record<string, string> = {};
      const held: Record<string, Graph> = {};
      for (const d of dependsOn.split(" ").filter(Boolean)) {
        const pinned = d.includes("/rev/1-");
        const version = pinned ? d : (await api.lineage(d).catch(() => null))?.value(d, CST("current"));
        if (!version) continue;
        const content = await api.version(version).catch(() => null);
        if (content) {
          const graph = pinned ? content : content.edit((e) => e.rename(version, d));
          dependencies[d] = graph;
          versions[d] = version;
          g = g.merge(graph);
        }
      }
      for (const digest of imports.split(" ").filter(Boolean)) {
        const content = await api.importGraph(id, digest).catch(() => null);
        if (content) {
          held[digest] = content;
          g = g.merge(content);
        }
      }
      if (!stale) setLoaded({ context: g, dependencies, versions, imports: held });
    })();
    return () => {
      stale = true;
    };
  }, [id, dependsOn, imports]);

  /** The baseline, every configuration as edited and the context, for references that cross parts. */
  const world = useMemo(() => {
    let g = (state.baseline?.graph ?? Graph.empty()).merge(context);
    for (const part of PARTS) {
      const c = state.configs[part];
      if (c) g = g.merge(c.current);
    }
    return g;
  }, [state.configs, state.baseline, context]);

  const issues = useMemo(() => {
    const out = Object.fromEntries([...PARTS, "baseline"].map((p) => [p, [] as Issue[]])) as Record<Validated, Issue[]>;
    out.baseline = [...(state.baselineValidation?.issues ?? [])].sort(bySeverity);
    for (const part of PARTS) {
      const c = state.configs[part];
      if (!c || !state.baseline) continue;
      out[part] = [...c.validation.issues, ...checkReferences(c.current, state.baseline.index, vocab, world)].sort(bySeverity);
    }
    return out;
  }, [state.configs, state.baseline, state.baselineValidation, vocab, world]);

  return {
    state,
    issues,
    world,
    /** The graph of each dependency by the IRI the workspace names, and of each held import by its digest, as the workspace loaded them. */
    dependencyGraphs: loaded.dependencies,
    /** The version each dependency was read at: the one a pin names, or the current version of a followed lineage. */
    dependencyVersions: loaded.versions,
    heldGraphs: loaded.imports,
    edit,
    save,
    resolve,
    replaceBaseline,
    reload: load,
    undo: (part: Part) => dispatch({ type: "undo", part }),
    redo: (part: Part) => dispatch({ type: "redo", part }),
    dismissError: () => dispatch({ type: "error" }),
    setSummary: (summary: WorkspaceSummary) => dispatch({ type: "summary", summary }),
  };
}

export type WorkspaceModel = ReturnType<typeof useWorkspace>;

function validationOf(state: State, subject: Validated): Validation | undefined {
  return subject === "baseline" ? state.baselineValidation : state.configs[subject]?.validation;
}

function useValidation(id: string, part: Validated, state: State, dispatch: (a: Action) => void) {
  const current = part === "baseline" ? state.baseline?.graph : state.configs[part]?.current;
  const baselineRevision = state.baseline?.revision;
  const inFlight = useRef(false);
  const queued = useRef<Graph | undefined>(undefined);
  const latest = useRef(state);
  latest.current = state;
  // A part is validated again when a part it depends on changes, the baseline when the held imports do.
  const dependencies: unknown[] = part === "baseline" ? [heldImportsKey(state.summary?.imports)] : DEPENDS[part].map((p) => state.configs[p]?.current);
  // Ends when the workspace's view goes, so no closure of an old mount goes on reading a job nobody shows (plan studio-worker-liveness, RC5).
  const gone = useRef<AbortController>(undefined);
  useEffect(() => {
    gone.current = new AbortController();
    return () => gone.current?.abort();
  }, []);

  useEffect(() => {
    if (!current || !baselineRevision) return;
    // The job checks this part with every other part as edited beside it, as context.
    const body = (graph: Graph) => {
      if (part === "baseline") return latest.current.baseline?.graph ?? graph;
      let g = Graph.empty();
      for (const p of PARTS) g = g.merge(latest.current.configs[p]?.current ?? Graph.empty());
      return g;
    };
    const run = async (graph: Graph): Promise<void> => {
      // An empty configuration conforms by definition, and the store holds no graph for it.
      if (graph.size === 0) {
        dispatch({ type: "validation", part, validation: { state: "done", issues: [], of: graph } });
        return;
      }
      if (inFlight.current) {
        queued.current = graph;
        return;
      }
      inFlight.current = true;
      const signal = gone.current?.signal;
      dispatch({ type: "validation", part, validation: { state: "running", issues: validationOf(latest.current, part)?.issues ?? [], of: graph, job: validationOf(latest.current, part)?.job } });
      let submitted: string | undefined;
      try {
        submitted = await api.submit(id, "validate", part, body(graph));
        const jobId = submitted;
        const job = await awaitJob(jobId, signal);
        void api.deleteJob(jobId).catch(() => undefined);
        const validation: Validation =
          job.status === "Failed"
            ? { state: "failed", issues: [], of: graph, message: job.failure ?? "The validation job failed." }
            : { state: "done", issues: job.issues, of: graph, job };
        if (!queued.current) dispatch({ type: "validation", part, validation });
      } catch (error) {
        if (signal?.aborted) {
          // The view went while the job waited. Nobody wants its result, so it leaves the queue and the store.
          if (submitted) void api.deleteJob(submitted).catch(() => undefined);
          return;
        }
        if (!queued.current) {
          dispatch({ type: "validation", part, validation: { state: "failed", issues: [], of: graph, message: error instanceof Error ? error.message : String(error) } });
        }
      } finally {
        inFlight.current = false;
        const next = queued.current;
        queued.current = undefined;
        if (next && !signal?.aborted) void run(next);
      }
    };
    const timer = setTimeout(() => void run(current), 600);
    return () => clearTimeout(timer);
  }, [id, part, current, baselineRevision, dispatch, ...dependencies]); // eslint-disable-line react-hooks/exhaustive-deps
}
