// SPDX-License-Identifier: MPL-2.0
// Template libraries in mapping mode (SVA-M2d): the libraries read and listed, own and a dependency's, and never counted as a scheme, each edit and the triples it writes, compared with
// the form's field where one exists, the slots of an instantiation by binding, position and index, empty and filled, "Use a template" naming a library once, and one undo for each edit.

import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { Graph, MORK, SH, SKOS, TYPE, XSD, typed } from "@lattice/authoring-domain";
import { kindOf, sectionsFor } from "./editors";
import { setValues } from "./fieldWrite";
import {
  addMapping, addPrefix, childrenOf, correlate, givePath, librariesOf, listLibraries, newLibrary, newTemplate, prefixesOf, removePrefix, revisionOf, schemesOf, slotsOf, slotsOfScheme, statesNoPath,
  templateChoices, unlink, useTemplate,
} from "./mapping";
import { reducer, type State } from "../state";
import { Vocabulary } from "./vocabulary";

const root = join(import.meta.dirname, "../../../..");
const assets = process.env.LATTICE_STUDIO_ASSETS ?? join(root, ".build/config-studio");
const vocab = Vocabulary.parse(readFileSync(join(assets, "vocabulary.ttl"), "utf-8"));
const read = (file: string) => Graph.parse(readFileSync(join(root, file), "utf-8"));
const HEAD = `@prefix mork: <http://www.nebularis.org/ontologies/Mork#> . @prefix skos: <http://www.w3.org/2004/02/skos/core#> . @prefix sh: <http://www.w3.org/ns/shacl#> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> . @prefix tgt: <http://example.org/tgt#> .\n`;
const int = (n: number) => typed(String(n), XSD("integer"));
const lines = (g: Graph) => g.quads().map((q) => `${q.subject.termType === "BlankNode" ? "_" : q.subject.value} ${q.predicate.value} ${q.object.termType === "BlankNode" ? "_" : q.object.termType === "Literal" ? JSON.stringify([q.object.value, q.object.language, q.object.datatype.value]) : q.object.value}`).sort();
const added = (before: Graph, after: Graph) => lines(after).filter((l) => !lines(before).includes(l));

// The library of ontology/mork/examples: a template with two children that state no path, and the two schemes that give them one.
const PROFILE_LIBRARY = read("ontology/mork/examples/Library/profile-library.ttl");
const PROFILE_SCHEMES = read("ontology/mork/examples/Library/profile-scheme-rdf.ttl");
const profiles = PROFILE_LIBRARY.merge(PROFILE_SCHEMES);
const LIB = "http://example.org/profiles#";
const MM = "http://example.org/mapping#";

