// SPDX-License-Identifier: MPL-2.0
// The mapping view's model: each MORK mapping scheme of the mapping part, its mappings as the tree their
// mork:compositeBroaderMapping and mork:compositeNarrowerMapping links make, the source concepts they read, the terms each
// writes and its latest review. It is read only, and lays the tree out the same way every time, one row per mapping in
// depth-first order.

import { Graph, LABEL, MORK, SH, SKOS, TYPE, XSD, blankNode, compact, iri, literal, typed, localName, namespaceOf, type Term } from "@lattice/authoring-domain";
import { mint } from "./editors";

export interface Targets {
  tbox: string[];
  rbox: string[];
  inverse: string[];
  abox: string[];
}

export interface Review {
  /** Accepted, Corrected, Rejected or Deferred. */
  decision: string;
  note?: string;
  correctedBy?: string;
  reviewer?: string;
  at?: string;
}

export interface MappingNode {
  iri: string;
  label: string;
  /** Datum, DataMapping or another MORK class, by its local name. */
  kind: string;
  parent?: string;
  template?: string;
  /** What it maps for: a source concept, an entity or a value. */
  source?: string;
  /** The path it reads, its inline value or the name it mints, as written. */
  reads?: string;
  guard?: string;
  targets: Targets;
  /** Whether another mapping names it as its template, or it is a member of a template library. */
  isTemplate: boolean;
  /** What a template says of itself, as skos annotations (SVA-Q77), which a card for it is built from. */
  definition?: string;
  scopeNote?: string;
  examples: string[];
  /** The template children it states itself to stand for with mork:templateBinding, and its mork:mappingIndex. The editor writes bindings alone (SVA-Q90). */
  binding: string[];
  index?: number;
  /** A child of a template that states no path, which every instantiation gives (SVA-Q88). */
  slot: boolean;
  review?: Review;
  /** The proposal run that generated it, where one did. */
  generatedBy?: string;
  depth: number;
  row: number;
}

export interface SourceConcept {
  iri: string;
  label: string;
  path?: string;
  representedAs: string[];
}

/** What a proposal run cost, as far as its provider counted. */
export interface RunCost {
  iri: string;
  model?: string;
  inputTokens?: number;
  outputTokens?: number;
  totalTokens?: number;
  seconds?: number;
}

/** A prefix a scheme or a library declares with sh:declare, which the paths of its mappings are read with. */
export interface Prefix {
  prefix: string;
  namespace: string;
}

export interface Scheme {
  iri: string;
  label: string;
  run?: RunCost;
  labelled: boolean;
  mappings: MappingNode[];
  sources: SourceConcept[];
  /** A template library (mork:MappingLibrary), whose mappings are all templates. Never one of `schemesOf`'s (SVA-Q87). */
  library: boolean;
  /** The libraries it names with mork:readsLibrary. */
  reads: string[];
  prefixes: Prefix[];
}

const label = (g: Graph, node: string) => g.value(node, LABEL) ?? g.value(node, SKOS("prefLabel")) ?? localName(node);
const LIBRARY = MORK("MappingLibrary");
const NARROWER = MORK("compositeNarrowerMapping");
const BROADER = MORK("compositeBroaderMapping");
const TEMPLATE = MORK("templateMapping");
const BINDING = MORK("templateBinding");
const INDEX = MORK("mappingIndex");

/** The members of a skos:OrderedCollection in order, from its skos:memberList, as mork_rdf reads them. */
function membersOf(g: Graph, collection: Term | string): Term[] {
  const heads = g.objects(collection, SKOS("memberList")).sort((a, b) => (a.value < b.value ? -1 : a.value > b.value ? 1 : 0));
  return heads.length ? (g.list(heads[0]) ?? []) : [];
}
const isCollection = (g: Graph, node: Term | string) => g.types(node).includes(SKOS("OrderedCollection"));

