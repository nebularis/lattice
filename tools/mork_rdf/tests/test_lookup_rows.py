# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""A lookup's rows are what they were before its queries were reshaped for cost (MLK-1, README §14).

`fixtures/lookup-before.json` holds, for a mapping scheme of each kind of lookup, every query the compiler wrote before
MLK-1. Each scheme is compiled again and run twice over the same source and reference, once with the queries as compiled
now and once with the earlier texts in their place, and the two runs must write the same triples and report the same
findings. The source holds a value that resolves, one that does not, one that several reference nodes match, one only a
node of another class matches, a blank node, an IRI and an ill-typed literal."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import pyoxigraph as ox
import pytest
from rdflib import Graph

from mork_rdf import compile_scheme, run
from mork_rdf.model import REFERENCE_GRAPH

SRC, TGT, REC, MM = (f"http://example.org/{n}" for n in ("src#", "tgt#", "records/", "mapping#"))
CASES = json.loads((Path(__file__).parent / "fixtures" / "lookup-before.json").read_text(encoding="utf-8"))["cases"]
PREFIXES = f"@prefix src: <{SRC}> . @prefix tgt: <{TGT}> . @prefix rec: <{REC}> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
SOURCE = PREFIXES + """
rec:x a src:Thing ; src:code "7" ; src:flag 2 ; src:label "x" ; src:part rec:xp .
rec:y a src:Thing ; src:code 7 ; src:flag 2 ; src:label "y" ; src:part rec:yp .
rec:z a src:Thing ; src:code "K1" ; src:flag 2 ; src:label "z" .
rec:w a src:Thing ; src:code "NONE" ; src:flag 2 ; src:label "w" ; src:part rec:wp .
rec:v a src:Thing ; src:code "OTHER" ; src:flag 2 ; src:label "v" .
rec:u a src:Thing ; src:code "K1" ; src:flag 3 ; src:label "u" .
rec:two a src:Thing ; src:code "K2" , "NOPE" ; src:flag 2 ; src:label "two" .
rec:iri a src:Thing ; src:code tgt:K2 ; src:flag 2 ; src:label "iri" .
rec:blank a src:Thing ; src:code [ src:label "a blank node" ] ; src:flag 2 ; src:label "blank" .
rec:ill a src:Thing ; src:code "abc"^^xsd:integer ; src:flag 2 ; src:label "ill" .
rec:none a src:Thing ; src:flag 2 ; src:label "none" .
rec:xp src:code "K1" . rec:yp src:code 7 , "K2" . rec:wp src:code "NONE" , "abc"^^xsd:integer .
"""
REFERENCE = PREFIXES + """@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
tgt:Seven a tgt:Code ; tgt:number 7 ; skos:inScheme tgt:Codes .
tgt:K1 a tgt:Code ; tgt:number "K1" ; skos:inScheme tgt:Codes .
tgt:Dup a tgt:Code ; tgt:number "K1" ; skos:inScheme tgt:Codes .
tgt:K1b a tgt:Code ; tgt:number "K1"@en ; skos:inScheme tgt:Codes .
tgt:K2 a tgt:Code ; tgt:number "K2" ; skos:inScheme tgt:Codes .
<http://example.org/alt/K2> a tgt:Code ; tgt:number "another" ; skos:inScheme tgt:Codes .
tgt:Other a tgt:Elsewhere ; tgt:number "OTHER" .
tgt:Linked a tgt:Code ; tgt:number tgt:K2 ; skos:inScheme tgt:Codes .
tgt:Bad a tgt:Code ; tgt:number "abc"^^xsd:integer ; skos:inScheme tgt:Codes .
tgt:Blank a tgt:Code ; tgt:number [ ] ; skos:inScheme tgt:Codes .
"""
SPECIES_SOURCE = PREFIXES + """rec:s1 a src:Species ; src:name "Falcon" . rec:s2 a src:Species ; src:name "Owl" .
rec:a7 a src:Animal ; src:species "Falcon" . rec:a8 a src:Animal ; src:species "Dodo" . rec:a9 a src:Animal ; src:species [ ] .
rec:t a src:Thing ."""
# What each case must report, so that no comparison below is of two empty runs.
REPORTS = {
    "lexical comparison": {("LookupAmbiguous", "z", "K1"), ("LookupAmbiguous", "u", "K1"), ("LookupUnresolved", "w", "NONE"), ("LookupUnresolved", "v", "OTHER"),
                           ("LookupUnresolved", "two", "NOPE")},
    "guarded, lexical": {("LookupAmbiguous", "z", "K1"), ("LookupUnresolved", "w", "NONE"), ("LookupUnresolved", "v", "OTHER")},
    "term comparison": {("LookupAmbiguous", "z", "K1"), ("LookupUnresolved", "x", "7"), ("LookupUnresolved", "v", "OTHER")},
    "cast to xsd:string": {("LookupAmbiguous", "z", "K1"), ("LookupUnresolved", "y", "7"), ("LookupUnresolved", "v", "OTHER")},
    "cast to xsd:integer": {("LookupUnresolved", "z", "K1"), ("LookupUnresolved", "v", "OTHER")},
    "reference node's name": {("LookupAmbiguous", "two", "K2"), ("LookupUnresolved", "x", "7"), ("LookupUnresolved", "v", "OTHER")},
    "an earlier mapping's output, by name": {("LookupUnresolved", "a8", "Dodo")},
}


