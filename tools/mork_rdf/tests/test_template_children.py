# SPDX-License-Identifier: MPL-2.0
"""A template's children through their instantiation (README §8): a child that stands for a template's child takes what the
template's child states, a child that states no path and is not stood for writes nothing, children are correlated by a
binding, by the order of a collection and by an index as Definition 3.7 says, and a scheme with its templates merged in
(§8.2) compiles to the queries of the scheme with its templates."""

from __future__ import annotations

import random
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import pytest
from rdflib import Graph, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import RDF

from mork_rdf import Severity, compile_scheme, run
from mork_rdf.merge import COPY_PREFIX, WAS_DERIVED_FROM, WAS_INFLUENCED_BY, copy_iri, merge_templates
from mork_rdf.read import read

AT = datetime(2026, 12, 1, tzinfo=timezone.utc)
BASE = "http://example.org/out/"
MORK = "http://www.nebularis.org/ontologies/Mork#"
S, T, I = (URIRef("http://example.org/mapping#" + n) for n in ("S", "T", "I"))
TGT = "http://example.org/tgt#"
PRE = f"""
@prefix mork: <{MORK}> . @prefix skos: <http://www.w3.org/2004/02/skos/core#> . @prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> . @prefix src: <http://example.org/src#> . @prefix tgt: <{TGT}> .
@prefix mm: <http://example.org/mapping#> .
mm:S a mork:MappingScheme ; sh:declare [ sh:prefix "src" ; sh:namespace "http://example.org/src#"^^xsd:anyURI ] .
src:Person a mork:Entity . mm:C a mork:DataConcept ; mork:representedAs src:Person .
"""


def scheme(template_children: str, own_children: str, extra: str = "", template_extra: str = "", own_extra: str = "") -> Graph:
    """A template with two children, a and b, and an instantiation with its own children. Each piece is Turtle."""
    return Graph().parse(data=PRE + f"""
mm:T a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:exactTBoxMatch tgt:Person ; mork:conceptName "p" ; {template_children} {template_extra} .
mm:TA a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:a .
mm:TB a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:b .
mm:I a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping mm:T ; mork:mappingFor mm:C ; mork:dataRef "src:id" ; {own_children} {own_extra} .
""" + "".join(f"mm:{n} a mork:DataMapping ; mork:mappingScheme mm:S ; mork:dataRef \"src:{d}\" .\n" for n, d in (("A", "x"), ("B", "y")) if f"mm:{n}" in own_children + extra + own_extra) + extra, format="turtle")


def rbox(reading, name: str):
    return reading.specs[URIRef("http://example.org/mapping#" + name)].strata.rbox.get("exact")


def codes(findings, severity=None) -> set[str]:
    return {f.code for f in findings if severity is None or f.severity is severity}


# --- a child bound to a template's child ------------------------------------------------------------------------------------

def test_a_child_that_states_no_path_is_bound_to_a_child_of_its_instantiation_and_the_instantiation_gives_the_path():
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A ;", "mm:A mork:templateBinding mm:TA . mm:B mork:templateBinding mm:TB .",
               own_extra="; mork:compositeNarrowerMapping mm:B")
    compiled = compile_scheme(g, S, base=BASE, at=AT)
    assert not compiled.errors, compiled.findings
    text = compiled.text()
    assert f"<{TGT}a>" in text and f"<{TGT}b>" in text and '"x"' not in text


def test_a_bound_child_takes_its_match_from_the_template_child_it_stands_for_and_keeps_its_own_path():
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A ;", "mm:A mork:templateBinding mm:TB .")
    reading = read(g, S, AT)
    a = reading.specs[URIRef("http://example.org/mapping#A")]
    assert a.strata.rbox == {"exact": URIRef(TGT + "b")} and a.data_ref_text == "src:x"
    assert URIRef("http://example.org/mapping#TB") not in reading.specs[I].children
    assert URIRef("http://example.org/mapping#A") in reading.specs[I].children


def test_a_bound_child_keeps_its_own_values_where_it_gives_them():
    g = scheme("mork:compositeNarrowerMapping mm:TA ;", "mork:compositeNarrowerMapping mm:A ;", "mm:A mork:templateBinding mm:TA ; mork:exactRBoxMatch tgt:own .")
    assert rbox(read(g, S, AT), "A") == URIRef(TGT + "own")


