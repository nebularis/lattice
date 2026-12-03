// SPDX-License-Identifier: MPL-2.0
// The persistence canvas's edits (SVA-P2): each gesture makes the triples its form field makes, one undo takes back everything it wrote, the closed choices of a place are the shapes', the
// node that decided an element is the one the compiled profile names, an edit is marked on its element until a compilation, and a shared profile is changed in place or overridden. Over the
// facility sample's persistence part and baseline, the staged vocabulary with its shapes, the compiled profile the canvas draws, and for a shared profile the base the fixture holds.

import { describe, expect, it } from "vitest";
import { DAL, Graph, SH, TYPE, literal } from "@lattice/authoring-domain";
import { ex } from "../../e2e/canvasEdits";
import { KINDS, create } from "../rdf/editors";
import { setValues } from "../rdf/fieldWrite";
import { reducer, type State } from "../state";
import {
  DECIDES, DIMENSIONS, KEY_DEFAULTS, MENU, addKeyClaim, changeKeyClaim, claimedBy, describeClaim, existingOverride, keyOptions, labelOf, menuOf, pendingOf, pickOf, rootProperties, removeKeyClaim, setEntry, sharedWith, topPriority,
  type Context, type KeyClaim, type Touch,
} from "./canvasEdit";
import { addTouch, touchesOf } from "./canvasStore";
import { NAMESPACE, again, baseline, docOf, facilityProfile, persistenceOf, read, recorded, vocab } from "./canvasEdit.fixture";
import { drawing, placeId, type LandingTarget, type Place, type PlaceKind } from "./landing";

const cfg = persistenceOf("facility");
const doc = docOf(facilityProfile);
const sharedDoc = docOf(recorded().bases.find((b) => b.id === "shared")!.profile!);
const sharedCfg = persistenceOf("shared");
const target = (d: typeof doc, id: string): LandingTarget => d.targets.find((t) => t.id === id)!;
const place = (t: LandingTarget, kind: PlaceKind, constraint = ""): Place => t.places.find((p) => p.kind === kind && p.constraint === constraint)!;
const context = (d: typeof doc, id: string, kind: PlaceKind, constraint = ""): Context => ({ doc: d, target: target(d, id), place: place(target(d, id), kind, constraint), namespace: NAMESPACE, vocab });
const keyContext = (id: string, element = `root:${id}`) => ({ doc, target: target(doc, id), namespace: NAMESPACE, vocab, baseline, element });

/** The triples of a graph, one string each, with a blank node written as `_`, so that two graphs are compared by what they say. */
function lines(g: Graph): string[] {
  const term = (t: { termType: string; value: string; datatype?: { value: string } }) => (t.termType === "BlankNode" ? "_" : t.termType === "Literal" ? `"${t.value}"${t.datatype && !t.datatype.value.endsWith("#string") ? `^^${t.datatype.value.split("#")[1]}` : ""}` : `<${t.value}>`);
  return g.quads().map((q) => `${term(q.subject)} ${term(q.predicate)} ${term(q.object)}`).sort();
}
function diff(before: Graph, after: Graph): { added: string[]; removed: string[] } {
  const a = lines(before);
  const b = lines(after);
  const minus = (x: string[], y: string[]) => {
    const rest = [...y];
    return x.filter((l) => {
      const i = rest.indexOf(l);
      if (i < 0) return true;
      rest.splice(i, 1);
      return false;
    });
  };
  return { added: minus(b, a), removed: minus(a, b) };
}
const short = (ls: string[]) => ls.map((l) => l.replaceAll("https://example.org/lending#", "ex:").replaceAll("https://www.nebularis.org/neuro-semantic/lattice/persistence#", "dal:").replaceAll("http://www.w3.org/1999/02/22-rdf-syntax-ns#", "rdf:")).sort();

const constraints = Graph.parse(read(new URL("../../../../ontology/persistence/shapes/constraints.ttl", import.meta.url).pathname));
/** The closed choices a property shape of the persistence shapes lists with `sh:in`, read from the shapes file itself and not through the vocabulary. */
function shapeChoices(property: string): string[] {
  const out: string[][] = [];
  for (const shape of constraints.subjects(SH("path"), property)) {
    const list = constraints.object(shape, SH("in"));
    if (list) out.push((constraints.list(list) ?? []).map((t) => t.value));
  }
  return [...new Set(out.flat())].sort();
}

