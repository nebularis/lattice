# SPDX-License-Identifier: MPL-2.0
"""A template's children through their instantiation (README §8): a child that stands for a template's child takes what the
template's child states, a child that states no path and is not stood for writes nothing, children are correlated by a
binding, by the order of a collection and by an index as MORK's README section 5.5 says, and a scheme with its templates merged in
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
from mork_rdf.merge import WAS_DERIVED_FROM, WAS_INFLUENCED_BY, copy_iri, merge_templates, part_of, rename_in_path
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


def test_an_index_against_a_collection_counts_the_positions_of_the_collection_from_0():
    g = scheme("mork:compositeNarrowerMapping mm:CT ;", "mork:compositeNarrowerMapping mm:A , mm:B ;", COLLECTIONS + "mm:A mork:mappingIndex 1 . mm:B mork:mappingIndex 0 .")
    reading = read(g, S, AT)
    assert (rbox(reading, "A"), rbox(reading, "B")) == (URIRef(TGT + "b"), URIRef(TGT + "a"))  # counted from 1, A would stand for TA
    assert not [f for f in reading.findings if f.severity is not Severity.INFO]
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:CI ;", COLLECTIONS + "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 0 .")
    reading = read(g, S, AT)
    assert (rbox(reading, "A"), rbox(reading, "B")) == (URIRef(TGT + "b"), URIRef(TGT + "a"))
    assert not [f for f in reading.findings if f.severity is not Severity.INFO]


def test_an_index_that_is_past_the_end_of_the_collection_stands_for_nothing():
    g = scheme("mork:compositeNarrowerMapping mm:CT ;", "mork:compositeNarrowerMapping mm:A , mm:B ;", COLLECTIONS + "mm:A mork:mappingIndex 2 ; mork:exactRBoxMatch tgt:own . mm:B mork:mappingIndex 1 .")
    reading = read(g, S, AT)
    assert rbox(reading, "A") == URIRef(TGT + "own") and rbox(reading, "B") == URIRef(TGT + "b")
    assert any(f.code == "TemplateChildNotBound" and "mapping#TA>" in f.message for f in reading.findings)  # nothing stands for position 0


def test_two_children_that_state_one_index_each_complete_the_template_child_and_write_their_values():
    by_index = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A , mm:B ;",
                      "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 2 . mm:A mork:mappingIndex 1 . mm:B mork:mappingIndex 1 .")
    by_name = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A , mm:B ;", "mm:A mork:templateBinding mm:TA . mm:B mork:templateBinding mm:TA .")
    reading = read(by_index, S, AT)
    assert (rbox(reading, "A"), rbox(reading, "B")) == (URIRef(TGT + "a"), URIRef(TGT + "a"))
    assert not [f for f in reading.findings if f.severity is Severity.ERROR]
    indexed, named = compile_scheme(by_index, S, base=BASE, at=AT), compile_scheme(by_name, S, base=BASE, at=AT)
    assert not indexed.errors and same_queries(indexed, named)
    assert indexed.text().count(f"<{TGT}a>") >= 2 and '"src:x"' not in indexed.text()


def test_an_index_that_two_children_of_a_template_state_is_an_error_naming_the_template_and_both_children_and_refuses_the_instantiation():
    g = scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A ;",
               "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 1 . mm:A mork:mappingIndex 1 . mm:J a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping mm:T ; mork:mappingFor mm:C ; mork:dataRef \"src:id\" .")
    reading = read(g, S, AT)
    found = [f for f in reading.findings if f.code == "TemplateIndexRepeated"]
    assert len(found) == 1 and found[0].severity is Severity.ERROR and found[0].mapping == str(T)  # once, though two instantiations read it
    assert all(f"mapping#{n}>" in found[0].message for n in ("T", "TA", "TB"))
    assert I not in reading.specs and URIRef("http://example.org/mapping#J") not in reading.specs
    compiled = compile_scheme(g, S, base=BASE, at=AT)
    assert "TemplateIndexRepeated" in codes(compiled.errors) and not [q for q in compiled.queries if q.mapping in (str(I), "http://example.org/mapping#J")]
    merged = merge_templates(g, S)
    assert "TemplateIndexRepeated" in codes(merged.findings, Severity.ERROR) and not list(merged.graph.triples((I, None, None)))
    assert "TemplateIndexRepeated" not in codes(read(scheme("mork:compositeNarrowerMapping mm:TA , mm:TB ;", "mork:compositeNarrowerMapping mm:A ;",
                                                             "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 2 . mm:A mork:mappingIndex 1 ."), S, AT).findings)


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
        assert str(copy) == f"http://example.org/mapping#{name}_TR"  # a template of the scheme's own part has no library to name it from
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


def test_a_library_alone_merges_nothing():
    lib = Graph().parse(data=PRE + """