def test_children_are_merged_at_every_level():
    g = Graph().parse(data=PRE + """
mm:T a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:exactTBoxMatch tgt:Person ; mork:conceptName "p" ; mork:compositeNarrowerMapping mm:TA .
mm:TA a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:exactTBoxMatch tgt:Pet ; mork:exactRBoxMatch tgt:owns ; mork:conceptName "pet" ; mork:compositeNarrowerMapping mm:TAA .
mm:TAA a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:petName .
mm:I a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping mm:T ; mork:mappingFor mm:C ; mork:dataRef "src:id" ; mork:compositeNarrowerMapping mm:A .
mm:A a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateBinding mm:TA ; mork:mappingFor mm:C ; mork:dataRef "src:pet" ; mork:compositeNarrowerMapping mm:AA .
mm:AA a mork:DataMapping ; mork:mappingScheme mm:S ; mork:templateBinding mm:TAA ; mork:dataRef "src:petName" .
""", format="turtle")
    compiled = compile_scheme(g, S, base=BASE, at=AT)
    assert not compiled.errors, compiled.findings
    assert f"<{TGT}petName>" in compiled.text() and f"<{TGT}owns>" in compiled.text()


# --- a child no child stands for -----------------------------------------------------------------------------------------

def test_an_unbound_child_that_states_no_path_writes_nothing_and_a_warning_names_the_instantiation_and_the_child():
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A ;", "mm:A mork:templateBinding mm:TA .")
    compiled = compile_scheme(g, S, base=BASE, at=AT)
    assert not compiled.errors and "NoValue" not in codes(compiled.findings)
    warned = [f for f in compiled.findings if f.code == "TemplateChildNotBound"]
    assert len(warned) == 1 and warned[0].severity is Severity.WARNING and warned[0].mapping == str(I) and "mapping#TB>" in warned[0].message
    assert f"<{TGT}b>" not in compiled.text() and f"<{TGT}a>" in compiled.text()


def test_an_unbound_child_that_states_a_path_is_taken_as_it_is():
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A ;", "mm:A mork:templateBinding mm:TA . mm:TB mork:dataInline \"fixed\" .")
    compiled = compile_scheme(g, S, base=BASE, at=AT)
    assert not compiled.errors and "TemplateChildNotBound" not in codes(compiled.findings)
    assert '"fixed"' in compiled.text() and URIRef("http://example.org/mapping#TB") in read(g, S, AT).specs[I].children


def test_a_template_is_never_classified_on_its_own():
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A ;", "mm:A mork:templateBinding mm:TA .")
    assert "NoValue" not in codes(read(g, S, AT).findings)


# --- the three ways of correlating children ------------------------------------------------------------------------------------

COLLECTIONS = """
mm:CT a skos:OrderedCollection ; skos:memberList ( mm:TA mm:TB ) .
mm:CI a skos:OrderedCollection ; skos:memberList ( mm:A mm:B ) .
"""


def test_children_given_as_ordered_collections_stand_for_each_other_by_position():
    g = scheme("mork:compositeNarrowerMapping mm:CT ;", "mork:compositeNarrowerMapping mm:CI ;", COLLECTIONS)
    reading = read(g, S, AT)
    assert (rbox(reading, "A"), rbox(reading, "B")) == (URIRef(TGT + "a"), URIRef(TGT + "b"))
    assert not [f for f in reading.findings if f.severity is Severity.ERROR]


def test_the_shorter_collection_is_the_range_of_the_correlation():
    g = scheme("mork:compositeNarrowerMapping mm:CT ;", "mork:compositeNarrowerMapping mm:CI ;",
               "mm:CT skos:memberList ( mm:TA ) . mm:CI skos:memberList ( mm:A mm:B ) . mm:B mork:exactRBoxMatch tgt:own .")
    # the two lists above are a second memberList each, so the first is read: build the short template list on its own
    g = Graph().parse(data=PRE + """
mm:T a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:exactTBoxMatch tgt:Person ; mork:conceptName "p" ; mork:compositeNarrowerMapping mm:CT .
mm:TA a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:a .
mm:CT a skos:OrderedCollection ; skos:memberList ( mm:TA ) .
mm:I a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping mm:T ; mork:mappingFor mm:C ; mork:dataRef "src:id" ; mork:compositeNarrowerMapping mm:CI .
mm:CI a skos:OrderedCollection ; skos:memberList ( mm:A mm:B ) .
mm:A a mork:DataMapping ; mork:mappingScheme mm:S ; mork:dataRef "src:x" .
mm:B a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:own ; mork:dataRef "src:y" .
""", format="turtle")
    reading = read(g, S, AT)
    assert (rbox(reading, "A"), rbox(reading, "B")) == (URIRef(TGT + "a"), URIRef(TGT + "own"))


def test_children_that_state_the_same_index_stand_for_each_other():
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A , mm:B ;",
               "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 2 . mm:A mork:mappingIndex 2 . mm:B mork:mappingIndex 1 .")
    reading = read(g, S, AT)
    assert (rbox(reading, "A"), rbox(reading, "B")) == (URIRef(TGT + "b"), URIRef(TGT + "a"))


