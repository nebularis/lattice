# SPDX-License-Identifier: MPL-2.0
"""Reads a MORK mapping scheme into one `Spec` per mapping node, the labelling of README §5: what each node targets,
where its values come from, and where it sits in the DAG. Templates are merged here (§8), a template of a library the
scheme names is resolved here with its library's prefixes (§8.1), and time, supersession, uncertainty and confidence are
applied here (§9), so the compiler sees only the mappings in force."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import Enum
from typing import Iterable, Optional

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from .model import FND, MORK, SH, SKOS, Finding, Severity, local
from . import paths


class Kind(Enum):
    DATUM = "datum"                    # individuates one target node per focus node (Case 2)
    CONTEXTUAL = "contextual"          # a datum in its parent's context, glued to the parent (Case 4)
    ASSERTION = "assertion"            # a property on its parent's target node (Case 3)
    LOOKUP = "lookup"                  # a property whose value is found in reference data (Case 6)
    CORRESPONDENCE = "correspondence"  # one source individual to one target individual, a row of its parent's table
    CLASS_REFERENCE = "class"          # names an existing class, and writes nothing (Case 1b)
    CLASS_CREATION = "new-class"       # a new class beneath a broader one (Case 1a)
    PROPERTY_CREATION = "new-property"  # a new property beneath a broader one, with its domain and range axioms
    CONTEXT = "context"                # a deferred context, which names what another mapping yields and writes nothing
    SOURCE_NODE = "source-node"        # a datum whose target node is the node it iterates, so nothing is minted or typed (§6)
    DERIVATION = "derivation"          # a property whose value is a value expression over what the focus node holds (§7.8)
    JOIN = "join"                      # a datum whose target node is the node of a second class that equals its parent's values (§7.10)


@dataclass(frozen=True)
class Strata:
    """The node's matches in each stratum, from the specific properties or inferred from the generic ones."""

    tbox: dict = field(default_factory=dict)  # "exact" | "broad" | "narrow" -> IRI
    rbox: dict = field(default_factory=dict)  # "exact" | "inverse" | "broad" | "narrow" -> IRI
    abox: dict = field(default_factory=dict)  # "exact" | "broad" | "narrow" -> IRI


@dataclass(frozen=True)
class Spec:
    node: URIRef
    kind: Kind
    strata: Strata
    parents: tuple[URIRef, ...] = ()        # a DAG node may sit beneath several parents, compiled in each context
    children: tuple[URIRef, ...] = ()
    sources: tuple[URIRef, ...] = ()        # source classes a root iterates, or the source individual of a correspondence
    data_ref: Optional[object] = None       # a path from the focus node, in the source format's path language
    data_ref_text: Optional[str] = None
    data_inline: Optional[Literal] = None
    concept_name: Optional[str] = None
    name_template: Optional[str] = None
    individual_iri: Optional[URIRef] = None
    identity: Optional[URIRef] = None       # a mork:TemplateExpression node
    deferred: Optional[URIRef] = None
    lookup_path: Optional[URIRef] = None    # mork:referenceDataPath, the predicate a Lookup matches on
    weighting: Optional[int] = None
    template: Optional[URIRef] = None       # the template this node instantiates, already merged in
    types: tuple[URIRef, ...] = ()          # every mork:exactTBoxMatch, which may name deferred contexts
    broader: tuple[URIRef, ...] = ()        # every mork:broadTBoxCategoryMatch
    comparison: URIRef = MORK.CastComparison  # mork:lookupComparison
    lookup_datatype: Optional[URIRef] = None
    domains: tuple[URIRef, ...] = ()        # mork:assertsPropertyDomains
    ranges: tuple[URIRef, ...] = ()         # mork:assertsPropertyRanges
    axiom_forms: tuple[URIRef, ...] = ()    # mork:axiomForm, GlobalAxioms when unset
    combination: URIRef = MORK.UnionOfClasses
    guard: Optional[object] = None          # mork:appliesWhen, a SHACL node shape its focus nodes conform to (§7.7)
    identity_rule: Optional[URIRef] = None  # mork:identityRule, the rule that gives the datum its identity without a template
    value: Optional[URIRef] = None          # mork:valueExpression, the root of a typed value expression (§7.8)
    joins: tuple = ()                       # mork:joinsOn, each condition as (parentRef path, parentRef text, ownRef path, ownRef text, its comparison, its datatype), sorted (§7.10)
    join_cardinality: Optional[URIRef] = None   # mork:joinCardinality, how many nodes one value finds
    link_cardinality: Optional[URIRef] = None   # mork:linkCardinality, how many nodes a parent finds in all
    reports_unmatched: Optional[bool] = None    # mork:reportsUnmatched
    unmatched_severity: Optional[URIRef] = None # mork:unmatchedSeverity
    member_ref: Optional[object] = None         # mork:memberRef, the path from the parent's node to the nodes a datum is made for (§7.12)
    member_ref_text: Optional[str] = None
    member_name: Optional[URIRef] = None        # mork:memberName, the property whose value names a member
    data_member: bool = False                   # mork:dataMember, an assertion whose value is the member itself

    @property
    def parent(self) -> Optional[URIRef]:
        return self.parents[0] if self.parents else None


@dataclass(frozen=True)
class Merged:
    """One merge of a template's values into a mapping, kept so that the merge can be written out as a graph (`merge.py`).
    `node` takes in `template`. `pairs` are the node's children that stand for a template child, with the child each stands
    for, and `carried` the template's children no own child stands for, which the node now has as children too."""

    node: URIRef
    template: URIRef
    before: "Spec"
    after: "Spec"
    pairs: tuple
    carried: tuple
    top: URIRef


@dataclass
class Reading:
    scheme: URIRef
    mode: str
    prefixes: dict
    specs: dict          # node -> Spec, the mappings in force
    findings: list
    templates: set       # nodes that are only templates, compiled through their instantiations
    node_prefixes: dict = field(default_factory=dict)  # a node of a library, or an expression of one, -> the prefixes its library declares (§8.1)


_TBOX = {"exact": MORK.exactTBoxMatch, "broad": MORK.broadTBoxCategoryMatch, "narrow": MORK.narrowTBoxCategoryMatch}
_RBOX = {"exact": MORK.exactRBoxMatch, "inverse": MORK.inverseRBoxMatch, "broad": MORK.broadRBoxCategoryMatch, "narrow": MORK.narrowRBoxCategoryMatch}
_ABOX = {"exact": MORK.exactABoxMatch, "broad": MORK.broadABoxCategoryMatch, "narrow": MORK.narrowABoxCategoryMatch}
_GENERIC = {"exact": MORK.intransitiveExactMatch, "broad": MORK.broadCategoryMatch, "narrow": MORK.narrowCategoryMatch}
_POSSIBLE = (MORK.possibleMatch, MORK.lexicalMatch, MORK.semanticMatch, MORK.structuralMatch, MORK.partialMatch,
             MORK.pathMatch, MORK.missingOrUnrelatedMatch, MORK.digraphMatch)
