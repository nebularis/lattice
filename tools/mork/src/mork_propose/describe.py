# SPDX-License-Identifier: MPL-2.0
"""One LATTICE term read deeply, where a card reads it in one line: its comment and its utility in full, where it sits,
the properties whose domain or range it is, its individuals, and the message of every shape that names it, which is
where a layer states the laws a mapping must keep. A proposing agent reads twenty terms this way rather than every
layer at length, so what it reads grows with the source and not with LATTICE."""

from __future__ import annotations

import functools
import re
from typing import Iterable, Optional

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, SKOS

from .cards import _layer_graph, _one

FND_UTILITY = URIRef("https://www.nebularis.org/neuro-semantic/lattice/foundation#utility")


@functools.lru_cache(maxsize=None)
def _shapes(module: str) -> Graph:
    import lattice_repo_catalogue as reader

    catalogue = reader.load()
    g = Graph()
    try:
        folder = catalogue.root / catalogue.module(module).directory("shapes")
    except (KeyError, ValueError):
        return g  # a module with no shapes
    for path in sorted(folder.glob("*.ttl")):
        g.parse(path, format="turtle")
    return g


def _members(g: Graph, node) -> list:
    """A class, or the members of an owl:unionOf."""
    if isinstance(node, URIRef):
        return [node]
    union = g.value(node, OWL.unionOf)
    return [m for m in g.items(union)] if union is not None else []


def _resolve(term: str, graphs: Iterable[Graph]) -> Optional[URIRef]:
    if "://" in term or term.startswith("urn:"):
        return URIRef(term)
    prefix, _, local = term.partition(":")
    for g in graphs:
        for p, ns in g.namespaces():
            if p == prefix:
                return URIRef(str(ns) + local)
    return None


def _messages(shapes: Graph, term: URIRef, curie: str) -> list[str]:
    """The message of each shape that targets the term, constrains it as a path or a class, lists it, or names it in its
    SPARQL, the nearest node's message first and never a message twice."""
    found: list[str] = []

    def add(node) -> None:
        for m in sorted(str(x) for x in shapes.objects(node, SH.message)):
            if m not in found:
                found.append(m)

    for shape in sorted(shapes.subjects(SH.targetClass, term), key=str):
        add(shape)
        for p in shapes.objects(shape, SH.property):
            add(p)
        for c in shapes.objects(shape, SH.sparql):
            add(c)
    for pred in (SH.path, SH["class"], SH.hasValue):
        for node in sorted(shapes.subjects(pred, term), key=str):
            add(node)
    # A name ends where a name character does not follow, so pty:Role never matches pty:RoleOccupancy.
    named = re.compile("(?:" + "|".join(re.escape(n) for n in (f"<{term}>", curie) if n) + r")(?![A-Za-z0-9_-])")
    for node, text in shapes.subject_objects(SH.select):
        if named.search(str(text)):
            add(node)
    return found


@functools.lru_cache(maxsize=8)
def _world(layers: tuple) -> tuple[Graph, Graph]:
    """The named layers merged, with every layer's prefixes, and their shapes merged. Cached, so never modified."""
    world, shapes = Graph(), Graph()
    for m in layers:
        layer = _layer_graph(m)
        world += layer
        for prefix, namespace in layer.namespaces():
            world.bind(prefix, namespace, override=False)
        shapes += _shapes(m)
    return world, shapes


def describe_term(term: str, layers: Iterable[str]) -> str:
    """The term, a CURIE such as ins:Permission or a full IRI, as it is declared in one of `layers`."""
    layers = list(layers)
    graphs = {m: _layer_graph(m) for m in layers}
    iri = _resolve(term, graphs.values())
    owner = next((m for m, g in graphs.items() if iri is not None and (iri, RDF.type, None) in g), None)
    if owner is None:
        raise ValueError(f"no layer of {', '.join(layers)} declares {term}")
    g = graphs[owner]
    world, shapes = _world(tuple(layers))
    nm = world.namespace_manager
    curie = lambda t: t.n3(nm) if isinstance(t, URIRef) else "a combination"
    kinds = sorted(curie(t) for t in g.objects(iri, RDF.type))
    lines = [f"# {curie(iri)} ({', '.join(kinds)}), in {owner}", f"label: {_one(g, iri, (RDFS.label, SKOS.prefLabel)) or '-'}"]
    for name, predicates in (("comment", (RDFS.comment, SKOS.definition)), ("utility", (FND_UTILITY,))):
        text = _one(g, iri, predicates)
        if text:
            lines.append(f"{name}: {' '.join(text.split())}")
    for name, pred in (("sub", RDFS.subClassOf), ("sub", RDFS.subPropertyOf), ("domain", RDFS.domain), ("range", RDFS.range),
                       ("inverse of", OWL.inverseOf), ("broader", SKOS.broader)):
        values = [curie(o) for o in sorted(g.objects(iri, pred), key=str) if isinstance(o, URIRef)]
        if values:
            lines.append(f"{name}: {', '.join(values)}")
    narrower = sorted(curie(s) for s in world.subjects(RDFS.subClassOf, iri) if isinstance(s, URIRef))
    if narrower:
        lines.append(f"narrower: {', '.join(narrower)}")
    as_domain = sorted({curie(p) + (f" -> {curie(world.value(p, RDFS.range))}" if world.value(p, RDFS.range) is not None else "")
                        for p, d in world.subject_objects(RDFS.domain) if iri in _members(world, d)})
    as_range = sorted({curie(p) + (f" from {curie(world.value(p, RDFS.domain))}" if world.value(p, RDFS.domain) is not None else "")
                       for p, r in world.subject_objects(RDFS.range) if iri in _members(world, r)})
    if as_domain:
        lines.append("properties of it: " + "; ".join(as_domain))
    if as_range:
        lines.append("properties to it: " + "; ".join(as_range))
    individuals = sorted(curie(s) for s in world.subjects(RDF.type, iri) if isinstance(s, URIRef))
    if individuals:
        lines.append(f"individuals: {', '.join(individuals)}")
    messages = _messages(shapes, iri, curie(iri))
    if messages:
        lines.append("laws and shapes:")
        lines += [f"- {' '.join(m.split())}" for m in messages]
    return "\n".join(lines) + "\n"


