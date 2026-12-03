# SPDX-License-Identifier: MPL-2.0
"""Cards: an ontology or vocabulary in one line per term, generated from its RDF, so a proposing model reads a layer in a
few thousand tokens and never the layer's whole specification. A card is deterministic, built in milliseconds, and never
stored, so it cannot drift from the graph it is read from."""

from __future__ import annotations

import functools
import re
from dataclasses import dataclass
from typing import Iterable, Optional

from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, SKOS

MORK = Namespace("http://www.nebularis.org/ontologies/Mork#")

_KINDS = ((OWL.Class, "class"), (RDFS.Class, "class"), (OWL.ObjectProperty, "object property"),
          (OWL.DatatypeProperty, "datatype property"), (RDF.Property, "property"), (OWL.AnnotationProperty, None),
          (SKOS.Concept, "concept"), (OWL.NamedIndividual, "individual"))
_DEFINITIONS = (RDFS.comment, SKOS.definition)
_UTILITY = (URIRef("https://www.nebularis.org/neuro-semantic/lattice/foundation#utility"),)
_LABELS = (RDFS.label, SKOS.prefLabel)


@dataclass(frozen=True)
class Card:
    """One term: its CURIE, its kind, its label, its definition or its utility, whichever says more, and what places it."""

    iri: URIRef
    curie: str
    kind: str
    label: str
    definition: str
    places: tuple[str, ...]  # "sub X", "domain X", "range X", "broader X", "type X"
    prefixes: tuple[tuple[str, str], ...] = ()  # (prefix, namespace) of each CURIE the line uses beyond its own, which a card of a template needs

    def line(self) -> str:
        return " | ".join([self.curie, self.kind, self.label, self.definition, ", ".join(self.places)])


def _text(g: Graph, s) -> str:
    """A term's rdfs:comment or skos:definition, which says what it is, or its fnd:utility, which says how to use it and
    often states the law that governs it, whichever is longer, in full on one line. A term with neither has none."""
    found = [_one(g, s, _DEFINITIONS) or "", _one(g, s, _UTILITY) or ""]
    return " ".join(max(found, key=len).split()).replace(" | ", " / ")


def _one(g: Graph, s, predicates) -> Optional[str]:
    for p in predicates:
        values = sorted((str(o) for o in g.objects(s, p)), key=lambda v: (len(v) == 0, v))
        english = [str(o) for o in g.objects(s, p) if getattr(o, "language", None) in (None, "en")]
        if english:
            return sorted(english)[0]
        if values:
            return values[0]
    return None


def cards(g: Graph, within: Optional[Iterable[str]] = None) -> list[Card]:
    """The cards of every named class, property, concept and individual of `g`, those under the namespaces `within`
    when it is given, sorted by CURIE."""
    nm = g.namespace_manager
    spaces = tuple(within) if within else None
    curie = lambda t: t.n3(nm) if isinstance(t, URIRef) else str(t)
    out = {}
    for rdf_type, kind in _KINDS:
        for s in g.subjects(RDF.type, rdf_type):
            if not isinstance(s, URIRef) or s in out or (spaces and not str(s).startswith(spaces)):
                continue
            if kind is None:
                out[s] = None
                continue
            places = [f"sub {curie(o)}" for o in sorted(g.objects(s, RDFS.subClassOf), key=str) if isinstance(o, URIRef)]
            places += [f"sub {curie(o)}" for o in sorted(g.objects(s, RDFS.subPropertyOf), key=str) if isinstance(o, URIRef)]
            places += [f"domain {curie(o)}" for o in sorted(g.objects(s, RDFS.domain), key=str) if isinstance(o, URIRef)]
            places += [f"range {curie(o)}" for o in sorted(g.objects(s, RDFS.range), key=str) if isinstance(o, URIRef)]
            places += [f"broader {curie(o)}" for o in sorted(g.objects(s, SKOS.broader), key=str)]
            if kind in ("individual", "concept"):
                places += [f"type {curie(o)}" for o in sorted(g.objects(s, RDF.type), key=str)
                           if isinstance(o, URIRef) and o not in (OWL.NamedIndividual, SKOS.Concept)]
            label = _one(g, s, _LABELS) or str(s).rsplit("#", 1)[-1].rsplit("/", 1)[-1]
            out[s] = Card(s, curie(s), kind, label, _text(g, s), tuple(places))
    # An individual a vocabulary types only with one of its classes, such as qnt:Upper a qnt:BoundSense.
    classes = {c for c in g.subjects(RDF.type, OWL.Class)} | {c for c in g.subjects(RDF.type, RDFS.Class)}
    for s, cls in g.subject_objects(RDF.type):
        if isinstance(s, URIRef) and s not in out and cls in classes and (not spaces or str(s).startswith(spaces)):
            label = _one(g, s, _LABELS) or str(s).rsplit("#", 1)[-1].rsplit("/", 1)[-1]
            types = tuple(f"type {curie(o)}" for o in sorted(g.objects(s, RDF.type), key=str) if o in classes)
            out[s] = Card(s, curie(s), "individual", label, _text(g, s), types)
    return sorted((c for c in out.values() if c is not None), key=lambda c: c.curie)