/** The children of a mapping in order, where they are given as one skos:OrderedCollection and nothing else (MORK's README section 5.5, the second way), and undefined where they are not. */
function orderedChildren(g: Graph, node: string): string[] | undefined {
  const objects = g.objects(node, NARROWER);
  const collections = objects.filter((o) => isCollection(g, o));
  if (collections.length !== 1 || objects.length !== 1) return undefined;
  return membersOf(g, collections[0]).filter((m) => m.termType === "NamedNode").map((m) => m.value);
}

const indexOf = (g: Graph, node: string): number | undefined => {
  const v = g.object(node, INDEX);
  return v && v.termType === "Literal" && /^[+-]?\d+$/.test(v.value) ? Number(v.value) : undefined;
};

/** The children of a mapping as the compile reads them: its narrower links, the members of its collection of children, and the mappings that name it as their broader mapping, applicative or lookup parent. */
export function childrenOf(g: Graph, node: string): string[] {
  const out = new Set<string>();
  const add = (t: Term) => t.termType === "NamedNode" && out.add(t.value);
  for (const o of g.objects(node, NARROWER)) isCollection(g, o) ? membersOf(g, o).forEach(add) : add(o);
  for (const p of [BROADER, MORK("broaderApplicative")]) g.subjects(p, node).forEach(add);
  g.objects(node, MORK("referenceDataMapping")).forEach(add);
  return [...out].sort();
}
const PROV = "http://www.w3.org/ns/prov#";

/** Each reviewed mapping's latest review, by its time. */
function reviewsOf(g: Graph): Map<string, Review> {
  const latest = new Map<string, Review>();
  for (const r of g.subjects(TYPE, MORK("MappingReview"))) {
    const of = g.value(r, MORK("reviewOf"));
    const decision = g.value(r, MORK("reviewDecision"));
    if (!of || !decision) continue;
    const review = { decision: localName(decision), note: g.value(r, MORK("reviewNote")), correctedBy: g.value(r, MORK("correctedBy")), reviewer: g.value(r, PROV + "wasAssociatedWith"), at: g.value(r, PROV + "endedAtTime") };
    if ((latest.get(of)?.at ?? "") <= (review.at ?? "")) latest.set(of, review);
  }
  return latest;
}
const iris = (terms: Term[]) => terms.filter((t) => t.termType === "NamedNode").map((t) => t.value).sort();

/** Every mapping scheme of the graph. A template library is never one, even where it is also typed as a scheme (SVA-Q87). */
export function schemesOf(g: Graph): Scheme[] {
  return readAll(g, false);
}

/** Every template library of the graph, read the same way as a scheme, each of its mappings a template. */
export function librariesOf(g: Graph): Scheme[] {
  return readAll(g, true);
}

/** The prefixes a scheme or a library declares. */
export function prefixesOf(g: Graph, owner: string): Prefix[] {
  return g
    .objects(owner, SH("declare"))
    .map((d) => ({ prefix: g.value(d, SH("prefix")) ?? "", namespace: g.value(d, SH("namespace")) ?? "" }))
    .filter((p) => p.prefix !== "")
    .sort((a, b) => a.prefix.localeCompare(b.prefix));
}

const statesValue = (g: Graph, m: string) =>
  [MORK("dataRef"), MORK("dataInline"), MORK("dataMember"), MORK("exactABoxMatch"), MORK("broadABoxCategoryMatch"), MORK("valueExpression"), MORK("memberRef"), MORK("joinsOn")].some((p) => g.objects(m, p).length > 0);

/** Whether a mapping states no path, so a template's child of it is for each instantiation to give. A child that writes a property and reads nothing, or that states nothing at all, is one. A child that only makes or names a class is not, since the compile asks nothing of it (mork_rdf's NoValue). */
export function statesNoPath(g: Graph, m: string): boolean {
  if (statesValue(g, m)) return false;
  const writesProperty = [MORK("exactRBoxMatch"), MORK("inverseRBoxMatch"), MORK("broadRBoxCategoryMatch")].some((p) => g.objects(m, p).length > 0);
  const writesClass = [MORK("exactTBoxMatch"), MORK("broadTBoxCategoryMatch")].some((p) => g.objects(m, p).length > 0);
  return writesProperty || !writesClass;
}

