// SPDX-License-Identifier: MPL-2.0
// What a form field writes. The form's controls (ui/Fields.tsx) and the gestures of the persistence canvas (persistence/canvasEdit.ts) both change a node's
// property through `setValues`, so a gesture makes exactly the triples the field makes for the same change and there is no second writer.

import { Graph, XSD, iri, literal, typed, type Term } from "@lattice/authoring-domain";
import type { Field } from "./vocabulary";

/** A text value as the field's datatype or language types it. A plain string is a plain literal. */
export function literalFor(field: Field, value: string): Term {
  if (field.lang) return literal(value, field.lang);
  return field.datatype && field.datatype !== XSD("string") ? typed(value, field.datatype) : literal(value);
}

/** The objects a field writes for the values it was given, in the order they were given. A list-valued field is written by `setValues` as a list. */
export function termsFor(field: Field, values: string[]): Term[] {
  switch (field.kind) {
    case "text":
    case "number":
      return values.map((v) => literalFor(field, v));
    case "boolean":
      return values.map((v) => typed(v, XSD("boolean")));
    case "textList":
      return values.map((v) => literal(v));
    default:
      return values.map((v) => iri(v));
  }
}

/** Replaces every value of the field's property on the node with `values`, which is one edit of the graph. No value clears the property. */
export function setValues(graph: Graph, node: string, field: Field, values: string[]): Graph {
  return graph.edit((e) => {
    if (field.kind === "propertyList" || field.kind === "textList") e.setList(node, field.property, termsFor(field.kind === "propertyList" ? { ...field, kind: "iri" } : field, values));
    else e.setAll(node, field.property, termsFor(field, values));
  });
}