def namespaces(entries: list[Card]) -> list[str]:
    """The prefix of each CURIE the cards use, with its namespace, so a proposal can declare them."""
    seen = {}
    for c in entries:
        prefix, _, local = c.curie.partition(":")
        if local and not c.curie.startswith("<"):
            seen.setdefault(prefix, str(c.iri)[: len(str(c.iri)) - len(local)])
        for prefix, namespace in c.prefixes:
            seen.setdefault(prefix, namespace)
    return [f"# prefix {p}: <{ns}>" for p, ns in sorted(seen.items())]


def render(title: str, entries: list[Card]) -> str:
    return "\n".join([f"# {title}", *namespaces(entries), "# curie | kind | label | definition | placement", *(c.line() for c in entries)]) + "\n"


# ---- the templates of a library (SVA-Q91) ---------------------------------------------------------------------------------

_LOCAL = re.compile(r"[A-Za-z_][A-Za-z0-9_\-]*")
# What a mapping states that gives it a value, so that it is no slot (the studio's `statesValue`, `rdf/mapping.ts`).
_VALUE = tuple(MORK[n] for n in ("dataRef", "dataInline", "dataMember", "exactABoxMatch", "broadABoxCategoryMatch", "valueExpression", "memberRef", "joinsOn"))
_CLASSES = (("class", MORK.exactTBoxMatch), ("broader class", MORK.broadTBoxCategoryMatch))
_PROPERTIES = (("property", MORK.exactRBoxMatch), ("inverse property", MORK.inverseRBoxMatch), ("broader property", MORK.broadRBoxCategoryMatch))
_INDIVIDUALS = (("individual", MORK.exactABoxMatch),)


class _Names:
    """The CURIEs of a library's cards. A library's own prefixes come first, since its author chose them, then the graph's,
    then those MCN predeclares. A namespace none of them names is given the last word of its own, so a graph read without its
    prefixes still gives short names. A prefix another namespace already holds takes a number, and an IRI that splits into no
    namespace and local name stays an IRI.
    Names are given in the order of the cards, which is sorted, so the same graph gives the same names."""

    def __init__(self, g: Graph, libraries: list) -> None:
        self._options: dict[str, list[str]] = {}
        for library in libraries:
            for declaration in sorted(g.objects(library, SH.declare), key=str):
                prefix, namespace = g.value(declaration, SH.prefix), g.value(declaration, SH.namespace)
                if prefix is not None and namespace is not None:
                    self._add(str(namespace), str(prefix))
        bound = {prefix for prefix, _ in g.namespaces()}
        for prefix, namespace in sorted(g.namespaces(), key=lambda p: (p[0], str(p[1]))):
            # A parse that meets a prefix bound to another namespace renames it with a number, by the order it parsed in. The
            # name before the number is the author's, and which namespace keeps it is decided below, by the order of the cards.
            base = prefix.rstrip("0123456789")
            self._add(str(namespace), base if base and base != prefix and base in bound else prefix)
        import mcn_codebook as cb

        for prefix, namespace in sorted(cb.PREDECLARED_PREFIXES.items()):
            self._add(namespace, prefix)
        self._given: dict[str, str] = {}   # namespace -> its prefix
        self._held: dict[str, str] = {}    # prefix -> its namespace
        self.trail: set = set()            # the (prefix, namespace) of each name given since the trail was last emptied

    def _add(self, namespace: str, prefix: str) -> None:
        if prefix and namespace and prefix not in self._options.setdefault(namespace, []):
            self._options[namespace].append(prefix)

    @staticmethod
    def _guess(text: str) -> Optional[tuple[str, str]]:
        """The namespace of an IRI no prefix reaches, up to its last `#`, `/` or `:`, and a prefix from the last word of it."""
        cut = max(text.rfind("#"), text.rfind("/"), text.rfind(":")) + 1
        namespace, local = text[:cut], text[cut:]
        words = re.findall(r"[A-Za-z][A-Za-z0-9]*", namespace.rstrip("#/:").rsplit("/", 1)[-1].rsplit(":", 1)[-1].rsplit("#", 1)[-1])
        return (namespace, (words[-1].lower() if words else "ns")) if local and _LOCAL.fullmatch(local) else None

    def curie(self, iri: URIRef) -> str:
        text = str(iri)
        if not any(text.startswith(n) and _LOCAL.fullmatch(text[len(n):]) for n in self._options) and (guess := self._guess(text)):
            self._add(*guess)
        for namespace in sorted((n for n in self._options if text.startswith(n) and _LOCAL.fullmatch(text[len(n):])), key=len, reverse=True):
            if namespace not in self._given:
                prefix = next((p for p in self._options[namespace] if self._held.get(p, namespace) == namespace), None)
                if prefix is None:
                    base = self._options[namespace][0]
                    prefix = next(f"{base}{n}" for n in range(1, 1000) if f"{base}{n}" not in self._held)
                self._given[namespace], self._held[prefix] = prefix, namespace
            self.trail.add((self._given[namespace], namespace))
            return f"{self._given[namespace]}:{text[len(namespace):]}"
        return f"<{text}>"