_PLACEHOLDER = (MORK.placeholderMapping, MORK.concatenation, MORK.interpolationComponent)
# Properties that change what a mapping writes, which this backend does not compile (README §10.2).
_UNSUPPORTED = (MORK.egressProjection,)
_GENERATIVE = (MORK.GenerativeMapping, MORK.ShapeMapping, MORK.RuleMapping, MORK.TransformMapping, MORK.ProjectionMapping)
_MAPPING_TYPES = (MORK.DataMapping, MORK.Datum, MORK.Lookup, MORK.IndexedMapping, MORK.WeightedMatch, MORK.UncertainMapping,
                  MORK.Hypothesis, MORK.DeferredContext) + _GENERATIVE
_MODES = {MORK.DraftMode: "draft", MORK.ReviewMode: "review", MORK.ProductionMode: "production"}


def _one(g: Graph, s, p) -> Optional[object]:
    values = sorted(g.objects(s, p), key=str)
    return values[0] if values else None


def _iri(g: Graph, s, p) -> Optional[URIRef]:
    value = _one(g, s, p)
    return value if isinstance(value, URIRef) else None


def _iris(g: Graph, s, p) -> tuple[URIRef, ...]:
    return tuple(sorted((o for o in g.objects(s, p) if isinstance(o, URIRef)), key=str))


def _text(g: Graph, s, p) -> Optional[str]:
    value = _one(g, s, p)
    return str(value) if isinstance(value, Literal) else None


def prefixes(g: Graph, scheme: URIRef) -> dict:
    """The prefixes a scheme declares with SHACL's vocabulary, on itself or on the nodes `sh:prefixes` names."""
    out = {}
    holders = [scheme] + sorted(o for o in g.objects(scheme, SH.prefixes) if isinstance(o, URIRef))
    for holder in holders:
        for declaration in g.objects(holder, SH.declare):
            prefix, namespace = _text(g, declaration, SH.prefix), _one(g, declaration, SH.namespace)
            if prefix is not None and namespace is not None:
                out[prefix] = str(namespace)
    return out


# The classes of a template expression and of a typed value expression, which an identity or a value expression is made of.
_EXPRESSIONS = tuple(MORK[n] for n in (
    "TemplateExpression", "ConcatExpression", "InterpolationExpression", "LiteralExpression", "RefExpression", "LookupExpression",
    "MemberExpression", "TypedRefExpression", "TypedLiteralExpression", "SumExpression", "DifferenceExpression", "ProductExpression",
    "QuotientExpression", "RoundingExpression", "ChoiceExpression"))
_NAME_PLACEHOLDER = re.compile(r"\$\{([^}]+)\}|\{\$([^}]+)\}")


def _schemes_of(g: Graph, node) -> list:
    return sorted({o for o in g.objects(node, MORK.mappingScheme) if isinstance(o, URIRef)}, key=str)


def _reach(g: Graph, scheme: URIRef, own: list, findings: list) -> tuple[dict, set]:
    """The mappings of the libraries a scheme reads that its mappings use (§8.1), each with the library it is a member of,
    and the mappings refused for naming a template that is not readable. A template is resolved from the scheme itself, or
    from a library the scheme names with `mork:readsLibrary`, and a template of a library the scheme does not name is a
    finding that refuses the mapping that names it, by name. Reading is not transitive, so a library's own templates are
    resolved from the libraries it names. The members reached are each template named from where it is read, and the children
    of a library's template, which keep their IRIs. A library's other members are not read, so a library holds a template
    nothing uses without it reaching any query."""
    readable: dict = {}

    def libraries(home) -> set:
        if home not in readable:
            found = set()
            for library in sorted({o for o in g.objects(home, MORK.readsLibrary) if isinstance(o, URIRef)}, key=str):
                if (library, RDF.type, MORK.MappingLibrary) in g:
                    found.add(library)
                else:
                    findings.append(Finding("LibraryNotGiven", str(home), f"it reads {library.n3()} with mork:readsLibrary, and the input holds no mork:MappingLibrary of that IRI"))
            readable[home] = found
        return readable[home]

    libraries(scheme)
    reached: dict = {}
    refused: set = set()
    seen = set(own)
    pending = [(node, scheme) for node in reversed(own)]
    while pending:
        node, home = pending.pop()
        for template in sorted(g.objects(node, MORK.templateMapping), key=str):
            if not isinstance(template, URIRef):
                continue
            homes = _schemes_of(g, template)
            if home in homes:
                found = home
            elif (usable := sorted(set(homes) & libraries(home), key=str)):
                found = usable[0]
            else:
                if homes:
                    refused.add(node)
                    findings.append(Finding("TemplateNotRead", str(node), f"it names the template {template.n3()} of {', '.join(h.n3() for h in homes)}, which {home.n3()} does not read with mork:readsLibrary"))
                continue
            if found != scheme and template not in seen:
                reached[template] = found
                seen.add(template)
                pending.append((template, found))
        if home != scheme:
            children = (set(g.objects(node, MORK.compositeNarrowerMapping)) | set(g.objects(node, MORK.referenceDataMapping))
                        | set(g.subjects(MORK.compositeBroaderMapping, node)) | set(g.subjects(MORK.broaderApplicative, node)))
            for child in sorted((c for c in children if isinstance(c, URIRef)), key=str):
                if child not in seen and (child, MORK.mappingScheme, home) in g:
                    reached[child] = home
                    seen.add(child)
                    pending.append((child, home))
    return reached, refused


def _library_prefixes(g: Graph, reached: dict) -> tuple[dict, dict]:
    """Each library's prefixes, and for each node read with them the same: a mapping of the library and each expression an
    identity or a value expression of it is made of, which the compiler reads a path in (§8.1). A node two libraries both
    reach is read with the prefixes of the first by IRI."""
    by_library = {library: prefixes(g, library) for library in sorted(set(reached.values()), key=str)}
    out: dict = {}
    for node, library in sorted(reached.items(), key=lambda kv: str(kv[0])):
        out.setdefault(node, by_library[library])
        roots = list(g.objects(node, MORK.identityTemplateMapping)) + list(g.subjects(MORK.resolvesIdentityFor, node)) + list(g.objects(node, MORK.valueExpression))
        stack = sorted((r for r in roots if isinstance(r, (URIRef, BNode))), key=str)
        while stack:
            expression = stack.pop()
            if expression in out or not any((expression, RDF.type, t) in g for t in _EXPRESSIONS):
                continue
            out[expression] = by_library[library]
            stack += sorted((o for _, o in g.predicate_objects(expression) if isinstance(o, (URIRef, BNode))), key=str)
    return by_library, out


