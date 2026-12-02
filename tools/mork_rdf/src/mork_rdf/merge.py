# SPDX-License-Identifier: MPL-2.0
"""A scheme with its templates merged in (README §8.2): a MORK graph in and an equivalent MORK graph out, in which every
template the scheme instantiates, from its own part or from a library it reads, is merged into its instantiations, and no
`mork:templateMapping`, `mork:templateBinding` or `mork:readsLibrary` is left. It is a step on the source, the first a
lowering of MORK takes, so it is pure, makes no choice that belongs to a backend and gives the same graph for the same input.

It decides nothing of its own. `read.read` decides what stands for what, which values an instantiation takes from its
template and which children are given nothing, and this module writes those decisions as triples. A template's child that
no child of the instantiation stands for is copied into the instantiation as a node of its own, named from the node it
is placed under, a part of its library's IRI and the child's local name (`copy_iri`), which says where it came from with
`prov:wasDerivedFrom` and `prov:wasInfluencedBy`. A node that takes values from a template says so the same way. A prefix
a library declares that clashes with the scheme's, or with an earlier library's, is renamed, and every path and name taken
from the library is written with the new prefix (README §8.2)."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Optional

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import RDF, XSD

from .model import MORK, SH, Finding, Severity, local
from .read import _EXPRESSIONS, Kind, _is_collection, _members, _ordered, prefixes, read

PROV_NS = "http://www.w3.org/ns/prov#"
WAS_DERIVED_FROM, WAS_INFLUENCED_BY = URIRef(PROV_NS + "wasDerivedFrom"), URIRef(PROV_NS + "wasInfluencedBy")

# The Spec field of each value a mapping takes from its template, and the properties that state it.
_FIELDS = (
    ("sources", ("mappingFor",)), ("data_ref", ("dataRef",)), ("data_inline", ("dataInline",)),
    ("concept_name", ("conceptName", "individualName")), ("name_template", ("conceptFQNameTemplate", "conceptNameTemplate")),
    ("individual_iri", ("individualIRI",)), ("deferred", ("deferredMapping",)), ("lookup_path", ("referenceDataPath",)),
    ("weighting", ("weighting",)), ("types", ("exactTBoxMatch",)), ("broader", ("broadTBoxCategoryMatch",)),
    ("lookup_datatype", ("lookupDatatype",)), ("domains", ("assertsPropertyDomains",)), ("ranges", ("assertsPropertyRanges",)),
    ("guard", ("appliesWhen",)), ("identity_rule", ("identityRule",)), ("value", ("valueExpression",)), ("joins", ("joinsOn",)),
    ("join_cardinality", ("joinCardinality",)), ("link_cardinality", ("linkCardinality",)),
    ("unmatched_severity", ("unmatchedSeverity",)), ("reports_unmatched", ("reportsUnmatched",)),
    ("member_ref", ("memberRef",)), ("member_name", ("memberName",)), ("data_member", ("dataMember",)),
)
_STRATA = {
    "tbox": {"exact": "exactTBoxMatch", "broad": "broadTBoxCategoryMatch", "narrow": "narrowTBoxCategoryMatch"},
    "rbox": {"exact": "exactRBoxMatch", "inverse": "inverseRBoxMatch", "broad": "broadRBoxCategoryMatch", "narrow": "narrowRBoxCategoryMatch"},
    "abox": {"exact": "exactABoxMatch", "broad": "broadABoxCategoryMatch", "narrow": "narrowABoxCategoryMatch"},
}
_STRUCTURE = (MORK.templateMapping, MORK.templateBinding)
_KEPT_FINDINGS = {"LibraryNotGiven", "TemplateNotRead", "TemplateChildNotBound", "TemplateIndexRepeated"}
# The texts that hold a path, a prefixed name or a name template, which a library writes with its own prefixes.
_PATHS = (MORK.dataRef, MORK.memberRef, MORK.parentRef, MORK.ownRef)
_NAMES = (MORK.conceptName, MORK.individualName)
_NAME_TEMPLATES = (MORK.conceptFQNameTemplate, MORK.conceptNameTemplate)
_TOKEN = re.compile(r"<[^<>\s]*>|\"[^\"]*\"|'[^']*'|([A-Za-z][A-Za-z0-9_.-]*):")
_PLACEHOLDER = re.compile(r"(\$\{)([^}]+)(\})|(\{\$)([^}]+)(\})")


@dataclass(frozen=True)
class MergedScheme:
    """The graph, and what the merge found: a library not given, a template not read, a child given nothing, a template that
    states an index twice, a prefix that still clashes after it is renamed, and a copy whose name is taken."""

    graph: Graph
    findings: tuple


def part_of(iri: URIRef | str) -> str:
    """The part of a library's IRI that names its copies and renames its prefixes, its last segment after a `#` or a `/`, with
    a separator that ends the IRI dropped. A character that a prefix or a local name could not hold is written `_`."""
    text = str(iri).rstrip("#/")
    return re.sub(r"[^A-Za-z0-9_-]", "_", text.rsplit("#", 1)[-1].rsplit("/", 1)[-1])


def copy_iri(parent: URIRef, child: URIRef, library: Optional[URIRef] = None) -> URIRef:
    """The node a template's child becomes under `parent`, the node it is placed under: the parent's IRI, the part of the
    child's library's IRI (`part_of`) and the child's local name, joined with `_`, as `https://example.org/shop#Thing_common_Name`
    for the child `Name` of the library `.../common` under `https://example.org/shop#Thing`. The name stays whole when it is read
    after its last `#` or `/`, as a compiler reads it. A child of a copy is named the same way from the copy. A child of
    the scheme's own part has no library, so it is named from the parent and its local name alone, `.../shop#Thing_Name`."""
    return URIRef("_".join([str(parent), *([part_of(library)] if library is not None else []), local(child)]))