def _chain(g: Graph, node) -> list:
    """The template and then the templates it instantiates, each once, which is the order its values are taken in."""
    out, pending = [], [node]
    while pending:
        item = pending.pop(0)
        if item not in out:
            out.append(item)
            pending += sorted((o for o in g.objects(item, MORK.templateMapping) if isinstance(o, URIRef)), key=str)
    return out


def _values(g: Graph, node, predicate) -> list:
    return sorted({o for n in _chain(g, node) for o in g.objects(n, predicate) if isinstance(o, URIRef)}, key=str)


def _parts(g: Graph, node) -> list:
    """The mappings directly beneath a mapping, as a child states itself with `mork:compositeBroaderMapping` or the mapping names
    it with `mork:compositeNarrowerMapping`, alone or as the members of a collection."""
    found = set()
    for child in g.objects(node, MORK.compositeNarrowerMapping):
        if (child, RDF.type, SKOS.OrderedCollection) in g:
            lists = sorted(g.objects(child, SKOS.memberList), key=str)
            if lists:
                from rdflib.collection import Collection

                found |= {m for m in Collection(g, lists[0]) if isinstance(m, URIRef)}
        elif isinstance(child, URIRef):
            found.add(child)
    found |= {s for s in g.subjects(MORK.compositeBroaderMapping, node) if isinstance(s, URIRef)}
    return sorted(found - {node}, key=str)


def _children(g: Graph, node) -> list:
    """The children a template offers an instantiation, its own and those of the template it instantiates."""
    return sorted({c for n in _chain(g, node) for c in _parts(g, n)} - {node}, key=str)


def _is_slot(g: Graph, node) -> bool:
    """A child that states no path, so each instantiation gives it one. One that only makes or names a class is none, since the
    compile asks nothing of it (`statesNoPath` of the studio, and `NoValue` of `mork_rdf`)."""
    if any(o is not None for p in _VALUE for n in _chain(g, node) for o in g.objects(n, p)):
        return False
    writes_property = any(_values(g, node, p) for _, p in _PROPERTIES)
    writes_class = any(_values(g, node, p) for _, p in _CLASSES)
    return writes_property or not writes_class


def _writes(g: Graph, node, names: _Names) -> list[str]:
    return [f"{kind} {names.curie(o)}" for kind, predicate in _CLASSES + _PROPERTIES + _INDIVIDUALS for o in _values(g, node, predicate)]


def _sentence(g: Graph, node, predicate) -> str:
    text = _one(g, node, (predicate,))
    return " ".join(text.split()).replace(" | ", " / ") if text else ""