def _spelled(text: Optional[str], parsed) -> Optional[str]:
    """A path as text that needs no prefix to be read, the path written back from its tree with every IRI in full."""
    if text is None or parsed is None:
        return text
    try:
        return paths.write(parsed)
    except Exception:  # a path of a format that is not RDF's has no written form here, so the text stays as written
        return text


def _name_template(text: Optional[str], declared: dict, parse_path) -> Optional[str]:
    """A name template with each placeholder's path written with its IRIs in full. A placeholder that does not parse is left
    as written, for the compiler to refuse by name."""
    if text is None:
        return None

    def full(match):
        path = match.group(1) or match.group(2)
        try:
            written = paths.write(parse_path(path, declared))
        except paths.PathError:
            return match.group(0)
        except Exception:
            return match.group(0)
        return "${" + written + "}"

    return _NAME_PLACEHOLDER.sub(full, text)


def _name(text: Optional[str], declared: dict) -> Optional[str]:
    """A concept name whose prefix is one the library declares, as the IRI it gives."""
    if text is None:
        return None
    prefix, _, rest = text.partition(":")
    return declared[prefix] + rest if rest and prefix in declared else text



def _members(g: Graph, collection) -> list:
    """The members of a `skos:OrderedCollection` in order, from its `skos:memberList`."""
    from rdflib.collection import Collection

    lists = sorted(g.objects(collection, SKOS.memberList), key=str)
    return list(Collection(g, lists[0])) if lists else []


def _is_collection(g: Graph, node) -> bool:
    return (node, RDF.type, SKOS.OrderedCollection) in g


def _ordered(g: Graph, node) -> Optional[list]:
    """The children of a mapping in order, where they are given as one `skos:OrderedCollection` and nothing else (MORK's README section 5.5, second way), and None where they are not. A mapping with a collection and another narrower mapping, or with two
    collections, is not read as ordered, since the definition does not say how to join them."""
    objects = sorted(g.objects(node, MORK.compositeNarrowerMapping), key=str)
    collections = [o for o in objects if _is_collection(g, o)]
    if len(collections) == 1 and len(objects) == 1:
        return [m for m in _members(g, collections[0]) if isinstance(m, URIRef)]
    return None


def _index(g: Graph, node) -> Optional[int]:
    value = _one(g, node, MORK.mappingIndex)
    return int(value) if isinstance(value, Literal) and isinstance(value.toPython(), int) else None


def _repeated_indexes(g: Graph, children: Iterable) -> list:
    """Each `mork:mappingIndex` that more than one of `children` states, as (the index, those children sorted). A template
    states an index once, so this is an error where `children` are a template's (§8)."""
    by_index: dict = {}
    for child in sorted(children, key=str):
        number = _index(g, child)
        if number is not None:
            by_index.setdefault(number, []).append(child)
    return [(number, found) for number, found in sorted(by_index.items()) if len(found) > 1]


def _correlate(g: Graph, instance: URIRef, template: URIRef, own: Iterable, offered: Iterable) -> dict:
    """Which child of `instance` stands for which child of `template`, in the three ways of MORK's README section 5.5 (the
    scope note of `mork:templateMapping`), in their order of precedence. An explicit `mork:templateBinding` on the
    instantiation's child comes first. Then, where both mappings give their children as an ordered collection, the children
    in the same position, up to the length of the shorter. Then the children with the same `mork:mappingIndex`, where the
    positions of a collection that the other side's indexes are set against count from 0. A child takes part in at most one
    correlation of the weaker ways, and a template child already named by a binding is left to it. Several children of the
    instantiation that state one index each stand for the template's child with it, as several that bind one do. An index
    that two children of the template state is an error (`_repeated_indexes`) and correlates nothing. Returns the
    instantiation's child -> the template's child."""
    own, offered = set(own), set(offered)
    pairs: dict = {}
    for child in sorted(own, key=str):
        for target in sorted(g.objects(child, MORK.templateBinding), key=str):
            if target in offered:
                pairs[child] = target
                break
    named = {t for c in own for t in g.objects(c, MORK.templateBinding)}
    taken = set(named)
    ordered_own, ordered_template = _ordered(g, instance), _ordered(g, template)
    if ordered_own is not None and ordered_template is not None:
        for c, t in zip(ordered_own, ordered_template):
            if c in own and t in offered and c not in pairs and t not in taken:
                pairs[c] = t
                taken.add(t)
    indexed_own = {c: _index(g, c) for c in own if _index(g, c) is not None and c not in pairs}
    indexed_offered = {t: _index(g, t) for t in offered if _index(g, t) is not None and t not in taken}
    if (ordered_own is None) != (ordered_template is None):
        # one side is a collection and the other states indexes, so the collection's positions are its indexes, counted from 0
        if ordered_own is not None:
            indexed_own = {c: n for n, c in enumerate(ordered_own) if c in own and c not in pairs}
        else:
            indexed_offered = {t: n for n, t in enumerate(ordered_template) if t in offered and t not in taken}
    repeated = {number for number, _ in _repeated_indexes(g, indexed_offered)}
    for number in sorted(set(indexed_own.values()) & set(indexed_offered.values()) - repeated):
        (target,) = (t for t, i in indexed_offered.items() if i == number)
        for child in (c for c, i in indexed_own.items() if i == number):
            pairs[child] = target
    return pairs


def _effective(g: Graph, node, at) -> bool:
    if at is None:
        return True
    start, end = _one(g, node, MORK.effectiveFrom), _one(g, node, MORK.effectiveUntil)
    if isinstance(start, Literal) and start.toPython() > at:
        return False
    if isinstance(end, Literal) and end.toPython() <= at:
        return False
    return True


def _kind_of(target_vocabulary: Graph, term: URIRef) -> Optional[str]:
    """The stratum a generic match targets, from the target vocabulary's typing of the term."""
    types = set(target_vocabulary.objects(term, RDF.type))
    if types & {OWL.Class, RDFS.Class}:
        return "tbox"
    if types & {OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty, RDF.Property}:
        return "rbox"
    if types:
        return "abox"
    return None


