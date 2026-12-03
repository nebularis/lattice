// SPDX-License-Identifier: MPL-2.0
// The persistence canvas's edits (SVA-P2). Each gesture is a graph in and a graph out, so the canvas makes it with one `model.edit` and one undo removes everything
// it wrote, as for the surface canvas's statements. A gesture writes through the functions the form uses, `setValues` for a field (rdf/fieldWrite.ts) and `create` and
// `classScopeFor` for a node (rdf/editors.ts), so it makes the triples the field makes for the same change. A gesture a rule forbids returns the graph it was given and
// says why. Closed choices come from the shapes through the vocabulary, as the form's controls do, and nothing here resolves a precedence or reads a compilation for more
// than which profile won a dimension, which the compiled profile states (`dal:wonBy`, `dal:wonThrough`). Which dimension decides which kind of place is the table `DECIDES`.

import { DAL, Graph, SH, XSD, iri, typed } from "@lattice/authoring-domain";
import type { Baseline } from "../rdf/baseline";
import { KINDS, create, keyOf, nameOf } from "../rdf/editors";
import { setValues } from "../rdf/fieldWrite";
import type { Kind } from "../rdf/editors";
import type { Option, Vocabulary } from "../rdf/vocabulary";
import { localName, placeId, targetLabel, type CanvasNode, type LandingPlaces, type LandingTarget, type Place, type PlaceKind } from "./landing";

// --- which dimension decides which place ------------------------------------------------------------------------------------------

/** What the compiler reads of a dimension: the class of its dedicated profile, the property that holds its value, and the properties it reads from the same winning node (`_DIMENSION_SPEC` of tools/persistence/src/persistence/resolver.py). */
export interface DimensionSpec {
  /** The name the compiled profile gives the dimension, `dal:dimension`. */
  name: string;
  title: string;
  profileClass: string;
  value: string;
  extras: string[];
}

const spec = (name: string, title: string, profileClass: string, value: string, extras: string[] = []): DimensionSpec => ({
  name, title, profileClass: DAL(profileClass), value: DAL(value), extras: extras.map(DAL),
});

export const DIMENSIONS: Record<string, DimensionSpec> = Object.fromEntries(
  [
    spec("aggregateBoundary", "Aggregate boundary", "AggregateBoundaryProfile", "strategy", ["graphIriTemplate", "boundaryShape", "dataGraph", "ownsReferenceData", "valueGuardProperty"]),
    spec("concurrencyProfile", "Concurrency", "ConcurrencyProfile", "concurrencyProfile", ["minConcurrencyLevel", "valueGuardProperty"]),
    spec("receiptModel", "Receipt model", "ReceiptProfile", "receiptModel"),
    spec("epochGuardScope", "Epoch guard", "EpochProfile", "epochGuardScope"),
    spec("epochAuthority", "Epoch authority", "EpochProfile", "epochAuthority"),
    spec("writeDiscipline", "Write discipline", "WriteDisciplineProfile", "writeDiscipline"),
    spec("orderingGrain", "Ordering", "OrderingProfile", "orderingGrain", ["opSeqRequired", "datasetTierModel"]),
    spec("metaTopology", "Meta topology", "MetaTopologyProfile", "metaTopology", ["metaShards", "priorMetaShards", "epochBumpAcknowledged"]),
    spec("retentionMode", "Retention", "ReceiptProfile", "retentionMode"),
  ].map((s) => [s.name, s]),
);

/**
 * The dimensions whose winning profile decides a kind of place, from the README of the persistence layer (sections 5.2, 5.6 and 5.8.2). The graph the data lands in is the
 * aggregate boundary's (`dal:dataGraph`, `dal:graphIriTemplate`). The receipt and the two patch logs follow the receipt model, and the retention mark its retention. The version
 * row exists for the concurrency strategy's compare-and-set and is guarded by the epoch, and it lives in the meta topology's graph. A version row's appended versions follow the
 * write discipline and the events of a stream the discipline and the ordering. The dataset epoch is the epoch's, and a key claim is its constraint's. The transaction claim,
 * the key quarantine and the merge record are constants of the compiler, or follow a constraint, and no dimension decides them.
 */
