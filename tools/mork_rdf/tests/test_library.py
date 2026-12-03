# SPDX-License-Identifier: MPL-2.0
"""A scheme that instantiates from a template library (README §8.1), against the example libraries of ontology/mork: the
queries it compiles to are the queries of the same scheme with the templates copied in, and each way a library can be read
wrongly is a finding that names what was refused."""

from __future__ import annotations

import random
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import pytest
from rdflib import Graph, URIRef
from rdflib.compare import isomorphic

from mork_rdf import CompileError, Severity, compile_scheme, run
from mork_rdf.read import read

SCHEME = "http://example.org/mapping#Shop"
COMMON, CATALOGUE = "http://example.org/library#Common", "http://example.org/library#Catalogue"
BASE = "http://example.org/out/"
AT = datetime(2026, 12, 1, tzinfo=timezone.utc)
MORK = "http://www.nebularis.org/ontologies/Mork#"


@lru_cache(maxsize=None)
def examples() -> Path:
    import lattice_repo_catalogue as reader

    catalogue = reader.load()
    return catalogue.root / catalogue.module("mork").directory("examples") / "Library"


def text(name: str) -> str:
    return (examples() / name).read_text(encoding="utf-8")


def parse(name: str) -> Graph:
    return Graph().parse(data=text(name), format="turtle")


def libraries() -> list[Graph]:
    return [parse("catalogue-library.ttl"), parse("common-library.ttl")]


def compiled(scheme: Graph | None = None, given=None, **options):
    return compile_scheme(scheme if scheme is not None else parse("shop-scheme.ttl"), SCHEME, base=BASE, at=AT,
                          libraries=libraries() if given is None else given, **options)


def codes(result, severity=None) -> set[str]:
    return {f.code for f in result.findings if severity is None or f.severity is severity}


@pytest.fixture(scope="module")
def library():
    return compiled()


@pytest.fixture(scope="module")
def copied():
    return compile_scheme(parse("shop-scheme-copied.ttl"), SCHEME, base=BASE, at=AT)


# --- the acceptance: the same queries as the template copied in -----------------------------------------------------------

def test_a_scheme_instantiating_from_a_library_compiles_to_the_queries_of_the_scheme_with_the_template_copied_in(library, copied):
    assert library.queries and library.queries == copied.queries
    assert library.constructs == copied.constructs and library.checks == copied.checks
    assert library.text().splitlines()[2:] == copied.text().splitlines()[2:]  # past the header, which names the digest of each graph
    assert library.confidence == copied.confidence
    assert library.findings == copied.findings
    assert not library.errors


def test_the_compiled_scheme_writes_the_graph_the_example_expects(library, copied):
    source, reference, expected = parse("shop-source.ttl"), parse("shop-reference.ttl"), parse("shop-expected.ttl")
    for result in (run(library, source, reference), run(copied, source, reference)):
        assert isomorphic(result.graph, expected)
        assert [(f.code, f.focus, f.value) for f in result.findings] == [("LookupUnresolved", "http://example.org/records/rebecca", "GOT")]


def test_the_libraries_a_compiler_is_given_may_be_in_the_graph_of_the_scheme_or_in_any_order(library):
    together = Graph()
    for part in (parse("shop-scheme.ttl"), *libraries()):
        together += part
    assert compile_scheme(together, SCHEME, base=BASE, at=AT).queries == library.queries
    assert compiled(given=list(reversed(libraries()))).queries == library.queries


def test_a_template_child_keeps_its_iri_and_stands_under_the_instantiation():
    reading = read(parse("shop-scheme.ttl") + libraries()[0] + libraries()[1], URIRef(SCHEME), AT)
    medium = reading.specs[URIRef("http://example.org/mapping#Map_Medium")]
    assert [str(c) for c in medium.children] == ["http://example.org/library#HardbackRow", "http://example.org/library#PaperbackRow", "http://example.org/mapping#Map_EbookRow"]
    assert reading.specs[URIRef("http://example.org/library#PaperbackRow")].parents == (URIRef("http://example.org/library#MediumTemplate"),)