@prefix lib: <http://example.org/l#> .
lib:L a mork:MappingLibrary .
lib:T a mork:DataMapping ; mork:mappingScheme lib:L ; mork:exactRBoxMatch tgt:a ; mork:dataRef "src:x" .
""", format="turtle")
    alone = merge_templates(lib, "http://example.org/l#L")
    assert codes(alone.findings) == {"LibraryNotCompiled"} and not list(alone.graph.triples((None, URIRef(MORK + "mappingScheme"), None)))


# --- prefixes that clash -------------------------------------------------------------------------------------------------------

def shift(prefix: str = "src", namespace: str = "http://example.org/other#", library: str = "http://example.org/l/common", scheme_prefix: str = "src", extra: str = "") -> Graph:
    """A scheme that declares `scheme_prefix` and reads a library, which writes a template's paths with `prefix`. The library's
    template is a child that states a path, a concept name and a name template, all with its prefix."""
    return Graph().parse(data=PRE.replace('sh:prefix "src"', f'sh:prefix "{scheme_prefix}"') + f"""
@prefix lib: <{library}#> .
<{library}> a mork:MappingLibrary ; sh:declare [ sh:prefix "{prefix}" ; sh:namespace "{namespace}"^^xsd:anyURI ] , [ sh:prefix "tgt" ; sh:namespace "{TGT}"^^xsd:anyURI ] .
lib:T a mork:DataMapping , mork:Datum ; mork:mappingScheme <{library}> ; mork:exactTBoxMatch tgt:Person ; mork:conceptFQNameTemplate "http://example.org/p/${{{prefix}:id}}" ;
    mork:compositeNarrowerMapping lib:Name .
lib:Name a mork:DataMapping ; mork:mappingScheme <{library}> ; mork:exactRBoxMatch tgt:name ; mork:dataRef "{prefix}:name/^{prefix}:name" .
mm:S mork:readsLibrary <{library}> .
mm:I a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping lib:T ; mork:mappingFor mm:C ; mork:dataRef "{scheme_prefix}:id" .
""" + extra, format="turtle")


def declared_on(graph: Graph, scheme_iri=S) -> dict:
    SHn = "http://www.w3.org/ns/shacl#"
    return {str(graph.value(d, URIRef(SHn + "prefix"))): str(graph.value(d, URIRef(SHn + "namespace"))) for d in graph.objects(scheme_iri, URIRef(SHn + "declare"))}


def test_a_prefix_a_library_declares_differently_from_the_scheme_is_renamed_and_its_paths_and_names_are_rewritten_and_compile_as_they_did():
    library = shift()
    merged = merge_templates(library, S)
    assert not [f for f in merged.findings if f.severity is Severity.ERROR], merged.findings
    assert declared_on(merged.graph) == {"src": "http://example.org/src#", "src_common": "http://example.org/other#", "tgt": TGT}
    texts = {str(o) for o in merged.graph.objects(None, URIRef(MORK + "dataRef"))}
    assert texts == {"src:id", "src_common:name/^src_common:name"}  # the scheme's own path is left as it is
    assert {str(o) for o in merged.graph.objects(None, URIRef(MORK + "conceptFQNameTemplate"))} == {"http://example.org/p/${src_common:id}"}
    before, after = compile_scheme(library, S, base=BASE, at=AT), compile_scheme(merged.graph, S, base=BASE, at=AT)
    assert not before.errors and not after.errors, after.findings
    assert same_queries(before, after) and "<http://example.org/other#name>" in after.text()


def test_the_expressions_and_join_conditions_of_a_library_are_written_with_the_renamed_prefix_where_they_stand():
    g = shift(extra="""