export const DECIDES: Record<PlaceKind, string[]> = {
  "data-graph": ["aggregateBoundary"],
  version: ["aggregateBoundary", "writeDiscipline"],
  events: ["writeDiscipline", "orderingGrain", "concurrencyProfile"],
  "version-row": ["concurrencyProfile", "epochGuardScope", "metaTopology"],
  receipt: ["receiptModel"],
  "transaction-claim": [],
  "patch-log-add": ["receiptModel"],
  "patch-log-del": ["receiptModel"],
  "key-claim": [],
  "merge-record": [],
  "key-quarantine": [],
  "retention-mark": ["retentionMode"],
  "dataset-epoch": ["epochGuardScope", "epochAuthority"],
};

/** What each kind of place offers in its menu, by the id of the field. A place that is not listed has no menu. */
export const MENU: Partial<Record<PlaceKind, string[]>> = {
  receipt: ["receiptModel"],
  "patch-log-add": ["receiptModel"],
  "patch-log-del": ["receiptModel"],
  "version-row": ["concurrencyProfile", "minConcurrencyLevel", "epochGuardScope"],
  "data-graph": ["dataGraph", "graphIriTemplate"],
};

// --- who decided an element -------------------------------------------------------------------------------------------------------

/** A configuration node that decided something, with what it decided. `node` is null where the compiler's baseline default decided it. */
export interface Decided {
  title: string;
  node: string | null;
  name: string;
  /** The scopes it applied through, from `dal:wonThrough`. */
  through: string[];
}

export interface Picked {
  element: string;
  title: string;
  decided: Decided[];
  /** What to say where nothing decided it, or where a default did. */
  note?: string;
}

const winner = (t: LandingTarget, dimension: string) => t.dimensions.find((d) => d.name === dimension);

/** The class scopes of a target, which decide its root: the matched scopes that are class scopes of its class, or else any matched class scope, or else every matched scope. */
export function classScopesOf(cfg: Graph, t: LandingTarget): string[] {
  const isClass = (s: string) => cfg.types(s).includes(DAL("ClassScope"));
  const own = t.matchedScopes.filter((s) => isClass(s) && cfg.value(s, DAL("targetClass")) === t.class);
  if (own.length) return own;
  const any = t.matchedScopes.filter(isClass);
  return any.length ? any : t.matchedScopes;
}

/** A node is named by its identifier, which is what the node list and the menus say, since a label is the author's and need not tell two nodes apart. */
const named = (_cfg: Graph, node: string) => localName(node);

/** The node of the configuration that decided an element of the drawing, and where several profiles decided parts of it, each with the dimension it won. */
export function pickOf(node: CanvasNode, doc: LandingPlaces, cfg: Graph): Picked {
  const targets = doc.targets.filter((t) => (node.targets ?? []).includes(t.id));
  const decided: Decided[] = [];
  const add = (d: Decided) => {
    if (!decided.some((x) => x.title === d.title && x.node === d.node)) decided.push(d);
  };
  const byDimension = (t: LandingTarget, dimension: string) => {
    const d = winner(t, dimension);
    const title = DIMENSIONS[dimension]?.title ?? dimension;
    if (!d || d.wonBy.length === 0) return add({ title, node: null, name: "the compiler's baseline default", through: [] });
    for (const profile of d.wonBy) add({ title, node: profile, name: named(cfg, profile), through: d.wonThrough });
  };
  let note: string | undefined;
  if (node.kind === "root" || node.kind === "target") {
    for (const t of targets) for (const s of classScopesOf(cfg, t)) add({ title: "Class scope", node: s, name: named(cfg, s), through: [] });
    if (decided.length === 0) note = "No scope matched this target.";
  } else if (node.kind === "owned" || node.kind === "reference") {
    for (const t of targets) byDimension(t, "aggregateBoundary");
  } else if (node.place) {
    const kind = node.place.kind;
    if (node.place.constraint) add({ title: "Key claim", node: cfg.has(node.place.constraint) ? node.place.constraint : null, name: named(cfg, node.place.constraint), through: [] });
    for (const t of targets) for (const dimension of DECIDES[kind]) byDimension(t, dimension);
    if (decided.length === 0) note = "The compiler fixes this graph, so no dimension and no profile decides it.";
  }
  return { element: node.id, title: node.label, decided, note };
}