describe("what a menu offers", () => {
  const entries = (id: string, kind: PlaceKind, d = doc, c = cfg) => menuOf(d, target(d, id), place(target(d, id), kind), c, vocab)!.entries;

  it("lists the closed choices of the shapes for the receipt model, the concurrency strategy, its minimum level and the epoch guard, and nothing else", () => {
    const receipt = entries("Facility", "receipt")[0];
    const row = entries("Facility", "version-row");
    expect(receipt.entry.options.map((o) => o.iri).sort()).toEqual(shapeChoices(DAL("receiptModel")));
    expect(shapeChoices(DAL("receiptModel"))).toEqual(["NoReceipt", "PatchLog", "ReceiptOnly", "SnapshotPerRevision"].map(DAL));
    expect(row.map((e) => e.entry.id)).toEqual(["concurrencyProfile", "minConcurrencyLevel", "epochGuardScope"]);
    expect(row.map((e) => e.entry.options.map((o) => o.iri).sort())).toEqual([shapeChoices(DAL("concurrencyProfile")), shapeChoices(DAL("minConcurrencyLevel")), shapeChoices(DAL("epochGuardScope"))]);
    expect(row[1].entry.options.map((o) => o.iri).sort()).toEqual([DAL("BestEffort"), DAL("Linearizable")]);
    expect(row[2].entry.options.map((o) => o.iri).sort()).toEqual([DAL("DatasetLevelGuard"), DAL("RowLevelGuardOnly")]);
    // Only the three of a place's kinds have a menu of dimensions, and a patch log place offers what a receipt does.
    expect(entries("Facility", "patch-log-add")[0].entry.id).toBe("receiptModel");
    expect(entries("Facility", "patch-log-del")[0].entry.options).toEqual(receipt.entry.options);
  });

  it("offers the graph or the template, whichever the profile that won the boundary states, and no choices", () => {
    const facility = entries("Facility", "data-graph");
    expect(facility.map((e) => [e.entry.id, e.entry.kind, e.entry.options.length, e.current])).toEqual([["dataGraph", "iri", 0, "urn:g:facilities"]]);
    const borrower = entries("Borrower", "data-graph");
    expect(borrower.map((e) => [e.entry.id, e.entry.kind, e.entry.options.length, e.current])).toEqual([["graphIriTemplate", "template", 0, "urn:g:borrower/{id}"]]);
  });

  it("offers a menu on the kinds of place the table lists and on no other", () => {
    for (const kind of Object.keys(DECIDES) as PlaceKind[]) {
      for (const t of doc.targets) {
        for (const p of t.places.filter((x) => x.kind === kind)) {
          const menu = menuOf(doc, t, p, cfg, vocab);
          expect(menu !== undefined, `${t.id} ${kind}`).toBe(MENU[kind] !== undefined);
        }
      }
    }
    expect(Object.keys(MENU).sort()).toEqual(["data-graph", "patch-log-add", "patch-log-del", "receipt", "version-row"]);
  });

  it("refuses a value the shapes do not allow, a graph that is not an IRI and a template without {id}, and returns the graph it was given", () => {
    const c = context(doc, "Facility", "receipt");
    for (const [id, value] of [["receiptModel", DAL("Linearizable")], ["receiptModel", ex("NotAModel")], ["receiptModel", null], ["epochGuardScope", DAL("PatchLog")], ["dataGraph", "not an iri"]] as const) {
      const place = id === "receiptModel" ? c : context(doc, "Facility", id === "epochGuardScope" ? "version-row" : "data-graph");
      const g = setEntry(cfg, place, id, value);
      expect(g.refused, `${id} ${value}`).toBeTruthy();
      expect(g.graph).toBe(cfg);
    }
    const t = setEntry(again(cfg), context(doc, "Borrower", "data-graph"), "graphIriTemplate", "urn:g:borrower");
    expect(t.refused).toContain("{id} exactly once");
    expect(setEntry(cfg, context(doc, "Facility", "receipt"), "minConcurrencyLevel", DAL("BestEffort")).refused).toContain("no such entry");
  });

  it("leaves the compiler's baseline default alone, since no profile states it", () => {
    // The facility's meta topology comes from the default, so a place that offered it could not be edited in a profile.
    const row = target(doc, "Facility").dimensions.find((d) => d.name === "metaTopology")!;
    expect(row.wonBy).toEqual([]);
    const missing = { ...target(doc, "Facility"), dimensions: target(doc, "Facility").dimensions.map((d) => (d.name === "receiptModel" ? { ...d, wonBy: [], wonThrough: [] } : d)) };
    const d2 = { targets: doc.targets.map((t) => (t.id === "Facility" ? missing : t)) };
    const menu = menuOf(d2, target(d2, "Facility"), place(target(d2, "Facility"), "receipt"), cfg, vocab)!;
    expect(menu.entries[0].holder).toBeNull();
    expect(menu.notes[0]).toContain("baseline default");
    expect(setEntry(cfg, { ...context(d2, "Facility", "receipt") }, "receiptModel", DAL("NoReceipt")).refused).toContain("baseline default");
  });
});

describe("the closed choices of a key claim", () => {
  it("are the shapes' and the root's properties, without a merge, which the shapes refuse without a merge relation", () => {
    const facility = keyOptions(baseline, vocab, target(doc, "Facility"));
    expect(facility.properties.map((p) => p.iri.slice(ex("").length)).sort()).toEqual(["arrangedBy", "borrower", "commitment", "facilityReference", "hasDrawdown", "lender", "margin"]);
    expect(facility.violations.map((o) => o.iri).sort()).toEqual([DAL("Quarantine"), DAL("Reject")]);
    expect(keyOptions(baseline, vocab, target(doc, "Facility"), { mergeRelation: true }).violations.map((o) => o.iri).sort()).toEqual([DAL("Merge"), DAL("Quarantine"), DAL("Reject")]);
    expect(facility.levels.map((o) => o.iri).sort()).toEqual(shapeChoices(DAL("minEnforcementLevel")));
    expect(facility.pipelines.map((o) => o.iri).sort()).toEqual([DAL("NfkcTrimCasefold"), DAL("NfkcTrimLowercase"), DAL("NfkcTrimUppercase")]);
    // A borrower's boundary names no shape, so its properties are the baseline's for the class.
    expect(target(doc, "Borrower").aggregate.rootShape).toBeNull();
    expect(rootProperties(baseline, target(doc, "Borrower")).map((p) => p.iri.slice(ex("").length))).toEqual(expect.arrayContaining(["legalName", "taxIdentifier", "borrowerRegion", "borrowerSector"]));
  });
});