def test_a_binding_comes_before_the_order_of_a_collection_and_the_order_before_an_index():
    g = scheme("mork:compositeNarrowerMapping mm:CT ;", "mork:compositeNarrowerMapping mm:CI ;", COLLECTIONS + "mm:A mork:templateBinding mm:TB . mm:B mork:exactRBoxMatch tgt:own .")
    reading = read(g, S, AT)
    assert rbox(reading, "A") == URIRef(TGT + "b") and rbox(reading, "B") == URIRef(TGT + "own")
    g = scheme("mork:compositeNarrowerMapping mm:CT ;", "mork:compositeNarrowerMapping mm:CI ;",
               COLLECTIONS + "mm:TA mork:mappingIndex 2 . mm:TB mork:mappingIndex 1 . mm:A mork:mappingIndex 1 . mm:B mork:mappingIndex 2 .")
    reading = read(g, S, AT)
    assert (rbox(reading, "A"), rbox(reading, "B")) == (URIRef(TGT + "a"), URIRef(TGT + "b"))  # the position, not the index


def test_an_index_against_a_collection_and_a_repeated_index_are_left_open_and_reported():
    g = scheme("mork:compositeNarrowerMapping mm:CT ;", "mork:compositeNarrowerMapping mm:A , mm:B ;", COLLECTIONS + "mm:A mork:mappingIndex 1 . mm:TA mork:mappingIndex 1 . mm:B mork:exactRBoxMatch tgt:own .")
    reading = read(g, S, AT)
    assert "ChildCorrelationOpen" in codes(reading.findings, Severity.WARNING)
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A , mm:B ;",
               "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 1 . mm:A mork:mappingIndex 1 . mm:B mork:mappingIndex 2 . mm:B mork:exactRBoxMatch tgt:own .")
    assert "ChildCorrelationOpen" in codes(read(g, S, AT).findings)


# --- libraries -----------------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def examples() -> Path:
    import lattice_repo_catalogue as reader

    catalogue = reader.load()
    return catalogue.root / catalogue.module("mork").directory("examples") / "Library"


def parse(name: str) -> Graph:
    return Graph().parse(examples() / name, format="turtle")


PEOPLE, STAFF = "http://example.org/mapping#People", "http://example.org/mapping#Staff"


def profiles() -> Graph:
    return parse("profile-scheme-rdf.ttl") + parse("profile-library.ttl")


def key(q):
    return (q.kind, q.code, q.box, q.stratum, q.text)


def same_queries(a, b) -> bool:
    return sorted(map(key, a.queries)) == sorted(map(key, b.queries))


def test_children_that_state_no_path_are_bound_across_a_library_and_the_unbound_one_is_reported():
    people = compile_scheme(profiles(), PEOPLE, base=BASE, at=AT)
    assert not people.errors
    assert [(f.code, f.mapping) for f in people.findings if f.code == "TemplateChildNotBound"] == [("TemplateChildNotBound", "http://example.org/mapping#Map_Person")]
    assert f"<{TGT}email>" not in people.text() and f"<{TGT}name>" in people.text()
    staff = compile_scheme(profiles(), STAFF, base=BASE, at=AT)
    assert not staff.errors and "TemplateChildNotBound" not in codes(staff.findings) and f"<{TGT}email>" in staff.text()


def test_the_schemes_write_the_graph_the_example_expects_and_equal_the_templates_written_out_by_hand():
    expected, source = parse("profile-expected.ttl"), parse("profile-source.ttl")
    written, library = parse("profile-scheme-rdf-written-out.ttl"), profiles()
    out = Graph()
    for iri in (PEOPLE, STAFF):
        a, b = compile_scheme(library, iri, base=BASE, at=AT), compile_scheme(written, iri, base=BASE, at=AT)
        assert same_queries(a, b)
        assert isomorphic(run(a, source).graph, run(b, source).graph)
        out += run(a, source).graph
    assert isomorphic(out, expected)


# --- the scheme with its templates merged in -------------------------------------------------------------------------------------

def test_a_merged_scheme_has_no_template_and_no_binding_and_compiles_to_the_queries_of_the_scheme_with_its_templates():
    library = profiles()
    for iri in (PEOPLE, STAFF):
        merged = merge_templates(library, iri)
        graph = merged.graph
        assert not list(graph.triples((None, URIRef(MORK + "templateMapping"), None))) and not list(graph.triples((None, URIRef(MORK + "templateBinding"), None)))
        assert not list(graph.triples((None, URIRef(MORK + "readsLibrary"), None))) and not list(graph.triples((None, RDF.type, URIRef(MORK + "MappingLibrary"))))
        assert same_queries(compile_scheme(graph, iri, base=BASE, at=AT), compile_scheme(library, iri, base=BASE, at=AT))
    assert codes(merge_templates(library, PEOPLE).findings) == {"TemplateChildNotBound"} and not merge_templates(library, STAFF).findings


