# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""A join's rows are what they were before its conditions were reshaped for cost (MLK-3, README §14).

`fixtures/join-before.json` holds, for a mapping scheme of each kind of join condition, every query the compiler wrote
before MLK-3. Each scheme is compiled again and run twice over the same source, once with the queries as compiled now and
once with the earlier texts in their place, and the two runs must write the same triples and report the same findings.
The source holds orders and customers that match, that match nothing, that match two customers, an order with two values,
a blank node, an IRI, an ill-typed literal, a language-tagged one, and an order whose guard excludes it."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import pyoxigraph as ox
import pytest
from rdflib import Graph

from mork_rdf import compile_scheme, run

SRC, TGT, REC, MM = (f"http://example.org/{n}" for n in ("src#", "tgt#", "records/", "mapping#"))
CASES = json.loads((Path(__file__).parent / "fixtures" / "join-before.json").read_text(encoding="utf-8"))["cases"]
PREFIXES = f"@prefix src: <{SRC}> . @prefix tgt: <{TGT}> . @prefix rec: <{REC}> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
# One node to a line, so a test that leaves out the ill-typed literals leaves out those lines.
SOURCE = PREFIXES + """
rec:c1 a src:Customer ; src:code "7" ; src:number 7 ; src:region "n" .
rec:c2 a src:Customer ; src:code 7 ; src:number 7 ; src:region "n" .
rec:c3 a src:Customer ; src:code "K1" ; src:number 1 ; src:region "s" .
rec:c4 a src:Customer ; src:code "K1" ; src:number 2 ; src:region "s" .
rec:c5 a src:Customer ; src:code "K1"@en ; src:number 3 ; src:region "s" .
rec:c6 a src:Customer ; src:code "abc"^^xsd:integer ; src:number 9 ; src:region "s" .
rec:c7 a src:Customer ; src:code "K9" ; src:number 5 , 6 ; src:region "e" .
rec:o1 a src:Order ; src:code "7" ; src:number "7" ; src:region "n" ; src:part rec:p1 .
rec:o2 a src:Order ; src:code 7 ; src:number 7 ; src:region "n" .
rec:o3 a src:Order ; src:code "K1" ; src:number "1" ; src:region "s" ; src:part rec:p3 .
rec:o4 a src:Order ; src:code "NONE" ; src:number "5" ; src:region "x" .
rec:o5 a src:Order ; src:code "K1" , "NONE" ; src:number "2" ; src:region "s" ; src:part rec:p5 .
rec:o6 a src:Order ; src:code [ src:label "a blank node" ] ; src:number "7" ; src:region "n" .
rec:o7 a src:Order ; src:code "abc"^^xsd:integer ; src:number "9" ; src:region "s" .
rec:o8 a src:Order ; src:code tgt:K2 ; src:number tgt:N2 ; src:region "e" .
rec:o9 a src:Order ; src:region "n" .
rec:o10 a src:Order ; src:code "K9" ; src:number "5" , "6" ; src:region "e" .
rec:o11 a src:Order ; src:code "K1"@en ; src:number "3" ; src:region "s" .
rec:o12 a src:Order ; src:code "K9" ; src:number "4" ; src:region "e" ; src:part rec:p12 .
rec:p1 src:code "7" . rec:p3 src:code "NONE" . rec:p5 src:code "K1" , 7 . rec:p12 src:code "K9" .
"""
CHECKS = {"InstanceExcluded", "JoinUnmatched", "JoinAmbiguous", "JoinManyMatches"}
# What each case must report, so that no comparison below is of two empty runs.
UNMATCHED = {
    "term comparison": {"o4", "o5", "o6", "o8"},
    "lexical comparison": {"o4", "o5", "o6", "o8"},
    "cast to xsd:integer": {"o4", "o5"},
}