# ---- a template of a library (SVA-Q91) -------------------------------------------------------------------------------------

def _mcn_value(value, names) -> str:
    from rdflib import Literal

    if isinstance(value, Literal):
        text = str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t")
        if value.language:
            return f'"{text}"@{value.language}'
        if value.datatype and str(value.datatype) != "http://www.w3.org/2001/XMLSchema#string":
            return f'"{text}"^{names.curie(value.datatype)}'
        return f'"{text}"'
    return names.curie(value)


def template_mcn(g: Graph, template: URIRef, names) -> str:
    """The template and every mapping beneath it in MCN, which is what a proposal writes to instantiate it and what an author
    reads to see what it states. Each line is a node with the codes of the codebook, and a term the codebook has no code for is
    written as a CURIE. A node a template gives as a collection of its children is left to its members, which are written."""
    import mcn_codebook as cb
    from rdflib import BNode, Literal

    from .cards import MORK, _parts

    type_codes = {spec.curie: code for code, spec in cb.TYPES.items()}
    property_codes = {spec.curie: code for code, spec in cb.PROPERTIES.items() if spec.kind != cb.KIND_POLYMORPHIC}
    nodes, pending = [], [template]
    while pending:
        node = pending.pop(0)
        if node not in nodes:
            nodes.append(node)
            pending += [c for c in _parts(g, node) if (c, MORK.mappingScheme, None) in g]
    names.trail = set()
    lines = []
    for node in nodes:
        types = sorted(names.curie(t) for t in g.objects(node, RDF.type) if t != OWL.NamedIndividual and isinstance(t, URIRef))
        tokens = [names.curie(node), "+".join(type_codes.get(t, t) for t in types) or "M"]
        by_property: dict = {}
        for p, o in g.predicate_objects(node):
            if p == RDF.type or isinstance(o, BNode) or (p == MORK.compositeNarrowerMapping and (o, RDF.type, SKOS.OrderedCollection) in g):
                continue
            by_property.setdefault(p, []).append(o)
        order = {spec.curie: n for n, spec in enumerate(cb.PROPERTIES.values())}
        for p in sorted(by_property, key=lambda p: (order.get(names.curie(p), len(order)), names.curie(p))):
            curie = names.curie(p)
            values = sorted(by_property[p], key=lambda o: (isinstance(o, Literal), str(o), getattr(o, "language", None) or ""))
            tokens += [property_codes.get(curie, curie), ",".join(_mcn_value(o, names) for o in values)]
        lines.append(" ".join(tokens))
    predeclared = {ns: p for p, ns in cb.PREDECLARED_PREFIXES.items()}
    declarations = [f"@p {prefix}=<{ns}>" for prefix, ns in sorted(names.trail) if predeclared.get(ns) != prefix]
    return "\n".join(declarations + ["%X"] + lines) + "\n"


def describe_template(g: Graph, term: str) -> Optional[str]:
    """A template of the libraries of `g` in depth, a CURIE as its card gives it or an IRI: its definition, when to use it and
    its examples in full, what it writes, where it sits, its slots, and the template in MCN. None where `term` is no template
    of `g`, so the caller reads it as one of LATTICE's terms."""
    from .cards import MORK, _children, _is_slot, _parts, _read_templates, _writes

    cards, names, homes = _read_templates(g)
    card = next((c for c in cards if term in (c.curie, str(c.iri))), None)
    if card is None:
        return None
    t = card.iri
    lines = [f"# {card.curie} (template), in {', '.join(names.curie(h) for h in homes[t])}", f"label: {card.label}"]
    for name, predicate in (("definition", SKOS.definition), ("when to use", SKOS.scopeNote)):
        text = _one(g, t, (predicate,))
        if text:
            lines.append(f"{name}: {' '.join(text.split())}")
    examples = sorted({" ".join(str(o).split()) for o in g.objects(t, SKOS.example)})
    if examples:
        lines += ["examples:"] + [f"- {e}" for e in examples]
    parents = sorted((p for p in homes if t in _parts(g, p)), key=str)
    if parents:
        lines.append("part of: " + ", ".join(names.curie(p) for p in parents))
    used = sorted((o for o in g.objects(t, MORK.templateMapping) if isinstance(o, URIRef)), key=str)
    if used:
        lines.append("instantiates: " + ", ".join(names.curie(o) for o in used))
    writes = _writes(g, t, names)
    if writes:
        lines.append("writes: " + ", ".join(writes))
    slots = [c for c in _children(g, t) if _is_slot(g, c)]
    if slots:
        lines.append("slots, each for the instantiation to give a path, in a child of its own that names it with mork:templateBinding (mcn tb):")
        lines += [f"- {names.curie(c)} writes {' and '.join(_writes(g, c, names)) or 'nothing the template names'}" for c in slots]
    elif _is_slot(g, t) and any(w.startswith(("property", "inverse", "broader property")) for w in writes):
        lines.append("path: the instantiation gives it, on its own mapping")
    lines += ["mcn:", template_mcn(g, t, names).rstrip("\n")]
    return "\n".join(lines) + "\n"