describe("libraries, read and listed", () => {
  it("reads a mork:MappingLibrary as a library, with its templates, its prefixes and what it reads, and never counts one as a scheme", () => {
    const [library] = librariesOf(profiles);
    expect(library).toMatchObject({ iri: LIB + "Profiles", label: "Profile templates", library: true, reads: [], prefixes: [{ prefix: "tgt", namespace: "http://example.org/tgt#" }] });
    expect(library.mappings.map((m) => m.label).sort()).toEqual(["Email", "Name", "Person"]);
    expect(library.mappings.every((m) => m.isTemplate)).toBe(true);
    const schemes = schemesOf(profiles);
    expect(schemes.map((s) => s.iri).sort()).toEqual([MM + "People", MM + "Staff"]);
    expect(schemes.every((s) => !s.library && s.reads.join() === LIB + "Profiles")).toBe(true);
    expect(schemes.flatMap((s) => s.mappings.map((m) => m.iri))).not.toContain(LIB + "PersonTemplate");
  });

  it("keeps a node typed as both a scheme and a library out of the schemes", () => {
    const both = Graph.parse(`${HEAD}<urn:x:both> a mork:MappingScheme , mork:MappingLibrary . <urn:x:plain> a mork:MappingScheme .`);
    expect(schemesOf(both).map((s) => s.iri)).toEqual(["urn:x:plain"]);
    expect(librariesOf(both).map((s) => s.iri)).toEqual(["urn:x:both"]);
  });

  it("draws a template's child that states no path as a slot, and a child that makes a class or reads a path as none", () => {
    const [library] = librariesOf(profiles);
    const by = Object.fromEntries(library.mappings.map((m) => [m.label, m]));
    expect(by.Name.slot && by.Email.slot).toBe(true);
    expect(by.Person.slot).toBe(false); // it has no parent
    const g = Graph.parse(`${HEAD}<urn:x:l> a mork:MappingLibrary .
      <urn:x:t> a mork:DataMapping ; mork:mappingScheme <urn:x:l> ; mork:exactTBoxMatch tgt:T .
      <urn:x:read> a mork:DataMapping ; mork:mappingScheme <urn:x:l> ; mork:compositeBroaderMapping <urn:x:t> ; mork:exactRBoxMatch tgt:a ; mork:dataRef "src:a" .
      <urn:x:class> a mork:DataMapping ; mork:mappingScheme <urn:x:l> ; mork:compositeBroaderMapping <urn:x:t> ; mork:exactTBoxMatch tgt:C .
      <urn:x:bare> a mork:DataMapping ; mork:mappingScheme <urn:x:l> ; mork:compositeBroaderMapping <urn:x:t> .
      <urn:x:value> a mork:DataMapping ; mork:mappingScheme <urn:x:l> ; mork:compositeBroaderMapping <urn:x:t> ; mork:exactRBoxMatch tgt:b ; mork:dataInline "x" .`);
    expect(["read", "class", "bare", "value"].map((m) => statesNoPath(g, `urn:x:${m}`))).toEqual([false, false, true, false]);
    expect(Object.fromEntries(librariesOf(g)[0].mappings.map((m) => [m.iri.slice(6), m.slot]))).toEqual({ t: false, read: false, class: false, bare: true, value: false });
  });

  it("lists the part's libraries, then each dependency's by the IRI the workspace names, with the version a followed lineage is read at and the version a pin names", () => {
    const records = read("workers/tests/fixtures/template-library/library.ttl");
    const LINEAGE = "https://example.org/lineage/records";
    const VERSION = "https://example.org/lineage/records/rev/1-3fa9c2b1";
    const PINNED = "https://example.org/published/other/rev/1-abcdef01";
    const followed = records.edit((e) => e.rename("http://example.org/library/records", LINEAGE));
    const pinned = profiles.edit((e) => e.rename(LIB + "Profiles", PINNED));
    const own = Graph.parse(`${HEAD}<urn:x:mine> a mork:MappingLibrary ; skos:prefLabel "Mine"@en .`);
    const listed = listLibraries(own, { [PINNED]: pinned, [LINEAGE]: followed }, { [LINEAGE]: VERSION, [PINNED]: PINNED });
    // Each dependency's libraries follow the part's, the dependencies in the order of the IRIs the workspace names.
    expect(listed.map((l) => [l.scheme.iri, l.from?.iri, l.from?.pinned, l.from?.version])).toEqual([
      ["urn:x:mine", undefined, undefined, undefined],
      [LINEAGE, LINEAGE, false, VERSION],
      [PINNED, PINNED, true, PINNED],
    ]);
    expect(listed.every((l) => l.scheme.library)).toBe(true);
    // The schemes a dependency holds are not libraries.
    expect(listed.map((l) => l.scheme.iri)).not.toContain(MM + "People");
    expect(revisionOf(VERSION)).toBe("1-3fa9c2b1");
    expect(listed[1].scheme.mappings.map((m) => m.label).sort()).toEqual(["Entry", "Entry name", "Entry note"]);
  });

  it("offers every template of the libraries it is given, with its label and definition, and never one that uses the mapping asking", () => {
    const libs = listLibraries(profiles, {});
    const choices = templateChoices(libs, profiles);
    // In the order of the library's tree, the template and then its children.
    expect(choices.map((c) => [c.label, c.library, c.libraryLabel])).toEqual([
      ["Person", LIB + "Profiles", "Profile templates"],
      ["Email", LIB + "Profiles", "Profile templates"],
      ["Name", LIB + "Profiles", "Profile templates"],
    ]);
    expect(choices.find((c) => c.label === "Person")!.definition).toMatch(/^Makes a node for each person/);
    // A template that names the mapping as its own template would make a cycle.
    const cyc = profiles.edit((e) => e.add(LIB + "EmailChild", MORK("templateMapping"), LIB + "NameChild"));
    expect(templateChoices(listLibraries(cyc, {}), cyc, LIB + "NameChild").map((c) => c.iri)).not.toContain(LIB + "EmailChild");
    expect(templateChoices(listLibraries(cyc, {}), cyc, LIB + "NameChild").map((c) => c.iri)).not.toContain(LIB + "NameChild");
    // A library mapping reads only what its library reads.
    expect(templateChoices(libs, profiles, undefined, (l) => l === "urn:none")).toEqual([]);
  });
});