describe("the node that decided an element", () => {
  const picked = (id: string, kind: PlaceKind, constraint = "") => {
    const t = target(doc, id);
    const p = place(t, kind, constraint);
    return pickOf({ id: placeId(p), kind: "place", label: p.label, sub: p.graph, rank: 1, place: p, targets: [id] }, doc, cfg);
  };
  const names = (p: ReturnType<typeof picked>) => p.decided.map((d) => `${d.title}: ${d.node ? d.node.slice(ex("").length) : null}${d.through.length ? ` through ${d.through.map((s) => s.slice(ex("").length)).join(",")}` : ""}`);

  it("is, for a place, the profile that won its dimension, with the scope it applied through", () => {
    expect(names(picked("Facility", "receipt"))).toEqual(["Receipt model: FacilityReceiptProfile through FacilityClass"]);
    expect(names(picked("Facility", "patch-log-add"))).toEqual(["Receipt model: FacilityReceiptProfile through FacilityClass"]);
    expect(names(picked("Facility", "data-graph"))).toEqual(["Aggregate boundary: FacilityBoundaryProfile through FacilityClass"]);
  });

  it("lists each profile and the dimension it won where several decided parts of one element", () => {
    expect(names(picked("Facility", "version-row"))).toEqual([
      "Concurrency: FacilityConcurrencyProfile through FacilityClass",
      "Epoch guard: FacilityEpoch through FacilityClass",
      "Meta topology: null",
    ]);
    // A data access profile that won two dimensions of the borrower is listed once for each.
    expect(names(picked("Borrower", "version-row"))).toEqual([
      "Concurrency: BorrowerAccessProfile through BorrowerEntity",
      "Epoch guard: BorrowerEpoch through BorrowerEntity",
      "Meta topology: BorrowerAccessProfile through BorrowerEntity",
    ]);
    expect(picked("Facility", "version-row").decided[2].name).toBe("the compiler's baseline default");
  });

  it("is, for a key claim, its constraint, and for a place the compiler fixes, none", () => {
    expect(names(picked("Facility", "key-claim", ex("FacilityReferencePerBranch")))).toEqual(["Key claim: FacilityReferencePerBranch"]);
    const fixed = picked("Facility", "transaction-claim");
    expect(fixed.decided).toEqual([]);
    expect(fixed.note).toContain("compiler fixes");
  });

  it("is, for the root and for a target, its class scope, and for the boundary the profile that won it", () => {
    const root = pickOf({ id: "root:Facility", kind: "root", label: "Facility", sub: "", rank: 0, target: target(doc, "Facility"), targets: ["Facility"] }, doc, cfg);
    expect(names(root)).toEqual(["Class scope: FacilityClass"]);
    const owned = pickOf({ id: "own:Facility:/hasDrawdown", kind: "owned", label: "Drawdown", sub: "", rank: -1, targets: ["Facility"] }, doc, cfg);
    expect(names(owned)).toEqual(["Aggregate boundary: FacilityBoundaryProfile through FacilityClass"]);
    const b = pickOf({ id: "target:Borrower", kind: "target", label: "Borrower", sub: "", rank: 0, target: target(doc, "Borrower"), targets: ["Borrower"] }, doc, cfg);
    expect(names(b)).toEqual(["Class scope: BorrowerEntity"]);
  });

  it("names each dimension of the table by the name the compiled profile gives it", () => {
    const named = new Set(doc.targets.flatMap((t) => t.dimensions.map((d) => d.name)));
    for (const [kind, dimensions] of Object.entries(DECIDES)) for (const d of dimensions) expect(named.has(d) && d in DIMENSIONS, `${kind} ${d}`).toBe(true);
  });
});

