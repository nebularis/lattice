# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI
"""Template libraries: the shapes of ontology/mork accept the example libraries and the scheme that reads them, and refuse
or warn of each defect a library can have. Nothing here compiles a scheme. A graph is checked as written, with no ontology
beside it, so a library is typed as one and not inferred to be."""

from __future__ import annotations

from pathlib import Path

import pytest
from pyshacl import validate
from rdflib import Graph
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
SHAPES = ROOT / "ontology" / "mork" / "shapes" / "constraints.ttl"
EXAMPLES = ROOT / "ontology" / "mork" / "examples" / "Library"

PREFIXES = """
@prefix mork: <http://www.nebularis.org/ontologies/Mork#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix tgt:  <http://example.org/tgt#> .
@prefix mm:   <http://example.org/mapping#> .
@prefix a:    <http://example.org/a#> .
@prefix b:    <http://example.org/b#> .
"""

MEMBER = "{iri} a mork:DataMapping ; mork:mappingScheme {scheme} ; skos:prefLabel \"x\" ; skos:definition \"y\" ; mork:exactRBoxMatch tgt:title"


def member(iri: str, scheme: str, extra: str = "") -> str:
    return MEMBER.format(iri=iri, scheme=scheme) + (f" ; {extra}" if extra else "") + " .\n"


def results(turtle: str | Graph) -> list[tuple[str, str]]:
    """Each result as the shape that reports it and its severity, sorted."""
    shapes = Graph().parse(SHAPES, format="turtle")
    data = turtle if isinstance(turtle, Graph) else Graph().parse(data=PREFIXES + turtle, format="turtle")
    _, report, _ = validate(data, shacl_graph=shapes, advanced=True, inference="none", allow_warnings=True)
    out = []
    for result in report.subjects(SH.resultSeverity, None):
        shape = str(report.value(result, SH.sourceShape)).rsplit("#", 1)[-1]
        out.append((shape, str(report.value(result, SH.resultSeverity)).rsplit("#", 1)[-1]))
    return sorted(out)


def values(turtle: str) -> set[str]:
    """The members the results name, which the message of each also carries."""
    shapes = Graph().parse(SHAPES, format="turtle")
    data = Graph().parse(data=PREFIXES + turtle, format="turtle")
    _, report, _ = validate(data, shacl_graph=shapes, advanced=True, inference="none", allow_warnings=True)
    return {str(report.value(r, SH.value)) for r in report.subjects(SH.resultSeverity, None)}


def test_the_example_libraries_and_the_scheme_that_reads_them_conform():
    g = Graph()
    for name in ("common-library", "catalogue-library", "shop-scheme"):
        g.parse(EXAMPLES / f"{name}.ttl", format="turtle")
    assert results(g) == []


def test_the_scheme_with_the_templates_copied_in_conforms():
    assert results(Graph().parse(EXAMPLES / "shop-scheme-copied.ttl", format="turtle")) == []


def test_a_library_that_reads_a_library_and_names_its_template_conforms():
    assert results("""
        a:L a mork:MappingLibrary ; mork:readsLibrary b:L .
        b:L a mork:MappingLibrary .
        a:T a mork:DataMapping ; mork:mappingScheme a:L ; skos:prefLabel "x" ; skos:definition "y" ; mork:templateMapping b:T .
        b:T a mork:DataMapping ; mork:mappingScheme b:L ; skos:prefLabel "x" ; skos:definition "y" ; mork:exactRBoxMatch tgt:title .
        a:U a mork:DataMapping ; mork:mappingScheme a:L ; skos:prefLabel "x" ; skos:definition "y" ; mork:templateMapping a:T .
    """) == []


def test_a_library_with_a_mapping_that_a_scheme_compiles_is_refused():
    turtle = """
        a:L a mork:MappingLibrary .
        mm:S a mork:MappingScheme .
    """ + member("a:T", "a:L", "mork:mappingScheme mm:S")
    assert results(turtle) == [("LibraryMemberShape", "Violation")]
    assert values(turtle) == {"http://example.org/a#T"}