// --- the closed choices of a place's menu ------------------------------------------------------------------------------------------

export type EntryKind = "choice" | "iri" | "template";

/** One thing a place's menu changes. */
export interface Entry {
  id: string;
  title: string;
  dimension: DimensionSpec;
  property: string;
  kind: EntryKind;
  /** The closed choices the shapes give, and none for a graph or a template. */
  options: Option[];
  /** Whether the author may leave it unset, which only the minimum concurrency level allows. */
  clearable: boolean;
  required: boolean;
}

const ENTRY_TITLES: Record<string, string> = {
  receiptModel: "Receipt model",
  concurrencyProfile: "Concurrency strategy",
  minConcurrencyLevel: "Minimum concurrency level",
  epochGuardScope: "Epoch guard scope",
  dataGraph: "Data graph",
  graphIriTemplate: "Graph IRI template",
};
const ENTRY_DIMENSION: Record<string, string> = {
  receiptModel: "receiptModel", concurrencyProfile: "concurrencyProfile", minConcurrencyLevel: "concurrencyProfile", epochGuardScope: "epochGuardScope", dataGraph: "aggregateBoundary", graphIriTemplate: "aggregateBoundary",
};
const ENTRY_PROPERTY: Record<string, string> = {
  receiptModel: DAL("receiptModel"), concurrencyProfile: DAL("concurrencyProfile"), minConcurrencyLevel: DAL("minConcurrencyLevel"), epochGuardScope: DAL("epochGuardScope"), dataGraph: DAL("dataGraph"), graphIriTemplate: DAL("graphIriTemplate"),
};

/** The entry with this id, its choices read from the shapes of the dimension's profile class through the vocabulary, as the form's control for the property reads them. */
export function entryOf(vocab: Vocabulary, id: string): Entry {
  const dimension = DIMENSIONS[ENTRY_DIMENSION[id]];
  const property = ENTRY_PROPERTY[id];
  const field = vocab.field(property, dimension.profileClass);
  const kind: EntryKind = id === "dataGraph" ? "iri" : id === "graphIriTemplate" ? "template" : "choice";
  return { id, title: ENTRY_TITLES[id], dimension, property, kind, options: kind === "choice" ? field.options : [], clearable: id === "minConcurrencyLevel", required: field.required === true };
}

const ABSOLUTE_IRI = /^[a-z][a-z0-9+.-]*:\S+$/i;

/** Why a value is not one the shapes allow for the entry, or undefined where it is. A graph is an IRI (`sh:nodeKind sh:IRI` of `dal:dataGraph`), and a template holds `{id}` once, as the compiler requires of a named-graph family's. */
export function refusalOf(entry: Entry, value: string | null): string | undefined {
  if (value === null || value === "") return entry.clearable ? undefined : `${entry.title} needs a value.`;
  if (entry.kind === "choice") return entry.options.some((o) => o.iri === value) ? undefined : `${localName(value)} is not one of the values the shapes allow for ${entry.title.toLowerCase()}.`;
  if (entry.kind === "iri") return ABSOLUTE_IRI.test(value) ? undefined : `${entry.title} is an IRI, and "${value}" is not an absolute one.`;
  return value.split("{id}").length === 2 ? undefined : `${entry.title} holds {id} exactly once, where the root's IRI goes.`;
}

/** What a place's menu offers for one of its entries. */
export interface MenuEntry {
  entry: Entry;
  /** The profile the next edit changes, and how it came to be it: the one that won the dimension, or an override this canvas stated that no compilation has yet drawn. */
  holder: { profile: string; scopes: string[]; via: "winner" | "override" } | null;
  /** The value the configuration states on the holder now. */
  current: string | null;
  /** The other targets the holder applies to, where an edit in place would change them too. */
  shared: LandingTarget[];
}