function readAll(g: Graph, library: boolean): Scheme[] {
  const sources = [...g.ofType(MORK("DataConcept")), ...g.ofType(MORK("Entity"))].map((s) => ({
    iri: s.value,
    label: label(g, s.value),
    path: g.value(s, MORK("path")),
    representedAs: iris(g.objects(s, MORK("representedAs"))),
  }));
  const reviews = reviewsOf(g);
  // The collections that give a mapping's children, so a child given by position has its parent.
  const collected = new Map<string, string>();
  for (const q of g.quads(null, NARROWER)) {
    if (q.subject.termType === "NamedNode" && isCollection(g, q.object)) for (const m of membersOf(g, q.object)) if (m.termType === "NamedNode") collected.set(m.value, q.subject.value);
  }
  return g.ofType(library ? LIBRARY : MORK("MappingScheme")).filter((s) => library || !g.types(s).includes(LIBRARY)).map((scheme): Scheme => {
    const members = g.subjects(MORK("mappingScheme"), scheme).filter((m) => m.termType === "NamedNode").map((m) => m.value);
    const templates = new Set(members.flatMap((m) => g.objects(m, TEMPLATE).map((t) => t.value)));
    const read = (m: string): MappingNode => {
      const inline = g.object(m, MORK("dataInline"));
      return {
        iri: m,
        label: label(g, m),
        kind: localName(g.types(m).find((t) => t.startsWith(MORK(""))) ?? MORK("Mapping")),
        parent: g.value(m, BROADER) ?? g.subjects(NARROWER, m).find((p) => p.termType === "NamedNode")?.value ?? collected.get(m),
        template: g.value(m, TEMPLATE),
        source: g.value(m, MORK("mappingFor")),
        reads: g.value(m, MORK("dataRef")) ?? (inline ? `= ${inline.value}` : undefined) ?? g.value(m, MORK("conceptName")) ?? g.value(m, MORK("conceptNameTemplate")),
        guard: g.value(m, MORK("appliesWhen")),
        targets: {
          tbox: iris(g.objects(m, MORK("exactTBoxMatch"))),
          rbox: iris(g.objects(m, MORK("exactRBoxMatch"))),
          inverse: iris(g.objects(m, MORK("inverseRBoxMatch"))),
          abox: iris(g.objects(m, MORK("exactABoxMatch"))),
        },
        isTemplate: library || templates.has(m),
        definition: g.value(m, SKOS("definition")),
        scopeNote: g.value(m, SKOS("scopeNote")),
        examples: g.objects(m, SKOS("example")).map((e) => e.value).sort(),
        binding: iris(g.objects(m, BINDING)),
        index: indexOf(g, m),
        slot: false,
        review: reviews.get(m),
        generatedBy: g.value(m, PROV + "wasGeneratedBy"),
        depth: 0,
        row: 0,
      };
    };
    const nodes = new Map(members.map((m) => [m, read(m)]));
    // A child of a template that states no path is a slot, for each instantiation to give.
    for (const n of nodes.values()) n.slot = !!n.parent && !!nodes.get(n.parent)?.isTemplate && statesNoPath(g, n.iri);
    const children = new Map<string, MappingNode[]>();
    for (const n of nodes.values()) if (n.parent && nodes.has(n.parent)) children.set(n.parent, [...(children.get(n.parent) ?? []), n]);
    const byLabel = (a: MappingNode, b: MappingNode) => a.label.localeCompare(b.label) || a.iri.localeCompare(b.iri);
    // Roots are the mappings with no parent in the scheme, templates after the rest.
    const roots = [...nodes.values()].filter((n) => !n.parent || !nodes.has(n.parent)).sort((a, b) => Number(a.isTemplate) - Number(b.isTemplate) || byLabel(a, b));
    const ordered: MappingNode[] = [];
    const seen = new Set<string>();
    const visit = (n: MappingNode, depth: number) => {
      if (seen.has(n.iri)) return;
      seen.add(n.iri);
      ordered.push({ ...n, depth, row: ordered.length });
      for (const c of (children.get(n.iri) ?? []).sort(byLabel)) visit(c, depth + 1);
    };
    roots.forEach((r) => visit(r, 0));
    // A cycle of parents has no root, and its mappings are listed after the rest, at depth 0.
    [...nodes.values()].sort(byLabel).forEach((n) => visit(n, 0));
    // A proposal's scheme is unlabelled, and is named by the run that generated its mappings.
    const run = members.map((m) => g.value(m, PROV + "wasGeneratedBy")).find(Boolean);
    const given = g.value(scheme, LABEL) ?? g.value(scheme, SKOS("prefLabel"));
    const name = given ?? (run ? `${localName(scheme.value)}, proposed in ${run.split(/[:/#]/).pop()}` : localName(scheme.value));
    const used = new Set(ordered.map((n) => n.source));
    return {
      iri: scheme.value, label: name, labelled: given !== undefined, run: run ? costOf(g, run) : undefined, mappings: ordered, sources: sources.filter((s) => used.has(s.iri)),
      library, reads: iris(g.objects(scheme, MORK("readsLibrary"))), prefixes: prefixesOf(g, scheme.value),
    };
  })
    // A labelled scheme, such as a hand-made pack, before the proposals.
    .sort((a, b) => Number(b.labelled) - Number(a.labelled) || a.label.localeCompare(b.label));
}