def rename_in_path(text: str, renames: dict) -> str:
    """A path written with prefixes, with each prefix in `renames` written with its new name. A prefix is the name before a
    `:` outside an IRI in angle brackets and outside a quotation, so what a path of a source format other than RDF's holds
    that is not a prefix is left as it is."""
    return _TOKEN.sub(lambda m: renames[m.group(1)] + ":" if m.group(1) in renames else m.group(0), text)


def rename_in_name(text: str, renames: dict) -> str:
    prefix, _, rest = text.partition(":")
    return f"{renames[prefix]}:{rest}" if rest and prefix in renames else text


def rename_in_name_template(text: str, renames: dict) -> str:
    def sub(m):
        head, body, tail = (m.group(1), m.group(2), m.group(3)) if m.group(1) else (m.group(4), m.group(5), m.group(6))
        return head + rename_in_path(body, renames) + tail

    return _PLACEHOLDER.sub(sub, text)


def _owners(given: Graph, reached: dict) -> dict:
    """The library each node is read with the prefixes of: a mapping the scheme reaches in a library, an expression of its
    identity or value, and a join condition of it. A node two libraries reach belongs to the first by IRI."""
    out: dict = {}
    for node, library in sorted(reached.items(), key=lambda kv: str(kv[0])):
        out.setdefault(node, library)
        roots = list(given.objects(node, MORK.identityTemplateMapping)) + list(given.subjects(MORK.resolvesIdentityFor, node)) + list(given.objects(node, MORK.valueExpression))
        for condition in given.objects(node, MORK.joinsOn):
            out.setdefault(condition, library)
        stack = sorted((r for r in roots if isinstance(r, (URIRef, BNode))), key=str)
        while stack:
            expression = stack.pop()
            if expression in out or not any((expression, RDF.type, t) in given for t in _EXPRESSIONS):
                continue
            out[expression] = library
            stack += sorted((o for _, o in given.predicate_objects(expression) if isinstance(o, (URIRef, BNode))), key=str)
    return out