export interface PlaceMenu {
  place: Place;
  target: LandingTarget;
  entries: MenuEntry[];
  /** What to say of the entries the profile does not state, such as a data graph beside a template. */
  notes: string[];
}

const priorityOf = (cfg: Graph, scope: string): number => Number(cfg.value(scope, DAL("priority")) ?? 0) || 0;
const scopesOfProfile = (cfg: Graph, profile: string): string[] => cfg.objects(profile, DAL("appliesTo")).map((t) => t.value);

/** The highest priority among the scopes a profile applies through. */
export function topPriority(cfg: Graph, profile: string, through: string[] = []): number {
  const all = [...new Set([...scopesOfProfile(cfg, profile), ...through])];
  return all.length === 0 ? 0 : Math.max(...all.map((s) => priorityOf(cfg, s)));
}

/**
 * An override this canvas stated for the target that no compilation has drawn: a profile of the dimension's class applied through a class scope of the target's class whose
 * priority is above the shared profile's. It is looked up so that a second edit before a compilation changes it and never states another at the same priority, which the
 * compiler refuses as a tie.
 */
export function existingOverride(cfg: Graph, t: LandingTarget, dimension: DimensionSpec, shared: string, through: string[]): string | undefined {
  const above = topPriority(cfg, shared, through);
  return cfg
    .ofType(dimension.profileClass)
    .map((p) => p.value)
    .filter((p) => p !== shared && scopesOfProfile(cfg, p).some((s) => cfg.types(s).includes(DAL("ClassScope")) && cfg.value(s, DAL("targetClass")) === t.class && priorityOf(cfg, s) > above))
    .sort()[0];
}

/** The targets other than this one that the profile resolved for, as the profile lens lists them. */
export function sharedWith(doc: LandingPlaces, t: LandingTarget, profile: string): LandingTarget[] {
  return doc.targets.filter((o) => o.id !== t.id && o.profiles.includes(profile));
}

function holderOf(cfg: Graph, doc: LandingPlaces, t: LandingTarget, dimension: DimensionSpec): { holder: MenuEntry["holder"]; shared: LandingTarget[] } {
  const d = winner(t, dimension.name);
  const won = d?.wonBy[0];
  if (!d || won === undefined) return { holder: null, shared: [] };
  const shared = sharedWith(doc, t, won);
  if (shared.length > 0) {
    const override = existingOverride(cfg, t, dimension, won, d.wonThrough);
    if (override) return { holder: { profile: override, scopes: scopesOfProfile(cfg, override), via: "override" }, shared: [] };
  }
  return { holder: { profile: won, scopes: d.wonThrough, via: "winner" }, shared };
}

/** The menu of a place: the entries its kind offers, each with the profile that holds it and the targets that share the profile. None where the kind has no menu. */
export function menuOf(doc: LandingPlaces, t: LandingTarget, place: Place, cfg: Graph, vocab: Vocabulary): PlaceMenu | undefined {
  const ids = MENU[place.kind];
  if (!ids) return undefined;
  const notes: string[] = [];
  let shown = ids;
  if (place.kind === "data-graph") {
    // The graph or the template, whichever the profile that won the boundary states, and a named-graph boundary's template where it states neither.
    const holder = holderOf(cfg, doc, t, DIMENSIONS.aggregateBoundary).holder;
    const states = (p: string) => holder !== null && cfg.objects(holder.profile, p).length > 0;
    const strategy = winner(t, "aggregateBoundary")?.value;
    const template = states(DAL("graphIriTemplate")) || (!states(DAL("dataGraph")) && strategy === "NamedGraphBoundary");
    shown = [template ? "graphIriTemplate" : "dataGraph"];
  }
  const entries = shown.map((id): MenuEntry => {
    const entry = entryOf(vocab, id);
    const { holder, shared } = holderOf(cfg, doc, t, entry.dimension);
    return { entry, holder, current: holder ? cfg.value(holder.profile, entry.property) ?? null : null, shared };
  });
  for (const e of entries) if (!e.holder) notes.push(`${e.entry.dimension.title} comes from the compiler's baseline default, so no profile states ${e.entry.title.toLowerCase()}. State a profile in the node list to change it.`);
  return { place, target: t, entries, notes };
}