/** What a scheme holds, counted from its mappings: how many, how many are templates, the latest decision of each reviewed
 * mapping by decision, and how many a proposal generated that no review has decided yet. Only decisions that occur are keys. */
export interface SchemeSummary {
  mappings: number;
  templates: number;
  reviews: Record<string, number>;
  toReview: number;
}

export function schemeSummary(scheme: Pick<Scheme, "mappings">): SchemeSummary {
  const reviews: Record<string, number> = {};
  let templates = 0;
  let toReview = 0;
  for (const m of scheme.mappings) {
    if (m.isTemplate) templates++;
    if (m.review) reviews[m.review.decision] = (reviews[m.review.decision] ?? 0) + 1;
    else if (m.generatedBy) toReview++;
  }
  return { mappings: scheme.mappings.length, templates, reviews, toReview };
}

function costOf(g: Graph, run: string): RunCost {
  const n = (p: string) => (g.value(run, p) === undefined ? undefined : Number(g.value(run, p)));
  const start = g.value(run, PROV + "startedAtTime");
  const end = g.value(run, PROV + "endedAtTime");
  return {
    iri: run,
    model: g.value(run, MORK("proposerModel")),
    inputTokens: n(MORK("inputTokens")),
    outputTokens: n(MORK("outputTokens")),
    totalTokens: n(MORK("totalTokens")),
    seconds: start && end ? Math.round((Date.parse(end) - Date.parse(start)) / 1000) : undefined,
  };
}

/** A review of one mapping, made in the studio: its decision, note and the mapping that corrects it, by the author, now. */
export function reviewGraph(mapping: string, decision: "Accepted" | "Corrected" | "Rejected" | "Deferred", note: string, at: string, n: number, correctedBy?: string): Graph {
  const review = `${mapping}/review/${n}`;
  return Graph.empty().edit((e) => {
    e.add(review, TYPE, iri(MORK("MappingReview")));
    e.add(review, TYPE, iri(PROV + "Activity"));
    e.add(review, MORK("reviewOf"), iri(mapping));
    e.add(review, MORK("reviewDecision"), iri(MORK(decision)));
    e.add(review, PROV + "wasAssociatedWith", iri("urn:lattice:studio:author"));
    e.add(review, PROV + "endedAtTime", typed(at, "http://www.w3.org/2001/XMLSchema#dateTime"));
    if (note.trim()) e.add(review, MORK("reviewNote"), literal(note.trim()));
    if (correctedBy) e.add(review, MORK("correctedBy"), iri(correctedBy));
  });
}

