# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI
"""mork2rml compiles a scheme that instantiates a template, or reads a library, from the scheme with its templates merged in
(`mork_rdf.merge`), so it resolves a template as the other backends do, and a graph that instantiates none is read as it is."""

from __future__ import annotations

from pathlib import Path

import mork2rml
from rdflib import Graph
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "ontology" / "mork" / "examples" / "Library"


def parse(name: str) -> Graph:
    return Graph().parse(EXAMPLES / name, format="turtle")


def rml(g: Graph) -> Graph:
    return mork2rml.MorkToRmlCompiler(g, base_iri="http://example.org/out/", default_source="people.json").compile()


def test_a_scheme_over_json_that_reads_a_library_compiles_to_the_rml_of_the_scheme_with_the_templates_written_out_by_hand():
    library = rml(parse("profile-scheme-json.ttl") + parse("profile-library.ttl"))
    written = rml(parse("profile-scheme-json-written-out.ttl"))
    assert len(library) > 20 and isomorphic(library, written)


def test_the_library_alone_writes_no_rml_and_a_graph_without_a_template_is_read_as_it_is():
    assert len(rml(parse("profile-library.ttl"))) == 0
    g = parse("profile-scheme-json-written-out.ttl")
    assert mork2rml._with_templates_merged(g) is g