def test_the_shop_example_with_a_library_that_reads_a_library_merges_to_the_same_queries():
    library = parse("shop-scheme.ttl") + parse("catalogue-library.ttl") + parse("common-library.ttl")
    shop = "http://example.org/mapping#Shop"
    merged = merge_templates(library, shop)
    assert not merged.findings
    assert same_queries(compile_scheme(merged.graph, shop, base=BASE, at=AT), compile_scheme(library, shop, base=BASE, at=AT))
    assert not list(merged.graph.triples((None, URIRef(MORK + "templateMapping"), None)))


def test_the_merge_is_deterministic_for_any_order_of_the_triples_and_when_repeated():
    library = profiles()
    first = merge_templates(library, PEOPLE).graph
    triples = list(library)
    for seed in range(3):
        random.Random(seed).shuffle(triples)
        shuffled = Graph()
        for t in triples:
            shuffled.add(t)
        assert isomorphic(merge_templates(shuffled, PEOPLE).graph, first)
    assert isomorphic(merge_templates(library, PEOPLE).graph, first)


def two_instantiations() -> Graph:
    return Graph().parse(data=PRE + """
mm:T a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:exactTBoxMatch tgt:Person ; mork:conceptName "p" ; mork:compositeNarrowerMapping mm:TR .
mm:TR a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:role ; mork:dataInline "member" .
mm:I1 a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping mm:T ; mork:mappingFor mm:C ; mork:dataRef "src:id" .
mm:I2 a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping mm:T ; mork:mappingFor mm:C ; mork:dataRef "src:other" .
""", format="turtle")


def test_a_child_copied_into_two_instantiations_is_a_node_of_its_own_in_each_with_the_provenance_of_each():
    g = two_instantiations()
    merged = merge_templates(g, S).graph
    TR = URIRef("http://example.org/mapping#TR")
    for name in ("I1", "I2"):
        instantiation = URIRef("http://example.org/mapping#" + name)
        copy = copy_iri(instantiation, TR)
        assert str(copy).startswith(COPY_PREFIX)
        assert (instantiation, URIRef(MORK + "compositeNarrowerMapping"), copy) in merged
        assert (copy, WAS_DERIVED_FROM, TR) in merged and (copy, WAS_INFLUENCED_BY, instantiation) in merged
        assert (instantiation, WAS_DERIVED_FROM, T) in merged
        assert (copy, URIRef(MORK + "mappingScheme"), S) in merged
    assert copy_iri(URIRef("http://example.org/mapping#I1"), TR) != copy_iri(URIRef("http://example.org/mapping#I2"), TR)
    assert same_queries(compile_scheme(merged, S, base=BASE, at=AT), compile_scheme(g, S, base=BASE, at=AT))
    assert not list(merged.triples((T, None, None))) and not list(merged.triples((TR, None, None)))  # the template is left out


def test_a_node_that_stands_for_a_template_child_records_it():
    merged = merge_templates(profiles(), PEOPLE).graph
    name = URIRef("http://example.org/mapping#Map_PersonName")
    assert (name, WAS_DERIVED_FROM, URIRef("http://example.org/profiles#NameChild")) in merged
    assert (name, WAS_INFLUENCED_BY, URIRef("http://example.org/mapping#Map_Person")) in merged


def test_a_prefix_two_libraries_declare_differently_is_an_error_and_a_library_alone_merges_nothing():
    lib = Graph().parse(data=PRE + """
@prefix lib: <http://example.org/l#> .
lib:L a mork:MappingLibrary ; sh:declare [ sh:prefix "src" ; sh:namespace "http://example.org/other#"^^xsd:anyURI ] .
lib:T a mork:DataMapping ; mork:mappingScheme lib:L ; mork:exactRBoxMatch tgt:a ; mork:dataRef "src:x" .
mm:S mork:readsLibrary lib:L .
mm:Q a mork:DataMapping ; mork:mappingScheme mm:S ; mork:templateMapping lib:T ; mork:compositeBroaderMapping mm:I .
mm:I a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:mappingFor mm:C ; mork:dataRef "src:id" ; mork:exactTBoxMatch tgt:Person ; mork:conceptName "p" .
""", format="turtle")
    assert "PrefixClash" in codes(merge_templates(lib, S).graph and merge_templates(lib, S).findings, Severity.ERROR)
    alone = merge_templates(lib, "http://example.org/l#L")
    assert codes(alone.findings) == {"LibraryNotCompiled"} and not list(alone.graph.triples((None, URIRef(MORK + "mappingScheme"), None)))