/** The mappings beneath `node` by their parent links, either way the links are written. */
export function descendants(g: Graph, node: string): Set<string> {
  const out = new Set<string>();
  const stack = [node];
  while (stack.length) {
    const n = stack.pop()!;
    const children = [...g.subjects(MORK("compositeBroaderMapping"), n), ...g.objects(n, MORK("compositeNarrowerMapping"))].map((t) => t.value);
    for (const c of children) if (!out.has(c)) out.add(c), stack.push(c);
  }
  return out;
}

/** `parent` made `child`'s one parent, as a broader link, or undefined where it would make a cycle. */
export function setParent(g: Graph, child: string, parent: string): Graph | undefined {
  if (child === parent || descendants(g, child).has(parent)) return undefined;
  return g.edit((e) => {
    for (const q of g.quads(null, MORK("compositeNarrowerMapping"), child)) e.store.removeQuad(q);
    e.setAll(child, MORK("compositeBroaderMapping"), [iri(parent)]);
  });
}

/** What a mapping maps for, a source concept. */
export function setSource(g: Graph, mapping: string, concept: string): Graph {
  return g.edit((e) => e.setAll(mapping, MORK("mappingFor"), [iri(concept)]));
}

/** A mapping's parent, template or source link removed. */
export function unlink(g: Graph, link: "parent" | "template" | "source", mapping: string): Graph {
  return g.edit((e) => {
    if (link === "parent") {
      for (const q of g.quads(null, MORK("compositeNarrowerMapping"), mapping)) e.store.removeQuad(q);
      e.setAll(mapping, MORK("compositeBroaderMapping"), []);
    } else {
      e.setAll(mapping, MORK(link === "template" ? "templateMapping" : "mappingFor"), []);
    }
  });
}

// --- Template libraries (SVA-M2d) ---------------------------------------------------------------------------------------------

/** A dependency the workspace follows or pins, which holds libraries. A followed lineage is read under the lineage's IRI, and a pinned version under its own. */
export interface Dependency {
  /** The IRI the workspace names. */
  iri: string;
  /** The version read, where it is known. */
  version?: string;
  pinned: boolean;
}

/** A library as the list shows it: one of the mapping part, edited there, or one a dependency holds, read only. */
export interface Listed {
  scheme: Scheme;
  from?: Dependency;
}

const VERSION = /\/rev\/([^/]+)$/;
/** The revision of a version IRI, as the list shows it. */
export const revisionOf = (version: string): string => version.match(VERSION)?.[1] ?? localName(version);

/** The libraries of the mapping part, then of each dependency by the IRI the workspace names, in that order. A library of a dependency is read only. */
export function listLibraries(part: Graph, dependencies: Record<string, Graph>, versions: Record<string, string> = {}): Listed[] {
  return [
    ...librariesOf(part).map((scheme): Listed => ({ scheme })),
    ...Object.keys(dependencies).sort().flatMap((d) => {
      const from: Dependency = { iri: d, version: versions[d] ?? (VERSION.test(d) ? d : undefined), pinned: VERSION.test(d) };
      return librariesOf(dependencies[d]).map((scheme): Listed => ({ scheme, from }));
    }),
  ];
}

/** One way an instantiation's child stands for a template's child (MORK's README section 5.5). */
export interface Filler {
  node: string;
  by: "binding" | "position" | "index";
}

/** A child of an instantiation's template that states no path, and the children of the instantiation that stand for it. Empty, it gives nothing and the compile says so (`TemplateChildNotBound`). */
export interface Slot {
  child: string;
  label: string;
  definition?: string;
  filledBy: Filler[];
}

const named = (ts: Term[]) => ts.filter((t) => t.termType === "NamedNode").map((t) => t.value);

