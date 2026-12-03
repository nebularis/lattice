// SPDX-License-Identifier: MPL-2.0
// The switch in the surface simulator pane that stops and restarts the runs it sends for each applied persistence step (SVA-Q64 (c)), remembered for the workspace in this
// browser as the other view choices are. A browser that keeps nothing still has the switch for this visit, and the page works without storage.

import { useSyncExternalStore } from "react";

export interface PrefStore {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
}

function browserStore(): PrefStore | undefined {
  try {
    return typeof localStorage === "undefined" ? undefined : localStorage;
  } catch {
    return undefined;
  }
}

export const autoKey = (workspace: string) => `lattice-studio:surface-simulator:auto:${workspace}`;

const memory = new Map<string, boolean>();
const listeners = new Set<() => void>();

/** Whether each persistence step's delta is sent to the surface and projection runs. On until the author switches it off. */
export function readAuto(workspace: string, store: PrefStore | undefined = browserStore()): boolean {
  const held = memory.get(workspace);
  if (held !== undefined) return held;
  try {
    return store?.getItem(autoKey(workspace)) !== "off";
  } catch {
    return true;
  }
}

export function writeAuto(workspace: string, on: boolean, store: PrefStore | undefined = browserStore()): void {
  memory.set(workspace, on);
  try {
    store?.setItem(autoKey(workspace), on ? "on" : "off");
  } catch {
    // kept for this page alone
  }
  listeners.forEach((l) => l());
}

/** Forgets what this page holds of the switch, for a test. */
export function forgetAuto(): void {
  memory.clear();
  listeners.forEach((l) => l());
}

export function useAuto(workspace: string): boolean {
  return useSyncExternalStore(
    (listener) => (listeners.add(listener), () => void listeners.delete(listener)),
    () => readAuto(workspace),
    () => true,
  );
}