describe("each edit and the triples it writes", () => {
  const empty = Graph.parse(`${HEAD}<http://example.org/s/scheme> a mork:MappingScheme .`);

  it("makes a library of the mapping part, typed and labelled, minted as the form mints a node", () => {
    const made = newLibrary(empty, "http://example.org/s/", "Profile templates");
    expect(made.iri).toBe("http://example.org/s/ProfileTemplates");
    expect(added(empty, made.graph)).toEqual(lines(Graph.parse(`${HEAD}<${made.iri}> a mork:MappingLibrary ; skos:prefLabel "Profile templates"@en .`)).sort());
    // A second of the name does not take the first's IRI, as a form's does not.
    expect(newLibrary(made.graph, "http://example.org/s/", "Profile templates").iri).toBe("http://example.org/s/ProfileTemplates2");
    expect(librariesOf(made.graph).map((l) => l.label)).toEqual(["Profile templates"]);
    expect(schemesOf(made.graph).map((s) => s.iri)).toEqual(["http://example.org/s/scheme"]);
  });

  it("adds a template to a library, labelled as the form's field writes the label", () => {
    const lib = newLibrary(empty, "http://example.org/s/", "Records").graph;
    const made = newTemplate(lib, "http://example.org/s/Records", "Entry");
    expect(made.iri).toBe("http://example.org/s/Entry");
    expect(added(lib, made.graph)).toEqual(lines(Graph.parse(`${HEAD}<${made.iri}> a mork:DataMapping ; mork:mappingScheme <http://example.org/s/Records> ; skos:prefLabel "Entry"@en .`)).sort());
    const field = vocab.field(SKOS("prefLabel"), MORK("DataMapping"));
    const byForm = setValues(lib.edit((e) => { e.add(made.iri, TYPE, MORK("DataMapping")); e.add(made.iri, MORK("mappingScheme"), "http://example.org/s/Records"); }), made.iri, field, ["Entry"]);
    expect(lines(made.graph)).toEqual(lines(byForm));
    expect(librariesOf(made.graph)[0].mappings.map((m) => [m.label, m.isTemplate])).toEqual([["Entry", true]]);
  });

  it("adds a child of a library with skos:prefLabel and of a scheme with rdfs:label", () => {
    const lib = newLibrary(empty, "http://example.org/s/", "Records").graph;
    const child = addMapping(lib, { iri: "http://example.org/s/Records", library: true }, "DataMapping", "Name", "http://example.org/s/Entry");
    expect(added(lib, child.graph)).toEqual(lines(Graph.parse(`${HEAD}<${child.iri}> a mork:DataMapping ; mork:mappingScheme <http://example.org/s/Records> ; skos:prefLabel "Name"@en ; mork:compositeBroaderMapping <http://example.org/s/Entry> .`)).sort());
    const plain = addMapping(empty, { iri: "http://example.org/s/scheme", library: false }, "Datum", "Root");
    expect(added(empty, plain.graph)).toEqual(lines(Graph.parse(`${HEAD}<${plain.iri}> a mork:Datum ; mork:mappingScheme <http://example.org/s/scheme> ; rdfs:label "Root" .`)).sort());
  });

  it("writes a template's annotations as its form's fields write them, a language-tagged label, definition and note, and any number of examples", () => {
    const g = Graph.parse(`${HEAD}<urn:x:t> a mork:DataMapping .`);
    const sections = sectionsFor(kindOf(g, "urn:x:t", "mapping")!, vocab, true);
    expect(sections[0].title).toBe("About the template");
    expect(sections[0].fields.map((f) => [f.property, f.kind, f.single, f.lang, f.label])).toEqual([
      [SKOS("prefLabel"), "text", true, "en", "Preferred label"],
      [SKOS("definition"), "text", true, "en", "Definition"],
      [SKOS("scopeNote"), "text", true, "en", "When to use it"],
      [SKOS("example"), "text", false, "en", "Examples"],
    ]);
    const set = (p: string, ...values: string[]) => lines(setValues(g, "urn:x:t", sections[0].fields.find((f) => f.property === p)!, values));
    expect(set(SKOS("scopeNote"), "Use it for records.")).toContain(`urn:x:t ${SKOS("scopeNote")} ${JSON.stringify(["Use it for records.", "en", "http://www.w3.org/1999/02/22-rdf-syntax-ns#langString"])}`);
    expect(set(SKOS("example"), "one", "two").filter((l) => l.includes(SKOS("example")))).toHaveLength(2);
    // A mapping that is no template has no such section, and a template has its other sections after it.
    expect(sectionsFor(kindOf(g, "urn:x:t", "mapping")!, vocab).map((s) => s.title)).toEqual(["Reads", "Writes", "Structure"]);
    expect(sections.map((s) => s.title)).toEqual(["About the template", "Reads", "Writes", "Structure"]);
    // And the annotations are read back as the card reads them.
    const annotated = setValues(setValues(g.edit((e) => e.add("urn:x:t", MORK("mappingScheme"), "urn:x:l")).edit((e) => e.add("urn:x:l", TYPE, MORK("MappingLibrary"))), "urn:x:t", sections[0].fields[3], ["a", "b"]), "urn:x:t", sections[0].fields[2], ["when"]);
    expect(librariesOf(annotated)[0].mappings[0]).toMatchObject({ scopeNote: "when", examples: ["a", "b"] });
  });

  it("gives a library a form of its own, with its label, the libraries it reads and its prefixes", () => {
    const g = Graph.parse(`${HEAD}<urn:x:l> a mork:MappingLibrary .`);
    const kind = kindOf(g, "urn:x:l", "mapping")!;
    expect(kind.title).toBe("Template library");
    const sections = sectionsFor(kind, vocab);
    expect(sections.map((s) => [s.title, s.special])).toEqual([["Template library", undefined], ["Prefixes", "prefixes"]]);
    expect(sections[0].fields.map((f) => [f.property, f.kind, f.single, f.label])).toEqual([[SKOS("prefLabel"), "text", true, "Preferred label"], [MORK("readsLibrary"), "reference", false, "Template libraries it reads"]]);
  });

  it("declares a prefix as sh:declare with an sh:prefix and an xsd:anyURI sh:namespace, and removes the one named and no other", () => {
    const g = Graph.parse(`${HEAD}<urn:x:l> a mork:MappingLibrary .`);
    const one = addPrefix(g, "urn:x:l", "tgt", "http://example.org/tgt#");
    expect(added(g, one)).toEqual(lines(Graph.parse(`${HEAD}<urn:x:l> sh:declare [ sh:prefix "tgt" ; sh:namespace "http://example.org/tgt#"^^xsd:anyURI ] .`)).sort());
    const two = addPrefix(one, "urn:x:l", "src", "http://example.org/src#");
    expect(prefixesOf(two, "urn:x:l")).toEqual([{ prefix: "src", namespace: "http://example.org/src#" }, { prefix: "tgt", namespace: "http://example.org/tgt#" }]);
    const without = removePrefix(two, "urn:x:l", "src");
    expect(prefixesOf(without, "urn:x:l")).toEqual([{ prefix: "tgt", namespace: "http://example.org/tgt#" }]);
    expect(lines(without)).toEqual(lines(one));
    expect(without.quads(null, SH("prefix")).filter((q) => q.object.value === "src")).toHaveLength(0);
    expect(XSD("anyURI")).toBeTruthy();
  });
});

