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


def test_rml_is_not_written_from_a_merge_that_reports_an_error(monkeypatch):
    # A merge with an error, such as a renamed prefix that clashes again, would give RML that reads a path with another namespace.
    import mork_rdf.merge
    from mork_rdf.model import Finding, Severity
    g = parse("profile-scheme-json.ttl") + parse("profile-library.ttl")
    real = mork_rdf.merge.merge_all

    def with_error(graph, *args, **kwargs):
        merged = real(graph, *args, **kwargs)
        return type(merged)(merged.graph, tuple(merged.findings) + (Finding("PrefixRenameClash", "http://example.org/s", "as a test", Severity.ERROR),))
    monkeypatch.setattr(mork_rdf.merge, "merge_all", with_error)
    try:
        rml(g)
    except ValueError as error:
        assert "PrefixRenameClash" in str(error)
    else:
        raise AssertionError("RML was written from a merge that reported an error")