lib:Name mork:identityTemplateMapping lib:E ; mork:joinsOn [ mork:parentRef "src:p" ; mork:ownRef "src:o/^src:o" ] .
lib:E a mork:RefExpression ; mork:dataRef "src:key" .
mm:Own a mork:RefExpression ; mork:dataRef "src:key" .
""")
    merged = merge_templates(g, S)
    E, own = URIRef("http://example.org/l/common#E"), URIRef("http://example.org/mapping#Own")
    assert {str(o) for o in merged.graph.objects(E, URIRef(MORK + "dataRef"))} == {"src_common:key"}
    assert {str(o) for o in merged.graph.objects(own, URIRef(MORK + "dataRef"))} == {"src:key"}
    refs = {str(o) for p in ("parentRef", "ownRef") for o in merged.graph.objects(None, URIRef(MORK + p))}
    assert refs == {"src_common:p", "src_common:o/^src_common:o"}


def test_a_prefix_a_library_declares_as_the_scheme_does_is_not_renamed():
    merged = merge_templates(shift(namespace="http://example.org/src#"), S)
    assert declared_on(merged.graph) == {"src": "http://example.org/src#", "tgt": TGT}
    assert {str(o) for o in merged.graph.objects(None, URIRef(MORK + "dataRef"))} == {"src:id", "src:name/^src:name"}


def two_libraries() -> Graph:
    """Two libraries, `.../l/a#Lib` and `.../l/b#Lib`, that declare `pre` as two namespaces, and a scheme with no `pre`. The
    instantiation takes a template of one, whose child is bound to the other's."""
    return Graph().parse(data=PRE + f"""
@prefix la: <http://example.org/l/a#> . @prefix lb: <http://example.org/l/b#> .
la:Lib a mork:MappingLibrary ; sh:declare [ sh:prefix "pre" ; sh:namespace "http://example.org/one#"^^xsd:anyURI ] , [ sh:prefix "tgt" ; sh:namespace "{TGT}"^^xsd:anyURI ] .
lb:Lib a mork:MappingLibrary ; sh:declare [ sh:prefix "pre" ; sh:namespace "http://example.org/two#"^^xsd:anyURI ] , [ sh:prefix "tgt" ; sh:namespace "{TGT}"^^xsd:anyURI ] .
la:T a mork:DataMapping , mork:Datum ; mork:mappingScheme la:Lib ; mork:exactTBoxMatch tgt:Person ; mork:conceptName "p" .
la:One a mork:DataMapping ; mork:mappingScheme la:Lib ; mork:exactRBoxMatch tgt:one ; mork:dataRef "pre:one" .
lb:Two a mork:DataMapping ; mork:mappingScheme lb:Lib ; mork:exactRBoxMatch tgt:two ; mork:dataRef "pre:two" .
mm:S mork:readsLibrary la:Lib , lb:Lib .
mm:I a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping la:T ; mork:mappingFor mm:C ; mork:dataRef "src:id" ;
    mork:compositeNarrowerMapping mm:J , mm:K .
mm:J a mork:DataMapping ; mork:mappingScheme mm:S ; mork:templateMapping la:One .
mm:K a mork:DataMapping ; mork:mappingScheme mm:S ; mork:templateMapping lb:Two .
""", format="turtle")


