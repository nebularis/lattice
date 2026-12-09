# SPDX-License-Identifier: MPL-2.0
"""The member links graph of a scheme version (law V7). The publication update is run on rdflib and
its graph compared with the links among members computed here apart, and each law check must be
false for a published version and true for the break it names. The same update and checks run on
every engine in ``tools/mork_compilers`` (``test_member_links_engines.py``)."""

from __future__ import annotations

import pytest
from rdflib import Dataset, Graph, Namespace, URIRef
from rdflib.namespace import RDFS, SKOS

from vocabulary.member_links import law_checks, links_graph, publication_update, publication_updates, relations

EX = Namespace("https://example.org/lattice/vocabulary/")
PART_OF = EX.partOf

# m reaches r only through n, which is no member. x is below r among members, by skos:broader, and y by ex:partOf.
SCHEME = """
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex: <https://example.org/lattice/vocabulary/> .
ex:partOf rdfs:subPropertyOf skos:broader .
ex:r skos:inScheme ex:s .
ex:x skos:inScheme ex:s ; skos:broader ex:r .
ex:y skos:inScheme ex:s ; ex:partOf ex:r .
ex:m skos:inScheme ex:s ; skos:broader ex:n .
ex:n skos:broader ex:r .
ex:other skos:inScheme ex:t ; skos:broader ex:r .
"""


def statements() -> Graph:
    return Graph().parse(data=SCHEME, format="turtle")


def published(graph: Graph) -> Dataset:
    store = Dataset()
    for triple in graph:
        store.default_graph.add(triple)
    for update in publication_updates(graph):
        store.update(update)
    return store


def links_of(store: Dataset, scheme: URIRef) -> set:
    return set(store.graph(links_graph(scheme)))


def test_the_graph_holds_the_links_among_members_and_nothing_else():
    store = published(statements())
    assert links_of(store, EX.s) == {(EX.x, SKOS.broader, EX.r), (EX.y, PART_OF, EX.r)}
    assert links_of(store, EX.t) == set()


def test_only_the_relations_asked_for_are_written():
    store = Dataset()
    for triple in statements():
        store.default_graph.add(triple)
    store.update(publication_update(EX.s))
    assert links_of(store, EX.s) == {(EX.x, SKOS.broader, EX.r)}


def test_the_relations_are_broader_and_its_declared_sub_properties():
    graph = statements()
    graph.add((EX.within, RDFS.subPropertyOf, PART_OF))
    assert relations(graph) == (SKOS.broader, PART_OF, EX.within)
    assert relations(Graph()) == (SKOS.broader,)


def test_the_law_holds_for_a_published_version():
    graph = statements()
    store = published(graph)
    for name, ask in law_checks(EX.s, relations(graph)).items():
        assert not store.query(ask).askAnswer, name


@pytest.mark.parametrize(
    "extra",
    [
        (EX.m, SKOS.broader, EX.r),  # no statement of the version
        (EX.m, SKOS.broader, EX.n),  # an end that is no member
        (EX.x, SKOS.related, EX.r),  # a predicate that is no relation
    ],
)
def test_a_triple_too_many_breaks_the_law(extra):
    graph = statements()
    if extra[1] == SKOS.related:
        graph.add(extra)
    store = published(graph)
    store.graph(links_graph(EX.s)).add(extra)
    checks = law_checks(EX.s, relations(graph))
    assert store.query(checks["too-many"]).askAnswer
    assert not store.query(checks["too-few"]).askAnswer


def test_a_link_too_few_breaks_the_law():
    graph = statements()
    store = published(graph)
    store.graph(links_graph(EX.s)).remove((EX.y, PART_OF, EX.r))
    checks = law_checks(EX.s, relations(graph))
    assert store.query(checks["too-few"]).askAnswer
    assert not store.query(checks["too-many"]).askAnswer


def test_a_version_not_published_breaks_the_law():
    graph = statements()
    store = Dataset()
    for triple in graph:
        store.default_graph.add(triple)
    assert store.query(law_checks(EX.s, relations(graph))["too-few"]).askAnswer


def test_publishing_one_version_leaves_another_as_it_was():
    graph = statements()
    store = published(graph)
    before = links_of(store, EX.s)
    graph.add((EX.z, SKOS.inScheme, EX.t))
    graph.add((EX.other, SKOS.broader, EX.z))
    store.default_graph.add((EX.z, SKOS.inScheme, EX.t))
    store.default_graph.add((EX.other, SKOS.broader, EX.z))
    store.update(publication_update(EX.t, relations(graph)))
    assert links_of(store, EX.t) == {(EX.other, SKOS.broader, EX.z)}
    assert links_of(store, EX.s) == before


def test_the_graph_name_is_injective_in_the_scheme():
    one, other = links_graph(URIRef("https://example.org/a#s")), links_graph(URIRef("https://example.org/a/s"))
    assert one == URIRef("urn:lattice:vocabulary:member-links:https%3A%2F%2Fexample.org%2Fa%23s")
    assert one != other


@pytest.mark.parametrize("text", ["https://example.org/a> } } ; DROP ALL ; #", "https://example.org/a b", ""])
def test_text_that_would_end_an_iri_is_refused(text):
    with pytest.raises(ValueError):
        publication_update(URIRef("https://example.org/s"), [URIRef(text)])
    with pytest.raises(ValueError):
        law_checks(URIRef("https://example.org/s"), [URIRef(text)])