/** Which child of `instance` stands for which child of `template`, in the three ways of MORK's README section 5.5 and in their order of precedence, as `mork_rdf` correlates them: a binding, then the position in a collection each gives its children as, then the same index. A child takes part in at most one correlation of the weaker ways. */
export function correlate(g: Graph, instance: string, template: string, own: string[], offered: string[]): Map<string, Filler & { to: string }> {
  const ownSet = new Set(own);
  const offeredSet = new Set(offered);
  const pairs = new Map<string, Filler & { to: string }>();
  for (const child of [...own].sort()) {
    const target = named(g.objects(child, BINDING)).sort().find((t) => offeredSet.has(t));
    if (target) pairs.set(child, { node: child, by: "binding", to: target });
  }
  const taken = new Set(own.flatMap((c) => named(g.objects(c, BINDING))));
  const orderedOwn = orderedChildren(g, instance);
  const orderedTemplate = orderedChildren(g, template);
  if (orderedOwn && orderedTemplate) {
    orderedOwn.forEach((c, n) => {
      const t = orderedTemplate[n];
      if (t !== undefined && ownSet.has(c) && offeredSet.has(t) && !pairs.has(c) && !taken.has(t)) {
        pairs.set(c, { node: c, by: "position", to: t });
        taken.add(t);
      }
    });
  }
  let indexedOwn = new Map(own.filter((c) => indexOf(g, c) !== undefined && !pairs.has(c)).map((c) => [c, indexOf(g, c)!]));
  let indexedOffered = new Map(offered.filter((t) => indexOf(g, t) !== undefined && !taken.has(t)).map((t) => [t, indexOf(g, t)!]));
  // Where one side gives its children as a collection and the other states indexes, a position in the collection is an index, counted from 0.
  if ((orderedOwn === undefined) !== (orderedTemplate === undefined)) {
    if (orderedOwn) indexedOwn = new Map(orderedOwn.flatMap((c, n) => (ownSet.has(c) && !pairs.has(c) ? [[c, n] as [string, number]] : [])));
    else indexedOffered = new Map(orderedTemplate!.flatMap((t, n) => (offeredSet.has(t) && !taken.has(t) ? [[t, n] as [string, number]] : [])));
  }
  // A template states an index once. Two children that state one are an error, and correlate nothing.
  const stated = new Map<number, number>();
  for (const t of indexedOffered.keys()) {
    const n = indexOf(g, t);
    if (n !== undefined) stated.set(n, (stated.get(n) ?? 0) + 1);
  }
  const repeated = new Set([...stated].filter(([, count]) => count > 1).map(([n]) => n));
  for (const number of new Set(indexedOwn.values())) {
    if (!new Set(indexedOffered.values()).has(number) || repeated.has(number)) continue;
    const target = [...indexedOffered].find(([, i]) => i === number)![0];
    for (const [child, i] of indexedOwn) if (i === number) pairs.set(child, { node: child, by: "index", to: target });
  }
  return pairs;
}

/** The children a template offers an instantiation: its own and those of the template it instantiates in turn. */
function offeredBy(g: Graph, template: string, seen = new Set<string>()): string[] {
  if (seen.has(template)) return [];
  seen.add(template);
  const next = g.value(template, TEMPLATE);
  return [...childrenOf(g, template), ...(next ? offeredBy(g, next, seen) : [])];
}

/** The slots of an instantiation, which `world` reads the template of from any library it can, from the mapping part or a dependency. One for each child of its template that states no path, in the order of their labels. */
export function slotsOf(world: Graph, instantiation: string): Slot[] {
  const template = world.value(instantiation, TEMPLATE);
  if (!template) return [];
  const offered = [...new Set(offeredBy(world, template))];
  const pairs = correlate(world, instantiation, template, childrenOf(world, instantiation), offered);
  return offered
    .filter((t) => statesNoPath(world, t))
    .map((t): Slot => ({
      child: t,
      label: label(world, t),
      definition: world.value(t, SKOS("definition")),
      filledBy: [...pairs.values()].filter((p) => p.to === t).map(({ node, by }) => ({ node, by })).sort((a, b) => a.node.localeCompare(b.node)),
    }))
    .sort((a, b) => a.label.localeCompare(b.label) || a.child.localeCompare(b.child));
}