def test_a_prefix_two_libraries_declare_differently_is_renamed_in_the_later_library_and_compiles_as_it_did():
    g = two_libraries()
    merged = merge_templates(g, S)
    assert not [f for f in merged.findings if f.severity is Severity.ERROR], merged.findings
    assert declared_on(merged.graph) == {"src": "http://example.org/src#", "pre": "http://example.org/one#", "pre_Lib": "http://example.org/two#", "tgt": TGT}
    texts = {str(o) for o in merged.graph.objects(None, URIRef(MORK + "dataRef"))}
    assert texts == {"src:id", "pre:one", "pre_Lib:two"}
    before, after = compile_scheme(g, S, base=BASE, at=AT), compile_scheme(merged.graph, S, base=BASE, at=AT)
    assert not before.errors and not after.errors, (before.findings, after.findings)
    assert same_queries(before, after) and "<http://example.org/two#two>" in after.text() and "<http://example.org/one#one>" in after.text()


def test_the_renaming_does_not_depend_on_the_order_of_the_input_nor_on_repeating_the_merge():
    g = two_libraries()
    first = merge_templates(g, S).graph
    triples = list(g)
    for seed in range(3):
        random.Random(seed).shuffle(triples)
        shuffled = Graph()
        for t in triples:
            shuffled.add(t)
        assert isomorphic(merge_templates(shuffled, S).graph, first)
    assert isomorphic(merge_templates(g, S).graph, first)


def test_a_renamed_prefix_that_clashes_again_is_an_error_naming_both():
    g = shift(extra="""
mm:S sh:declare [ sh:prefix "src_common" ; sh:namespace "http://example.org/third#"^^xsd:anyURI ] .
""")
    merged = merge_templates(g, S)
    clash = [f for f in merged.findings if f.code == "PrefixRenameClash"]
    assert len(clash) == 1 and clash[0].severity is Severity.ERROR
    assert "http://example.org/l/common>" in clash[0].message and "http://example.org/other#" in clash[0].message and "http://example.org/third#" in clash[0].message
    assert "src_common" in clash[0].message and declared_on(merged.graph)["src_common"] == "http://example.org/third#"


def test_the_prefix_of_a_path_is_renamed_outside_an_iri_and_a_quotation_only():
    assert rename_in_path("src:a/^src:b|<http://x/src:c>/src:d*", {"src": "src_x"}) == "src_x:a/^src_x:b|<http://x/src:c>/src_x:d*"
    assert rename_in_path('$.items[?(@.k=="src:v")].other', {"src": "src_x"}) == '$.items[?(@.k=="src:v")].other'
    assert rename_in_path("a/b", {"src": "src_x"}) == "a/b" and rename_in_path("tgt:a", {"src": "src_x"}) == "tgt:a"
    assert part_of("http://example.org/l/common") == "common" and part_of("http://example.org/library#Common") == "Common" and part_of("http://example.org/l/common/") == "common"


# --- the names of copied children ------------------------------------------------------------------------------------------------

def nested(extra: str = "", second_child: str = "mm:TB") -> Graph:
    """A library `.../l/common` whose template has a child with a child, and a scheme that instantiates it."""
    return Graph().parse(data=PRE + f"""
@prefix lc: <http://example.org/l/common#> .
<http://example.org/l/common> a mork:MappingLibrary ; sh:declare [ sh:prefix "tgt" ; sh:namespace "{TGT}"^^xsd:anyURI ] .
lc:T a mork:DataMapping , mork:Datum ; mork:mappingScheme <http://example.org/l/common> ; mork:exactTBoxMatch tgt:Person ; mork:conceptName "p" ; mork:compositeNarrowerMapping lc:Name .
lc:Name a mork:DataMapping , mork:Datum ; mork:mappingScheme <http://example.org/l/common> ; mork:exactTBoxMatch tgt:Name ; mork:exactRBoxMatch tgt:name ; mork:conceptName "n" ; mork:dataInline "x" ; mork:compositeNarrowerMapping lc:First .
lc:First a mork:DataMapping ; mork:mappingScheme <http://example.org/l/common> ; mork:exactRBoxMatch tgt:first ; mork:dataInline "f" .
mm:S mork:readsLibrary <http://example.org/l/common> .
mm:Thing a mork:DataMapping , mork:Datum ; mork:mappingScheme mm:S ; mork:templateMapping lc:T ; mork:mappingFor mm:C ; mork:dataRef "src:id" .
""" + extra, format="turtle")


