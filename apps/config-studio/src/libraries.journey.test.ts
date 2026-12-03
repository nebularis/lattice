// SPDX-License-Identifier: MPL-2.0
// The template library journey (SVA-M2d): what the browser submits to validate and compile the workspace at each recorded state of the journey in e2e/libraries.ts, held against the
// fixture the Playwright journey's fake service answers from. Each state is made by the functions the browser calls, applied to the part the workspace starts from. The fixture also
// holds what the worker gave for each, which test_config_studio_libraries.py writes and keeps current, so a fixture that is current here and there is what the worker does with what the
// browser sends. To rewrite it after a change, run this test with UPDATE_LIBRARIES=1, then the worker's test with LATTICE_WRITE_LIBRARIES=1. What the worker gave is never written by hand.

import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { Graph, MORK, SKOS, namespaceOf } from "@lattice/authoring-domain";
import { ACTS, EMAIL, FIXTURE, LIBRARY, NAME, NAME_PATH, PERSON, ROOT, SCHEME, START, type Act, type Recorded, type RecordedState } from "../e2e/libraries";
import { kindOf, sectionsFor } from "./rdf/editors";
import { setValues } from "./rdf/fieldWrite";
import { addMapping, addPrefix, givePath, newLibrary, newTemplate, useTemplate } from "./rdf/mapping";
import { CONFIG_PARTS, split } from "./rdf/split";
import { Vocabulary } from "./rdf/vocabulary";

const assets = process.env.LATTICE_STUDIO_ASSETS ?? join(import.meta.dirname, "../../../.build/config-studio");
const vocab = Vocabulary.parse(readFileSync(join(assets, "vocabulary.ttl"), "utf-8"));
const file = new URL(`../e2e/${FIXTURE}`, import.meta.url);
const recorded = (): Recorded => (existsSync(file) ? (JSON.parse(readFileSync(file, "utf-8")) as Recorded) : { states: [] });

/** What a workspace holds once it is saved and read again, which is what the browser edits. */
const again = (g: Graph) => Graph.parse(g.toTurtle());

/** The author's step as the browser makes it, on the mapping part, by the function the interface calls. */
export function apply(g: Graph, act: Act): Graph {
  switch (act.kind) {
    case "library": {
      const made = newLibrary(g, namespaceOf(SCHEME), act.name);
      expect(made.iri).toBe(LIBRARY.iri);
      return made.graph;
    }
    case "prefix":
      return addPrefix(g, LIBRARY.iri, act.prefix, act.namespace);
    case "template": {
      const made = newTemplate(g, LIBRARY.iri, act.name);
      expect(made.iri).toBe(PERSON.iri);
      return made.graph;
    }
    case "child": {
      const made = addMapping(g, { iri: LIBRARY.iri, library: true }, "DataMapping", act.name, act.parent);
      expect(made.iri).toBe(act.name === NAME.name ? NAME.iri : EMAIL.iri);
      return made.graph;
    }
    case "field": {
      // The field the form gives the node, as its editor places it, for a template.
      const kind = kindOf(g, act.node, "mapping")!;
      const field = sectionsFor(kind, vocab, true).flatMap((s) => s.fields).find((f) => f.property === act.property)!;
      return setValues(g, act.node, field, act.values);
    }
    case "use":
      return useTemplate(g, SCHEME, act.mapping, act.template, LIBRARY.iri);
    case "path": {
      const made = givePath(g, act.instantiation, SCHEME, { child: act.slot, label: NAME.name }, act.path);
      expect(made.iri).toBe(NAME_PATH.iri);
      return made.graph;
    }
    case "record":
      return g;
  }
}

/** The recorded states of the journey, with the bodies the browser submits for each. */
export function states(): Pick<RecordedState, "id" | "label" | "compileBody" | "validateBody" | "baseline" | "context">[] {
  const parts = split(Graph.parse(START));
  const others = CONFIG_PARTS.filter((p) => p !== "mapping").reduce((all, p) => all.merge(again(parts[p])), Graph.empty());
  const baseline = again(parts.baseline).toTurtle();
  const context = others.toTurtle();
  let mapping = again(parts.mapping);
  const out: ReturnType<typeof states> = [];
  for (const act of ACTS) {
    mapping = apply(mapping, act);
    if (act.kind !== "record") continue;
    let body = Graph.empty();
    for (const p of CONFIG_PARTS) body = body.merge(p === "mapping" ? mapping : again(parts[p]));
    out.push({ id: act.id, label: act.label, compileBody: mapping.toTurtle(), validateBody: body.toTurtle(), baseline, context });
  }
  return out;
}

describe("the template library journey", () => {
  it("is the bodies of the fixture the fake service answers from", () => {
    const now = states();
    const known = recorded();
    if (process.env.UPDATE_LIBRARIES) {
      const next: Recorded = {
        states: now.map((s) => {
          const old = known.states.find((k) => k.id === s.id);
          // What a worker gave for other input is not carried over.
          const same = old && old.compileBody === s.compileBody && old.validateBody === s.validateBody && old.baseline === s.baseline && old.context === s.context;
          return { ...s, validated: same ? old.validated : { conforms: true, findings: [] }, compiled: same ? old.compiled : { conforms: true, findings: [], artefacts: [] } };
        }),
      };
      writeFileSync(file, `${JSON.stringify(next, null, 2)}\n`);
      return;
    }
    const stale = "Run this test with UPDATE_LIBRARIES=1, then the Python worker's test with LATTICE_WRITE_LIBRARIES=1";
    expect(known.states.map((s) => [s.id, s.label, s.compileBody, s.validateBody, s.baseline, s.context]), stale).toEqual(now.map((s) => [s.id, s.label, s.compileBody, s.validateBody, s.baseline, s.context]));
  });

  it("holds what the worker gave for each state, which is a compilation with its artefacts", () => {
    for (const s of recorded().states) expect(s.compiled.artefacts.length, `the compilation of ${s.id}`).toBeGreaterThan(0);
  });

  it("states the journey's steps in the vocabulary the worker reads", () => {
    const final = states().at(-1)!;
    const g = Graph.parse(final.compileBody);
    expect(g.types(LIBRARY.iri)).toEqual([MORK("MappingLibrary")]);
    expect(g.value(PERSON.iri, SKOS("definition"))).toBeTruthy();
    expect(g.value(ROOT, MORK("templateMapping"))).toBe(PERSON.iri);
    expect(g.value(NAME_PATH.iri, MORK("templateBinding"))).toBe(NAME.iri);
  });
});