def _strata(g: Graph, node, target_vocabulary: Graph, findings: list) -> Strata:
    tbox = {k: v for k, p in _TBOX.items() if (v := _iri(g, node, p)) is not None}
    rbox = {k: v for k, p in _RBOX.items() if (v := _iri(g, node, p)) is not None}
    abox = {k: v for k, p in _ABOX.items() if (v := _iri(g, node, p)) is not None}
    for degree, prop in _GENERIC.items():
        term = _iri(g, node, prop)
        if term is None:
            continue
        stratum = _kind_of(target_vocabulary, term)
        box = {"tbox": tbox, "rbox": rbox, "abox": abox}.get(stratum)
        if box is None:
            findings.append(Finding("StratumUnknown", str(node), f"{prop.n3()} targets {term.n3()}, which the target vocabulary does not type, so its stratum is unknown"))
        else:
            box.setdefault(degree, term)
    return Strata(tbox, rbox, abox)


def _mapping_nodes(g: Graph, scheme: URIRef) -> list[URIRef]:
    nodes = {s for s in g.subjects(MORK.mappingScheme, scheme) if isinstance(s, URIRef)}
    return sorted(nodes, key=str)


def _sources(g: Graph, node) -> tuple[URIRef, ...]:
    """The source terms a node is for: each `mork:mappingFor` concept's `mork:representedAs` representations, or the
    concept itself when it represents nothing else (an individual of the source vocabulary)."""
    out = set()
    for concept in g.objects(node, MORK.mappingFor):
        represented = [r for r in g.objects(concept, MORK.representedAs) if isinstance(r, URIRef)]
        represented += [r for r in g.subjects(MORK.representationOf, concept) if isinstance(r, URIRef)]
        if represented:
            out.update(represented)
        elif isinstance(concept, URIRef):
            out.add(concept)
    return tuple(sorted(out, key=str))


def _joins(g: Graph, node, parse_path, declared: dict, findings: list) -> tuple:
    """The conditions a datum joins on, each read once and sorted by its two paths, so the order they were written in
    never changes a query. A condition missing a path, or with one that does not parse, is kept with `None` for it, and
    classification refuses the datum by name. A condition's own comparison and datatype are kept as stated, `None` where it
    states none, and the compiler reads the datum's where they are."""
    out = []
    for condition in sorted(g.objects(node, MORK.joinsOn), key=str):
        texts = [_text(g, condition, p) for p in (MORK.parentRef, MORK.ownRef)]
        parsed = []
        for text in texts:
            try:
                parsed.append(parse_path(text, declared) if text is not None else None)
            except paths.PathError as error:
                findings.append(Finding("BadPath", str(node), str(error)))
                parsed.append(None)
        out.append((parsed[0], texts[0], parsed[1], texts[1], _iri(g, condition, MORK.lookupComparison), _iri(g, condition, MORK.lookupDatatype)))
    return tuple(sorted(out, key=lambda c: (c[1] or "", c[3] or "", str(c[4] or ""), str(c[5] or ""))))


def _identity(g: Graph, node) -> Optional[URIRef]:
    """The template expression that forms a node's identity: the target of `mork:identityTemplateMapping`, or the node
    that `mork:resolvesIdentityFor` it, when that is a template expression."""
    candidates = list(g.objects(node, MORK.identityTemplateMapping)) + list(g.subjects(MORK.resolvesIdentityFor, node))
    for candidate in sorted(candidates, key=str):
        if any((candidate, RDF.type, t) in g for t in (MORK.TemplateExpression, MORK.ConcatExpression, MORK.InterpolationExpression,
                                                       MORK.LiteralExpression, MORK.RefExpression, MORK.LookupExpression, MORK.MemberExpression)):
            return candidate
    return None