def both(case: str):
    """The scheme compiled now, and the same compilation with each query's text as it was before MLK-1."""
    held = CASES[case]
    now = compile_scheme(Graph().parse(data=held["scheme"], format="turtle"), MM + "S", base="http://example.org/out/", at=datetime(2026, 12, 9, tzinfo=timezone.utc))
    assert not now.errors and len(now.queries) == len(held["queries"])
    return now, replace(now, queries=tuple(replace(q, text=text) for q, text in zip(now.queries, held["queries"])))


def outcome(compiled, case: str) -> tuple[set, set]:
    def parsed(text: str) -> ox.Dataset:
        # Oxigraph parses the ill-typed literal as it stands, where rdflib logs a traceback for each read of it
        return ox.Dataset(ox.Quad(t.subject, t.predicate, t.object) for t in ox.parse(text, format=ox.RdfFormat.TURTLE))

    species = "earlier mapping" in case
    out = run(compiled, parsed(SPECIES_SOURCE if species else SOURCE), None if species else parsed(REFERENCE))
    return set(out.graph), {(f.code, f.mapping, f.focus, f.value) for f in out.findings}


@pytest.mark.parametrize("case", sorted(CASES))
def test_a_lookup_writes_and_reports_what_it_did_before_its_queries_were_reshaped(case):
    now, before = both(case)
    assert [q.text for q in now.queries] != [q.text for q in before.queries], "the fixture holds the text compiled now, so nothing is compared"
    triples, findings = outcome(now, case)
    assert (triples, findings) == outcome(before, case)
    assert triples and REPORTS.get(case, set()) <= {(code, focus.rsplit("/", 1)[-1], value) for code, _, focus, value in findings}


@pytest.mark.parametrize("case", sorted(CASES))
def test_no_query_of_a_lookup_pairs_every_record_with_every_reference_node(case):
    """The shape the cost rests on (README §14). The unresolved check subtracts with a MINUS, never a FILTER NOT EXISTS over
    the join, and a query compares no reference value in a FILTER, so each joins on a term both sides hold."""
    now, _ = both(case)
    for query in now.queries:
        graph = REFERENCE_GRAPH if REFERENCE_GRAPH in query.text else MM + "GenSpecies" if query.reads else None
        if graph is None:
            continue
        after = query.text.split(f"GRAPH <{graph}>", 1)[1]
        assert "FILTER (STR(" not in after and "FILTER (REPLACE(" not in after
        assert f"FILTER NOT EXISTS {{ GRAPH <{graph}>" not in query.text and f"FILTER NOT EXISTS {{ {{ GRAPH <{graph}>" not in query.text
        assert (query.code == "LookupUnresolved") == (f"MINUS {{ GRAPH <{graph}>" in query.text)
        if "term comparison" not in case and "guarded, term" not in case:
            assert "BIND (COALESCE(" in query.text


@pytest.mark.parametrize("case", sorted(c for c in CASES if "earlier mapping" not in c and "xsd:string" not in c and c != "guarded, cast"))
def test_a_lookup_means_the_same_on_rdflib(case):
    """The reshaped queries are SPARQL 1.1 with nothing engine-specific. rdflib joins a group lazily, handing it the outer
    row, and a BIND inside the group then overwrites the term the two sides share, so the members of a comparison of text
    are a DISTINCT sub-select, which rdflib evaluates on its own. The ill-typed literal is left out, since rdflib logs a
    traceback for each read of one, and so are the casts to `xsd:string`, since rdflib parses a plain literal and an
    `xsd:string` one apart, where they are one term in RDF 1.1 and on Oxigraph."""
    from rdflib import Dataset, URIRef

    from mork_rdf.run import skolemise

    def well_typed(text: str) -> str:
        return "\n".join(line.replace(' , "abc"^^xsd:integer', "") for line in text.splitlines() if "rec:ill" not in line and "tgt:Bad" not in line)

    now, _ = both(case)
    source, reference = Graph().parse(data=well_typed(SOURCE), format="turtle"), Graph().parse(data=well_typed(REFERENCE), format="turtle")
    out = run(now, source, reference)
    dataset = Dataset()
    for t in Graph().parse(data=ox.serialize(skolemise(source), format=ox.RdfFormat.N_TRIPLES).decode("utf-8"), format="nt"):
        dataset.default_graph.add(t)
    for t in reference:
        dataset.graph(URIRef(REFERENCE_GRAPH)).add(t)
    triples, findings = set(), set()
    for query in now.queries:
        if query.kind == "construct":
            triples |= set(dataset.query(query.text))
        else:
            found = [row.asdict() for row in dataset.query(query.text)]
            findings |= {(query.code, str(row["focus"]), str(row["value"]) if "value" in row else None) for row in found}
    assert triples == set(out.graph) and triples
    assert findings == {(f.code, f.focus, f.value) for f in out.findings if f.code != "SkolemCanonical"}