def test_the_members_of_a_library_are_templates_and_never_roots_to_compile(library):
    reading = read(parse("shop-scheme.ttl") + libraries()[0] + libraries()[1], URIRef(SCHEME), AT)
    library_members = {n for n in reading.specs if str(n).startswith("http://example.org/library#")}
    assert library_members and library_members <= reading.templates


def test_a_template_binding_across_the_boundary_stands_in_for_the_template_child(library):
    text_ = library.text()
    assert "http://example.org/tgt#EBook" in text_
    assert "http://example.org/tgt#Digital" not in text_  # the library's own ebook row is replaced
    assert "(<http://example.org/src#Ebook> <http://example.org/tgt#EBook>)" in text_


def test_a_library_that_reads_a_library_gives_a_template_through_both(library):
    """The label of the common library is the template of the title template of the catalogue library, which the scheme names."""
    reading = read(parse("shop-scheme.ttl") + libraries()[0] + libraries()[1], URIRef(SCHEME), AT)
    title = reading.specs[URIRef("http://example.org/mapping#Map_Title")]
    assert title.strata.rbox == {"exact": URIRef("http://example.org/tgt#title")} and title.data_ref_text.startswith("<http://example.org/src#title>")
    genre = reading.specs[URIRef("http://example.org/mapping#Map_Genre")]
    assert genre.lookup_path == URIRef("http://www.w3.org/2004/02/skos/core#notation")


# --- the paths of a template are read with the prefixes of its library ----------------------------------------------------

def test_a_scheme_needs_not_declare_the_prefixes_of_the_library_it_reads():
    from mork_rdf.read import prefixes

    assert set(prefixes(parse("shop-scheme.ttl"), URIRef(SCHEME))) == {"src"}  # the scheme declares no cat, which the library's paths use
    assert set(prefixes(parse("catalogue-library.ttl"), URIRef(CATALOGUE))) == {"cat", "tgt"}
    assert not (codes(compiled()) & {"BadPath"})


def test_a_prefix_both_declare_is_read_as_the_library_declares_it():
    scheme = text("shop-scheme.ttl").replace('sh:declare [ sh:prefix "src" ;', 'sh:declare [ sh:prefix "cat" ; sh:namespace "http://example.org/wrong#"^^xsd:anyURI ] , [ sh:prefix "src" ;')
    result = compiled(Graph().parse(data=scheme, format="turtle"))
    assert result.queries == compiled().queries
    assert "wrong#" not in result.text()


def test_a_library_path_that_the_library_does_not_declare_is_refused_whatever_the_scheme_declares():
    library = text("catalogue-library.ttl").replace('mork:dataRef "cat:title"', 'mork:dataRef "src:title"')
    scheme = text("shop-scheme.ttl")  # the scheme declares src, which the library does not
    result = compile_scheme(Graph().parse(data=scheme, format="turtle"), SCHEME, base=BASE, at=AT,
                            libraries=[Graph().parse(data=library, format="turtle"), parse("common-library.ttl")])
    assert "BadPath" in codes(result, Severity.ERROR)
    assert any(f.code == "BadPath" and f.mapping == "http://example.org/library#BookTitleTemplate" for f in result.findings)


# --- a template is read only from a library the scheme names --------------------------------------------------------------