describe("a gesture and the form field", () => {
  it("writes, for a receipt model, the one triple the form's field writes and no other", () => {
    const g = setEntry(cfg, context(doc, "Facility", "patch-log-add"), "receiptModel", DAL("NoReceipt"));
    expect(g.refused).toBeUndefined();
    expect(short(diff(cfg, g.graph).removed)).toEqual(["<ex:FacilityReceiptProfile> <dal:receiptModel> <dal:PatchLog>"]);
    expect(short(diff(cfg, g.graph).added)).toEqual(["<ex:FacilityReceiptProfile> <dal:receiptModel> <dal:NoReceipt>"]);
    const form = setValues(cfg, ex("FacilityReceiptProfile"), vocab.field(DAL("receiptModel"), DAL("ReceiptProfile")), [DAL("NoReceipt")]);
    expect(g.graph.toTurtle()).toBe(form.toTurtle());
  });

  it("writes, for the version row's strategy, minimum level and epoch guard, what the form's fields write, and the minimum level may be cleared", () => {
    const form = (node: string, property: string, cls: string, values: string[], from = cfg) => setValues(from, node, vocab.field(property, DAL(cls)), values).toTurtle();
    const strategy = setEntry(cfg, context(doc, "Facility", "version-row"), "concurrencyProfile", DAL("AppendOnly"));
    expect(strategy.graph.toTurtle()).toBe(form(ex("FacilityConcurrencyProfile"), DAL("concurrencyProfile"), "ConcurrencyProfile", [DAL("AppendOnly")]));
    const level = setEntry(cfg, context(doc, "Facility", "version-row"), "minConcurrencyLevel", DAL("BestEffort"));
    expect(short(diff(cfg, level.graph).added)).toEqual(["<ex:FacilityConcurrencyProfile> <dal:minConcurrencyLevel> <dal:BestEffort>"]);
    expect(level.graph.toTurtle()).toBe(form(ex("FacilityConcurrencyProfile"), DAL("minConcurrencyLevel"), "ConcurrencyProfile", [DAL("BestEffort")]));
    const cleared = setEntry(cfg, context(doc, "Facility", "version-row"), "minConcurrencyLevel", null);
    expect(short(diff(cfg, cleared.graph).removed)).toEqual(["<ex:FacilityConcurrencyProfile> <dal:minConcurrencyLevel> <dal:Linearizable>"]);
    expect(diff(cfg, cleared.graph).added).toEqual([]);
    const guard = setEntry(cfg, context(doc, "Facility", "version-row"), "epochGuardScope", DAL("RowLevelGuardOnly"));
    expect(guard.graph.toTurtle()).toBe(form(ex("FacilityEpoch"), DAL("epochGuardScope"), "EpochProfile", [DAL("RowLevelGuardOnly")]));
    // The concurrency strategy is required, so it is never cleared.
    expect(setEntry(cfg, context(doc, "Facility", "version-row"), "concurrencyProfile", null).refused).toContain("needs a value");
  });

  it("writes a graph as an IRI and a template as a plain string, on the profile that won the boundary, as the form's fields do", () => {
    const graph = setEntry(cfg, context(doc, "Facility", "data-graph"), "dataGraph", "urn:g:facilities-2");
    expect(short(diff(cfg, graph.graph).removed)).toEqual(["<ex:FacilityBoundaryProfile> <dal:dataGraph> <urn:g:facilities>"]);
    expect(short(diff(cfg, graph.graph).added)).toEqual(["<ex:FacilityBoundaryProfile> <dal:dataGraph> <urn:g:facilities-2>"]);
    expect(graph.graph.toTurtle()).toBe(setValues(cfg, ex("FacilityBoundaryProfile"), vocab.field(DAL("dataGraph"), DAL("AggregateBoundaryProfile")), ["urn:g:facilities-2"]).toTurtle());
    const template = setEntry(cfg, context(doc, "Borrower", "data-graph"), "graphIriTemplate", "urn:g:borrowers/{id}");
    expect(short(diff(cfg, template.graph).added)).toEqual(['<ex:BorrowerAccessProfile> <dal:graphIriTemplate> "urn:g:borrowers/{id}"']);
    expect(template.graph.toTurtle()).toBe(setValues(cfg, ex("BorrowerAccessProfile"), vocab.field(DAL("graphIriTemplate"), DAL("AggregateBoundaryProfile")), ["urn:g:borrowers/{id}"]).toTurtle());
  });

  it("states a key claim as the form states a uniqueness constraint, with the parts that were not picked given their defaults", () => {
    const g = addKeyClaim(cfg, keyContext("Borrower"), { keyProperties: [ex("legalName")], scopeProperty: ex("borrowerRegion") });
    expect(g.refused).toBeUndefined();
    const claim = ex("BorrowerLegalNameUnique");
    // The form: Add, Uniqueness constraint, for the class, then each field of the editor.
    let form = create(cfg, KINDS.find((k) => k.type === DAL("UniquenessConstraint"))!, "Borrower legal name unique", NAMESPACE, ex("Borrower")).graph;
    const field = (p: string) => vocab.field(DAL(p), DAL("UniquenessConstraint"));
    form = setValues(form, claim, field("constraintId"), ["borrower-legal-name-unique"]);
    form = setValues(form, claim, field("keyProperty"), [ex("legalName")]);
    form = setValues(form, claim, field("scopeProperty"), [ex("borrowerRegion")]);
    for (const [p, v] of [["normalizePipeline", KEY_DEFAULTS.normalizePipeline], ["onViolation", KEY_DEFAULTS.onViolation], ["minEnforcementLevel", KEY_DEFAULTS.minEnforcementLevel]] as const) form = setValues(form, claim, field(p), [v]);
    expect(g.graph.toTurtle()).toBe(form.toTurtle());
    expect(short(diff(cfg, g.graph).added)).toEqual(
      short([
        `<${claim}> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <${DAL("UniquenessConstraint")}>`,
        `<${claim}> <${DAL("constraintId")}> "borrower-legal-name-unique"`,
        `<${claim}> <${DAL("appliesTo")}> <${ex("BorrowerEntity")}>`,
        `<${claim}> <${DAL("keyProperty")}> _`,
        `_ <http://www.w3.org/1999/02/22-rdf-syntax-ns#first> <${ex("legalName")}>`,
        `_ <http://www.w3.org/1999/02/22-rdf-syntax-ns#rest> <http://www.w3.org/1999/02/22-rdf-syntax-ns#nil>`,
        `<${claim}> <${DAL("scopeProperty")}> <${ex("borrowerRegion")}>`,
        `<${claim}> <${DAL("normalizePipeline")}> <${DAL("NfkcTrimCasefold")}>`,
        `<${claim}> <${DAL("onViolation")}> <${DAL("Reject")}>`,
        `<${claim}> <${DAL("minEnforcementLevel")}> <${DAL("Transactional")}>`,
      ]),
    );
    expect(diff(cfg, g.graph).removed).toEqual([]);
  });
});

