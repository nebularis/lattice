// SPDX-License-Identifier: MPL-2.0
// What the persistence simulator keeps for a workspace in this tab (SVA-Q3, SVA-Q13, ADR-A154 decision 11): the sample world and the steps that made
// it, what the author has typed, and the places the last step lit on the canvas. It is memory of the page and nothing else, so a reload starts
// the world again, no worker holds it, and the surface simulator reads the same world later. The canvas and the pane read it through `useSim`.

import { useSyncExternalStore } from "react";
import type { FormValues } from "./objectForm";
import { EMPTY_FORM } from "./objectForm";
import { applyEdit, type Edit, type StepResults, type TargetRef } from "../surface/simulator";
import type { Lit, StepRecord, WriteKind, World } from "./simulator";

/** What the author has given for the object of a target. */
export interface Draft {
  root: string;
  mode: "form" | "turtle";
  form: FormValues;
  turtle: string;
  /** What the last generation left for the author, as sentences. Undefined until the author generates. */
  left?: string[];
}

/** What the surface simulator holds of the world's steps (SVA-S3). It is the tab's as the world is, and a step that goes takes its results with it. */
export interface SurfaceSim {
  /** The results of each step of the world by its number. A step the runs were not sent for has none. */
  results: Record<number, StepResults>;
  /** The step whose results the surface pane shows. The last step where none is picked. */
  picked?: number;
  /** The target whose rows the pane lists, which a click on the canvas picks. */
  target?: TargetRef;
}

export interface Sim {
  /** Undefined until the first target of a compilation gives it its starting point. */
  world?: World;
  steps: StepRecord[];
  target?: string;
  write: WriteKind;
  /** The operation by name where more than one serves the write. */
  operation?: string;
  asAnotherWriter: boolean;
  time: string;
  drafts: Record<string, Draft>;
  lit: Lit[];
  surface: SurfaceSim;
}

/** The transaction time a step is stated at until the author states another. A fixed time, never the clock, so that a step sent twice is the same. */
export const DEFAULT_TIME = "2026-01-15T09:00:00Z";

export const INITIAL: Sim = { steps: [], write: "create", asAnotherWriter: false, time: DEFAULT_TIME, drafts: {}, lit: [], surface: { results: {} } };

const sims = new Map<string, Sim>();
const listeners = new Set<() => void>();

export function getSim(workspace: string): Sim {
  return sims.get(workspace) ?? INITIAL;
}

export function setSim(workspace: string, change: Partial<Sim> | ((current: Sim) => Partial<Sim>)): void {
  const current = getSim(workspace);
  sims.set(workspace, { ...current, ...(typeof change === "function" ? change(current) : change) });
  listeners.forEach((l) => l());
}

export function subscribeSim(listener: () => void): () => void {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

export function useSim(workspace: string): Sim {
  return useSyncExternalStore(subscribeSim, () => getSim(workspace), () => INITIAL);
}

/** The results of the steps up to `kept`, so that a step that goes takes its surface results with it, and the step picked and the target listed stay only where they still hold. */
function surfaceKept(surface: SurfaceSim, kept: number): SurfaceSim {
  const results = Object.fromEntries(Object.entries(surface.results).filter(([n]) => Number(n) <= kept));
  return { results, ...(surface.picked !== undefined && surface.picked <= kept ? { picked: surface.picked } : {}), ...(surface.target ? { target: surface.target } : {}) };
}

/** Removes the last step and restores the world before it, in either pane, with the surface results the step had. Nothing happens when there is no step. The places lit by that step go dark. */
export function stepBack(workspace: string): void {
  setSim(workspace, (s) => {
    const last = s.steps[s.steps.length - 1];
    return last ? { world: last.before, steps: s.steps.slice(0, -1), lit: [], surface: surfaceKept(s.surface, s.steps.length - 1) } : {};
  });
}

/** The sample world a file gives, which replaces the shared world and its steps, with every surface result (SVA-Q66 (a)). */
export function loadWorld(workspace: string, world: World): void {
  setSim(workspace, { world, steps: [], lit: [], surface: { results: {} } });
}

/** A hand edit (SVA-Q65 (b)) applied to the shared world as a step, which both panes list and either can step back. The step is returned for the runs to be sent. */
export function applyHandEdit(workspace: string, edit: Edit, time: string): StepRecord | undefined {
  const s = getSim(workspace);
  if (!s.world) return undefined;
  const before = s.world;
  const record: StepRecord = { number: s.steps.length + 1, write: "replace", operation: "hand edit", root: edit.map((g) => g.graph ?? "the default graph").join(", "), time, before, edit, hand: true };
  setSim(workspace, { world: applyEdit(before, edit), steps: [...s.steps, record], lit: [] });
  return record;
}

/** Records a step's surface results, or what has become of them, where the step is still in the world. A step stepped back while its runs were in flight is not written to, nor is the step that took its number. */
export function setStepResults(workspace: string, step: StepRecord, change: (current: StepResults | undefined) => StepResults): void {
  setSim(workspace, (s) => (s.steps[step.number - 1] === step ? { surface: { ...s.surface, results: { ...s.surface.results, [step.number]: change(s.surface.results[step.number]) } } } : {}));
}

/** The step whose results the surface pane shows, the one picked where it is still in the world, else the last. */
export function pickedStep(sim: Sim): StepRecord | undefined {
  return sim.steps.find((s) => s.number === sim.surface.picked) ?? sim.steps[sim.steps.length - 1];
}

export function draftOf(sim: Sim, target: string, root: string): Draft {
  return sim.drafts[target] ?? { root, mode: "form", form: EMPTY_FORM, turtle: "" };
}

/** Forgets everything of a workspace, for a test. */
export function forgetSims(): void {
  sims.clear();
  listeners.forEach((l) => l());
}