def test_a_copied_child_is_named_from_the_instantiation_the_part_of_its_library_and_its_name_and_a_child_of_a_copy_from_the_copy():
    merged = merge_templates(nested(), S)
    assert not merged.findings
    name = URIRef("http://example.org/mapping#Thing_common_Name")
    first = URIRef("http://example.org/mapping#Thing_common_Name_common_First")
    nodes = {s for s in merged.graph.subjects(URIRef(MORK + "mappingScheme"), S)}
    assert nodes == {URIRef("http://example.org/mapping#Thing"), name, first}
    assert (URIRef("http://example.org/mapping#Thing"), URIRef(MORK + "compositeNarrowerMapping"), name) in merged.graph
    assert (name, URIRef(MORK + "compositeNarrowerMapping"), first) in merged.graph
    assert (first, WAS_DERIVED_FROM, URIRef("http://example.org/l/common#First")) in merged.graph and (first, WAS_INFLUENCED_BY, URIRef("http://example.org/mapping#Thing")) in merged.graph
    compiled = compile_scheme(merged.graph, S, base=BASE, at=AT)
    assert not compiled.errors, compiled.findings
    assert copy_iri(URIRef("http://example.org/mapping#Thing"), URIRef("http://example.org/l/common#Name"), URIRef("http://example.org/l/common")) == name
    assert copy_iri(URIRef("http://example.org/mapping#Thing"), URIRef("http://example.org/l/common#Name")) == URIRef("http://example.org/mapping#Thing_Name")


def test_two_copies_with_one_name_are_an_error_naming_both_and_the_second_is_not_copied():
    g = nested(extra="""
@prefix other: <http://example.org/other#> .
other:Name a mork:DataMapping ; mork:mappingScheme <http://example.org/l/common> ; mork:exactRBoxMatch tgt:other ; mork:dataInline "o" .
lc:T mork:compositeNarrowerMapping other:Name .
""")
    merged = merge_templates(g, S)
    clash = [f for f in merged.findings if f.code == "CopyNameClash"]
    assert len(clash) == 1 and clash[0].severity is Severity.ERROR
    assert "common#Name>" in clash[0].message and "other#Name>" in clash[0].message and "Thing_common_Name>" in clash[0].message
    assert sum(1 for _ in merged.graph.subjects(WAS_DERIVED_FROM, URIRef("http://example.org/l/common#Name"))) + sum(1 for _ in merged.graph.subjects(WAS_DERIVED_FROM, URIRef("http://example.org/other#Name"))) == 1


def test_a_copy_named_as_a_node_of_the_scheme_is_an_error_naming_both():
    g = nested(extra="""
mm:Thing_common_Name a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:mine ; mork:dataRef "src:mine" ; mork:compositeBroaderMapping mm:Thing .
""")
    merged = merge_templates(g, S)
    clash = [f for f in merged.findings if f.code == "CopyNameClash"]
    assert len(clash) == 1 and "common#Name>" in clash[0].message and "Thing_common_Name>" in clash[0].message and "already holds" in clash[0].message
    assert (URIRef("http://example.org/mapping#Thing_common_Name"), WAS_DERIVED_FROM, URIRef("http://example.org/l/common#Name")) not in merged.graph


def test_the_names_of_copies_do_not_depend_on_the_order_of_the_input_nor_on_repeating_the_merge():
    for g, scheme_iri in ((nested(), S), (two_instantiations(), S), (profiles(), URIRef(PEOPLE))):
        first = merge_templates(g, scheme_iri)
        triples = list(g)
        for seed in range(3):
            random.Random(seed).shuffle(triples)
            shuffled = Graph()
            for t in triples:
                shuffled.add(t)
            again = merge_templates(shuffled, scheme_iri)
            assert isomorphic(again.graph, first.graph) and again.findings == first.findings
        assert isomorphic(merge_templates(g, scheme_iri).graph, first.graph)
