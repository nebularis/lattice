// SPDX-License-Identifier: MPL-2.0
// The edits of the persistence canvas that the journeys and the workers' tests share (SVA-P2). Each is a gesture made on the facility sample, or on it with a shared profile added
// for the purpose, and the fixture, fixtures/canvas-edits.json, holds for each the configuration the gesture writes and what the compiler gave for it. The unit test
// canvasEdit.journey.test.ts writes each configuration from the browser's own functions, as the browser would submit it to compile, and the Python worker's test
// test_config_studio_canvas_edits.py validates each against the persistence shapes, compiles it with the real compiler and writes the compilation. A compilation is never written by
// hand. To write the fixture again after a change, run the unit test with UPDATE_CANVAS_EDITS=1, then the worker's test with LATTICE_WRITE_CANVAS_EDITS=1, and repeat until neither
// changes a file, at most once for each base the edits start from.

export const FIXTURE = "fixtures/canvas-edits.json";

const EX = "https://example.org/lending#";
const DAL = "https://www.nebularis.org/neuro-semantic/lattice/persistence#";
export const ex = (name: string) => EX + name;
export const dal = (name: string) => DAL + name;

/** A base a gesture starts from: the facility sample as it is, or with a profile shared by two targets that the journey adds to its own workspace and never to the sample's file. */
export type BaseId = "facility" | "shared";

/**
 * A scope that matches the borrower and the branch, since a namespace scope matches a target class by its IRI's prefix and `lending#B` begins both and no other target's, and a receipt profile applied through it
 * that wins over their own at a higher priority. Both targets resolve to the shared profile for the receipt model, with the value each already had.
 */
export const SHARED_PROFILE = `@prefix dal: <${DAL}> .
@prefix ex:  <${EX}> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:LendingBScope a dal:NamespaceScope ;
    dal:iriPrefix "https://example.org/lending#B" ;
    dal:priority "30"^^xsd:integer .

ex:SharedReceipts a dal:ReceiptProfile ;
    dal:appliesTo ex:LendingBScope ;
    dal:receiptModel dal:ReceiptOnly .
`;

export type Step =
  | { kind: "entry"; target: string; place: string; entry: string; value: string | null; where?: "in-place" | "override" }
  | { kind: "add-key"; target: string; claim: { keyProperties: string[]; scopeProperty?: string } }
  | { kind: "change-key"; target: string; constraint: string; change: { scopeProperty?: string | null; onViolation?: string; normalizePipeline?: string; minEnforcementLevel?: string; keyProperties?: string[] } }
  | { kind: "remove-key"; target: string; constraint: string };

export interface EditSpec {
  id: string;
  base: BaseId;
  label: string;
  step: Step;
  /** Whether a journey draws its compiled profile, which the fixture then holds. The others keep what the compiler said and the places of each target. */
  served?: boolean;
}

export const EDITS: EditSpec[] = [
  { id: "facility-no-receipt", base: "facility", label: "the facility's receipt model, from the patch log place, is no receipt", step: { kind: "entry", target: "Facility", place: "patch-log-add", entry: "receiptModel", value: dal("NoReceipt") }, served: true },
  { id: "facility-receipt-only", base: "facility", label: "the facility's receipt model is receipt only, which the compiler refuses for a composite boundary", step: { kind: "entry", target: "Facility", place: "receipt", entry: "receiptModel", value: dal("ReceiptOnly") } },
  { id: "facility-min-level", base: "facility", label: "the facility's minimum concurrency level is best effort", step: { kind: "entry", target: "Facility", place: "version-row", entry: "minConcurrencyLevel", value: dal("BestEffort") } },
  { id: "facility-no-level", base: "facility", label: "the facility's minimum concurrency level is cleared", step: { kind: "entry", target: "Facility", place: "version-row", entry: "minConcurrencyLevel", value: null } },
  { id: "borrower-provided", base: "facility", label: "the borrower's concurrency strategy is provided", step: { kind: "entry", target: "Borrower", place: "version-row", entry: "concurrencyProfile", value: dal("ProvidedConcurrency") } },
  { id: "facility-row-level-guard", base: "facility", label: "the facility's epoch guard is the row level guard", step: { kind: "entry", target: "Facility", place: "version-row", entry: "epochGuardScope", value: dal("RowLevelGuardOnly") } },
  { id: "facility-data-graph", base: "facility", label: "the facility's data graph is another graph", step: { kind: "entry", target: "Facility", place: "data-graph", entry: "dataGraph", value: "urn:g:facilities-2" } },
  { id: "borrower-template", base: "facility", label: "the borrower's graph template is another template", step: { kind: "entry", target: "Borrower", place: "data-graph", entry: "graphIriTemplate", value: "urn:g:borrowers/{id}" } },
  { id: "borrower-key-claim", base: "facility", label: "a key claim on the borrower, its legal name within its region", step: { kind: "add-key", target: "Borrower", claim: { keyProperties: [ex("legalName")], scopeProperty: ex("borrowerRegion") } }, served: true },
  { id: "facility-key-claim", base: "facility", label: "a key claim on the facility, its borrower within its arranging branch", step: { kind: "add-key", target: "Facility", claim: { keyProperties: [ex("borrower")], scopeProperty: ex("arrangedBy") } } },
  { id: "facility-key-quarantine", base: "facility", label: "the facility's reference key quarantines a duplicate", step: { kind: "change-key", target: "Facility", constraint: ex("FacilityReferencePerBranch"), change: { onViolation: dal("Quarantine") } } },
  { id: "facility-key-removed", base: "facility", label: "the facility's reference key is removed", step: { kind: "remove-key", target: "Facility", constraint: ex("FacilityReferencePerBranch") } },
  { id: "shared-branch-override", base: "shared", label: "the branch's receipt model is the patch log by an override, and the borrower keeps the shared profile's", step: { kind: "entry", target: "Branch", place: "receipt", entry: "receiptModel", value: dal("PatchLog"), where: "override" }, served: true },
  { id: "shared-branch-in-place", base: "shared", label: "the shared receipt profile is the patch log for the borrower and the branch", step: { kind: "entry", target: "Branch", place: "receipt", entry: "receiptModel", value: dal("PatchLog"), where: "in-place" } },
];

export interface Finding {
  severity: string;
  code: string;
  focus: string;
  message: string;
}

/** What a compilation gave: whether it conformed, its findings, and the compiled profile where it gave one. Written by the Python worker's test. */
export interface Compiled {
  conforms: boolean;
  findings: Finding[];
  /** The number of places of each target the compiled profile states, by the target's name. */
  places: Record<string, number>;
  profile: string | null;
}

export interface Base extends Compiled {
  id: BaseId;
  /** The persistence part as the browser holds it, and the body it submits to compile the workspace. Written by the unit test. */
  persistence: string;
  compileBody: string;
}

export interface Edit extends Compiled {
  id: string;
  base: BaseId;
  label: string;
  /** What the gesture wrote, and the body the browser submits to compile it. Written by the unit test. */
  persistence: string;
  compileBody: string;
  /** Set where the gesture made no edit, and why. */
  refused?: string;
}

export interface Recorded {
  bases: Base[];
  edits: Edit[];
}