def test_a_mapping_in_two_libraries_is_no_violation():
    assert results("""
        a:L a mork:MappingLibrary . b:L a mork:MappingLibrary .
    """ + member("a:T", "a:L", "mork:mappingScheme b:L")) == []


def test_a_template_naming_a_template_of_a_library_its_library_does_not_read_is_refused():
    turtle = """
        a:L a mork:MappingLibrary .
        b:L a mork:MappingLibrary .
    """ + member("a:T", "a:L", "mork:templateMapping b:T") + member("b:T", "b:L")
    assert results(turtle) == [("LibraryTemplateReadShape", "Violation")]
    assert values(turtle) == {"http://example.org/a#T"}


def test_a_template_naming_a_template_of_a_scheme_that_is_no_library_is_refused():
    assert results("""
        a:L a mork:MappingLibrary .
        mm:S a mork:MappingScheme .
    """ + member("a:T", "a:L", "mork:templateMapping mm:T") + member("mm:T", "mm:S")) == [("LibraryTemplateReadShape", "Violation")]


def test_a_library_reads_only_the_libraries_it_names_and_not_those_they_read():
    """Reading is not transitive, so a template names one of the library read, and not one of the library it reads."""
    turtle = """
        a:L a mork:MappingLibrary ; mork:readsLibrary b:L .
        b:L a mork:MappingLibrary ; mork:readsLibrary mm:L .
        mm:L a mork:MappingLibrary .
    """ + member("a:T", "a:L", "mork:templateMapping mm:T") + member("mm:T", "mm:L") + member("b:T", "b:L")
    assert results(turtle) == [("LibraryTemplateReadShape", "Violation")]


def test_a_template_naming_a_template_in_its_own_library_conforms():
    assert results("a:L a mork:MappingLibrary .\n" + member("a:T", "a:L", "mork:templateMapping a:U") + member("a:U", "a:L")) == []


def test_a_library_that_reads_a_library_that_reads_it_back_is_refused():
    turtle = """
        a:L a mork:MappingLibrary ; mork:readsLibrary b:L .
        b:L a mork:MappingLibrary ; mork:readsLibrary a:L .
    """
    assert results(turtle) == [("LibraryReadingAcyclicityShape", "Violation")] * 2


def test_a_library_that_reads_itself_is_refused():
    assert results("a:L a mork:MappingLibrary ; mork:readsLibrary a:L .") == [("LibraryReadingAcyclicityShape", "Violation")]


def test_a_cycle_of_templates_across_two_libraries_is_refused_by_the_precedence_shape():
    """The two libraries read each other, which is itself refused, and the templates that name each other are a cycle the
    shape that keeps the mapping graph acyclic finds across the libraries, whichever scheme each end is in."""
    turtle = """
        a:L a mork:MappingLibrary ; mork:readsLibrary b:L .
        b:L a mork:MappingLibrary ; mork:readsLibrary a:L .
    """ + member("a:T", "a:L", "mork:templateMapping b:T") + member("b:T", "b:L", "mork:templateMapping a:T")
    found = results(turtle)
    assert ("PrecedenceAcyclicityShape", "Violation") in found
    assert found.count(("PrecedenceAcyclicityShape", "Violation")) == 2
    assert {shape for shape, _ in found} == {"PrecedenceAcyclicityShape", "LibraryReadingAcyclicityShape"}


def test_a_chain_of_templates_across_two_libraries_in_one_direction_conforms():
    assert results("""
        a:L a mork:MappingLibrary ; mork:readsLibrary b:L .
        b:L a mork:MappingLibrary .
    """ + member("a:T", "a:L", "mork:templateMapping b:T") + member("b:T", "b:L")) == []