describe("a key claim", () => {
  const added = addKeyClaim(cfg, keyContext("Facility"), { keyProperties: [ex("borrower"), ex("commitment")] });

  it("is added through the target's own class scope, which is reused, and a scope is made for a class that has none", () => {
    expect(added.refused).toBeUndefined();
    expect(added.graph.value(ex("FacilityBorrowerCommitmentUnique"), DAL("appliesTo"))).toBe(ex("FacilityClass"));
    expect(added.graph.ofType(DAL("ClassScope")).length).toBe(cfg.ofType(DAL("ClassScope")).length);
    const bare = Graph.parse(cfg.toTurtle().replace(/ex:BranchEntity a dal:ClassScope[\s\S]*?\.\n/, "")).edit((e) => e.remove(ex("BranchEntity")));
    const g = addKeyClaim(bare, keyContext("Branch"), { keyProperties: [ex("branchCode")] });
    expect(g.refused).toBeUndefined();
    expect(g.graph.ofType(DAL("ClassScope")).map((s) => s.value)).toContain(ex("BranchClass"));
  });

  it("is given an identifier no other constraint holds, and picks keys in order", () => {
    const again2 = addKeyClaim(added.graph, keyContext("Facility"), { keyProperties: [ex("borrower"), ex("commitment")] });
    expect(again2.graph.value(ex("FacilityBorrowerCommitmentUnique2"), DAL("constraintId"))).toBe("facility-borrower-commitment-unique-2");
    expect(describeClaim(added.graph, ex("FacilityBorrowerCommitmentUnique"), labelOf(baseline, vocab))).toMatch(/^facility-borrower-commitment-unique: key borrower, commitment, normalised by .+, on violation Reject, at least Transactional$/);
  });

  it("is never one the shapes would refuse: a property outside the boundary, none, a repeat, or a choice they do not give", () => {
    for (const [claim, why] of [
      [{ keyProperties: [ex("legalName")] }, "not a property of Facility in its boundary"],
      [{ keyProperties: [] }, "at least one key property"],
      [{ keyProperties: [ex("margin"), ex("margin")] }, "named twice"],
      [{ keyProperties: [ex("margin")], scopeProperty: ex("legalName") }, "cannot scope a key"],
      [{ keyProperties: [ex("margin")], onViolation: DAL("Merge") }, "not one of the values the shapes allow"],
      [{ keyProperties: [ex("margin")], minEnforcementLevel: DAL("PatchLog") }, "not one of the values the shapes allow"],
    ] as [KeyClaim, string][]) {
      const g = addKeyClaim(cfg, keyContext("Facility"), claim);
      expect(g.refused, JSON.stringify(claim)).toContain(why);
      expect(g.graph).toBe(cfg);
    }
  });

  it("is changed a part at a time as the form's field changes it, and the key may be changed to another the boundary holds", () => {
    const standing = ex("FacilityReferencePerBranch");
    const ctx = keyContext("Facility", "place");
    const field = (p: string) => vocab.field(DAL(p), DAL("UniquenessConstraint"));
    const quarantine = changeKeyClaim(cfg, ctx, standing, { onViolation: DAL("Quarantine") });
    expect(short(diff(cfg, quarantine.graph).removed)).toEqual(["<ex:FacilityReferencePerBranch> <dal:onViolation> <dal:Reject>"]);
    expect(quarantine.graph.toTurtle()).toBe(setValues(cfg, standing, field("onViolation"), [DAL("Quarantine")]).toTurtle());
    const key = changeKeyClaim(cfg, ctx, standing, { keyProperties: [ex("facilityReference"), ex("margin")] });
    expect(key.graph.toTurtle()).toBe(setValues(cfg, standing, field("keyProperty"), [ex("facilityReference"), ex("margin")]).toTurtle());
    const scope = changeKeyClaim(cfg, ctx, standing, { scopeProperty: undefined });
    expect(short(diff(cfg, scope.graph).removed)).toEqual(["<ex:FacilityReferencePerBranch> <dal:scopeProperty> <ex:arrangedBy>"]);
    expect(changeKeyClaim(cfg, ctx, standing, { keyProperties: [ex("legalName")] }).refused).toContain("boundary");
    // A merge is refused until the constraint states a merge relation, which the form's field for it writes.
    expect(changeKeyClaim(cfg, ctx, standing, { onViolation: DAL("Merge") }).refused).toBeTruthy();
    const related = setValues(cfg, standing, vocab.field(DAL("mergeRelation"), DAL("UniquenessConstraint")), [ex("margin")]);
    expect(changeKeyClaim(related, ctx, standing, { onViolation: DAL("Merge") }).refused).toBeUndefined();
  });

  it("is removed as the form's Delete removes it, and the removal of one that an identity profile claims is refused, saying why", () => {
    const removed = removeKeyClaim(cfg, { baseline, vocab, element: "place" }, ex("FacilityReferencePerBranch"));
    expect(removed.graph.toTurtle()).toBe(cfg.edit((e) => e.remove(ex("FacilityReferencePerBranch"))).toTurtle());
    expect(removed.graph.has(ex("FacilityReferencePerBranch"))).toBe(false);
    expect(claimedBy(cfg, ex("BorrowerTaxIdentifierUnique"))).toEqual([ex("BorrowerIdentity")]);
    const refused = removeKeyClaim(cfg, { baseline, vocab, element: "place" }, ex("BorrowerTaxIdentifierUnique"));
    expect(refused.graph).toBe(cfg);
    expect(refused.refused).toContain("dal:claimsConstraint");
    expect(refused.refused).toContain("Borrower identity");
    expect(refused.touch).toBeUndefined();
  });
});