describe("Use a template", () => {
  const P = "http://example.org/u/";
  const g = Graph.parse(`${HEAD}
    <${P}lib> a mork:MappingLibrary .
    <${P}T> a mork:DataMapping ; mork:mappingScheme <${P}lib> .
    <${P}scheme> a mork:MappingScheme .
    <${P}A> a mork:Datum ; mork:mappingScheme <${P}scheme> .
    <${P}B> a mork:Datum ; mork:mappingScheme <${P}scheme> .`);

  it("writes the template as the form's field writes it and names the library on the scheme, once however many mappings use it", () => {
    const first = useTemplate(g, P + "scheme", P + "A", P + "T", P + "lib");
    const field = vocab.field(MORK("templateMapping"), MORK("DataMapping"));
    const byField = setValues(g, P + "A", field, [P + "T"]);
    expect(added(g, first)).toEqual([...added(g, byField), `${P}scheme ${MORK("readsLibrary")} ${P}lib`].sort());
    expect(first.objects(P + "scheme", MORK("readsLibrary")).map((o) => o.value)).toEqual([P + "lib"]);
    const second = useTemplate(first, P + "scheme", P + "B", P + "T", P + "lib");
    expect(second.objects(P + "scheme", MORK("readsLibrary"))).toHaveLength(1);
    expect(second.value(P + "B", MORK("templateMapping"))).toBe(P + "T");
    // Changing the template of a mapping replaces the old one.
    const other = useTemplate(second, P + "scheme", P + "A", P + "T", P + "lib");
    expect(other.objects(P + "A", MORK("templateMapping")).map((o) => o.value)).toEqual([P + "T"]);
  });

  it("names a dependency's library by the IRI the workspace names, and a library's own template with no reads", () => {
    const lineage = "https://example.org/lineage/records";
    expect(useTemplate(g, P + "scheme", P + "A", P + "T", lineage).value(P + "scheme", MORK("readsLibrary"))).toBe(lineage);
    expect(useTemplate(g, P + "lib", P + "T", P + "T", P + "lib").objects(P + "lib", MORK("readsLibrary"))).toEqual([]);
  });

  it("stops using a template with the edit the form's own unlink makes", () => {
    const used = useTemplate(g, P + "scheme", P + "A", P + "T", P + "lib");
    const stopped = unlink(used, "template", P + "A");
    expect(stopped.objects(P + "A", MORK("templateMapping"))).toEqual([]);
    expect(stopped.objects(P + "scheme", MORK("readsLibrary")).length).toBe(1);
  });
});