def read(g: Graph, scheme: URIRef, at: Optional[datetime], target_vocabulary: Optional[Graph] = None, min_confidence: Optional[float] = None,
         source_format: Optional[URIRef] = MORK.RDF, parse_path=None, trace: Optional[dict] = None, raw: bool = False) -> Reading:
    """`source_format` is the format of the source the backend reads, and `parse_path` reads `mork:dataRef` in that
    format's path language, SPARQL's property paths for RDF (ADR-A148). A mapping for a source of another format is left
    to its backend.

    `trace` is for `merge.py`, which writes the merge out as a graph. Given a dict, it is filled with what the merge decided.
    Then `at` may be None, which takes every mapping as in force, `source_format` may be None, which leaves no mapping to
    another backend, and `raw` leaves each path as the text written, since the format of the source is not known."""
    target_vocabulary = target_vocabulary if target_vocabulary is not None else Graph()
    parse_path = parse_path or paths.parse
    findings: list[Finding] = []
    mode = _MODES.get(_iri(g, scheme, MORK.compilationMode), "draft")
    declared = prefixes(g, scheme)
    if (scheme, RDF.type, MORK.MappingLibrary) in g:
        findings.append(Finding("LibraryNotCompiled", str(scheme), "a library's mappings are templates, compiled through the schemes that instantiate them, so nothing is compiled for the library itself", Severity.INFO))
        return Reading(scheme, mode, declared, {}, findings, set())
    own = _mapping_nodes(g, scheme)
    if not own:
        findings.append(Finding("EmptyScheme", str(scheme), "the scheme holds no mapping node (none names it with mork:mappingScheme)"))
    reached, refused = _reach(g, scheme, own, findings)
    library_prefixes, node_prefixes = _library_prefixes(g, reached)
    nodes = sorted(set(own) | set(reached), key=str)

    # --- what is in force at `at` (§9.1) ---------------------------------------------------------------------------
    superseded = set()
    for node in nodes:
        for older in list(g.objects(node, MORK.supersedes)) + list(g.subjects(FND.supersededBy, node)):
            if _effective(g, node, at):
                superseded.add(older)
    in_force = []
    for node in nodes:
        if not _effective(g, node, at):
            findings.append(Finding("NotInForce", str(node), f"not in force at {at.isoformat()}", Severity.INFO))
        elif node in superseded:
            findings.append(Finding("Superseded", str(node), "superseded by a mapping in force", Severity.INFO))
        else:
            in_force.append(node)

    # --- excluded outright (§10) -----------------------------------------------------------------------------------
    candidates = []
    elsewhere: set = set()
    for node in in_force:
        if any((node, RDF.type, t) in g for t in _GENERATIVE):
            findings.append(Finding("OtherBackend", str(node), "a generative mapping, compiled by the SHACL, SWRL, projection or RML backend", Severity.INFO))
        elif source_format is not None and (formats := sorted({f for c in g.objects(node, MORK.mappingFor)
                                 for sc in list(g.objects(c, SKOS.inScheme)) + list(g.objects(c, MORK.representationScheme))
                                 for f in g.objects(sc, MORK["format"])} - {source_format}, key=str)):
            findings.append(Finding("OtherBackend", str(node), f"its source is {', '.join(local(f) for f in formats)}, not {local(source_format)}", Severity.INFO))
            elsewhere.add(node)
        elif (node, RDF.type, MORK.UncertainMapping) in g or _one(g, node, MORK.incompleteMapping) == Literal(True):
            findings.append(Finding("Uncertain", str(node), "an uncertain or incomplete mapping is a question for review, never compiled"))
        elif any(_one(g, node, p) is not None for p in _PLACEHOLDER):
            findings.append(Finding("PlaceholderForm", str(node), "the placeholder forms predate template expressions. Write the value as a mork:TemplateExpression"))
        elif (unsupported := next((p for p in _UNSUPPORTED if _one(g, node, p) is not None), None)) is not None:
            findings.append(Finding("NotCompiled", str(node), f"{unsupported.n3()} changes what the mapping writes, and this backend does not compile it"))
        elif any((node, RDF.type, t) in g for t in (MORK.Hypothesis, MORK.WeightedMatch)) and not any(
            _one(g, node, p) is not None for p in list(_TBOX.values()) + list(_RBOX.values()) + list(_ABOX.values())
        ):
            findings.append(Finding("Evidence", str(node), "a hypothesis or weighted match is evidence for review, and writes nothing", Severity.INFO))
        else:
            candidates.append(node)

    # A mapping beneath one left to another format's backend reads the same source, so it is left there too.
    def beneath(node) -> bool:
        above = set(g.objects(node, MORK.compositeBroaderMapping)) | set(g.objects(node, MORK.broaderApplicative))
        above |= set(g.subjects(MORK.compositeNarrowerMapping, node)) | set(g.subjects(MORK.referenceDataMapping, node))
        return bool(above & elsewhere)

    changed = True
    while changed:
        changed = False
        for node in list(candidates):
            if beneath(node):
                findings.append(Finding("OtherBackend", str(node), f"it is beneath a mapping whose source is not {local(source_format)}", Severity.INFO))
                elsewhere.add(node)
                candidates.remove(node)
                changed = True

    # --- the DAG's parent edges (§5.2) -----------------------------------------------------------------------------
    for node in candidates:
        if _one(g, node, MORK.propertyMappingAssertions) is not None:
            findings.append(Finding("NotCompiled", str(node), "mork:propertyMappingAssertions is abstract. Name the axioms with mork:assertsPropertyDomains or mork:assertsPropertyRanges"))
    candidates = [n for n in candidates if _one(g, n, MORK.propertyMappingAssertions) is None]
    present = set(candidates)
    parents: dict[URIRef, set] = {n: set() for n in candidates}
    for node in candidates:
        # mork:referenceDataMapping names a lookup beneath its parent. It is a subproperty of mork:templateMapping, but
        # the lookup is a child, never a template merged in (§7.3).
        direct = list(g.objects(node, MORK.compositeNarrowerMapping))
        for collection in [o for o in direct if _is_collection(g, o)]:
            direct += _members(g, collection)  # children given as an ordered collection are children of the mapping (MORK's README section 5.5)
        for child in direct + list(g.objects(node, MORK.referenceDataMapping)):
            if child in present:
                parents[child].add(node)
        for parent in list(g.objects(node, MORK.compositeBroaderMapping)) + list(g.objects(node, MORK.broaderApplicative)):
            if parent in present:
                parents[node].add(parent)
    templates = {t for n in candidates for t in g.objects(n, MORK.templateMapping) if t in present}
    template_children = {c for c, ps in parents.items() if ps & templates}

    specs: dict[URIRef, Spec] = {}
    for node in candidates:
        # A mapping of a library is read with the prefixes its library declares, whoever instantiates it (§8.1), and its texts
        # are kept with every IRI in full, so a scheme that takes them in needs none of the library's prefixes.
        here = library_prefixes[reached[node]] if node in reached else declared
        data_ref_text = _text(g, node, MORK.dataRef)
        try:
            data_ref = parse_path(data_ref_text, here) if data_ref_text is not None else None
        except paths.PathError as error:
            findings.append(Finding("BadPath", str(node), str(error)))
            continue
        member_ref_text = _text(g, node, MORK.memberRef)
        try:
            member_ref = parse_path(member_ref_text, here) if member_ref_text is not None else None
        except paths.PathError as error:
            findings.append(Finding("BadPath", str(node), str(error)))
            continue
        name_template = _text(g, node, MORK.conceptFQNameTemplate) or _text(g, node, MORK.conceptNameTemplate)
        concept_name = _text(g, node, MORK.conceptName) or _text(g, node, MORK.individualName)
        if node in reached and not raw:
            data_ref_text, member_ref_text = _spelled(data_ref_text, data_ref), _spelled(member_ref_text, member_ref)
            name_template, concept_name = _name_template(name_template, here, parse_path), _name(concept_name, here)
        weighting = _one(g, node, MORK.weighting)
        specs[node] = Spec(
            node=node,
            kind=Kind.DATUM,  # classified below, once templates are merged
            strata=_strata(g, node, target_vocabulary, findings),
            parents=tuple(sorted(parents[node], key=str)),
            children=tuple(sorted((c for c in candidates if node in parents[c]), key=str)),
            sources=_sources(g, node),
            data_ref=data_ref,
            data_ref_text=data_ref_text,
            data_inline=_one(g, node, MORK.dataInline) if isinstance(_one(g, node, MORK.dataInline), Literal) else None,
            concept_name=concept_name,
            name_template=name_template,
            individual_iri=URIRef(v) if (v := _text(g, node, MORK.individualIRI)) else None,
            identity=_identity(g, node),
            deferred=_iri(g, node, MORK.deferredMapping),
            lookup_path=_iri(g, node, MORK.referenceDataPath),
            weighting=int(weighting) if isinstance(weighting, Literal) else None,
            template=_iri(g, node, MORK.templateMapping),
            types=_iris(g, node, MORK.exactTBoxMatch),
            broader=_iris(g, node, MORK.broadTBoxCategoryMatch),
            comparison=_iri(g, node, MORK.lookupComparison) or MORK.CastComparison,
            lookup_datatype=_iri(g, node, MORK.lookupDatatype),
            domains=_iris(g, node, MORK.assertsPropertyDomains),
            ranges=_iris(g, node, MORK.assertsPropertyRanges),
            axiom_forms=_iris(g, node, MORK.axiomForm) or (MORK.GlobalAxioms,),
            combination=_iri(g, node, MORK.classCombination) or MORK.UnionOfClasses,
            guard=_one(g, node, MORK.appliesWhen),
            identity_rule=_iri(g, node, MORK.identityRule),
            value=_iri(g, node, MORK.valueExpression),
            joins=_joins(g, node, parse_path, here, findings),
            join_cardinality=_iri(g, node, MORK.joinCardinality),
            link_cardinality=_iri(g, node, MORK.linkCardinality),
            unmatched_severity=_iri(g, node, MORK.unmatchedSeverity),
            reports_unmatched=flag.toPython() if isinstance(flag := _one(g, node, MORK.reportsUnmatched), Literal) and isinstance(flag.toPython(), bool) else None,
            member_ref=member_ref,
            member_ref_text=member_ref_text,
            member_name=_iri(g, node, MORK.memberName),
            data_member=isinstance(flag := _one(g, node, MORK.dataMember), Literal) and flag.toPython() is True,
        )

    # --- templates (§8) ----------------------------------------------------------------------------------------------
    # A template is merged into its instantiations after it has taken in its own template, so a library's template that
    # instantiates another is merged whole whatever order the IRIs sort in. An instantiation's child that stands for a
    # template's child is merged with it the same way, at every level (MORK's README section 5.5), and a template's children are
    # classified only as part of an instantiation.
    merged: set = set()
    events: list = []
    repeated: set = set()  # (template, index) already reported as stated twice
    indexed: set = set()   # the nodes refused for a template that states an index twice

    def combine(node, template, top, chain=()):
        key = (node, template)
        if key in merged or node in chain or node not in specs or template not in specs:
            return
        merged.add(key)
        merge(template, chain + (node,))
        merge(node, chain + (node,))
        if template in refused and node not in refused:
            refused.add(node)
            findings.append(Finding("TemplateNotRead", str(node), f"its template {template.n3()} is refused, which its own finding says why"))
        instance, offered = specs[node], specs[template]
        for number, found in _repeated_indexes(g, offered.children):
            if (template, number) not in repeated:
                repeated.add((template, number))
                findings.append(Finding("TemplateIndexRepeated", str(template), f"the template {template.n3()} states mork:mappingIndex {number} on {found[0].n3()} and {' and '.join(c.n3() for c in found[1:])}, and a template states an index once, so no instantiation of it is read", Severity.ERROR))
            indexed.add(node)
            refused.add(node)
        pairs = _correlate(g, node, template, instance.children, offered.children)
        for child, stands_for in sorted(pairs.items(), key=lambda kv: str(kv[0])):
            combine(child, stands_for, top, chain + (node,))
        instance = specs[node]
        left = {t for c in instance.children for t in g.objects(c, MORK.templateBinding)} | set(pairs.values())
        carried = tuple(sorted((c for c in offered.children if c not in left), key=str))
        after = _merge(instance, offered, tuple(sorted(set(instance.children) | set(carried), key=str)))
        events.append(Merged(node, template, instance, after, tuple(sorted(pairs.items(), key=lambda kv: str(kv[0]))), carried, top))
        specs[node] = after

    def merge(node, chain=()):
        spec = specs.get(node)
        if spec is None or spec.template is None or spec.template not in specs or ("own", node) in merged:
            return
        merged.add(("own", node))
        combine(node, spec.template, node, chain)

    for node in sorted(specs, key=str):
        merge(node)

    # --- classification (§5.1) ---------------------------------------------------------------------------------------
    # A library's mappings are templates and are compiled only through an instantiation, so none is a root to compile.
    abstract = {t for t in templates if t in specs and not specs[t].sources and not specs[t].parents}
    abstract |= {n for n in reached if n in specs and not specs[n].parents}
    # A template's children are its pieces. A piece is classified as part of an instantiation and never on its own, so a piece
    # that states no path, which an instantiation's child gives, is no error in the template.
    pieces: set = set()
    changed = True
    while changed:
        changed = False
        for node, spec in specs.items():
            if node not in pieces and spec.parents and all(p in abstract or p in pieces for p in spec.parents):
                pieces.add(node)
                changed = True
    pathless: set = set()
    for node in list(specs):
        spec = specs[node]
        if node in refused:
            del specs[node]  # its finding is already made
            continue
        if node in abstract:
            continue  # a template is classified only as part of each instantiation it is merged into
        kind, finding = _classify(g, spec, specs)
        if finding is not None:
            if node in pieces and (finding.code == "NoValue" or (finding.code == "LookupIncomplete" and spec.data_ref is None)):
                pathless.add(node)
            else:
                findings.append(finding)
            del specs[node]
        else:
            specs[node] = replace(spec, kind=kind)
    dropped: list = []
    for event in events:
        holder = event.node
        if holder in abstract or holder in pieces or holder not in specs:
            continue
        gone = [c for c in event.carried if c in pathless]
        for child in gone:
            findings.append(Finding("TemplateChildNotBound", str(holder), f"it gives nothing for {child.n3()} of its template {event.template.n3()}, which states no path, so nothing is written for it", Severity.WARNING))
            dropped.append((holder, child))
        if gone:
            specs[holder] = replace(specs[holder], children=tuple(c for c in specs[holder].children if c not in gone))
    if trace is not None:
        trace.update(events=events, dropped=dropped, abstract=abstract, pieces=pieces, reached=reached, refused=refused, indexed=indexed, own=own, specs=dict(specs), prefixes=library_prefixes, findings=findings)

    # --- confidence (§9.4) -------------------------------------------------------------------------------------------
    if min_confidence is not None:
        for node, value in effective_confidence(specs).items():
            if value < min_confidence and node in specs:
                findings.append(Finding("BelowConfidence", str(node), f"effective confidence {value:.2f} is below {min_confidence:.2f}"))
                del specs[node]

    # A child of a removed node is unreachable.
    changed = True
    while changed:
        changed = False
        for node, spec in list(specs.items()):
            if spec.parents and not any(p in specs for p in spec.parents):
                findings.append(Finding("ParentNotCompiled", str(node), "no parent of it is compiled: " + ", ".join(p.n3() for p in spec.parents), Severity.WARNING))
                del specs[node]
                changed = True

    return Reading(scheme, mode, declared, specs, findings, abstract | {c for c in template_children if c in specs} | {n for n in reached if n in specs},
                   {n: p for n, p in node_prefixes.items()})