describe("one undo", () => {
  const state = (graph: Graph): State => ({ configs: { persistence: { saved: graph, current: graph, revision: "1", past: [], future: [], validation: { state: "idle", issues: [] }, saving: false } } });
  const undone = (g: Graph) => {
    const edited = reducer(state(cfg), { type: "edit", part: "persistence", graph: g });
    expect(edited.configs.persistence!.past).toHaveLength(1);
    const back = reducer(edited, { type: "undo", part: "persistence" });
    return back.configs.persistence!.current;
  };

  it("removes everything a gesture wrote, whichever it is", () => {
    const gestures = [
      setEntry(cfg, context(doc, "Facility", "receipt"), "receiptModel", DAL("NoReceipt")).graph,
      setEntry(cfg, context(doc, "Facility", "data-graph"), "dataGraph", "urn:g:other").graph,
      addKeyClaim(cfg, keyContext("Borrower"), { keyProperties: [ex("legalName")], scopeProperty: ex("borrowerRegion") }).graph,
      changeKeyClaim(cfg, keyContext("Facility", "p"), ex("FacilityReferencePerBranch"), { keyProperties: [ex("margin")], onViolation: DAL("Quarantine") }).graph,
      removeKeyClaim(cfg, { baseline, vocab, element: "p" }, ex("FacilityReferencePerBranch")).graph,
    ];
    for (const g of gestures) {
      expect(g).not.toBe(cfg);
      expect(undone(g)).toBe(cfg);
    }
  });

  it("removes an override's profile and class scope with its value, in one step", () => {
    const g = setEntry(sharedCfg, context(sharedDoc, "Branch", "receipt"), "receiptModel", DAL("PatchLog"), "override");
    expect(g.override).toBeDefined();
    expect(g.graph.has(g.override!.profile) && g.graph.has(g.override!.scope)).toBe(true);
    const edited = reducer({ configs: { persistence: { saved: sharedCfg, current: sharedCfg, revision: "1", past: [], future: [], validation: { state: "idle", issues: [] }, saving: false } } }, { type: "edit", part: "persistence", graph: g.graph });
    expect(edited.configs.persistence!.past).toHaveLength(1);
    const back = reducer(edited, { type: "undo", part: "persistence" }).configs.persistence!.current;
    expect(back).toBe(sharedCfg);
    expect(back.has(g.override!.profile) || back.has(g.override!.scope)).toBe(false);
  });

  it("is not made for a gesture that is refused, which returns the graph it was given and so adds no step", () => {
    const refused = setEntry(cfg, context(doc, "Facility", "receipt"), "receiptModel", DAL("Linearizable"));
    const after = reducer(state(cfg), { type: "edit", part: "persistence", graph: refused.graph });
    expect(after.configs.persistence!.past).toHaveLength(0);
  });
});