def both(case: str):
    """The scheme compiled now, and the same compilation with each query's text as it was before MLK-3."""
    held = CASES[case]
    now = compile_scheme(Graph().parse(data=held["scheme"], format="turtle"), MM + "S", base="http://example.org/out/", at=datetime(2026, 12, 9, tzinfo=timezone.utc))
    assert not now.errors and len(now.queries) == len(held["queries"])
    return now, replace(now, queries=tuple(replace(q, text=text) for q, text in zip(now.queries, held["queries"])))


def outcome(compiled) -> tuple[set, set]:
    # Oxigraph parses the ill-typed literal as it stands, where rdflib logs a traceback for each read of it
    source = ox.Dataset(ox.Quad(t.subject, t.predicate, t.object) for t in ox.parse(SOURCE, format=ox.RdfFormat.TURTLE))
    out = run(compiled, source)
    return set(out.graph), {(f.code, f.mapping, f.focus, f.value) for f in out.findings}


@pytest.mark.parametrize("case", sorted(CASES))
def test_a_join_writes_and_reports_what_it_did_before_its_conditions_were_reshaped(case):
    now, before = both(case)
    triples, findings = outcome(now)
    if "term comparison" != case:
        assert [q.text for q in now.queries] != [q.text for q in before.queries], "the fixture holds the text compiled now, so nothing is compared"
    assert (triples, findings) == outcome(before)
    assert triples or case == "cast to xsd:string"
    unmatched = {focus.rsplit("/", 1)[-1] for code, _, focus, _ in findings if code == "JoinUnmatched"}
    assert UNMATCHED.get(case, set()) <= unmatched and unmatched, "a join reports the orders it does not find a customer for"


@pytest.mark.parametrize("case", sorted(CASES))
def test_no_query_of_a_join_compares_in_a_filter_or_subtracts_with_a_not_exists(case):
    """The shape the cost rests on (README §14). The unmatched check subtracts with a MINUS, never a FILTER NOT EXISTS over
    the join, and a query compares no text in a FILTER, so each joins on a term both sides hold."""
    now, _ = both(case)
    for query in now.queries:
        assert "FILTER (STR(" not in query.text and "= STR(" not in query.text
        assert "BIND (IF(" not in query.text and "BIND (STR(" not in query.text
        if query.code == "JoinUnmatched":
            assert "MINUS {" in query.text and "FILTER NOT EXISTS { ?f" not in query.text


@pytest.mark.parametrize("case", sorted(c for c in CASES if "xsd:string" not in c))
def test_a_join_means_the_same_on_rdflib(case):
    """The reshaped queries are SPARQL 1.1 with nothing engine-specific. rdflib joins a group lazily, handing it the outer
    row, and a BIND inside the group then overwrites the term the two sides share, so a node's side of a comparison of text is
    a DISTINCT sub-select, which rdflib evaluates on its own. The ill-typed literal is left out, since rdflib logs a
    traceback for each read of one, and so are the casts to `xsd:string`, since rdflib parses a plain literal and an
    `xsd:string` one apart, where they are one term in RDF 1.1 and on Oxigraph."""
    from rdflib import Dataset

    from mork_rdf.run import skolemise

    text = "\n".join(line for line in SOURCE.splitlines() if "abc" not in line)
    now, _ = both(case)
    source = Graph().parse(data=text, format="turtle")
    out = run(now, source)
    dataset = Dataset()
    for t in Graph().parse(data=ox.serialize(skolemise(source), format=ox.RdfFormat.N_TRIPLES).decode("utf-8"), format="nt"):
        dataset.default_graph.add(t)
    triples, findings = set(), set()
    for query in now.queries:
        if query.kind == "construct":
            triples |= set(dataset.query(query.text))
        else:
            findings |= {(query.code, str(row["focus"]), None if row["value"] is None else str(row["value"])) for row in dataset.query(query.text)}
    assert triples == set(out.graph) and triples
    assert {r for r in findings if r[0] in CHECKS} == {(f.code, f.focus, f.value) for f in out.findings if f.code in CHECKS}