describe("the slots of an instantiation", () => {
  const P = "http://example.org/slot/";
  /** A template of three children that state no path, and the instantiation `I` of it, given `body` as what its children say. */
  const world = (body: string) => Graph.parse(`${HEAD}
    <${P}lib> a mork:MappingLibrary .
    <${P}T> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Thing"@en ; mork:compositeNarrowerMapping <${P}Ta> , <${P}Tb> , <${P}Tc> .
    <${P}Ta> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Alpha"@en ; skos:definition "The first."@en ; mork:exactRBoxMatch tgt:a .
    <${P}Tb> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Beta"@en ; mork:exactRBoxMatch tgt:b .
    <${P}Tc> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Gamma"@en ; mork:exactRBoxMatch tgt:c ; mork:dataRef "src:c" .
    <${P}scheme> a mork:MappingScheme ; mork:readsLibrary <${P}lib> .
    <${P}I> a mork:Datum ; mork:mappingScheme <${P}scheme> ; mork:templateMapping <${P}T> ; mork:dataRef "src:id" .
    ${body}`);
  const by = (g: Graph) => Object.fromEntries(slotsOf(g, P + "I").map((s) => [s.label, s.filledBy.map((f) => `${f.node.slice(P.length)} by ${f.by}`)]));

  it("has a slot for each child of the template that states no path, in the order of their labels, empty where no child stands for it", () => {
    const g = world("");
    expect(slotsOf(g, P + "I").map((s) => [s.label, s.child.slice(P.length), s.definition])).toEqual([["Alpha", "Ta", "The first."], ["Beta", "Tb", undefined]]);
    expect(by(g)).toEqual({ Alpha: [], Beta: [] });
    expect(slotsOf(g, P + "T")).toEqual([]);
    expect(slotsOf(g, P + "nobody")).toEqual([]);
    expect([...slotsOfScheme(g, schemesOf(g)[0]).keys()]).toEqual([P + "I"]);
  });

  it("is filled by a child that names it with mork:templateBinding, whichever way the child is linked", () => {
    const g = world(`<${P}c1> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:compositeBroaderMapping <${P}I> ; mork:templateBinding <${P}Ta> ; mork:dataRef "src:a" .
      <${P}I> mork:compositeNarrowerMapping <${P}c2> . <${P}c2> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:templateBinding <${P}Tb> ; mork:dataRef "src:b" .`);
    expect(by(g)).toEqual({ Alpha: ["c1 by binding"], Beta: ["c2 by binding"] });
    expect(childrenOf(g, P + "I")).toEqual([P + "c1", P + "c2"]);
  });

  it("is filled by a child in the same position of a collection, and the slot a binding names is left to the binding", () => {
    /** The template gives its two children with no path as one collection, and the instantiation gives `members` as one. */
    const ordered = (members: string[]) => Graph.parse(`${HEAD}
      <${P}lib> a mork:MappingLibrary . <${P}scheme> a mork:MappingScheme .
      <${P}T> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; mork:compositeNarrowerMapping <${P}Tcol> .
      <${P}Tcol> a skos:OrderedCollection ; skos:memberList ( <${P}Ta> <${P}Tb> ) .
      <${P}Ta> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Alpha"@en ; mork:exactRBoxMatch tgt:a .
      <${P}Tb> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Beta"@en ; mork:exactRBoxMatch tgt:b .
      <${P}I> a mork:Datum ; mork:mappingScheme <${P}scheme> ; mork:templateMapping <${P}T> ; mork:compositeNarrowerMapping <${P}Icol> .
      <${P}Icol> a skos:OrderedCollection ; skos:memberList ( ${members.map((m) => `<${P}${m}>`).join(" ")} ) .
      <${P}c1> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:dataRef "src:one" .
      <${P}c2> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:dataRef "src:two" .`);
    const both = ordered(["c1", "c2"]);
    expect(by(both)).toEqual({ Alpha: ["c1 by position"], Beta: ["c2 by position"] });
    // A child of the collection has its parent, so the tree draws it under the instantiation.
    expect(schemesOf(both)[0].mappings.filter((m) => m.parent === P + "I").map((m) => m.iri.slice(P.length)).sort()).toEqual(["c1", "c2"]);
    // A binding takes precedence over a position, and the position of the template's child it names is then left to it.
    const bound = both.edit((e) => e.add(P + "c2", MORK("templateBinding"), P + "Ta"));
    expect(by(bound)).toEqual({ Alpha: ["c2 by binding"], Beta: [] });
    // A shorter collection of the instantiation fills the first slots only.
    expect(by(ordered(["c1"]))).toEqual({ Alpha: ["c1 by position"], Beta: [] });
    // A template that gives its children as a collection and also as a direct child is not read as ordered, so nothing stands for anything by position.
    const mixed = both.edit((e) => { e.add(P + "T", MORK("compositeNarrowerMapping"), P + "Tother"); e.add(P + "Tother", MORK("dataRef"), "src:x"); });
    expect(by(mixed)).toEqual({ Alpha: [], Beta: [] });
  });

  it("is filled by every child that states the index of a slot, a collection's position counting as an index against one that states indexes", () => {
    const g = world(`<${P}Ta> mork:mappingIndex 0 . <${P}Tb> mork:mappingIndex 1 .
      <${P}c1> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:compositeBroaderMapping <${P}I> ; mork:mappingIndex 1 ; mork:dataRef "src:b" .
      <${P}c2> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:compositeBroaderMapping <${P}I> ; mork:mappingIndex 1 ; mork:dataRef "src:b2" .
      <${P}c3> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:compositeBroaderMapping <${P}I> ; mork:mappingIndex 0 ; mork:dataRef "src:a" .
      <${P}c4> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:compositeBroaderMapping <${P}I> ; mork:mappingIndex 7 ; mork:dataRef "src:z" .`);
    expect(by(g)).toEqual({ Alpha: ["c3 by index"], Beta: ["c1 by index", "c2 by index"] });
    // An index two children of the template state correlates nothing, which the compile refuses the template for.
    const repeated = g.edit((e) => e.add(P + "Tb", MORK("mappingIndex"), int(0)));
    expect(by(repeated)).toEqual({ Alpha: [], Beta: [] });
    // The collection of the instantiation against indexes in the template: position 0 is index 0.
    const mixed = Graph.parse(`${HEAD}
      <${P}lib> a mork:MappingLibrary . <${P}scheme> a mork:MappingScheme .
      <${P}T> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; mork:compositeNarrowerMapping <${P}Ta> , <${P}Tb> .
      <${P}Ta> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Alpha"@en ; mork:mappingIndex 0 ; mork:exactRBoxMatch tgt:a .
      <${P}Tb> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Beta"@en ; mork:mappingIndex 1 ; mork:exactRBoxMatch tgt:b .
      <${P}I> a mork:Datum ; mork:mappingScheme <${P}scheme> ; mork:templateMapping <${P}T> ; mork:compositeNarrowerMapping <${P}Icol> .
      <${P}Icol> a skos:OrderedCollection ; skos:memberList ( <${P}c1> <${P}c2> ) .
      <${P}c1> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:dataRef "src:one" .
      <${P}c2> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; mork:dataRef "src:two" .`);
    expect(by(mixed)).toEqual({ Alpha: ["c1 by index"], Beta: ["c2 by index"] });
  });

  it("is read through the template of a template, and from the world a dependency's library is in", () => {
    const g = world("").edit((e) => {
      e.add(P + "U", TYPE, MORK("DataMapping"));
      e.add(P + "U", MORK("mappingScheme"), P + "lib");
      e.add(P + "U", MORK("templateMapping"), P + "T");
      e.add(P + "J", TYPE, MORK("DataMapping"));
      e.add(P + "J", MORK("mappingScheme"), P + "scheme");
      e.add(P + "J", MORK("templateMapping"), P + "U");
    });
    expect(slotsOf(g, P + "J").map((s) => s.label)).toEqual(["Alpha", "Beta"]);
  });

  it("correlates as mork_rdf does, a binding before a position before an index, and a child standing for at most one", () => {
    const g = Graph.parse(`${HEAD} <${P}c> mork:templateBinding <${P}Ta> , <${P}Tb> .`);
    const pairs = correlate(g, P + "I", P + "T", [P + "c"], [P + "Ta", P + "Tb"]);
    // The first of its bindings by IRI that the template offers.
    expect([...pairs].map(([c, p]) => [c.slice(P.length), p.to.slice(P.length), p.by])).toEqual([["c", "Ta", "binding"]]);
  });
});