@pytest.mark.parametrize("missing, shapes", [
    ("skos:prefLabel", 1),
    ("skos:definition", 1),
])
def test_a_template_without_a_label_or_a_definition_is_a_warning_and_no_violation(missing, shapes):
    keep = {"skos:prefLabel": 'skos:definition "y"', "skos:definition": 'skos:prefLabel "x"'}[missing]
    turtle = f"a:L a mork:MappingLibrary . a:T a mork:DataMapping ; mork:mappingScheme a:L ; {keep} ; mork:exactRBoxMatch tgt:title ."
    assert results(turtle) == [("LibraryTemplateAnnotationShape", "Warning")] * shapes
    assert values(turtle) == {"http://example.org/a#T"}


def test_a_template_with_neither_gives_two_warnings():
    assert results("a:L a mork:MappingLibrary . a:T a mork:DataMapping ; mork:mappingScheme a:L ; mork:exactRBoxMatch tgt:title .") \
        == [("LibraryTemplateAnnotationShape", "Warning")] * 2


def test_a_scope_note_and_an_example_are_optional_and_may_be_stated():
    base = "a:L a mork:MappingLibrary .\n"
    assert results(base + member("a:T", "a:L")) == []
    assert results(base + member("a:T", "a:L", 'skos:scopeNote "when" ; skos:example "e"')) == []


def test_a_mapping_of_a_scheme_that_is_no_library_needs_no_annotation():
    assert results("mm:S a mork:MappingScheme . mm:M a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:title .") == []


# --- a template states an index once ---------------------------------------------------------------------------------------

def template_with(children: str, extra: str = "") -> str:
    return f"""
        mm:T a mork:DataMapping ; mork:exactTBoxMatch tgt:Person ; {children} .
        mm:TA a mork:DataMapping ; mork:exactRBoxMatch tgt:a .
        mm:TB a mork:DataMapping ; mork:exactRBoxMatch tgt:b .
        mm:I a mork:DataMapping ; mork:templateMapping mm:T .
        {extra}
    """


def test_a_template_that_states_one_index_on_two_children_is_refused_and_names_both():
    turtle = template_with("mork:compositeNarrowerMapping mm:TA , mm:TB", "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 1 .")
    assert results(turtle) == [("TemplateIndexShape", "Violation")]
    shapes = Graph().parse(SHAPES, format="turtle")
    data = Graph().parse(data=PREFIXES + turtle, format="turtle")
    _, report, _ = validate(data, shacl_graph=shapes, advanced=True, inference="none", allow_warnings=True)
    messages = [str(m) for m in report.objects(None, SH.resultMessage)]
    assert len(messages) == 1 and all(f"mapping#{n}" in messages[0] for n in ("T", "TA", "TB")) and "1" in messages[0]


def test_children_of_a_template_in_a_collection_or_naming_it_as_their_broader_mapping_are_its_children_too():
    assert results(template_with("mork:compositeNarrowerMapping [ a skos:OrderedCollection ; skos:memberList ( mm:TA mm:TB ) ]", "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 1 .")) == [("TemplateIndexShape", "Violation")]
    assert results(template_with("", "mm:TA mork:compositeBroaderMapping mm:T ; mork:mappingIndex 1 . mm:TB mork:compositeBroaderMapping mm:T ; mork:mappingIndex 1 .")) == [("TemplateIndexShape", "Violation")]


def test_a_template_whose_children_state_different_indexes_or_one_index_once_conforms():
    assert results(template_with("mork:compositeNarrowerMapping mm:TA , mm:TB", "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 2 .")) == []
    assert results(template_with("mork:compositeNarrowerMapping mm:TA , mm:TB", "mm:TA mork:mappingIndex 1 .")) == []
    assert results(template_with("mork:compositeNarrowerMapping mm:TA , mm:TB")) == []


def test_two_instantiations_that_state_one_index_each_are_no_violation():
    assert results(template_with("mork:compositeNarrowerMapping mm:TA , mm:TB", "mm:TA mork:mappingIndex 1 . mm:TB mork:mappingIndex 2 . mm:A mork:mappingIndex 1 . mm:B mork:mappingIndex 1 . mm:I mork:compositeNarrowerMapping mm:A , mm:B .")) == []
