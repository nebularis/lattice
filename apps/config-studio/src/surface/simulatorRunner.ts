// SPDX-License-Identifier: MPL-2.0
// What sends the surface simulator's runs (SVA-S3, SVA-Q64 (c)). For each step of the sample world the surface run and the projection run are sent with the same body,
// the world before the step and the step's edit (surface/simulator.ts), over the latest finished surface compilation, and each run's parts are read into the step's
// results. A lane sends one run at a time and keeps the rest in order, since a controller keeps only the newest request waiting and a step must never lose another's
// run, and a run for a step that has gone from the world, stepped back while it waited or ran, is never sent and never written. The runner depends on a controller, the
// latest compilation and the store as inputs, so every rule here is tested with a controller that answers at once.

import { jobId } from "../api";
import type { RunController, RunRequest, RunState } from "../runs";
import { getSim, setStepResults } from "../persistence/simulatorStore";
import type { StepRecord } from "../persistence/simulator";
import type { SurfaceLoad } from "./compilation";
import { compilationMark, planSend, readRun, readsProjection, surfaceStepBody, type RunName, type Slot, type StepResults } from "./simulator";

/** A queue of runs for one controller, each sent when the one before it has ended. */
export interface Lane {
  /** Resolves with the state the run ended in, or undefined where the run was dropped by `alive` before it was sent. */
  enqueue(request: RunRequest, alive: () => boolean, onState: (state: RunState) => void): Promise<RunState | undefined>;
}

const ENDED: RunState["phase"][] = ["complete", "failed", "incomplete", "refused"];

export function createLane(controller: RunController): Lane {
  let tail: Promise<unknown> = Promise.resolve();
  return {
    enqueue(request, alive, onState) {
      const result = tail.then(
        () =>
          new Promise<RunState | undefined>((resolve) => {
            if (!alive()) return resolve(undefined);
            const off = controller.subscribe(() => {
              const state = controller.getState();
              onState(state);
              if (ENDED.includes(state.phase)) {
                off();
                resolve(state);
              }
            });
            controller.start(request);
          }),
      );
      tail = result;
      return result;
    },
  };
}

/** What a run that ended says, as a slot. The parts of a run that finished are read into the step's results, and a run whose outcome cannot be read is a failure that says so. */
export function slotOfEnd(run: RunName, job: string, state: RunState): Slot {
  switch (state.phase) {
    case "complete": {
      const reading = readRun(run, state.parts);
      return reading ? { phase: "complete", job, parts: state.parts, reading } : { phase: "failed", job, parts: state.parts, message: `The ${run} run's outcome part is missing or is not what the contract states, so its result cannot be read.` };
    }
    case "failed":
      return { phase: "failed", job, parts: state.parts, message: `${state.message}${state.partial ? " Frames were missing, so the parts shown are only those that arrived whole." : ""}` };
    case "incomplete":
      return { phase: "failed", job, parts: state.parts, message: `The run did not finish before its deadline. ${state.received} ${state.received === 1 ? "frame" : "frames"} arrived.${state.message ? ` The service said: ${state.message}` : ""}` };
    case "refused":
      return { phase: "failed", job, parts: [], message: `Refused${state.status ? ` (${state.status})` : ""}. ${state.message}` };
    default:
      return { phase: "running", job };
  }
}

export interface SendInput {
  step: StepRecord;
  source: "persistence" | "hand" | "again";
  /** The one run to send where the author runs a single run again. Both are sent otherwise. */
  only?: RunName;
}

export interface Runner {
  /** Sends the runs of a step where the rules of `planSend` allow it, and resolves when each has ended. The reason is given where they do not. */
  send(input: SendInput): Promise<{ sent: boolean; reason?: string }>;
}

export interface RunnerDeps {
  workspace: string;
  lanes: Record<RunName, Lane>;
  /** The latest finished surface compilation, read as the canvas reads it. */
  readCompilation(): Promise<SurfaceLoad>;
  /** Whether the switch that sends each persistence step's delta is on. */
  auto(): boolean;
}

const NO_PROJECTION = "The compilation holds no compiled projection, so there is no projection run.";

export function createRunner(deps: RunnerDeps): Runner {
  const { workspace } = deps;
  return {
    async send({ step, source, only }) {
      const load = await deps.readCompilation();
      const mark = compilationMark(load, {}, "");
      const projection = load.state === "ready" && readsProjection(load.projections);
      const plan = planSend({ source, auto: deps.auto(), mark, projection });
      if (!plan.send) return { sent: false, reason: plan.reason };
      // A step that went while the compilation was read is not sent.
      if (getSim(workspace).steps[step.number - 1] !== step) return { sent: false, reason: "The step is no longer in the sample world." };
      const body = surfaceStepBody({ world: step.before, edit: step.edit ?? [], time: step.time });
      const names: RunName[] = only ? [only] : ["surface", "projection"];
      const set = (name: RunName, slot: Slot) =>
        setStepResults(workspace, step, (held) => ({ number: step.number, surface: held?.surface ?? { phase: "skipped", job: plan.job, reason: "Not sent." }, projection: held?.projection ?? { phase: "skipped", job: plan.job, reason: "Not sent." }, [name]: slot }) as StepResults);
      if ("problem" in body) {
        for (const name of names) set(name, { phase: "failed", job: plan.job, parts: [], message: body.problem });
        return { sent: true };
      }
      const alive = () => getSim(workspace).steps[step.number - 1] === step;
      const runs = names.map((name) => {
        if (name === "projection" && !plan.projection) {
          set(name, { phase: "skipped", job: plan.job, reason: NO_PROJECTION });
          return Promise.resolve();
        }
        set(name, { phase: "queued", job: plan.job });
        const request: RunRequest = { workspace, kind: "simulate", target: name, job: jobId(plan.job), body: body.trig, mediaType: "application/trig" };
        return deps.lanes[name].enqueue(request, alive, (state) => {
          if (state.phase === "running") set(name, { phase: "running", job: plan.job });
        }).then((state) => {
          if (state && alive()) set(name, slotOfEnd(name, plan.job, state));
        });
      });
      await Promise.all(runs);
      return { sent: true };
    },
  };
}