def merge_templates(g: Graph, scheme: URIRef | str, libraries: Iterable[Graph] = (), *, at: Optional[datetime] = None,
                    target_vocabulary: Optional[Graph] = None) -> MergedScheme:
    """`scheme` of `g`, with the libraries it reads taken from `libraries` or from `g`, as one MORK graph with no template left.
    Everything the scheme needs is in it, its own mappings merged and its concepts, sources and expressions as they were. The
    mappings of other schemes and every library's are not. A path or a name a library wrote is read with the library's
    prefixes, so the prefixes of each library the scheme reads are declared on the scheme. A prefix that the scheme or an earlier
    library, in the order of their IRIs, declares with another namespace is renamed, `src` of the library `.../common` becoming
    `src_common`, and every path and name taken from that library is written with the new prefix. A renamed prefix that clashes
    again is an error naming both. `at` is the instant the mappings in force are read at, as in `compile_scheme`, and None
    takes every mapping as in force."""
    scheme = URIRef(scheme)
    given = Graph()
    for part in (g, *libraries):
        given += part
    for prefix, namespace in g.namespaces():
        given.bind(prefix, namespace, override=False)
    out, findings = Graph(), []
    for prefix, namespace in given.namespaces():
        out.bind(prefix, namespace, override=False)
    if (scheme, RDF.type, MORK.MappingLibrary) in given:
        findings.append(Finding("LibraryNotCompiled", str(scheme), "a library's mappings are templates, merged into the schemes that instantiate them, so nothing is merged for the library itself", Severity.INFO))
        return MergedScheme(out, tuple(sorted(set(findings))))
    trace: dict = {}
    reading = read(given, scheme, at, target_vocabulary, None, source_format=None, parse_path=lambda text, declared: text, trace=trace, raw=True)
    findings += [f for f in trace.get("findings", reading.findings) if f.code in _KEPT_FINDINGS]
    own, reached, abstract, pieces, specs = trace["own"], trace["reached"], trace["abstract"], trace["pieces"], trace["specs"]
    own_set = set(own)
    gone = (abstract | pieces | trace["indexed"]) & own_set
    libraries_given = set(given.subjects(RDF.type, MORK.MappingLibrary))
    other_schemes = {s for s, o in given.subject_objects(MORK.mappingScheme) if o != scheme}
    declared_by_libraries = {d for lib in libraries_given for d in given.objects(lib, SH.declare)}

    def skip(s, p, o) -> bool:
        if s in reached or s in gone or s in libraries_given or s in declared_by_libraries:
            return True
        if s in other_schemes and s not in own_set:
            return True
        if s in own_set and p in _STRUCTURE:
            return True
        if p == MORK.readsLibrary:
            return True
        return o in gone and p in (MORK.compositeNarrowerMapping, MORK.referenceDataMapping) or s in gone

    base = [t for t in given if not skip(*t)]

    # The libraries' prefixes, declared on the scheme and renamed where they clash. A library is taken after the scheme and
    # after each library whose IRI sorts before it, so what is renamed does not depend on the order of the input.
    declared = dict(prefixes(given, scheme))
    holders = {prefix: scheme.n3() for prefix in declared}
    renames: dict = {}
    for library, mine in sorted(trace["prefixes"].items(), key=lambda kv: str(kv[0])):
        renames[library] = {}
        for prefix, namespace in sorted(mine.items()):
            name = prefix
            if name in declared and declared[name] != namespace:
                name = f"{prefix}_{part_of(library)}"
                renames[library][prefix] = name
                if name in declared and declared[name] != namespace:
                    findings.append(Finding("PrefixRenameClash", str(scheme), f"{library.n3()} declares {prefix} as {namespace}, which {holders[prefix]} declares as {declared[prefix]}, so it is renamed {name}, which {holders[name]} declares as {declared[name]}, so a path or a name that {library.n3()} writes with {prefix} cannot be merged in"))
                    continue
            if name not in declared:
                declared[name], holders[name] = namespace, library.n3()
                holder = BNode("p" + hashlib.sha256(f"{name}\n{namespace}".encode("utf-8")).hexdigest()[:24])
                out.add((scheme, SH.declare, holder))
                out.add((holder, SH.prefix, Literal(name)))
                out.add((holder, SH.namespace, Literal(namespace, datatype=XSD.anyURI)))
    owners = _owners(given, trace["reached"])

    def written(node, p, o):
        """What `o` is where `node` is a library's and states `p` with a path or a name, written with the library's prefixes
        as renamed."""
        found = renames.get(owners.get(node), {})
        if not found or not isinstance(o, Literal):
            return o
        if p in _PATHS:
            return Literal(rename_in_path(str(o), found), datatype=o.datatype, lang=o.language)
        if p in _NAMES:
            return Literal(rename_in_name(str(o), found), datatype=o.datatype, lang=o.language)
        if p in _NAME_TEMPLATES:
            return Literal(rename_in_name_template(str(o), found), datatype=o.datatype, lang=o.language)
        return o
    # What each node holds after the merge: its own triples and what it took in, so a template read later has the values it took.
    extra: dict = {}
    events = trace["events"]

    def held(node) -> list:
        return [(p, written(node, p, o)) for _, p, o in given.triples((node, None, None))] + extra.get(node, [])

    def objects(node, predicate) -> list:
        return sorted((o for p, o in held(node) if p == predicate), key=str)

    for event in events:
        node, before, after = event.node, event.before, event.after
        add = extra.setdefault(node, [])
        for field_name, names in _FIELDS:
            old, new = getattr(before, field_name), getattr(after, field_name)
            if field_name == "data_member":
                gives = new and not old
            else:
                gives = old in (None, (), {}) and new not in (None, (), {})
            if gives:
                for name in names:
                    add += [(MORK[name], o) for o in objects(event.template, MORK[name])]
        for stratum, degrees in _STRATA.items():
            for degree, property_name in degrees.items():
                term = getattr(after.strata, stratum).get(degree)
                if term is not None and getattr(before.strata, stratum).get(degree) != term:
                    add.append((MORK[property_name], term))
        if before.identity is None and after.identity is not None:
            add.append((MORK.identityTemplateMapping, after.identity))
        add.append((WAS_DERIVED_FROM, event.template))
        add += [(WAS_DERIVED_FROM, o) for o in objects(event.template, WAS_DERIVED_FROM)]  # what the template took in, in turn
        if event.top != node:
            add.append((WAS_INFLUENCED_BY, event.top))

    for s_, p_, o_ in base:
        out.add((s_, p_, written(s_, p_, o_)))
    for node, added in sorted(extra.items(), key=lambda kv: str(kv[0])):
        if node in own_set and node not in gone:
            for p, o in added:
                out.add((node, p, o))

    # Children: an instantiation's own children stay, and a template's child it was given as its own is copied under it.
    def structure(parent, child) -> list:
        """The ways `child` is attached to `parent`, as (forward property or None, inverse property or None)."""
        forms = [(p, None) for p in (MORK.compositeNarrowerMapping, MORK.referenceDataMapping) if (parent, p, child) in given]
        forms += [(None, p) for p in (MORK.compositeBroaderMapping, MORK.broaderApplicative) if (child, p, parent) in given]
        if any(_is_collection(given, c) and child in _members(given, c) for c in given.objects(parent, MORK.compositeNarrowerMapping)):
            forms.append((MORK.compositeNarrowerMapping, None))
        return forms or [(MORK.compositeNarrowerMapping, None)]

    def origin_of(child, preferred):
        """The node `child` is attached to in the graph given, which is where its attachment is read from."""
        parents = specs[child].parents
        return preferred if preferred in parents else (parents[0] if parents else child)

    made: dict = {}  # the name of each copy -> the node it is placed under and the child it copies
    held_nodes = {s_ for s_ in out.subjects()}

    def mint(parent, child) -> Optional[URIRef]:
        """The name of `child` copied under `parent`, or None, with an error naming both, where another copy has it or the graph
        holds a node of that name. Nothing is then copied under the name."""
        name = copy_iri(parent, child, trace["reached"].get(child))
        if name in made:
            other_parent, other_child = made[name]
            findings.append(Finding("CopyNameClash", str(parent), f"{child.n3()} copied under {parent.n3()} and {other_child.n3()} copied under {other_parent.n3()} are both named {name.n3()}, so the second is not copied"))
        elif name in held_nodes:
            findings.append(Finding("CopyNameClash", str(parent), f"{child.n3()} copied under {parent.n3()} would be named {name.n3()}, which is a node the merged graph already holds, so it is not copied"))
        else:
            made[name] = (parent, child)
            return name
        return None

    def copy(minted, child, origin, placed_under) -> None:
        for p, o in held(child):
            if p in _STRUCTURE or p == MORK.mappingScheme or p == MORK.compositeNarrowerMapping and _is_collection(given, o) or o == origin and p in (MORK.compositeBroaderMapping, MORK.broaderApplicative):
                continue
            if p in (MORK.compositeNarrowerMapping, MORK.referenceDataMapping) and o in specs:
                continue  # its children are copied below
            out.add((minted, p, o))
        out.add((minted, MORK.mappingScheme, scheme))
        spec = specs[child]
        if spec.kind in (Kind.DATUM, Kind.CONTEXTUAL) and not (spec.concept_name or spec.name_template or spec.individual_iri or spec.identity or spec.identity_rule):
            # a datum that names itself from its node's name, which the copy's name no longer is, keeps the name it had
            out.add((minted, MORK.conceptName, Literal(local(child))))
        out.add((minted, WAS_DERIVED_FROM, child))
        top = tops.get(placed_under, placed_under)
        out.add((minted, WAS_INFLUENCED_BY, top))
        tops[minted] = top
        for forward, inverse in structure(origin, child):
            out.add((placed_under, forward, minted)) if forward is not None else out.add((minted, inverse, placed_under))
        for grandchild in specs[child].children:
            if grandchild in specs and (name := mint(minted, grandchild)) is not None:
                copy(name, grandchild, origin_of(grandchild, child), minted)

    tops: dict = {}
    for event in events:
        tops.setdefault(event.node, event.top)
    carried_in: dict = {}
    for event in events:
        if event.node in gone or event.node not in specs:
            continue
        carried_in.setdefault(event.node, set()).update(event.carried)
    for node in sorted(carried_in, key=str):
        final = specs[node].children
        ordered = _ordered(given, node)
        if ordered is not None:
            for collection in [o for o in given.objects(node, MORK.compositeNarrowerMapping) if _is_collection(given, o)]:
                out.remove((node, MORK.compositeNarrowerMapping, collection))
            for child in ordered:
                out.add((node, MORK.compositeNarrowerMapping, child))
        for child in final:
            if child in carried_in[node] and child in specs and (name := mint(node, child)) is not None:
                copy(name, child, origin_of(child, None), node)
    # a child merged into by a pair keeps its own IRI, and the nodes a dropped child would have been are not written
    return MergedScheme(out, tuple(sorted(set(findings))))


