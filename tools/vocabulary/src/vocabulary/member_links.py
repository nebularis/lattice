# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI
"""The member links graph of a scheme version (law V7, ``ontology/vocabulary/README.md``).

Publishing a scheme version writes, into a named graph of the version, each link of ``skos:broader`` or
of a declared sub-property of it whose two ends are members of the version, and nothing else. A reader
that walks a hierarchy inside that graph stays among the scheme's members, since a SPARQL property path
binds only its ends and cannot test the concepts it passes.

This module generates the text, and runs nothing. :func:`publication_update` is the one SPARQL 1.1 Update
request that writes the graph, :func:`law_checks` the ``ASK`` queries that are true when the graph breaks
V7, and :func:`links_graph` the graph's name. All three read the version's statements from the default
graph, where the compiled Eligibility queries read them.

**Cost.** The update runs one ``INSERT`` for each relation, over that relation's links, with two existence
tests a link. Its ``WHERE`` tests each end's membership in an ``EXISTS`` filter and never as a triple
pattern beside the link, since rdflib evaluates the three patterns as a cross product (TSD-144). Measured
on rdflib 7.6.0, pyoxigraph 0.5.13, Jena ARQ 5.1.0 and dotNetRDF 3.5.2 by
``spikes/eligibility-walk-forms/links_beside_walk.py``, which runs the law checks too.
"""

from __future__ import annotations

from typing import Dict, Iterable, Sequence, Tuple
from urllib.parse import quote

from rdflib import Graph, URIRef
from rdflib.namespace import RDFS, SKOS

LINKS_GRAPH_TEMPLATE = "urn:lattice:vocabulary:member-links:{id}"
"""``{id}`` is the scheme version's IRI, percent-encoded as SPARQL's ``ENCODE_FOR_URI`` encodes it, so the
name is injective in the scheme, the form a named graph's IRI takes in Persistence (ADR-A122)."""

_NOT_IN_AN_IRI = set('<>"{}|^`\\')


def _iri(term) -> str:
    """``term`` written as a SPARQL IRI reference. Text that could end the reference is refused, since
    the queries here are text (PRI-55)."""
    text = str(term)
    if not text or any(ch in _NOT_IN_AN_IRI or ch <= " " for ch in text):
        raise ValueError(f"{text!r} cannot be written as an IRI in a query")
    return f"<{text}>"


def links_graph(scheme) -> URIRef:
    """The name of the member links graph of the scheme version ``scheme``."""
    return URIRef(LINKS_GRAPH_TEMPLATE.replace("{id}", quote(str(scheme), safe="")))


def relations(graph: Graph) -> Tuple[URIRef, ...]:
    """``skos:broader`` and every property ``graph`` declares a sub-property of it, sorted."""
    return tuple(sorted(set(graph.transitive_subjects(RDFS.subPropertyOf, SKOS.broader)) | {SKOS.broader}, key=str))


def _member_link(scheme, relation) -> str:
    member = f"skos:inScheme {_iri(scheme)}"
    return f"?a {_iri(relation)} ?b . FILTER EXISTS {{ ?a {member} }} FILTER EXISTS {{ ?b {member} }}"


PREFIX = "PREFIX skos: <http://www.w3.org/2004/02/skos/core#>\n"


def publication_update(scheme, relations: Sequence = (SKOS.broader,)) -> str:
    """The update that writes the member links graph of ``scheme``, one ``INSERT`` a relation in one request."""
    target = _iri(links_graph(scheme))
    return PREFIX + " ;\n".join(
        f"INSERT {{ GRAPH {target} {{ ?a {_iri(relation)} ?b }} }} WHERE {{ {_member_link(scheme, relation)} }}"
        for relation in relations
    )


def publication_updates(graph: Graph, schemes: Iterable | None = None) -> Tuple[str, ...]:
    """The publication update of each scheme version of ``graph``, or of ``schemes``, with the relations ``graph`` declares."""
    found = sorted(set(graph.objects(None, SKOS.inScheme)) if schemes is None else set(schemes), key=str)
    declared = relations(graph)
    return tuple(publication_update(scheme, declared) for scheme in found)


def law_checks(scheme, relations: Sequence = (SKOS.broader,)) -> Dict[str, str]:
    """V7 as ``ASK`` queries, each true when the law is broken. ``too-many`` finds a triple of the graph
    that is no link among members of the version's statements, and ``too-few`` a link among members the
    graph lacks. ``too-many`` takes the links among members away with ``MINUS``, since dotNetRDF takes
    quadratic time for the same test written ``NOT EXISTS`` (TSD-146), and binds the predicate on the
    right so a triple of another predicate between the same two concepts stays."""
    target = _iri(links_graph(scheme))
    among = " UNION ".join(f"{{ {_member_link(scheme, relation)} BIND({_iri(relation)} AS ?p) }}" for relation in relations)
    missing = " UNION ".join(
        f"{{ {_member_link(scheme, relation)} FILTER NOT EXISTS {{ GRAPH {target} {{ ?a {_iri(relation)} ?b }} }} }}"
        for relation in relations
    )
    return {
        "too-many": f"{PREFIX}ASK {{ GRAPH {target} {{ ?a ?p ?b }} MINUS {{ {among} }} }}",
        "too-few": f"{PREFIX}ASK {{ {missing} }}",
    }