/** The slots of each instantiation of a scheme. A mapping that names no template, or whose template has no child without a path, has none. */
export function slotsOfScheme(world: Graph, scheme: Pick<Scheme, "mappings">): Map<string, Slot[]> {
  const out = new Map<string, Slot[]>();
  for (const m of scheme.mappings) {
    const slots = m.template ? slotsOf(world, m.iri) : [];
    if (slots.length) out.set(m.iri, slots);
  }
  return out;
}

/** A template a mapping may use, with what a card for it says. */
export interface TemplateChoice {
  iri: string;
  label: string;
  definition?: string;
  library: string;
  libraryLabel: string;
  /** Held by a dependency, so using it names a library the part does not hold. */
  from?: Dependency;
}

/** Every template of the libraries, in the order of their trees. A mapping never uses itself, nor a template that uses it. */
export function templateChoices(libraries: Listed[], world: Graph, mapping?: string, readable?: (library: string) => boolean): TemplateChoice[] {
  const usesMapping = (template: string, seen = new Set<string>()): boolean => {
    if (template === mapping) return true;
    if (seen.has(template)) return false;
    seen.add(template);
    const next = world.value(template, TEMPLATE);
    return !!next && usesMapping(next, seen);
  };
  return libraries
    .filter((l) => !readable || readable(l.scheme.iri))
    .flatMap((l) =>
      l.scheme.mappings
        .filter((m) => !mapping || !usesMapping(m.iri))
        .map((m): TemplateChoice => ({ iri: m.iri, label: m.label, definition: m.definition, library: l.scheme.iri, libraryLabel: l.scheme.label, from: l.from })),
    );
}

/** The template a mapping names, written as the form's field writes it, and the library it is in, named by the scheme the mapping is in unless that scheme is the library or already names it. One edit, so one undo takes both. */
export function useTemplate(g: Graph, scheme: string, mapping: string, template: string, library: string): Graph {
  return g.edit((e) => {
    e.setAll(mapping, TEMPLATE, [iri(template)]);
    if (library !== scheme && !g.objects(scheme, MORK("readsLibrary")).some((o) => o.value === library)) e.add(scheme, MORK("readsLibrary"), iri(library));
  });
}

/** A template library of the mapping part, named and labelled as the form names a node. */
export function newLibrary(g: Graph, namespace: string, name: string): { graph: Graph; iri: string } {
  const node = mint(g, namespace, name);
  return { iri: node, graph: g.edit((e) => {
    e.add(node, TYPE, iri(LIBRARY));
    e.add(node, SKOS("prefLabel"), literal(name, "en"));
  }) };
}

/** A new mapping in a scheme or a library, under `parent` when one is given, named by the author, minted in the scheme's namespace. A mapping of a library is labelled as a template is, with skos:prefLabel, and one of a scheme with rdfs:label. */
export function addMapping(g: Graph, scheme: { iri: string; library: boolean }, type: "Datum" | "DataMapping", name: string, parent?: string): { graph: Graph; iri: string } {
  const node = mint(g, namespaceOf(scheme.iri), name);
  return { iri: node, graph: g.edit((e) => {
    e.add(node, TYPE, iri(MORK(type)));
    e.add(node, MORK("mappingScheme"), iri(scheme.iri));
    if (scheme.library) e.add(node, SKOS("prefLabel"), literal(name, "en"));
    else e.add(node, LABEL, literal(name));
    if (parent) e.add(node, BROADER, iri(parent));
  }) };
}

/** A template of a library: a data mapping the library holds, labelled as a template is, minted as the form mints. */
export function newTemplate(g: Graph, library: string, name: string): { graph: Graph; iri: string } {
  const node = mint(g, namespaceOf(library), name);
  return { iri: node, graph: g.edit((e) => {
    e.add(node, TYPE, iri(MORK("DataMapping")));
    e.add(node, MORK("mappingScheme"), iri(library));
    e.add(node, SKOS("prefLabel"), literal(name, "en"));
  }) };
}