def _merge(instance: Spec, template: Spec, children: tuple) -> Spec:
    """An instantiation's own values first, the template's where it gives none (MORK's README section 5.5). `children` are its own,
    then the template's that no own child stands for (`_correlate`)."""
    def pick(a, b):
        return a if a not in (None, (), {}) else b

    strata = Strata(
        {**template.strata.tbox, **instance.strata.tbox},
        {**template.strata.rbox, **instance.strata.rbox},
        {**template.strata.abox, **instance.strata.abox},
    )
    return replace(
        instance,
        strata=strata,
        children=children,
        sources=pick(instance.sources, template.sources),
        data_ref=pick(instance.data_ref, template.data_ref),
        data_ref_text=pick(instance.data_ref_text, template.data_ref_text),
        data_inline=pick(instance.data_inline, template.data_inline),
        concept_name=pick(instance.concept_name, template.concept_name),
        name_template=pick(instance.name_template, template.name_template),
        individual_iri=pick(instance.individual_iri, template.individual_iri),
        identity=pick(instance.identity, template.identity),
        deferred=pick(instance.deferred, template.deferred),
        lookup_path=pick(instance.lookup_path, template.lookup_path),
        weighting=pick(instance.weighting, template.weighting),
        types=pick(instance.types, template.types),
        broader=pick(instance.broader, template.broader),
        lookup_datatype=pick(instance.lookup_datatype, template.lookup_datatype),
        domains=pick(instance.domains, template.domains),
        ranges=pick(instance.ranges, template.ranges),
        guard=pick(instance.guard, template.guard),
        identity_rule=pick(instance.identity_rule, template.identity_rule),
        value=pick(instance.value, template.value),
        joins=pick(instance.joins, template.joins),
        join_cardinality=pick(instance.join_cardinality, template.join_cardinality),
        link_cardinality=pick(instance.link_cardinality, template.link_cardinality),
        unmatched_severity=pick(instance.unmatched_severity, template.unmatched_severity),
        reports_unmatched=pick(instance.reports_unmatched, template.reports_unmatched),
        member_ref=pick(instance.member_ref, template.member_ref),
        member_ref_text=pick(instance.member_ref_text, template.member_ref_text),
        member_name=pick(instance.member_name, template.member_name),
        data_member=instance.data_member or template.data_member,
    )