describe("what is not yet compiled", () => {
  const label = labelOf(baseline, vocab);
  const touchOf = (g: ReturnType<typeof setEntry>): Touch => g.touch!;

  it("is read from the configuration for the element an edit was made from, and is gone when the value is back as it was", () => {
    const g = setEntry(cfg, context(doc, "Facility", "patch-log-add"), "receiptModel", DAL("NoReceipt"));
    const touch = touchOf(g);
    expect(touch).toMatchObject({ element: placeId(place(target(doc, "Facility"), "patch-log-add")), profile: ex("FacilityReceiptProfile"), before: DAL("PatchLog") });
    expect(pendingOf([touch], g.graph, vocab, label)).toEqual([{ element: touch.element, text: "Receipt model: No receipt" }]);
    expect(pendingOf([touch], cfg, vocab, label)).toEqual([]);
    // The value is read now, so a second edit of the same value shows the latest.
    const next = setEntry(g.graph, context(doc, "Facility", "patch-log-add"), "receiptModel", DAL("ReceiptOnly"));
    expect(pendingOf([touch], next.graph, vocab, label)[0].text).toBe("Receipt model: Receipt only");
    expect(pendingOf([touch], g.graph.edit((e) => e.set(ex("FacilityReceiptProfile"), DAL("receiptModel"), undefined)), vocab, label)[0].text).toBe("Receipt model: not set");
  });

  it("moves no place and adds none, since the drawing is a function of the compilation alone", () => {
    const before = JSON.stringify(drawing(doc, "aggregate", "Facility"));
    const g = setEntry(cfg, context(doc, "Facility", "patch-log-add"), "receiptModel", DAL("NoReceipt"));
    addKeyClaim(g.graph, keyContext("Facility"), { keyProperties: [ex("margin")] });
    expect(JSON.stringify(drawing(doc, "aggregate", "Facility"))).toBe(before);
    expect(drawing(doc, "aggregate", "Facility").nodes.map((n) => n.id)).toContain(placeId(place(target(doc, "Facility"), "patch-log-add")));
  });

  it("is kept for the job drawn when the edit was made and is cleared by a newer compilation", () => {
    const g = setEntry(cfg, context(doc, "Facility", "patch-log-add"), "receiptModel", DAL("NoReceipt"));
    addTouch("w1", "job:1", g.touch!);
    expect(touchesOf("w1", "job:1")).toHaveLength(1);
    // A second edit of the same value keeps what it was before the first, so an edit made back to it is no edit.
    const again2 = setEntry(g.graph, context(doc, "Facility", "patch-log-add"), "receiptModel", DAL("PatchLog"));
    addTouch("w1", "job:1", again2.touch!);
    expect(touchesOf("w1", "job:1")).toHaveLength(1);
    expect(pendingOf(touchesOf("w1", "job:1"), again2.graph, vocab, label)).toEqual([]);
    expect(touchesOf("w1", "job:2")).toEqual([]);
    expect(touchesOf("w2", "job:1")).toEqual([]);
    // The next edit after a compilation starts again.
    addTouch("w1", "job:2", g.touch!);
    expect(touchesOf("w1", "job:1")).toEqual([]);
    expect(touchesOf("w1", "job:2")).toHaveLength(1);
  });

  it("shows a key claim added on the root, changed on its place and removed, each read from the configuration", () => {
    const added = addKeyClaim(cfg, keyContext("Borrower"), { keyProperties: [ex("legalName")], scopeProperty: ex("borrowerRegion") });
    expect(pendingOf([added.touch!], added.graph, vocab, label)).toEqual([
      { element: "root:Borrower", text: "Key claim added, borrower-legal-name-unique: key legal name, scoped by borrower region, normalised by Nfkc trim casefold, on violation Reject, at least Transactional" },
    ]);
    const standing = ex("FacilityReferencePerBranch");
    const changed = changeKeyClaim(cfg, keyContext("Facility", "place"), standing, { scopeProperty: undefined });
    expect(pendingOf([changed.touch!], changed.graph, vocab, label)[0].text).toBe("Key claim changed, facility-reference-per-branch: key facility reference, normalised by Nfkc trim uppercase, on violation Reject, at least Transactional");
    expect(pendingOf([changed.touch!], cfg, vocab, label)).toEqual([]);
    const removed = removeKeyClaim(cfg, { baseline, vocab, element: "place" }, standing);
    expect(pendingOf([removed.touch!], removed.graph, vocab, label)[0].text).toBe("Key claim removed: facility-reference-per-branch: key facility reference, scoped by arranged by, normalised by Nfkc trim uppercase, on violation Reject, at least Transactional");
  });
});