/** A child of `instantiation` that stands for the template's child `slot` and states the path, which is how the editor correlates children (SVA-Q90): by `mork:templateBinding`, never a position or an index. */
export function givePath(g: Graph, instantiation: string, scheme: string, slot: { child: string; label: string }, path: string): { graph: Graph; iri: string } {
  const node = mint(g, namespaceOf(scheme), `${label(g, instantiation)} ${slot.label}`);
  return { iri: node, graph: g.edit((e) => {
    e.add(node, TYPE, iri(MORK("DataMapping")));
    e.add(node, MORK("mappingScheme"), iri(scheme));
    e.add(node, LABEL, literal(slot.label));
    e.add(node, BROADER, iri(instantiation));
    e.add(node, BINDING, iri(slot.child));
    e.add(node, MORK("dataRef"), literal(path));
  }) };
}

/** A prefix declared with sh:declare on a scheme or a library. The paths of its mappings are read with the prefixes of the library that holds them. */
export function addPrefix(g: Graph, owner: string, prefix: string, namespace: string): Graph {
  return g.edit((e) => {
    const declaration = blankNode();
    e.add(owner, SH("declare"), declaration);
    e.add(declaration, SH("prefix"), literal(prefix));
    e.add(declaration, SH("namespace"), typed(namespace, XSD("anyURI")));
  });
}

/** The declaration of a prefix removed. */
export function removePrefix(g: Graph, owner: string, prefix: string): Graph {
  return g.edit((e) => {
    for (const d of g.objects(owner, SH("declare"))) {
      if (g.value(d, SH("prefix")) !== prefix) continue;
      e.store.removeQuad(g.quads(owner, SH("declare"), d)[0]);
      for (const q of g.quads(d)) e.store.removeQuad(q);
    }
  });
}

/** The terms a mapping writes, compacted, each with the box it writes in. */
export function written(n: MappingNode, prefixes: Record<string, string>): { box: string; term: string }[] {
  const c = (t: string) => compact(t, prefixes);
  return [
    ...n.targets.tbox.map((t) => ({ box: "a", term: c(t) })),
    ...n.targets.rbox.map((t) => ({ box: "→", term: c(t) })),
    ...n.targets.inverse.map((t) => ({ box: "←", term: c(t) })),
    ...n.targets.abox.map((t) => ({ box: "=", term: c(t) })),
  ];
}

/** The formats a sample source may be in. Turtle runs on the SPARQL backend, XML and JSON on the transforms (ADR-A148). */
export type SampleFormat = "text/turtle" | "application/xml" | "application/json";
export const SAMPLE_FORMATS: [SampleFormat, string][] = [["text/turtle", "Turtle"], ["application/xml", "XML"], ["application/json", "JSON"]];

/** The format of a pasted or loaded sample: by the file's extension, else XML when it opens with a declaration or an
 * element, JSON when it parses as JSON, and Turtle otherwise. The author can change it. */
export function sampleFormat(text: string, filename?: string): SampleFormat {
  const ext = filename?.toLowerCase().match(/\.([a-z]+)$/)?.[1];
  if (ext === "xml") return "application/xml";
  if (ext === "json") return "application/json";
  if (ext === "ttl" || ext === "nt") return "text/turtle";
  const s = text.trimStart();
  if (/^(<\?xml|<[A-Za-z_][\w.-]*(:[\w.-]+)?[\s/>])/.test(s)) return "application/xml";
  try {
    JSON.parse(s);
    return "application/json";
  } catch {
    return "text/turtle";
  }
}

/** The example document each representation scheme of the part carries as `skos:example`, with the format it is in. */
export function exampleSources(g: Graph): { scheme: string; text: string; format: SampleFormat }[] {
  const formats: Record<string, SampleFormat> = { XML: "application/xml", JSON: "application/json", RDF: "text/turtle" };
  return g
    .subjects(MORK("format"))
    .map((s) => ({ scheme: s.value, text: g.value(s.value, SKOS("example")), format: formats[localName(g.value(s.value, MORK("format")) ?? "")] }))
    .filter((e): e is { scheme: string; text: string; format: SampleFormat } => !!e.text && !!e.format)
    .sort((a, b) => a.scheme.localeCompare(b.scheme));
}