def test_a_template_of_a_library_the_scheme_does_not_name_is_refused_by_name():
    scheme = text("shop-scheme.ttl").replace("mork:readsLibrary lib:Catalogue ;", "") + "\nmm:Map_Label a mork:DataMapping ; mork:mappingScheme mm:Shop ; mork:templateMapping lib:BookTitleTemplate ; mork:dataRef \"src:title\" .\n"
    scheme = scheme.replace("mm:Map_Book a mork:DataMapping , mork:Datum ;", "mm:Map_Book a mork:DataMapping , mork:Datum ;\n    mork:compositeNarrowerMapping mm:Map_Label ;")
    result = compiled(Graph().parse(data=scheme, format="turtle"))
    refused = [f for f in result.findings if f.code == "TemplateNotRead"]
    assert {f.mapping for f in refused} == {"http://example.org/mapping#Map_Title", "http://example.org/mapping#Map_Genre", "http://example.org/mapping#Map_Medium", "http://example.org/mapping#Map_Label"}
    assert all(f.severity is Severity.ERROR and "http://example.org/library#" in f.message and "mork:readsLibrary" in f.message for f in refused)
    assert any("BookTitleTemplate" in f.message for f in refused)
    assert not any(q.mapping in {f.mapping for f in refused} for q in result.queries)  # nothing of a refused mapping is written


def test_reading_is_not_transitive_so_a_scheme_never_takes_a_template_of_the_library_a_library_reads():
    scheme = text("shop-scheme.ttl").replace("mork:templateMapping lib:BookTitleTemplate", "mork:templateMapping lib:LabelTemplate")
    result = compiled(Graph().parse(data=scheme, format="turtle"))
    refused = [f for f in result.findings if f.code == "TemplateNotRead"]
    assert [f.mapping for f in refused] == ["http://example.org/mapping#Map_Title"]
    assert "LabelTemplate" in refused[0].message and COMMON in refused[0].message


def test_a_library_that_is_given_and_not_named_is_never_read():
    scheme = text("shop-scheme.ttl").replace("mork:readsLibrary lib:Catalogue ;", "")
    result = compiled(Graph().parse(data=scheme, format="turtle"))
    assert {f.mapping for f in result.findings if f.code == "TemplateNotRead"} >= {"http://example.org/mapping#Map_Title"}
    assert not any("library#" in q.text for q in result.queries)


def test_a_library_that_is_named_and_not_given_is_a_finding():
    result = compiled(given=[parse("common-library.ttl")])
    assert any(f.code == "LibraryNotGiven" and f.mapping == SCHEME and CATALOGUE in f.message for f in result.findings)
    assert result.errors and not any("library#" in q.text for q in result.queries)


def test_a_scheme_that_is_named_and_is_no_library_is_not_read():
    plain = Graph().parse(data=text("catalogue-library.ttl").replace("lib:Catalogue a mork:MappingLibrary ;", "lib:Catalogue a mork:MappingScheme ;"), format="turtle")
    result = compiled(given=[plain, parse("common-library.ttl")])
    assert any(f.code == "LibraryNotGiven" and CATALOGUE in f.message for f in result.findings)
    assert result.errors


def test_a_refusal_fails_a_production_scheme():
    scheme = text("shop-scheme.ttl").replace("mork:DraftMode", "mork:ProductionMode").replace("mork:readsLibrary lib:Catalogue ;", "")
    with pytest.raises(CompileError) as raised:
        compiled(Graph().parse(data=scheme, format="turtle"))
    assert any(f.code == "TemplateNotRead" for f in raised.value.findings)


def test_a_template_of_the_scheme_itself_needs_no_library():
    result = compile_scheme(parse("shop-scheme-copied.ttl"), SCHEME, base=BASE, at=AT)
    assert "TemplateNotRead" not in codes(result) and "LibraryNotGiven" not in codes(result)


# --- a library compiled on its own writes nothing -------------------------------------------------------------------------

@pytest.mark.parametrize("library, name", [(CATALOGUE, "catalogue-library.ttl"), (COMMON, "common-library.ttl")])
def test_a_library_compiled_on_its_own_writes_no_query_and_says_so(library, name):
    result = compile_scheme(parse(name), library, base=BASE, at=AT, libraries=libraries())
    assert result.queries == ()
    assert [(f.code, f.severity, f.mapping) for f in result.findings] == [("LibraryNotCompiled", Severity.INFO, library)]


