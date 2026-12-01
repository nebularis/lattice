// SPDX-License-Identifier: MPL-2.0
// What the unit tests of the persistence canvas's edits start from: the staged vocabulary, the facility sample's baseline and persistence part, the compiled profile the
// canvas draws, and the steps of e2e/canvasEdits.ts as the browser's own functions make them. Not a test.

import { readFileSync } from "node:fs";
import { join } from "node:path";
import { DAL, Graph } from "@lattice/authoring-domain";
import { EDITS, FIXTURE, SHARED_PROFILE, type BaseId, type Recorded, type Step } from "../../e2e/canvasEdits";
import { Baseline } from "../rdf/baseline";
import { CONFIG_PARTS, split } from "../rdf/split";
import { Vocabulary } from "../rdf/vocabulary";
import { addKeyClaim, changeKeyClaim, removeKeyClaim, setEntry, type Gesture } from "./canvasEdit";
import { placeId, readLanding, type LandingPlaces } from "./landing";

export const assets = process.env.LATTICE_STUDIO_ASSETS ?? join(import.meta.dirname, "../../../../.build/config-studio");
const root = join(import.meta.dirname, "../../../..");
export const read = (file: string) => readFileSync(file, "utf-8");
export const vocab = Vocabulary.parse(read(join(assets, "vocabulary.ttl")));

const sample = split(Graph.parse(read(join(assets, "samples/facility.ttl"))));
/** What a workspace holds once it is saved and read again, which is what the browser edits. */
export const again = (g: Graph) => Graph.parse(g.toTurtle());
export const baseline = new Baseline(again(sample.baseline));
export const NAMESPACE = baseline.namespace;
export const facilityProfile = read(new URL("../../e2e/fixtures/compiled-profile-facility.ttl", import.meta.url).pathname);
export const fixtureFile = new URL(`../../e2e/${FIXTURE}`, import.meta.url);

/** The persistence part of a base, as the browser holds it. */
export function persistenceOf(base: BaseId): Graph {
  const own = again(sample.persistence);
  return base === "facility" ? own : again(own.merge(Graph.parse(SHARED_PROFILE)));
}

/** The body the browser submits to compile the workspace with this persistence part, every part merged in the order the browser merges them. */
export function bodyOf(persistence: Graph): string {
  let body = Graph.empty();
  for (const p of CONFIG_PARTS) body = body.merge(p === "persistence" ? persistence : again(sample[p]));
  return body.toTurtle();
}

export const sampleFile = (name: string) => read(join(root, "contracts/config-studio/samples", name));

export function docOf(profile: string): LandingPlaces {
  const reading = readLanding(profile);
  if (reading.state !== "ready") throw new Error("the compiled profile predates the landing places");
  return reading.doc;
}

/** The step of an edit, made on a persistence part over the profile its base was compiled to. */
export function applyStep(cfg: Graph, doc: LandingPlaces, step: Step): Gesture {
  const target = doc.targets.find((t) => t.id === step.target);
  if (!target) throw new Error(`no target ${step.target}`);
  const common = { doc, target, namespace: NAMESPACE, vocab, baseline };
  switch (step.kind) {
    case "entry": {
      const place = target.places.find((p) => p.kind === step.place);
      if (!place) throw new Error(`${step.target} has no ${step.place} place`);
      return setEntry(cfg, { ...common, place }, step.entry, step.value, step.where);
    }
    case "add-key":
      return addKeyClaim(cfg, { ...common, element: `root:${target.id}` }, step.claim);
    case "change-key": {
      const place = target.places.find((p) => p.constraint === step.constraint && p.kind === "key-claim");
      return changeKeyClaim(cfg, { ...common, element: place ? placeId(place) : "" }, step.constraint, step.change.scopeProperty === null ? { ...step.change, scopeProperty: undefined } : (step.change as never));
    }
    case "remove-key": {
      const place = target.places.find((p) => p.constraint === step.constraint && p.kind === "key-claim");
      return removeKeyClaim(cfg, { baseline, vocab, element: place ? placeId(place) : "" }, step.constraint);
    }
  }
}

export const recorded = (): Recorded => JSON.parse(read(fixtureFile.pathname)) as Recorded;
export { EDITS, DAL };