// --- the gestures of a menu --------------------------------------------------------------------------------------------------------

/**
 * Where a value was set, so that the canvas can show it before a compilation, read from the configuration for that element alone. `before` is what the configuration stated
 * on the profile before the edit.
 */
export interface Touch {
  /** The id of the element of the drawing the edit was made from. */
  element: string;
  title: string;
  profile: string | null;
  property: string | null;
  before: string | null;
  /** For a key claim, the constraint, which is read instead of a property. */
  constraint?: string;
}

export interface Gesture {
  graph: Graph;
  /** Why nothing was written, where nothing was. The graph is then the one the gesture was given. */
  refused?: string;
  touch?: Touch;
  /** The profile and the class scope an override stated, and the priority it gave the scope. */
  override?: { profile: string; scope: string; priority: number };
}

const refuse = (graph: Graph, why: string): Gesture => ({ graph, refused: why });

export type Where = "in-place" | "override";

export interface Context {
  doc: LandingPlaces;
  target: LandingTarget;
  place: Place;
  /** The baseline's namespace, where a node is minted. */
  namespace: string;
  vocab: Vocabulary;
}

const kindOfType = (type: string): Kind => KINDS.find((k) => k.type === type) ?? { type, part: "persistence", title: localName(type), plural: localName(type), creatable: false };

/**
 * Changes one value of a place's menu. Where the profile that holds it applies to other targets too, `where` says whether to change it in place, for every target it applies to, or
 * to override it for this target alone, and a call without it is refused, naming the targets. An override states a new profile with the one value, applied through a class
 * scope for this target whose priority is one above the highest among the scopes the shared profile applied through, both minted as the form mints. Where the profile
 * applies to this target alone, the edit is made in place without asking. A compilation draws the new value, and until then the canvas shows it marked.
 */
export function setEntry(g: Graph, ctx: Context, id: string, value: string | null, where?: Where): Gesture {
  const menu = menuOf(ctx.doc, ctx.target, ctx.place, g, ctx.vocab);
  const item = menu?.entries.find((e) => e.entry.id === id);
  if (!menu || !item) return refuse(g, "This place has no such entry in its menu.");
  const { entry } = item;
  const why = refusalOf(entry, value);
  if (why) return refuse(g, why);
  if (!item.holder) return refuse(g, `No profile states ${entry.title.toLowerCase()}. The compiler's baseline default decided it.`);
  const field = ctx.vocab.field(entry.property, entry.dimension.profileClass);
  const values = value === null || value === "" ? [] : [value];
  const before = g.value(item.holder.profile, entry.property) ?? null;
  const touch = (profile: string, was: string | null): Touch => ({ element: placeId(ctx.place), title: entry.title, profile, property: entry.property, before: was });
  if (item.shared.length === 0) return { graph: setValues(g, item.holder.profile, field, values), touch: touch(item.holder.profile, before) };
  if (where === undefined) return refuse(g, `${localName(item.holder.profile)} applies to ${item.shared.map(targetLabel).join(", ")} too. Choose whether to change it for every target it applies to, or to override it for ${targetLabel(ctx.target)} alone.`);
  if (where === "in-place") return { graph: setValues(g, item.holder.profile, field, values), touch: touch(item.holder.profile, before) };
  return override(g, ctx, item, entry, values);
}