describe("the editor writes bindings alone", () => {
  const P = "http://example.org/slot/";
  const g = Graph.parse(`${HEAD}
    <${P}lib> a mork:MappingLibrary .
    <${P}T> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; mork:compositeNarrowerMapping <${P}Ta> .
    <${P}Ta> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Alpha"@en ; mork:exactRBoxMatch tgt:a .
    <${P}scheme> a mork:MappingScheme ; mork:readsLibrary <${P}lib> ; sh:declare [ sh:prefix "src" ; sh:namespace "http://example.org/src#"^^xsd:anyURI ] .
    <${P}Person> a mork:Datum ; rdfs:label "Person" ; mork:mappingScheme <${P}scheme> ; mork:templateMapping <${P}T> ; mork:dataRef "src:id" .`);

  it("gives a path as a child of the instantiation that binds the slot and states the path, and never a position or an index", () => {
    const [slot] = slotsOf(g, P + "Person");
    const made = givePath(g, P + "Person", P + "scheme", slot, "src:alpha");
    expect(made.iri).toBe(P + "PersonAlpha");
    expect(added(g, made.graph)).toEqual(
      lines(Graph.parse(`${HEAD}<${made.iri}> a mork:DataMapping ; mork:mappingScheme <${P}scheme> ; rdfs:label "Alpha" ; mork:compositeBroaderMapping <${P}Person> ; mork:templateBinding <${P}Ta> ; mork:dataRef "src:alpha" .`)).sort(),
    );
    const written = made.graph.quads().map((q) => q.predicate.value);
    expect(written).not.toContain(MORK("mappingIndex"));
    expect(written).not.toContain(SKOS("memberList"));
    expect(written.filter((p) => p === MORK("templateBinding"))).toHaveLength(1);
    // The slot is then filled by the child it made, by binding, and the child is drawn under the instantiation.
    expect(slotsOf(made.graph, P + "Person")[0].filledBy).toEqual([{ node: made.iri, by: "binding" }]);
    expect(schemesOf(made.graph)[0].mappings.find((m) => m.iri === made.iri)).toMatchObject({ parent: P + "Person", binding: [P + "Ta"], slot: false });
    // A second slot given a path with the same label is minted apart.
    expect(givePath(made.graph, P + "Person", P + "scheme", slot, "src:other").iri).toBe(P + "PersonAlpha2");
  });

  it("reads and draws a position and an index it never writes, as the compile reads them", () => {
    const indexed = g.edit((e) => {
      e.add(P + "Ta", MORK("mappingIndex"), int(0));
      e.add(P + "k", TYPE, MORK("DataMapping"));
      e.add(P + "k", MORK("mappingScheme"), P + "scheme");
      e.add(P + "k", MORK("compositeBroaderMapping"), P + "Person");
      e.add(P + "k", MORK("mappingIndex"), int(0));
    });
    expect(slotsOf(indexed, P + "Person")[0].filledBy).toEqual([{ node: P + "k", by: "index" }]);
    expect(schemesOf(indexed)[0].mappings.find((m) => m.iri === P + "k")!.index).toBe(0);
  });
});