def _classify(g: Graph, spec: Spec, specs: dict) -> tuple[Kind, Optional[Finding]]:
    """The node's role, from Definition 10.7's case analysis in the order `mork2rml` uses, so both backends read a
    graph alike. A node that fits no case is an error, never a guess."""
    node, s = str(spec.node), spec.strata
    for box, name in ((s.tbox, "T-Box"), (s.rbox, "R-Box"), (s.abox, "A-Box")):
        if "narrow" in box:
            return Kind.DATUM, Finding("NarrowMatch", node, f"a narrow {name} match says the target is narrower than the source, so a compiled mapping would claim more than the source says")
    has_value = spec.data_ref is not None or spec.data_inline is not None or spec.data_member or "exact" in s.abox or "broad" in s.abox
    rbox = s.rbox.get("exact") or s.rbox.get("inverse") or s.rbox.get("broad")
    if (spec.node, RDF.type, MORK.Lookup) in g or spec.lookup_path is not None:
        if rbox is None or "exact" not in s.tbox or spec.data_ref is None:
            return Kind.LOOKUP, Finding("LookupIncomplete", node, "a lookup needs an R-Box match, the reference class as mork:exactTBoxMatch and mork:dataRef")
        if spec.lookup_path is None and spec.data_inline is not None and str(spec.data_inline) != "":
            return Kind.LOOKUP, Finding("LookupInline", node, "a lookup's own mork:dataInline may only be \"\", which matches on the reference individual's name")
        return Kind.LOOKUP, None
    if (spec.domains or spec.ranges) and set(s.rbox) - {"broad"}:
        return Kind.ASSERTION, Finding("AxiomsOnExistingProperty", node, "domain and range axioms are made only for a property the mapping creates with a broad R-Box match, never for an existing one")
    if (spec.node, RDF.type, MORK.DeferredContext) in g and not (s.tbox or s.rbox or s.abox):
        return Kind.CONTEXT, None
    if spec.joins:
        return Kind.JOIN, _join_finding(spec, rbox)
    if spec.member_ref is not None:
        return Kind.CONTEXTUAL, _member_finding(spec, rbox, specs)
    if spec.data_member:
        if spec.data_ref is not None or spec.data_inline is not None or s.abox or rbox is None or spec.parent is None:
            return Kind.ASSERTION, Finding("MemberValueIncomplete", node, "a mapping that states mork:dataMember writes the member as its value with an R-Box match beneath a datum that states mork:memberRef, and states no other value")
        return Kind.ASSERTION, None
    if spec.identity_rule is not None:
        if spec.identity_rule != MORK.SourceNodeIdentity:
            return Kind.SOURCE_NODE, Finding("IdentityRuleUnknown", node, f"{spec.identity_rule.n3()} is not an identity rule the compiler knows. It knows mork:SourceNodeIdentity")
        return Kind.SOURCE_NODE, None
    if spec.value is not None:
        if rbox is None or spec.parent is None or has_value:
            return Kind.DERIVATION, Finding("DerivationIncomplete", node, "a derived value is written on its parent's target node by an R-Box match, and takes no other value: no mork:dataRef, mork:dataInline or A-Box match")
        return Kind.DERIVATION, None
    applicative = _iri(g, spec.node, MORK.broaderApplicative)
    if applicative is not None or (spec.deferred is not None and spec.parent is not None and rbox is not None and not has_value):
        if rbox is None:
            return Kind.CONTEXTUAL, Finding("NoGluingProperty", node, "a contextual mapping names the property that joins it to its parent with an R-Box match")
        return Kind.CONTEXTUAL, None
    if rbox is not None and has_value and not s.tbox and spec.deferred is None and spec.parent is not None:
        # A datum whose value is a literal or an existing individual is that value on its parent, not a new node.
        return Kind.ASSERTION, None
    if spec.deferred is not None or (spec.node, RDF.type, MORK.Datum) in g:
        return Kind.DATUM, None
    if "broad" in s.tbox:
        return Kind.CLASS_CREATION, None
    if "exact" in s.tbox and rbox is None:
        return Kind.CLASS_REFERENCE, None
    if rbox is not None and set(s.rbox) == {"broad"} and spec.parent is None and not has_value and not spec.children:
        return Kind.PROPERTY_CREATION, None
    if rbox is not None:
        if spec.parent is None:
            return Kind.ASSERTION, Finding("NoParent", node, "a property assertion is made on its parent's target node, and this mapping has no parent")
        if not has_value and not any(specs[c].strata.abox for c in spec.children if c in specs):
            return Kind.ASSERTION, Finding("NoValue", node, "a property assertion takes its value from mork:dataRef, mork:dataInline, an A-Box match or correspondences beneath it")
        return Kind.ASSERTION, None
    parent = specs.get(spec.parent) if spec.parent is not None else None
    if s.abox and parent is not None and parent.strata.rbox:
        if not spec.sources:
            return Kind.CORRESPONDENCE, Finding("CorrespondenceSource", node, "a correspondence names the source individual it is for with mork:mappingFor")
        return Kind.CORRESPONDENCE, None
    if s.abox:
        return Kind.CORRESPONDENCE, Finding("CorrespondenceUnused", node, "a correspondence is a row of its parent assertion's table, and this one has no parent", Severity.WARNING)
    return Kind.DATUM, Finding("Unclassified", node, "matches no case of the compiler: no T-Box, R-Box or A-Box match, and no datum")