/** The override of a shared profile for the target of the menu. */
function override(g: Graph, ctx: Context, item: MenuEntry, entry: Entry, values: string[]): Gesture {
  const shared = item.holder!.profile;
  const dimension = entry.dimension;
  const name = targetLabel(ctx.target);
  const priority = topPriority(g, shared, item.holder!.scopes) + 1;
  const scopeMade = create(g, kindOfType(DAL("ClassScope")), `${name} ${dimension.title.toLowerCase()} override scope`, ctx.namespace, ctx.target.class);
  const profileMade = create(scopeMade.graph, kindOfType(dimension.profileClass), `${name} ${dimension.title.toLowerCase()} override`, ctx.namespace);
  const profile = profileMade.iri;
  const scope = scopeMade.iri;
  // The compiler reads the properties of a dimension from the node that wins it, so the override states the shared profile's own, with the one value changed.
  const graph = profileMade.graph.edit((e) => {
    e.set(scope, DAL("priority"), typed(String(priority), XSD("integer")));
    e.add(profile, DAL("appliesTo"), iri(scope));
    for (const p of [dimension.value, ...dimension.extras]) {
      if (p === entry.property) continue;
      for (const o of g.objects(shared, p)) e.add(profile, p, o);
    }
  });
  const field = ctx.vocab.field(entry.property, dimension.profileClass);
  const written = setValues(graph, profile, field, values);
  return { graph: written, override: { profile, scope, priority }, touch: { element: placeId(ctx.place), title: entry.title, profile, property: entry.property, before: g.value(shared, entry.property) ?? null } };
}

// --- key claims --------------------------------------------------------------------------------------------------------------------

/** The properties of the target's root a key may use: those of its boundary shape, and where the profile names none, those the baseline declares for its class. */
export function rootProperties(baseline: Baseline, t: LandingTarget): Option[] {
  const shape = t.aggregate.rootShape;
  const listed = shape
    ? baseline.graph.objects(shape, SH("property")).map((p) => baseline.graph.object(p, SH("path"))).filter((p): p is NonNullable<typeof p> => p !== undefined && p.termType === "NamedNode").map((p) => p.value)
    : baseline.propertiesOf(t.aggregate.rootClass).map((p) => p.iri);
  return [...new Set(listed)].map((p) => ({ iri: p, label: baseline.label(p), comment: baseline.properties.get(p)?.comment ?? "" })).sort((a, b) => a.label.localeCompare(b.label) || a.iri.localeCompare(b.iri));
}

export interface KeyOptions {
  properties: Option[];
  pipelines: Option[];
  violations: Option[];
  levels: Option[];
}

/** What a key claim may take. The closed choices are the shapes', and a merge is not offered, since the shapes refuse it without a merge relation. */
export function keyOptions(baseline: Baseline, vocab: Vocabulary, t: LandingTarget, constraint?: { mergeRelation?: boolean }): KeyOptions {
  const field = (p: string) => vocab.field(DAL(p), DAL("UniquenessConstraint")).options;
  return {
    properties: rootProperties(baseline, t),
    pipelines: field("normalizePipeline"),
    violations: field("onViolation").filter((o) => o.iri !== DAL("Merge") || constraint?.mergeRelation === true),
    levels: field("minEnforcementLevel"),
  };
}

/** What a new key claim states for the parts its author does not pick. The shapes give no default for a pipeline or a level, so the first caseless pipeline of the README and the level both samples use. */
export const KEY_DEFAULTS = { normalizePipeline: DAL("NfkcTrimCasefold"), onViolation: DAL("Reject"), minEnforcementLevel: DAL("Transactional") } as const;

export interface KeyClaim {
  keyProperties: string[];
  scopeProperty?: string;
  normalizePipeline?: string;
  onViolation?: string;
  minEnforcementLevel?: string;
}

const CONSTRAINT = DAL("UniquenessConstraint");

/** How a term is named in a sentence: by the baseline's label where the baseline declares it, and by the vocabulary's otherwise. */
export const labelOf = (baseline: Baseline, vocab: Vocabulary) => (iri: string): string => (baseline.declares(iri) ? baseline.label(iri) : vocab.label(iri));

/** The key claim as a sentence for the pending mark and the menu. */
export function describeClaim(g: Graph, constraint: string, label: (iri: string) => string): string | null {
  if (!g.types(constraint).includes(CONSTRAINT)) return null;
  const head = g.object(constraint, DAL("keyProperty"));
  const key = (head ? g.list(head) ?? [] : []).map((t) => label(t.value));
  const scope = g.value(constraint, DAL("scopeProperty"));
  const part = (p: string, words: string) => {
    const v = g.value(constraint, DAL(p));
    return v ? `, ${words} ${label(v)}` : "";
  };
  return `${g.value(constraint, DAL("constraintId")) ?? localName(constraint)}: key ${key.join(", ") || "none"}${scope ? `, scoped by ${label(scope)}` : ""}${part("normalizePipeline", "normalised by")}${part("onViolation", "on violation")}${part("minEnforcementLevel", "at least")}`;
}