describe("one undo", () => {
  const P = "http://example.org/undo/";
  const base = Graph.parse(`${HEAD}
    <${P}lib> a mork:MappingLibrary .
    <${P}T> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; mork:compositeNarrowerMapping <${P}Ta> .
    <${P}Ta> a mork:DataMapping ; mork:mappingScheme <${P}lib> ; skos:prefLabel "Alpha"@en ; mork:exactRBoxMatch tgt:a .
    <${P}scheme> a mork:MappingScheme .
    <${P}Person> a mork:Datum ; rdfs:label "Person" ; mork:mappingScheme <${P}scheme> .`);
  const state = (graph: Graph): State => ({ configs: { mapping: { saved: graph, current: graph, revision: "1", past: [], future: [], validation: { state: "idle", issues: [] }, saving: false } } });

  it("takes back each edit whole, as the editor makes it with one model.edit", () => {
    const used = useTemplate(base, P + "scheme", P + "Person", P + "T", P + "lib");
    const [slot] = slotsOf(used, P + "Person");
    const edits: Graph[] = [
      newLibrary(base, P, "Another").graph,
      newTemplate(base, P + "lib", "Beta").graph,
      addMapping(base, { iri: P + "lib", library: true }, "DataMapping", "Gamma", P + "T").graph,
      used,
      givePath(used, P + "Person", P + "scheme", slot, "src:a").graph,
      addPrefix(base, P + "lib", "src", "http://example.org/src#"),
      removePrefix(addPrefix(base, P + "lib", "src", "http://example.org/src#"), P + "lib", "src"),
    ];
    for (const edit of edits) {
      const edited = reducer(state(base), { type: "edit", part: "mapping", graph: edit });
      expect(edited.configs.mapping!.past).toHaveLength(1);
      expect(reducer(edited, { type: "undo", part: "mapping" }).configs.mapping!.current).toBe(base);
    }
    // Using a template and then giving a path are two edits, and undo takes the second first.
    const first = reducer(state(base), { type: "edit", part: "mapping", graph: used });
    const second = reducer(first, { type: "edit", part: "mapping", graph: edits[4] });
    expect(reducer(second, { type: "undo", part: "mapping" }).configs.mapping!.current).toBe(used);
    expect(reducer(reducer(second, { type: "undo", part: "mapping" }), { type: "undo", part: "mapping" }).configs.mapping!.current).toBe(base);
    expect(used.objects(P + "scheme", MORK("readsLibrary"))).toHaveLength(1);
    expect(reducer(first, { type: "undo", part: "mapping" }).configs.mapping!.current.objects(P + "scheme", MORK("readsLibrary"))).toHaveLength(0);
  });
});
