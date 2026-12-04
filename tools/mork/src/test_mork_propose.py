# SPDX-License-Identifier: MPL-2.0
"""The mapping proposal tools: cards are deterministic and read only a layer's own terms, ranking puts the matching
relation first for ODRL's rule kinds, and the check turns every failure into a finding."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from rdflib import Graph, URIRef
from rdflib.namespace import RDF

from mork_propose.cards import codebook_card, layer_card, render, source_card
from mork_propose.rank import candidates, words
from mork_propose.server import check_mapping, target_cards, teaching_pack

ROOT = Path(__file__).resolve().parents[3]
ODRL = ROOT / "contracts" / "config-studio" / "odrl" / "odrl22.ttl"
DEONTIC = ("instrument", "eligibility", "party", "behaviour")


@pytest.fixture(scope="module")
def odrl():
    return source_card(Graph().parse(ODRL), ["http://www.w3.org/ns/odrl/2/"])


@pytest.fixture(scope="module")
def target():
    return [c for m in DEONTIC for c in layer_card(m)]


def test_a_card_is_the_same_each_time_and_holds_only_the_layers_own_terms():
    first = render("instrument", layer_card("instrument"))
    assert first == render("instrument", layer_card("instrument"))
    assert all(line.startswith(("#", "ins:")) for line in first.splitlines())


@pytest.mark.parametrize("source, expected", [("odrl:Permission", "ins:Permission"), ("odrl:Prohibition", "ins:Prohibition"), ("odrl:Duty", "ins:Obligation")])
def test_an_odrl_rule_kind_ranks_its_instrument_relation_first(odrl, target, source, expected):
    card = next(c for c in odrl if c.curie == source)
    assert candidates(card, target, 4)[0][0].curie == expected


def test_words_split_names_and_drop_plurals():
    assert words("hasCompositionRules of_the Parties") == ["has", "composition", "rule", "partie"]
    assert words("assigneeParty") == ["assignee", "party"]


def test_the_pack_holds_mtp_and_the_codebook():
    pack = teaching_pack()
    assert "MORK Teaching Pack L0" in pack and "# MCN codebook" in pack and "cassette C-LOAN" in pack
    assert "xt | mork:exactTBoxMatch" in codebook_card()


def test_the_check_reports_a_proposal_that_does_not_decode_or_names_no_scheme():
    bad = json.loads(check_mapping("this is not mcn"))
    assert not bad["decoded"] and bad["findings"][0]["stage"] == "decode"
    cassette = yaml.safe_load((ROOT / "ontology" / "mork" / "mtp" / "data" / "cassettes" / "C-LOAN.yaml").read_text(encoding="utf-8"))["mcn"]
    loan = json.loads(check_mapping(cassette))
    assert loan["decoded"] and loan["errors"] == 0, "a JSON source is left to its backend, not refused"


def test_an_unknown_layer_is_refused():
    with pytest.raises(ValueError):
        target_cards(["instrument", "nowhere"])


# ---- the history of proposals and reviews ----------------------------------------------------------------------------

from datetime import datetime, timezone

from rdflib import URIRef

from mork_propose.history import History, agreement, patterns, review_against, scores

AT = datetime(2026, 10, 29, tzinfo=timezone.utc)
PACK = ROOT / "contracts" / "config-studio" / "odrl" / "odrl-instrument.mork.ttl"
SCHEME = URIRef("https://www.nebularis.org/neuro-semantic/lattice/config-studio/odrl-mapping#Scheme")


def test_the_pack_reviewed_against_itself_is_accepted_whole():
    g = Graph().parse(PACK)
    assert scores(review_against(g, SCHEME, g, SCHEME, AT))["accepted_share"] == 1.0


def test_a_review_recorded_is_the_mapping_s_latest_decision_and_a_lesson(tmp_path):
    history = History(tmp_path / "history.ttl")
    g = Graph().parse(PACK)
    run = URIRef("urn:x:run/1")
    mappings = history.record_run(run, g, SCHEME, model="a model", pack="MTP 0", source=None, at=AT)
    history.record_review(URIRef("urn:x:review/1"), mappings[0], "rejected", reviewer=URIRef("urn:x:me"), at=AT, note="wrong")
    history.record_review(URIRef("urn:x:review/2"), mappings[0], "accepted", reviewer=URIRef("urn:x:me"), at=AT.replace(hour=1))
    history.save()
    again = History(tmp_path / "history.ttl")
    assert again.decisions()[mappings[0]][0] == URIRef("http://www.nebularis.org/ontologies/Mork#Accepted")
    assert len(again.lessons()) == 1


def test_a_run_s_patterns_do_not_depend_on_minted_names():
    from rdflib import Literal
    from rdflib.namespace import RDF
    a, b = Graph(), Graph()
    for g, base in ((a, "urn:one/"), (b, "urn:two/")):
        g.add((URIRef(base + "x"), RDF.type, URIRef("urn:t#Permission")))
        g.add((URIRef(base + "x"), URIRef("urn:t#activity"), URIRef("urn:o#use")))
    assert agreement(patterns(a, "urn:one/"), patterns(b, "urn:two/"))["recall"] == 1.0


# ---- the LangGraph pipeline meets the same check ----------------------------------------------------------------------

def test_the_pipeline_compiles_an_rdf_scheme_with_mork_rdf_and_refuses_what_the_check_refuses():
    import asyncio
    from mork_communities.pipeline import PipelineNodes

    nodes = PipelineNodes(None, None, None)
    state = {"mapping_turtle": PACK.read_text(encoding="utf-8"), "iteration_count": 0, "session_id": "s", "provenance": []}
    compiled = asyncio.run(nodes.compile(state))
    assert [a["artefact_type"] for a in compiled["compiled_artefacts"]] == ["sparql"]
    cycle = """@prefix mork: <http://www.nebularis.org/ontologies/Mork#> . @prefix mm: <http://example.org/m#> .
        mm:S a mork:MappingScheme . mm:A mork:mappingScheme mm:S ; mork:precedes mm:B . mm:B mork:mappingScheme mm:S ; mork:precedes mm:A ."""
    validated = asyncio.run(nodes.validate({"mapping_turtle": cycle, "iteration_count": 0}))
    assert not validated["validation_passed"]


def test_an_uncertain_mapping_in_a_proposal_waits_for_review_and_is_no_error():
    mcn = (ROOT / "ontology" / "mork" / "mtp" / "data" / "cassettes" / "C-UNCERTAIN.yaml")
    text = yaml.safe_load(mcn.read_text(encoding="utf-8"))["mcn"]
    checked = json.loads(check_mapping(text))
    reviews = [f for f in checked["findings"] if f["code"] == "Uncertain"]
    assert reviews and all(f["severity"] == "review" for f in reviews)


def test_a_target_term_the_target_vocabulary_does_not_declare_in_its_own_namespace_is_an_error():
    from mork_propose.check import unknown_targets

    vocabulary = Graph().parse(data="""@prefix ins: <https://example.org/ins#> . @prefix owl: <http://www.w3.org/2002/07/owl#> .
        ins:Obligation a owl:Class . ins:activity a owl:ObjectProperty .""", format="turtle")
    g = Graph().parse(data="""@prefix mork: <http://www.nebularis.org/ontologies/Mork#> . @prefix ins: <https://example.org/ins#> .
        @prefix ex: <https://example.org/m#> . @prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
        ex:a mork:exactTBoxMatch ins:Obligatio . ex:b mork:exactRBoxMatch ins:activity . ex:c mork:exactRBoxMatch rdf:type .
        ex:d mork:exactABoxMatch ex:Own .""", format="turtle")
    assert [(str(m), code) for _, _, code, m, _ in unknown_targets(g, vocabulary)] == [("https://example.org/m#a", "UnknownTarget")]


def test_a_card_gives_the_comment_or_the_utility_whichever_says_more_in_full():
    from mork_propose.cards import cards

    g = Graph().parse(data="""@prefix owl: <http://www.w3.org/2002/07/owl#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
        @prefix fnd: <https://www.nebularis.org/neuro-semantic/lattice/foundation#> . @prefix ex: <https://example.org/x#> .
        ex:A a owl:Class ; rdfs:comment "Short." ; fnd:utility "Subject: a permission. Excepts exactly one prohibition | whose obligor is its holder (law I8)." .
        ex:B a owl:Class ; rdfs:comment "What B is, said at length. And a second sentence the old cards cut." ; fnd:utility "Use B." .""", format="turtle")
    by = {c.curie.rsplit(":", 1)[-1]: c.definition for c in cards(g, ["https://example.org/x#"])}
    assert by == {"A": "Subject: a permission. Excepts exactly one prohibition / whose obligor is its holder (law I8).",
                  "B": "What B is, said at length. And a second sentence the old cards cut."}


def test_describe_term_gives_a_term_s_utility_and_the_laws_its_shapes_state():
    from mork_propose.server import describe_term

    permission = describe_term("ins:Permission")
    assert "utility: Subject: a permission. Excepts exactly one prohibition" in permission
    assert any("(law I8)" in line for line in permission.splitlines() if line.startswith("- "))
    role = describe_term("pty:Role")
    assert "individuals: pty:Accountable, pty:Guarantor, pty:Obligee, pty:Obligor, pty:Performing" in role
    assert "laws and shapes" not in role  # a shape about pty:RoleOccupancy is not about pty:Role
    with pytest.raises(ValueError):
        describe_term("ins:NoSuchTerm")


def test_the_check_holds_what_a_proposal_writes_on_a_sample_to_the_target_layers_laws():
    from mork_propose.server import check_mapping

    odrl = Path(__file__).resolve().parents[3] / "contracts" / "config-studio" / "odrl"
    sample = str(odrl / "trial" / "software-licence.ttl")
    run_1 = json.loads(check_mapping((odrl / "trial" / "run-1" / "proposal.mcn").read_text(encoding="utf-8"), sample))
    broken = {f["message"].split(" (on ")[0] for f in run_1["findings"] if f["code"] == "TargetShape" and f["severity"] == "error"}
    assert "A permission excepts exactly one prohibition." in broken  # law I8, which the trial's reviews corrected
    assert all(f["about"] for f in run_1["findings"] if f["stage"] == "meaning")  # each on the mapping that wrote it

    from mork_propose.check import check_graph
    from mork_propose.server import _target

    vocabulary, shapes = _target()
    pack = check_graph(Graph().parse(odrl / "odrl-instrument.mork.ttl"), sample=Graph().parse(sample), target_vocabulary=vocabulary, target_shapes=shapes)
    assert {f[2] for f in pack.findings if f[1] == "error"} == set()
    assert {f[2] for f in pack.findings if f[0] == "meaning"} == {"ContextShape"}


def test_the_context_supplies_a_stated_terms_clause_and_nothing_else_of_law_I2():
    from rdflib import URIRef
    from rdflib.namespace import RDF

    from mork_propose.check import meaning_findings
    from mork_propose.server import _target

    ins = "https://www.nebularis.org/neuro-semantic/lattice/instrument#"
    stated, untyped = URIRef("urn:x:stated"), URIRef("urn:x:untyped")
    output = Graph()
    output.add((stated, RDF.type, URIRef(ins + "Term")))
    output.add((stated, RDF.type, URIRef(ins + "Template")))
    output.add((untyped, RDF.type, URIRef(ins + "Term")))  # neither stated nor bound
    vocabulary, shapes = _target()
    found = {(f[1], f[2], f[4].rsplit("(on ", 1)[1]) for f in meaning_findings(output, {str(stated): "m1", str(untyped): "m2"}, vocabulary, shapes)}
    assert ("info", "ContextShape", "urn:x:stated)") in found and ("error", "TargetShape", "urn:x:untyped)") in found
    assert not any(sv == "error" and on == "urn:x:stated)" for sv, _, on in found)


def test_a_run_records_what_it_cost(tmp_path):
    from datetime import datetime, timezone
    from rdflib import Literal, URIRef
    from rdflib.namespace import PROV, XSD

    from mork_propose.history import MORK, History

    history = History(tmp_path / "history.ttl")
    run = URIRef("urn:mork-propose:run:cost")
    at, started = datetime(2026, 10, 30, 12, tzinfo=timezone.utc), datetime(2026, 10, 30, 11, 55, tzinfo=timezone.utc)
    history.record_run(run, Graph(), URIRef("urn:x:s"), model="m", pack="p", source=None, at=at, started=started, total_tokens=150000)
    g = history.graph
    assert (run, PROV.startedAtTime, Literal(started.isoformat(), datatype=XSD.dateTime)) in g
    assert (run, MORK.totalTokens, Literal(150000, datatype=XSD.nonNegativeInteger)) in g
    assert g.value(run, MORK.inputTokens) is None


def test_every_term_of_the_translation_table_is_declared_by_a_layer():
    from mork_propose.server import LAYERS, describe_term
    from mork_propose.translations import table

    for entry in table():
        for reading in entry["means"]:
            assert describe_term(reading["term"]).startswith("# "), reading["term"]


def test_a_source_s_right_finds_each_relation_it_may_mean_through_the_translation_table():
    from mork_propose.server import candidate_terms, teaching_pack

    lrml = Path(__file__).resolve().parents[3] / "contracts" / "config-studio" / "legalruleml" / "trial" / "legalruleml-metamodel.ttl"
    found = {line.split(" | ")[1] for line in candidate_terms(str(lrml), "lrmlmm:Right", ["instrument", "eligibility", "party", "behaviour"], 6).splitlines()}
    assert {"ins:Permission", "ins:Power", "ins:Exclusion", "ins:Obligation"} <= found
    assert "right, entitlement | ins:Power | a right to terminate" in teaching_pack()


@pytest.mark.parametrize("cassette", ["C-STATED-OBLIGATION", "C-PERMISSION", "C-CONCEPT-CONDITION", "C-INTERVAL-CONDITION", "C-REMEDY-ON-BREACH"])
def test_a_target_side_cassette_runs_over_its_sample_and_keeps_the_target_layers_laws(cassette):
    import mcn_decoder
    from mork_propose.check import check_graph
    from mork_propose.server import _mtp, _target

    root = Path(__file__).resolve().parents[3]
    data = yaml.safe_load((_mtp() / "data" / "cassettes" / f"{cassette}.yaml").read_text(encoding="utf-8"))
    vocabulary, shapes = _target()
    checked = check_graph(mcn_decoder.decode(data["mcn"]), sample=Graph().parse(root / data["sample"]), target_vocabulary=vocabulary, target_shapes=shapes)
    assert checked.output is not None and len(checked.output) > 0
    assert [f for f in checked.findings if f[1] in ("error", "warning")] == []


def test_a_history_teaches_rules_grouped_by_what_was_corrected_the_most_frequent_first():
    from mork_propose.history import History
    from mork_propose.server import _target

    trial = Path(__file__).resolve().parents[3] / "contracts" / "config-studio"
    vocabulary = _target()[0]
    lrml = History(trial / "legalruleml" / "trial" / "history.ttl").rules(None, vocabulary)
    assert lrml[0].startswith("stated meaning names roles, never occupancies") and "6x" in lrml[0] and "[recurring" in lrml[0]
    odrl = History(trial / "odrl" / "trial" / "history.ttl").rules(Graph().parse(trial / "odrl" / "odrl-instrument.mork.ttl"), vocabulary)
    assert any(r.startswith("Instead of elg:ExactCondition, write elg:Condition. The proposal wrote a subclass") for r in odrl)


def test_the_communities_baseline_is_the_same_for_the_same_reviews_and_groups_a_source_s_parties_with_its_relations(tmp_path):
    from rdflib.compare import isomorphic
    from rdflib.namespace import RDF

    from mork_propose import baseline
    from mork_propose.history import MORK

    first, second = tmp_path / "a.ttl", tmp_path / "b.ttl"
    assert baseline.main(["--out", str(first)]) == 0 and baseline.main(["--out", str(second)]) == 0
    a, b = Graph().parse(first), Graph().parse(second)
    assert isomorphic(a, b)
    members = [{str(a.value(ms, MORK.memberConcept)) for ms in a.objects(c, MORK.hasCommunityMembership)}
               for c in a.subjects(RDF.type, MORK.SemanticCommunity)]
    lrml = "http://docs.oasis-open.org/legalruleml/ns/v1.0/metamodel#"
    assert any({lrml + "Bearer", lrml + "AuxiliaryParty", lrml + "Obligation"} <= m for m in members)


# ---- template cards, and a proposal that instantiates a template (SVA-M2e) ------------------------------------------

LIBRARIES = ROOT / "ontology" / "mork" / "examples" / "Library"
PROFILES = str(LIBRARIES / "profile-library.ttl")
PEOPLE = """@b <https://example.org/proposal/people#>
@p src=<http://example.org/src#>
@p lib=<http://example.org/profiles#>
%R Source fm mork:RDF
%X
src:Person RE
%T Concepts
PersonConcept C ra src:Person
%M People md mork:ReviewMode rdl lib:Profiles sdl [src <http://example.org/src#>]
Map_Person MD f PersonConcept tp lib:PersonTemplate r src:id
Map_PersonName M cb Map_Person tb lib:NameChild r src:name
Map_PersonEmail M cb Map_Person tb lib:EmailChild r src:mail
"""


def library_graph(*names: str) -> Graph:
    g = Graph()
    for name in names:
        g.parse(LIBRARIES / f"{name}.ttl", format="turtle")
    return g


def test_a_template_card_says_where_the_template_is_what_it_writes_and_what_an_instantiation_gives():
    from mork_propose.cards import template_cards

    by = {c.curie: c for c in template_cards(library_graph("profile-library"))}
    assert list(by) == ["lib:EmailChild", "lib:NameChild", "lib:PersonTemplate"]
    person = by["lib:PersonTemplate"]
    assert person.kind == "template" and person.label == "Person" and person.definition.startswith("Makes a node for each person")
    assert person.places == ("library lib:Profiles", "writes class tgt:Person",
                             "slot lib:EmailChild writes property tgt:email with the path given by the instantiation",
                             "slot lib:NameChild writes property tgt:name with the path given by the instantiation")
    # A child is a template of its own line, placed as a part of its template, and it says that its path is given.
    assert by["lib:NameChild"].places == ("library lib:Profiles", "part of lib:PersonTemplate", "writes property tgt:name", "path given by the instantiation")
    assert dict(person.prefixes) == {"lib": "http://example.org/profiles#", "tgt": "http://example.org/tgt#"}


def test_a_template_card_gives_when_to_use_the_template_and_the_template_it_instantiates():
    from mork_propose.cards import template_cards

    by = {c.curie: c for c in template_cards(library_graph("common-library", "catalogue-library"))}
    title = by["lib:BookTitleTemplate"]
    assert title.definition == "The label template, read at the catalogue's title property. When to use: Use it beneath a datum for a book."
    assert title.places == ("library lib:Catalogue", "instantiates lib:LabelTemplate", "writes property tgt:title")  # it states its path, so no slot
    assert by["lib:LabelTemplate"].places[-1] == "path given by the instantiation"
    assert by["lib:PaperbackRow"].places[:2] == ("library lib:Catalogue", "part of lib:MediumTemplate")


def test_template_cards_are_the_same_whatever_order_the_graph_was_read_in_and_never_stored():
    from mork_propose.cards import render, template_cards

    forward = library_graph("common-library", "catalogue-library", "profile-library")
    backward = library_graph("profile-library", "catalogue-library", "common-library")
    first = render("template libraries", template_cards(forward))
    assert first == render("template libraries", template_cards(backward)) == render("template libraries", template_cards(forward))
    # Two libraries that bind one prefix to two namespaces each keep their own, the second renamed.
    assert "# prefix lib: <http://example.org/library#>" in first and "# prefix lib1: <http://example.org/profiles#>" in first
    assert all(line.startswith(("#", "lib:", "lib1:")) for line in first.splitlines())
    assert template_cards(Graph()) == []


def test_a_library_named_by_a_lineage_and_a_version_lists_each_name_on_the_one_card():
    from mork_propose.cards import template_cards

    g = library_graph("profile-library")
    lineage = URIRef("urn:lattice:studio:lineage:profiles")
    g.add((lineage, RDF.type, URIRef("http://www.nebularis.org/ontologies/Mork#MappingLibrary")))
    for member in list(g.subjects(URIRef("http://www.nebularis.org/ontologies/Mork#mappingScheme"), URIRef("http://example.org/profiles#Profiles"))):
        g.add((member, URIRef("http://www.nebularis.org/ontologies/Mork#mappingScheme"), lineage))
    person = next(c for c in template_cards(g) if c.curie == "lib:PersonTemplate")
    assert person.places[:2] == ("library lib:Profiles", "library lineage:profiles")
    assert len([c for c in template_cards(g)]) == 3


def test_a_template_with_a_slot_it_inherits_from_the_template_it_instantiates_offers_that_slot():
    from rdflib import Graph as G

    from mork_propose.cards import template_cards

    g = G().parse(data="""@prefix mork: <http://www.nebularis.org/ontologies/Mork#> . @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
        @prefix t: <http://example.org/t#> . @prefix l: <http://example.org/l#> .
        l:L a mork:MappingLibrary .
        l:Base a mork:DataMapping ; mork:mappingScheme l:L ; skos:prefLabel "Base" ; skos:definition "A base." ; mork:exactTBoxMatch t:Thing ; mork:compositeNarrowerMapping l:Part .
        l:Part a mork:DataMapping ; mork:mappingScheme l:L ; skos:prefLabel "Part" ; skos:definition "A part." ; mork:exactRBoxMatch t:size .
        l:Fixed a mork:DataMapping ; mork:mappingScheme l:L ; skos:prefLabel "Fixed" ; skos:definition "A fixed part." ; mork:exactRBoxMatch t:kind ; mork:dataInline "x" ; mork:compositeBroaderMapping l:Base .
        l:Special a mork:DataMapping ; mork:mappingScheme l:L ; skos:prefLabel "Special" ; skos:definition "A special base." ; mork:templateMapping l:Base .""", format="turtle")
    by = {c.curie: c for c in template_cards(g)}
    assert [p for p in by["l:Special"].places if p.startswith("slot")] == ["slot l:Part writes property t:size with the path given by the instantiation"]
    assert not any(p.startswith("slot l:Fixed") for p in by["l:Base"].places)  # it states its value, so no slot
    assert "instantiates l:Base" in by["l:Special"].places


def test_describe_term_on_a_template_gives_its_definition_and_examples_in_full_and_the_template_in_mcn():
    from mork_propose.server import describe_term

    text = describe_term("lib:LabelTemplate", [str(LIBRARIES / "common-library.ttl")])
    assert "definition: Writes a source value as the title of the node it sits beneath." in text
    assert "examples:\n- A book's title, a work's name." in text
    assert "when to use: Use it for any value that names its subject." in text
    assert "writes: property tgt:title" in text and "path: the instantiation gives it" in text
    person = describe_term("lib:PersonTemplate", [PROFILES])
    assert "- lib:NameChild writes property tgt:name" in person and "mork:templateBinding (mcn tb)" in person
    assert describe_term("ins:Permission", [PROFILES]).startswith("# ins:Permission")  # a term of a layer is read as before
    with pytest.raises(ValueError):
        describe_term("lib:NoSuchTemplate", [PROFILES])


@pytest.mark.parametrize("names, template", [(("profile-library",), "profile-library"), (("common-library",), "common-library"), (("common-library", "catalogue-library"), "catalogue-library")])
def test_the_mcn_of_a_template_decodes_to_the_template_s_own_triples(names, template):
    import mcn_decoder
    from rdflib.compare import isomorphic
    from rdflib.namespace import OWL, RDF

    from mork_propose.cards import _read_templates
    from mork_propose.describe import template_mcn

    g = library_graph(*names)
    _, written, homes = _read_templates(g)
    for node in sorted(homes, key=str):
        text = template_mcn(g, node, written)
        decoded = mcn_decoder.decode(text)
        for triple in list(decoded.triples((None, RDF.type, OWL.NamedIndividual))):
            decoded.remove(triple)
        # What it decodes to is a subset of the library's own triples, and holds every triple of each node it writes.
        nodes = {s for s in decoded.subjects() if s in homes}
        assert nodes and node in nodes
        expected = Graph()
        for n in nodes:
            for t in g.triples((n, None, None)):
                expected.add(t)
        assert isomorphic(decoded, expected), node


def test_the_check_reads_the_libraries_it_is_given_and_refuses_a_library_it_is_not():
    from mork_propose.server import check_mapping

    without = json.loads(check_mapping(PEOPLE, str(LIBRARIES / "profile-source.ttl")))
    assert "LibraryNotGiven" in {f["code"] for f in without["findings"]} and without["errors"] > 0
    given = json.loads(check_mapping(PEOPLE, str(LIBRARIES / "profile-source.ttl"), [PROFILES]))
    assert given["decoded"] and given["errors"] == 0 and given["schemes"] == [{"scheme": "https://example.org/proposal/people#People", "queries": 5, "strata": 1}]
    assert "LibraryNotGiven" not in {f["code"] for f in given["findings"]} and given["output_triples"] == 4


def test_a_proposal_that_instantiates_a_template_is_run_with_the_template_it_names():
    from mork_propose.check import check

    sample = Graph().parse(LIBRARIES / "profile-source.ttl")
    checked = check(PEOPLE, sample=sample, libraries=library_graph("profile-library"))
    assert [f for f in checked.findings if f[1] == "error"] == []
    written = checked.output
    assert written is not None
    tgt = "http://example.org/tgt#"
    assert len(list(written.subjects(RDF.type, URIRef(tgt + "Person")))) == 2
    assert {str(o) for o in written.objects(None, URIRef(tgt + "name"))} == {"Ann", "Bo"}
    assert (None, URIRef(tgt + "email"), None) not in written  # a person of the sample holds no email, and the warning said so
    staff = check(PEOPLE.replace("src:Person", "src:Employee").replace("PersonConcept", "EmployeeConcept"), sample=sample, libraries=library_graph("profile-library"))
    assert {str(o) for o in staff.output.objects(None, URIRef(tgt + "email"))} == {"cy@example.org", "di@example.org"}
    assert [f for f in staff.findings if f[1] in ("error", "warning")] == []


def test_a_library_is_given_as_a_file_of_mcn_as_well(tmp_path):
    from mork_propose.server import check_mapping, template_cards

    library = tmp_path / "library.mcn"
    library.write_text("""@b <http://example.org/profiles#>
@p tgt=<http://example.org/tgt#>
%X
Profiles SL pl "Profile templates"@en sdl [tgt http://example.org/tgt#]
PersonTemplate M ms Profiles pl "Person"@en sd "Makes a node for each person a source holds."@en xt tgt:Person cn NameChild,EmailChild
NameChild M ms Profiles pl "Name"@en sd "The person's name."@en xr tgt:name
EmailChild M ms Profiles pl "Email"@en sd "The person's email."@en xr tgt:email
""", encoding="utf-8")
    cards = template_cards([str(library)])
    assert "slot" in cards and "NameChild" in cards
    checked = json.loads(check_mapping(PEOPLE, str(LIBRARIES / "profile-source.ttl"), [str(library)]))
    assert checked["errors"] == 0


def test_the_server_offers_the_template_cards_and_the_libraries_to_the_check():
    import asyncio

    from mork_propose import server

    tools = {t.name: t for t in asyncio.run(server.build().list_tools())}
    assert "template_cards" in tools and "libraries" in tools["template_cards"].input_schema["properties"]
    assert "libraries" in tools["check_mapping"].input_schema["properties"] and "libraries" in tools["describe_term"].input_schema["properties"]
    assert tools["template_cards"].description


def test_the_teaching_pack_teaches_how_a_proposal_instantiates_a_template_and_its_example_runs_with_a_library():
    from mork_propose.server import check_mapping, teaching_pack

    pack = teaching_pack()
    assert "cassette C-TEMPLATE" in pack and "mork:templateMapping" in pack and "mork:readsLibrary" in pack and "mork:templateBinding" in pack
    cassette = yaml.safe_load((ROOT / "ontology" / "mork" / "mtp" / "data" / "cassettes" / "C-TEMPLATE.yaml").read_text(encoding="utf-8"))
    library = Graph().parse(data="""@prefix mork: <http://www.nebularis.org/ontologies/Mork#> . @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
        @prefix lib: <https://example.org/lattice/mtp/library#> . @prefix tgt: <http://example.org/tgt#> .
        lib:Contacts a mork:MappingLibrary .
        lib:ContactTemplate a mork:DataMapping ; mork:mappingScheme lib:Contacts ; skos:prefLabel "Contact" ; skos:definition "A contact." ; mork:exactTBoxMatch tgt:Contact ;
            mork:compositeNarrowerMapping lib:NameSlot , lib:PhoneSlot .
        lib:NameSlot a mork:DataMapping ; mork:mappingScheme lib:Contacts ; skos:prefLabel "Name" ; skos:definition "A name." ; mork:exactRBoxMatch tgt:name .
        lib:PhoneSlot a mork:DataMapping ; mork:mappingScheme lib:Contacts ; skos:prefLabel "Phone" ; skos:definition "A phone." ; mork:exactRBoxMatch tgt:phone .""", format="turtle")
    from mork_propose.check import check

    checked = check(cassette["mcn"], libraries=library)
    assert [f for f in checked.findings if f[1] in ("error", "warning")] == []
    assert len(checked.schemes) == 1