def merge_all(g: Graph, libraries: Iterable[Graph] = (), *, at: Optional[datetime] = None, target_vocabulary: Optional[Graph] = None) -> MergedScheme:
    """Every scheme of `g` merged by `merge_templates`, and what is not a mapping of a scheme or a library kept, as one graph, for a
    compiler that compiles every mapping of the graph it is given. A library and its members are left out, since a compiler
    reads a library's templates only through the scheme that instantiates them."""
    given = Graph()
    for part in (g, *libraries):
        given += part
    for prefix, namespace in g.namespaces():
        given.bind(prefix, namespace, override=False)
    library_nodes = set(given.subjects(RDF.type, MORK.MappingLibrary))
    members = {s for s, o in given.subject_objects(MORK.mappingScheme) if o in library_nodes}
    out = Graph()
    for prefix, namespace in given.namespaces():
        out.bind(prefix, namespace, override=False)
    for s, p, o in given:
        if s not in library_nodes and s not in members and p != MORK.readsLibrary:
            out.add((s, p, o))
    findings: list = []
    schemes = sorted({o for o in given.objects(None, MORK.mappingScheme) if isinstance(o, URIRef) and o not in library_nodes}, key=str)
    for scheme in schemes:
        merged = merge_templates(given, scheme, at=at, target_vocabulary=target_vocabulary)
        stale = {s for s in given.subjects(MORK.mappingScheme, scheme)}
        for s in stale:  # the scheme's own nodes are replaced by their merged form
            for t in list(out.triples((s, None, None))):
                out.remove(t)
        for t in list(out.triples((None, MORK.templateMapping, None))) + list(out.triples((None, MORK.templateBinding, None))):
            if t[0] in stale:
                out.remove(t)
        out += merged.graph
        findings += merged.findings
    return MergedScheme(out, tuple(sorted(set(findings))))
