# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""Vocabulary's generated publication update and the checks of its law V7 on Oxigraph, the engine this suite
runs by default (STD-153). ``tools/vocabulary/tests/test_member_links.py`` runs the same on rdflib, and
``spikes/eligibility-walk-forms/links_beside_walk.py`` on Jena ARQ and dotNetRDF as well."""

from __future__ import annotations

import unittest

import pyoxigraph as ox
from rdflib import Graph, Namespace
from rdflib.namespace import SKOS

from vocabulary.member_links import law_checks, links_graph, publication_updates, relations

EX = Namespace("https://example.org/lattice/vocabulary/")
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
"""


class MemberLinksOnOxigraphTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = Graph().parse(data=SCHEME, format="turtle")
        self.store = ox.Store()
        self.store.load(input=self.graph.serialize(format="nt").encode("utf-8"), format=ox.RdfFormat.N_TRIPLES)
        self.links = links_graph(EX.s)
        self.checks = law_checks(EX.s, relations(self.graph))

    def publish(self) -> None:
        for update in publication_updates(self.graph):
            self.store.update(update)

    def broken(self) -> dict:
        return {name: bool(self.store.query(ask)) for name, ask in self.checks.items()}

    def test_the_graph_holds_the_links_among_members_and_the_law_holds(self) -> None:
        # ECC1M-10
        self.publish()
        rows = self.store.query(f"SELECT ?a ?p ?b WHERE {{ GRAPH <{self.links}> {{ ?a ?p ?b }} }}")
        self.assertEqual(
            {tuple(term.value for term in row) for row in rows},
            {(str(EX.x), str(SKOS.broader), str(EX.r)), (str(EX.y), str(EX.partOf), str(EX.r))},
        )
        self.assertEqual(self.broken(), {"too-many": False, "too-few": False})

    def test_a_version_not_published_has_too_few(self) -> None:
        # ECC1M-10
        self.assertEqual(self.broken(), {"too-many": False, "too-few": True})

    def test_a_link_through_a_non_member_is_one_too_many(self) -> None:
        # ECC1M-10
        self.publish()
        self.store.update(f"INSERT DATA {{ GRAPH <{self.links}> {{ <{EX.m}> <{SKOS.broader}> <{EX.n}> }} }}")
        self.assertEqual(self.broken(), {"too-many": True, "too-few": False})

    def test_a_link_taken_out_is_one_too_few(self) -> None:
        # ECC1M-10
        self.publish()
        self.store.update(f"DELETE DATA {{ GRAPH <{self.links}> {{ <{EX.x}> <{SKOS.broader}> <{EX.r}> }} }}")
        self.assertEqual(self.broken(), {"too-many": False, "too-few": True})


if __name__ == "__main__":
    unittest.main()
