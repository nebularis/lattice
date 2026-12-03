// SPDX-License-Identifier: MPL-2.0
// The template library journey of mapping mode (SVA-M2d), shared by the unit test that builds what the browser submits and by the Playwright journey that types it, so that both
// mean the same steps. The author starts from a workspace with one scheme, builds a library with one template and two children that state no path, annotates the template, and
// from the scheme uses the template, gives one slot a path and leaves the other empty. The fixture, fixtures/libraries.json, holds for each recorded state the bodies the browser submits
// to validate and compile the workspace and what the worker gave for them. The unit test libraries.journey.test.ts writes the bodies from the browser's own functions, and the Python
// worker's test test_config_studio_libraries.py writes what the compiler gave. To write the fixture again after a change, run the unit test with UPDATE_LIBRARIES=1, then the worker's
// test with LATTICE_WRITE_LIBRARIES=1. What the worker gave is never written by hand.

export const FIXTURE = "fixtures/libraries.json";

export const STAFF = "http://example.org/staff/";
export const TGT = "http://example.org/tgt#";
export const SCHEME = `${STAFF}people`;
export const ROOT = `${STAFF}Map_Person`;

/** What the author uploads as Your own Turtle: a scheme over a source of people, with the root mapping that reads a person's id, and the terms it may write. */
export const START = `@prefix mork: <http://www.nebularis.org/ontologies/Mork#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix src:  <http://example.org/src#> .
@prefix tgt:  <${TGT}> .

<${SCHEME}> a mork:MappingScheme ;
    rdfs:label "People" ;
    sh:declare [ sh:prefix "src" ; sh:namespace "http://example.org/src#"^^xsd:anyURI ] .

src:Person a mork:Entity .
<${SCHEME}/Concept_Person> a mork:DataConcept ; rdfs:label "Person source" ; mork:representedAs src:Person .

<${ROOT}> a mork:DataMapping , mork:Datum ;
    rdfs:label "Person record" ;
    mork:mappingScheme <${SCHEME}> ;
    mork:mappingFor <${SCHEME}/Concept_Person> ;
    mork:dataRef "src:id" .

tgt:Person a owl:Class ; rdfs:label "Person" .
tgt:name a owl:DatatypeProperty ; rdfs:label "name" .
tgt:email a owl:DatatypeProperty ; rdfs:label "email" .
`;

export const LIBRARY = { name: "Profile templates", iri: `${STAFF}ProfileTemplates` };
export const PERSON = { name: "Person", iri: `${STAFF}Person` };
export const NAME = { name: "Name", iri: `${STAFF}Name` };
export const EMAIL = { name: "Email", iri: `${STAFF}Email` };

/** What the tree calls each node of the journey. */
export const LABELS: Record<string, string> = { [ROOT]: "Person record", [PERSON.iri]: PERSON.name, [NAME.iri]: NAME.name, [EMAIL.iri]: EMAIL.name, [`${STAFF}PersonRecordName`]: "Name" };

/** The child the scheme gives for the name slot, minted from the instantiation's label and the slot's. */
export const NAME_PATH = { iri: `${STAFF}PersonRecordName`, path: "src:name" };

export const TEXT = {
  definition: "Makes a node for each person a source holds, typed as a person, with a name and an email address.",
  scopeNote: "Use it for any source that describes people. The scheme gives the paths to the name and the email address.",
  example: "A staff list with a name and a mail column, a customer table with a full name and an address.",
  nameDefinition: "The person's name. Each scheme gives the path to it.",
};

/** One step of the author, performed in the browser by typing it and in the unit test by the function the browser calls. `record` marks the states the fake service answers for. */
export type Act =
  | { kind: "library"; name: string }
  | { kind: "prefix"; prefix: string; namespace: string }
  | { kind: "template"; name: string }
  | { kind: "child"; parent: string; name: string }
  /** A value of a field of the form of a node, as the form writes it, by the field's property's local name in the namespace given. */
  | { kind: "field"; node: string; property: string; values: string[] }
  | { kind: "use"; mapping: string; template: string }
  | { kind: "path"; instantiation: string; slot: string; path: string }
  | { kind: "record"; id: string; label: string };

const MORK = "http://www.nebularis.org/ontologies/Mork#";
const SKOS = "http://www.w3.org/2004/02/skos/core#";

export const ACTS: Act[] = [
  { kind: "library", name: LIBRARY.name },
  { kind: "prefix", prefix: "tgt", namespace: TGT },
  { kind: "template", name: PERSON.name },
  { kind: "field", node: PERSON.iri, property: `${MORK}exactTBoxMatch`, values: [`${TGT}Person`] },
  { kind: "field", node: PERSON.iri, property: `${SKOS}definition`, values: [TEXT.definition] },
  { kind: "field", node: PERSON.iri, property: `${SKOS}scopeNote`, values: [TEXT.scopeNote] },
  { kind: "field", node: PERSON.iri, property: `${SKOS}example`, values: [TEXT.example] },
  { kind: "child", parent: PERSON.iri, name: NAME.name },
  { kind: "field", node: NAME.iri, property: `${MORK}exactRBoxMatch`, values: [`${TGT}name`] },
  { kind: "field", node: NAME.iri, property: `${SKOS}definition`, values: [TEXT.nameDefinition] },
  { kind: "child", parent: PERSON.iri, name: EMAIL.name },
  { kind: "field", node: EMAIL.iri, property: `${MORK}exactRBoxMatch`, values: [`${TGT}email`] },
  // The email child has no definition yet, which the compile warns of.
  { kind: "record", id: "library", label: "the library, with the email child not yet defined" },
  { kind: "use", mapping: ROOT, template: PERSON.iri },
  { kind: "record", id: "used", label: "the scheme uses the template and gives no slot a path" },
  { kind: "path", instantiation: ROOT, slot: NAME.iri, path: NAME_PATH.path },
  { kind: "record", id: "given", label: "the scheme gives the name slot a path and leaves the email slot empty" },
];

export interface Finding {
  severity: string;
  code: string;
  focus: string;
  message: string;
}

/** What a worker gave for one body: whether it conformed, its findings, and for a compilation its artefacts. */
export interface Given {
  conforms: boolean;
  findings: Finding[];
}

export interface Compiled extends Given {
  artefacts: { path: string; mediaType: string; group: string; content: string }[];
}

export interface RecordedState {
  id: string;
  label: string;
  /** The bodies the browser submits, written by the unit test: the mapping part, to compile it, and every part merged, to validate it. */
  compileBody: string;
  validateBody: string;
  /** The baseline and the other parts the service reads beside them. */
  baseline: string;
  context: string;
  /** Written by the Python worker's test. */
  validated: Given;
  compiled: Compiled;
}

export interface Recorded {
  states: RecordedState[];
}