def test_a_library_in_production_mode_compiled_on_its_own_does_not_fail():
    g = Graph().parse(data=text("common-library.ttl").replace("lib:Common a mork:MappingLibrary ;", "lib:Common a mork:MappingLibrary ; mork:compilationMode mork:ProductionMode ;"), format="turtle")
    result = compile_scheme(g, COMMON, base=BASE, at=AT)
    assert result.queries == () and result.mode == "production" and not result.errors


def test_the_members_of_a_library_are_compiled_only_through_an_instantiation(library):
    assert not any(q.path and q.path[0].startswith("http://example.org/library#") for q in library.queries)
    unused = text("catalogue-library.ttl") + '\nlib:Unused a mork:DataMapping ; mork:mappingScheme lib:Catalogue ; mork:exactRBoxMatch tgt:unused ; mork:dataRef "cat:isbn" .\n'
    result = compiled(given=[Graph().parse(data=unused, format="turtle"), parse("common-library.ttl")])
    assert result.queries == library.queries and "Unused" not in result.text()


# --- determinism (PRI-58) -------------------------------------------------------------------------------------------------

def test_compilation_is_the_same_for_any_order_of_the_inputs_and_for_a_repeat(library):
    parts = [parse("shop-scheme.ttl"), *libraries()]
    for seed in range(4):
        rng = random.Random(seed)
        shuffled = []
        for part in parts:
            triples = list(part)
            rng.shuffle(triples)
            g = Graph()
            for t in triples:
                g.add(t)
            shuffled.append(g)
        scheme, rest = shuffled[0], shuffled[1:]
        rng.shuffle(rest)
        again = compile_scheme(scheme, SCHEME, base=BASE, at=AT, libraries=rest)
        assert again.text() == library.text() and again.mapping_digest == library.mapping_digest
        assert again.findings == library.findings and again.confidence == library.confidence
    repeat = compiled()
    assert repeat.text() == library.text() and repeat.digest == library.digest


def test_the_templates_merge_whatever_order_their_iris_sort_in():
    """A library template that instantiates another is merged whole, as one that sorts after it would be."""
    renamed = text("catalogue-library.ttl").replace("lib:GenreTemplate", "lib:AaGenreTemplate")
    scheme = text("shop-scheme.ttl").replace("lib:GenreTemplate", "lib:AaGenreTemplate")
    result = compiled(Graph().parse(data=scheme, format="turtle"), [Graph().parse(data=renamed, format="turtle"), parse("common-library.ttl")])
    assert result.queries == compiled().queries


# --- the shapes read the libraries the compiler is given ---------------------------------------------------------------------

def test_the_shapes_find_no_fault_in_the_example_libraries(library):
    assert "MorkShape" not in codes(library)


def test_a_template_without_a_definition_is_a_warning_and_the_scheme_still_compiles(library):
    unannotated = text("common-library.ttl").replace('    skos:definition "Writes a source value as the title of the node it sits beneath."@en ;\n', "")
    result = compiled(given=[parse("catalogue-library.ttl"), Graph().parse(data=unannotated, format="turtle")])
    warned = [f for f in result.findings if f.code == "MorkShape"]
    assert [f.severity for f in warned] == [Severity.WARNING] and "skos:definition" in warned[0].message
    assert result.queries == library.queries


def test_libraries_that_read_each_other_are_refused_before_anything_is_read():
    cyclic = text("common-library.ttl").replace("lib:Common a mork:MappingLibrary ;", "lib:Common a mork:MappingLibrary ; mork:readsLibrary lib:Catalogue ;")
    result = compiled(given=[parse("catalogue-library.ttl"), Graph().parse(data=cyclic, format="turtle")])
    assert [f.severity for f in result.findings if f.code == "MorkShape"] == [Severity.ERROR] * 2
