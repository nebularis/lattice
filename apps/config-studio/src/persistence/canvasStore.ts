// SPDX-License-Identifier: MPL-2.0
// What the persistence canvas keeps for a workspace in this tab (SVA-P2): where an edit was made from since the compilation it draws, so that the element can show its new
// value marked as not yet compiled, and the element the author picked, whose deciding nodes the dock lists. It is memory of the page and nothing else. A touch belongs to the job
// the canvas drew when it was made, so a newer compilation, started here or elsewhere, leaves it behind and the marks are gone.

import { useSyncExternalStore } from "react";
import type { Picked, Touch } from "./canvasEdit";

interface Held {
  picked?: Picked;
  job?: string;
  touches: Touch[];
}

const held = new Map<string, Held>();
const listeners = new Set<() => void>();
const EMPTY: Held = { touches: [] };

const get = (workspace: string): Held => held.get(workspace) ?? EMPTY;
const put = (workspace: string, next: Held) => {
  held.set(workspace, next);
  listeners.forEach((l) => l());
};

const same = (a: Touch, b: Touch) => a.element === b.element && a.property === b.property && a.constraint === b.constraint;

/** Notes an edit made from an element while the canvas drew `job`. A second edit of the same value keeps what it was before the first, so an edit made back to it leaves no mark. */
export function addTouch(workspace: string, job: string, touch: Touch): void {
  const now = get(workspace);
  const kept = now.job === job ? now.touches : [];
  const first = kept.find((k) => same(k, touch));
  put(workspace, { ...now, job, touches: [...kept.filter((k) => !same(k, touch)), first ? { ...touch, before: first.before } : touch] });
}

/** The touches made while the canvas drew `job`, and none once another job is drawn. */
export function touchesOf(workspace: string, job: string | undefined): Touch[] {
  const now = get(workspace);
  return job !== undefined && now.job === job ? now.touches : [];
}

export function pick(workspace: string, picked: Picked | undefined): void {
  put(workspace, { ...get(workspace), picked });
}

export function getPicked(workspace: string): Picked | undefined {
  return get(workspace).picked;
}

export function clearCanvas(workspace: string): void {
  held.delete(workspace);
  listeners.forEach((l) => l());
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

const NONE: Touch[] = [];

export function useTouches(workspace: string, job: string | undefined): Touch[] {
  const now = useSyncExternalStore(subscribe, () => get(workspace));
  return job !== undefined && now.job === job ? now.touches : NONE;
}

export function usePicked(workspace: string): Picked | undefined {
  return useSyncExternalStore(subscribe, () => get(workspace).picked);
}