def _member_finding(spec: Spec, rbox, specs: dict) -> Optional[Finding]:
    """Why a datum that states `mork:memberRef` is no datum made for each member, or None where it is one (§7.12)."""
    node = str(spec.node)
    if rbox is None:
        return Finding("NoGluingProperty", node, "a datum made for each member names the property that joins it to its parent with an R-Box match")
    parent = specs.get(spec.parent) if spec.parent is not None else None
    if parent is None or parent.identity_rule != MORK.SourceNodeIdentity or parent.parents:
        return Finding("MemberIncomplete", node, "a datum made for each member sits beneath a root datum that takes mork:SourceNodeIdentity, since the members are those of the node it iterates")
    if spec.identity_rule not in (None, MORK.MemberIdentity):
        return Finding("IdentityRuleUnknown", node, f"{spec.identity_rule.n3()} is not an identity rule a datum made for each member takes. It takes mork:MemberIdentity or none")
    if spec.identity_rule == MORK.MemberIdentity and (spec.identity is not None or spec.member_name is not None or spec.concept_name or spec.individual_iri is not None):
        return Finding("MemberIncomplete", node, "a datum whose node is the member states no identity template, member name, concept name or individual IRI, since it mints nothing")
    return None


def _join_finding(spec: Spec, rbox) -> Optional[Finding]:
    """Why a datum that states `mork:joinsOn` is no join, or None where it is one (§7.10)."""
    node = str(spec.node)
    if spec.identity_rule != MORK.SourceNodeIdentity:
        return Finding("JoinIncomplete", node, "a join datum takes the node it finds, so it states mork:identityRule mork:SourceNodeIdentity")
    if any(condition[0] is None or condition[2] is None for condition in spec.joins):
        return Finding("JoinIncomplete", node, "a join condition names both mork:parentRef and mork:ownRef, each a path that parses")
    if rbox is None or spec.parent is None or not spec.sources:
        return Finding("JoinIncomplete", node, "a join datum names the class it iterates with mork:mappingFor, sits beneath a parent, and writes its link with an R-Box match")
    if spec.join_cardinality not in (MORK.AtMostOneMatch, MORK.AnyNumberOfMatches):
        return Finding("JoinIncomplete", node, "a join datum states mork:joinCardinality, mork:AtMostOneMatch or mork:AnyNumberOfMatches")
    if spec.link_cardinality not in (None, MORK.AtMostOneMatch, MORK.AnyNumberOfMatches):
        return Finding("JoinIncomplete", node, "a join datum states mork:linkCardinality, mork:AtMostOneMatch or mork:AnyNumberOfMatches, or none")
    if spec.reports_unmatched is None:
        return Finding("JoinIncomplete", node, "a join datum states mork:reportsUnmatched, true or false")
    if spec.unmatched_severity not in (None, MORK.WarningFinding, MORK.InfoFinding):
        return Finding("JoinIncomplete", node, "a join datum states mork:unmatchedSeverity, mork:WarningFinding or mork:InfoFinding, or none")
    if spec.children:
        return Finding("JoinWrites", node, "a join writes its link and nothing beneath it, so no mapping may sit beneath a join datum")
    return None


def effective_confidence(specs: dict) -> dict:
    """MORK's rule: a node's local confidence times the least of its children's, a node with no weighting counting as
    certain (README §9.4). Values are 0 to 1."""
    out: dict = {}

    def of(node, seen=()):
        if node in out:
            return out[node]
        spec = specs[node]
        local = (spec.weighting / 100) if spec.weighting is not None else 1.0
        kids = [of(c, seen + (node,)) for c in spec.children if c in specs and c not in seen]
        out[node] = local * (min(kids) if kids else 1.0)
        return out[node]

    for node in sorted(specs, key=str):
        of(node)
    return out


@dataclass(frozen=True)
class Yielded:
    """What a deferred reference stands for (README §7.5): a name the referrer's base resolves, a name template
    evaluated over the referrer's focus, or the outcome of another mapping."""

    name: Optional[str] = None       # a constant name or IRI, as mork:conceptName or mork:individualIRI gives it
    template: Optional[str] = None   # a name template
    outcome: Optional[URIRef] = None  # the mapping whose outcome is yielded


def _named(spec: Spec) -> Optional[Yielded]:
    if spec.individual_iri is not None:
        return Yielded(name=str(spec.individual_iri))
    if spec.name_template:
        return Yielded(template=spec.name_template)
    if spec.concept_name:
        return Yielded(name=spec.concept_name)
    return None


def resolve(g: Graph, term: URIRef, own: Spec, specs: dict) -> Optional[Yielded]:
    """A deferred reference in a match, or None when `term` is an ordinary term of the target vocabulary.

    `mork:DeferredConceptIRI` names what `own` itself names, and `mork:DeferredClassDefinition` the class created by the
    mapping `own` defers to. A `mork:DeferredContext` yields the IRI its own name gives when it yields
    `mork:DeferredConceptIRI`, else the outcome of the mapping it yields or that yields it. A mapping named directly
    stands for its outcome."""
    if term == MORK.DeferredConceptIRI:
        return _named(own) or Yielded()
    if term == MORK.DeferredClassDefinition:
        return Yielded(outcome=own.deferred) if own.deferred is not None else Yielded()
    if (term, RDF.type, MORK.DeferredContext) not in g:
        return Yielded(outcome=term) if term in specs and specs[term].kind is not Kind.CONTEXT else None
    yielded = _iri(g, term, MORK.yieldConcept)
    if yielded in (MORK.DeferredConceptIRI, MORK.DeferredClassDefinition):
        context = specs.get(term)
        if context is not None and (named := _named(context)) is not None:
            return named
        name = _text(g, term, MORK.conceptName) or _text(g, term, MORK.individualName)
        return Yielded(name=name) if name else Yielded()
    if yielded is not None:
        return Yielded(outcome=yielded)
    return Yielded(outcome=next((m for m in sorted(g.subjects(MORK.yieldConcept, term), key=str) if m in specs), None))


def iter_roots(specs: dict) -> Iterable[Spec]:
    return (specs[n] for n in sorted(specs, key=str) if not specs[n].parents)