def template_cards(g: Graph) -> list[Card]:
    """One card per template of every `mork:MappingLibrary` of `g`, sorted by CURIE: its libraries, its label, its definition
    and when to use it, what it writes, the template it instantiates, the template it is a part of, and its slots. A slot is a
    child that states no path, and says what it writes and that the instantiation gives its path. A template's child is a template,
    so it has a card of its own, placed as a part of its template. A library may be named by more than one IRI, such as a lineage and a version of it, and a template
    then lists each.

    The cards are read from the graph and never stored, as every card is."""
    return _read_templates(g)[0]


def _read_templates(g: Graph) -> tuple[list[Card], "_Names", dict]:
    """The cards of `template_cards`, with the names they were given and the libraries each template is a member of, so a
    reader of one template in depth names every term as its card does."""
    libraries = sorted((s for s in g.subjects(RDF.type, MORK.MappingLibrary) if isinstance(s, URIRef)), key=str)
    homes: dict = {}
    for library in libraries:
        for member in g.subjects(MORK.mappingScheme, library):
            if isinstance(member, URIRef):
                homes.setdefault(member, []).append(library)
    names = _Names(g, libraries)
    out = []
    for template in sorted(homes, key=str):
        names.trail = set()
        places = [f"library {names.curie(h)}" for h in homes[template]]
        places += [f"part of {names.curie(p)}" for p in sorted((p for p in homes if template in _parts(g, p)), key=str)]
        places += [f"instantiates {names.curie(o)}" for o in sorted((o for o in g.objects(template, MORK.templateMapping) if isinstance(o, URIRef)), key=str)]
        places += [f"writes {w}" for w in _writes(g, template, names)]
        if _is_slot(g, template) and any(_values(g, template, p) for _, p in _PROPERTIES):
            places.append("path given by the instantiation")
        for child in _children(g, template):
            if _is_slot(g, child):
                writes = " and ".join(_writes(g, child, names)) or "nothing the template names"
                places.append(f"slot {names.curie(child)} writes {writes} with the path given by the instantiation")
        definition, when = _sentence(g, template, SKOS.definition), _sentence(g, template, SKOS.scopeNote)
        label = _one(g, template, _LABELS) or str(template).rsplit("#", 1)[-1].rsplit("/", 1)[-1]
        text = " ".join(t for t in (definition, f"When to use: {when}" if when else "") if t)
        curie = names.curie(template)
        out.append(Card(template, curie, "template", label, text, tuple(places), tuple(sorted(names.trail))))
    return sorted(out, key=lambda c: c.curie), names, homes


@functools.lru_cache(maxsize=None)
def _layer_graph(module: str) -> Graph:
    import lattice_repo_catalogue as reader

    catalogue = reader.load()
    g = Graph()
    entry = catalogue.module(module)
    for role in ("spec", "vocab"):
        try:
            folder = catalogue.root / entry.directory(role)
        except (KeyError, ValueError):
            continue  # a module with no vocab directory
        for path in sorted(folder.glob("*.ttl")):
            g.parse(path, format="turtle")
    return g


def layer_card(module: str) -> list[Card]:
    """The cards of one LATTICE module's specification and vocabulary, its own terms only, its individuals among them."""
    g = _layer_graph(module)
    # A module's own namespaces are those of the terms it declares, which a reference to another layer's term is not.
    w3c = ("http://www.w3.org/", "http://purl.org/dc/", "http://xmlns.com/")
    declared = set()
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty, RDF.Property, OWL.NamedIndividual):
        for t in g.subjects(RDF.type, kind):
            if isinstance(t, URIRef) and not str(t).startswith(w3c):
                text = str(t)
                declared.add(text[: max(text.rfind("#"), text.rfind("/")) + 1])
    return cards(g, declared or None)


def source_card(g: Graph, within: Optional[Iterable[str]] = None) -> list[Card]:
    """The cards of a source vocabulary, such as ODRL's, read from its RDF."""
    return cards(g, within)


def codebook_card() -> str:
    """MCN's codebook in one line per code, the codes a proposal is written in."""
    import mcn_codebook as cb

    lines = ["# MCN codebook", "# code | term | family or group"]
    lines += [f"{code} | {spec.curie} | type, {spec.family}" for code, spec in sorted(cb.TYPES.items())]
    lines += [f"{code} | {spec.curie} | {spec.group or 'property'}" for code, spec in sorted(cb.PROPERTIES.items())]
    return "\n".join(lines) + "\n"