describe("a shared profile", () => {
  const branch = () => context(sharedDoc, "Branch", "receipt");
  const SHARED = ex("SharedReceipts");

  it("is the winner of the receipt model of both targets, and the menu names the other target", () => {
    expect(target(sharedDoc, "Branch").dimensions.find((d) => d.name === "receiptModel")!.wonBy).toEqual([SHARED]);
    expect(target(sharedDoc, "Borrower").dimensions.find((d) => d.name === "receiptModel")!.wonBy).toEqual([SHARED]);
    expect(target(sharedDoc, "Facility").dimensions.find((d) => d.name === "receiptModel")!.wonBy).not.toEqual([SHARED]);
    expect(sharedWith(sharedDoc, target(sharedDoc, "Branch"), SHARED).map((t) => t.id)).toEqual(["Borrower"]);
    const entry = menuOf(sharedDoc, target(sharedDoc, "Branch"), place(target(sharedDoc, "Branch"), "receipt"), sharedCfg, vocab)!.entries[0];
    expect(entry.holder).toEqual({ profile: SHARED, scopes: [ex("LendingBScope")], via: "winner" });
    expect(entry.shared.map((t) => t.id)).toEqual(["Borrower"]);
  });

  it("is asked about, and a gesture that does not say is refused, naming the targets", () => {
    const g = setEntry(sharedCfg, branch(), "receiptModel", DAL("PatchLog"));
    expect(g.graph).toBe(sharedCfg);
    expect(g.refused).toContain("SharedReceipts applies to Borrower too");
    expect(g.refused).toContain("override it for Branch alone");
  });

  it("is changed in place, for every target it applies to, by the one triple the form's field writes", () => {
    const g = setEntry(sharedCfg, branch(), "receiptModel", DAL("PatchLog"), "in-place");
    expect(short(diff(sharedCfg, g.graph).removed)).toEqual(["<ex:SharedReceipts> <dal:receiptModel> <dal:ReceiptOnly>"]);
    expect(short(diff(sharedCfg, g.graph).added)).toEqual(["<ex:SharedReceipts> <dal:receiptModel> <dal:PatchLog>"]);
    expect(g.override).toBeUndefined();
  });

  it("is overridden for the target alone, by a new profile with the one value applied through a class scope one priority above the shared scope's, both named after the target", () => {
    const g = setEntry(sharedCfg, branch(), "receiptModel", DAL("PatchLog"), "override");
    expect(g.override).toEqual({ profile: ex("BranchReceiptModelOverride"), scope: ex("BranchReceiptModelOverrideScope"), priority: 31 });
    expect(short(diff(sharedCfg, g.graph).removed)).toEqual([]);
    expect(short(diff(sharedCfg, g.graph).added)).toEqual(
      short([
        `<${ex("BranchReceiptModelOverrideScope")}> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <${DAL("ClassScope")}>`,
        `<${ex("BranchReceiptModelOverrideScope")}> <${DAL("targetClass")}> <${ex("Branch")}>`,
        `<${ex("BranchReceiptModelOverrideScope")}> <${DAL("priority")}> "31"^^integer`,
        `<${ex("BranchReceiptModelOverride")}> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <${DAL("ReceiptProfile")}>`,
        `<${ex("BranchReceiptModelOverride")}> <${DAL("appliesTo")}> <${ex("BranchReceiptModelOverrideScope")}>`,
        `<${ex("BranchReceiptModelOverride")}> <${DAL("receiptModel")}> <${DAL("PatchLog")}>`,
      ]),
    );
    // The shared profile stays as it was, and the form's own functions mint both nodes.
    expect(g.graph.value(SHARED, DAL("receiptModel"))).toBe(DAL("ReceiptOnly"));
    expect(topPriority(sharedCfg, SHARED, [ex("LendingBScope")])).toBe(30);
    expect(g.touch).toMatchObject({ profile: ex("BranchReceiptModelOverride"), property: DAL("receiptModel"), before: DAL("ReceiptOnly") });
    // It outranks every scope the shared profile applied through and the target's own class scope, so the compiler's rank by priority alone never ties.
    expect(31).toBeGreaterThan(Number(sharedCfg.value(ex("BranchEntity"), DAL("priority"))));
  });

  it("is overridden again, before a compilation, in the override and never in a second profile at the same priority", () => {
    const first = setEntry(sharedCfg, branch(), "receiptModel", DAL("PatchLog"), "override");
    expect(existingOverride(first.graph, target(sharedDoc, "Branch"), DIMENSIONS.receiptModel, SHARED, [ex("LendingBScope")])).toBe(ex("BranchReceiptModelOverride"));
    const menu = menuOf(sharedDoc, target(sharedDoc, "Branch"), place(target(sharedDoc, "Branch"), "receipt"), first.graph, vocab)!.entries[0];
    expect(menu.holder).toMatchObject({ profile: ex("BranchReceiptModelOverride"), via: "override" });
    expect(menu.shared).toEqual([]);
    const second = setEntry(first.graph, branch(), "receiptModel", DAL("NoReceipt"));
    expect(second.refused).toBeUndefined();
    expect(short(diff(first.graph, second.graph).added)).toEqual(["<ex:BranchReceiptModelOverride> <dal:receiptModel> <dal:NoReceipt>"]);
    expect(second.graph.ofType(DAL("ClassScope")).length).toBe(first.graph.ofType(DAL("ClassScope")).length);
  });

  it("is edited in place without asking where it applies to one target, which is every profile of the facility", () => {
    const facility = menuOf(doc, target(doc, "Facility"), place(target(doc, "Facility"), "receipt"), cfg, vocab)!.entries[0];
    expect(facility.shared).toEqual([]);
    const g = setEntry(cfg, context(doc, "Facility", "receipt"), "receiptModel", DAL("NoReceipt"));
    expect(g.refused).toBeUndefined();
    expect(g.override).toBeUndefined();
    // An override asked for where nothing is shared is still an edit in place.
    const alone = setEntry(cfg, context(doc, "Facility", "receipt"), "receiptModel", DAL("NoReceipt"), "override");
    expect(alone.override).toBeUndefined();
    expect(alone.graph.toTurtle()).toBe(g.graph.toTurtle());
  });

  it("copies the properties the compiler reads from the winner of a dimension, so the override wins them whole", () => {
    // A boundary profile shared by two targets: the override states the strategy and the shape too, which the compiler reads from the node that wins.
    const shared = sharedCfg.edit((e) => {
      e.add(ex("LendingBoundary"), TYPE, DAL("AggregateBoundaryProfile"));
      e.add(ex("LendingBoundary"), DAL("appliesTo"), ex("LendingBScope"));
      e.add(ex("LendingBoundary"), DAL("strategy"), DAL("NamedGraphBoundary"));
      e.add(ex("LendingBoundary"), DAL("graphIriTemplate"), literal("urn:g:b/{id}"));
    });
    const profile = sharedDoc.targets.map((t) => (t.id === "Branch" || t.id === "Borrower" ? { ...t, profiles: [...t.profiles, ex("LendingBoundary")], dimensions: t.dimensions.map((d) => (d.name === "aggregateBoundary" ? { ...d, wonBy: [ex("LendingBoundary")], wonThrough: [ex("LendingBScope")] } : d)) } : t));
    const d2 = { targets: profile };
    const g = setEntry(shared, { ...context(d2, "Branch", "data-graph") }, "graphIriTemplate", "urn:g:branch-2/{id}", "override");
    const made = g.override!.profile;
    expect(g.graph.value(made, DAL("strategy"))).toBe(DAL("NamedGraphBoundary"));
    expect(g.graph.value(made, DAL("graphIriTemplate"))).toBe("urn:g:branch-2/{id}");
    expect(g.graph.types(made)).toEqual([DAL("AggregateBoundaryProfile")]);
  });
});