function checkClaim(ctx: { baseline: Baseline; vocab: Vocabulary; target: LandingTarget }, claim: Partial<KeyClaim>, mergeRelation = false): string | undefined {
  const options = keyOptions(ctx.baseline, ctx.vocab, ctx.target, { mergeRelation });
  const within = (choices: Option[], v: string | undefined, what: string) => (v === undefined || choices.some((o) => o.iri === v) ? undefined : `${localName(v)} is not one of the values the shapes allow for ${what}.`);
  if (claim.keyProperties !== undefined) {
    if (claim.keyProperties.length === 0) return "A key claim needs at least one key property.";
    if (new Set(claim.keyProperties).size !== claim.keyProperties.length) return "A key property is named twice.";
    const bad = claim.keyProperties.find((p) => !options.properties.some((o) => o.iri === p));
    if (bad) return `${localName(bad)} is not a property of ${localName(ctx.target.aggregate.rootClass)} in its boundary, so the shapes refuse it as a key.`;
  }
  if (claim.scopeProperty !== undefined && !options.properties.some((o) => o.iri === claim.scopeProperty)) return `${localName(claim.scopeProperty)} is not a property of ${localName(ctx.target.aggregate.rootClass)} in its boundary, so it cannot scope a key.`;
  return within(options.pipelines, claim.normalizePipeline, "the normalisation") ?? within(options.violations, claim.onViolation, "what a violation does") ?? within(options.levels, claim.minEnforcementLevel, "the enforcement level");
}

export interface KeyContext {
  doc: LandingPlaces;
  target: LandingTarget;
  namespace: string;
  vocab: Vocabulary;
  baseline: Baseline;
  /** The id of the element the gesture is made from, which is the root for a new claim and the key claim place for a change. */
  element: string;
}

const idsOf = (g: Graph) => new Set(g.ofType(CONSTRAINT).map((c) => g.value(c.value, DAL("constraintId"))));

/**
 * Adds a key claim on the root. It is a `dal:UniquenessConstraint` made as the form makes one, applying through the target's class scope, with its key properties and scope property picked from the
 * root's properties, and the parts that are left out given their defaults. The key properties, the scope property and each closed choice are checked against what the menu offers.
 */
export function addKeyClaim(g: Graph, ctx: KeyContext, claim: KeyClaim): Gesture {
  const full = { ...KEY_DEFAULTS, ...Object.fromEntries(Object.entries(claim).filter(([, v]) => v !== undefined)) } as KeyClaim & typeof KEY_DEFAULTS;
  const why = checkClaim(ctx, full);
  if (why) return refuse(g, why);
  const label = (p: string) => ctx.baseline.label(p);
  const name = `${localName(ctx.target.aggregate.rootClass)} ${full.keyProperties.map(label).join(" ")} unique`;
  const made = create(g, kindOfType(CONSTRAINT), name, ctx.namespace, ctx.target.aggregate.rootClass);
  // The form keys a name by `keyOf`, and two constraints never share an identifier, which every claim IRI and operation name carries.
  const taken = idsOf(g);
  let id = keyOf(name);
  for (let n = 2; taken.has(id); n++) id = `${keyOf(name)}-${n}`;
  const field = (p: string) => ctx.vocab.field(DAL(p), CONSTRAINT);
  let graph = setValues(made.graph, made.iri, field("constraintId"), [id]);
  graph = setValues(graph, made.iri, field("keyProperty"), full.keyProperties);
  if (full.scopeProperty) graph = setValues(graph, made.iri, field("scopeProperty"), [full.scopeProperty]);
  graph = setValues(graph, made.iri, field("normalizePipeline"), [full.normalizePipeline]);
  graph = setValues(graph, made.iri, field("onViolation"), [full.onViolation]);
  graph = setValues(graph, made.iri, field("minEnforcementLevel"), [full.minEnforcementLevel]);
  return { graph, touch: { element: ctx.element, title: "Key claim", profile: null, property: null, before: null, constraint: made.iri } };
}

/** Changes the parts of a key claim given, each as the form's field for it does. A part the shapes refuse for it, or a key the boundary does not hold, changes nothing. */
export function changeKeyClaim(g: Graph, ctx: KeyContext, constraint: string, change: Partial<KeyClaim>): Gesture {
  if (!g.types(constraint).includes(CONSTRAINT)) return refuse(g, "That key claim is not in the configuration any more.");
  const why = checkClaim(ctx, change, g.objects(constraint, DAL("mergeRelation")).length > 0);
  if (why) return refuse(g, why);
  const field = (p: string) => ctx.vocab.field(DAL(p), CONSTRAINT);
  const before = describeClaim(g, constraint, labelOf(ctx.baseline, ctx.vocab));
  let graph = g;
  if (change.keyProperties !== undefined) graph = setValues(graph, constraint, field("keyProperty"), change.keyProperties);
  if ("scopeProperty" in change) graph = setValues(graph, constraint, field("scopeProperty"), change.scopeProperty ? [change.scopeProperty] : []);
  for (const p of ["normalizePipeline", "onViolation", "minEnforcementLevel"] as const) if (change[p] !== undefined) graph = setValues(graph, constraint, field(p), [change[p]!]);
  return { graph, touch: { element: ctx.element, title: "Key claim", profile: null, property: null, before, constraint } };
}

/** The identity profiles that claim the constraint or derive an identifier from it, which a removal would leave without its key. */
export function claimedBy(g: Graph, constraint: string): string[] {
  return [...new Set([DAL("claimsConstraint"), DAL("keyConstraint")].flatMap((p) => g.subjects(p, constraint).map((s) => s.value)))].sort();
}

/** Removes a key claim as the form's Delete does, and is refused where an identity profile claims it. */
export function removeKeyClaim(g: Graph, ctx: Pick<KeyContext, "element" | "baseline" | "vocab">, constraint: string): Gesture {
  if (!g.types(constraint).includes(CONSTRAINT)) return refuse(g, "That key claim is not in the configuration any more.");
  const claimed = claimedBy(g, constraint);
  if (claimed.length > 0) {
    return refuse(g, `${claimed.map((c) => nameOf(g, c)).join(" and ")} claims ${nameOf(g, constraint)} (dal:claimsConstraint), so the identifiers it mints come from the claim. Change the identity profile first.`);
  }
  const before = describeClaim(g, constraint, labelOf(ctx.baseline, ctx.vocab));
  return { graph: g.edit((e) => e.remove(constraint)), touch: { element: ctx.element, title: "Key claim", profile: null, property: null, before, constraint } };
}

// --- what is not yet compiled ------------------------------------------------------------------------------------------------------

export interface Pending {
  element: string;
  /** For example `Receipt model: No receipt`, or `Key claim removed`. */
  text: string;
}

/**
 * What the configuration states now for each element an edit was made from, where it differs from what it stated before. Each is read from the configuration for that element alone,
 * from the profile the edit wrote or the constraint it touched. Nothing is resolved, so a value that loses on precedence is marked until a compilation draws what the compiler says.
 */
export function pendingOf(touches: readonly Touch[], cfg: Graph, vocab: Vocabulary, label: (iri: string) => string): Pending[] {
  const out: Pending[] = [];
  for (const t of touches) {
    if (t.constraint !== undefined) {
      const now = describeClaim(cfg, t.constraint, label);
      if (now === t.before) continue;
      out.push({ element: t.element, text: now === null ? `Key claim removed${t.before ? `: ${t.before}` : ""}` : `Key claim ${t.before === null ? "added" : "changed"}, ${now}` });
      continue;
    }
    if (!t.profile || !t.property) continue;
    const now = cfg.value(t.profile, t.property) ?? null;
    if (now === t.before) continue;
    const shown = now === null ? "not set" : vocab.graph.has(now) ? vocab.label(now) : now;
    out.push({ element: t.element, text: `${t.title}: ${shown}` });
  }
  return out;
}

