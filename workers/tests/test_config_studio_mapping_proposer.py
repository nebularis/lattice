# SPDX-License-Identifier: MPL-2.0
"""The mapping proposer's loop, with a scripted model in place of a language model: it calls the tools, answers with the
ODRL trial's second proposal, and the job returns the proposal for the mapping part with its run and the tokens counted."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import PROV, RDF, XSD

from lattice_workers import config_studio_jobs as jobs
from lattice_workers.config_studio_jobs import CST
from lattice_workers.config_studio_mapping_proposer import propose_mapping

ROOT = jobs.find_root()
ODRL = ROOT / "contracts" / "config-studio" / "odrl"
MORK = "http://www.nebularis.org/ontologies/Mork#"
JOB = URIRef("urn:lattice:studio:job:00000000-0000-0000-0000-0000000000aa")


class Scripted:
    """Answers each turn from a script, and records what the tools gave it."""

    name = "scripted"

    def __init__(self, answer: str):
        self.turns = [
            {"role": "assistant", "content": None, "tool_calls": [
                {"id": "1", "type": "function", "function": {"name": "teaching_pack", "arguments": "{}"}},
                {"id": "2", "type": "function", "function": {"name": "describe_term", "arguments": json.dumps({"term": "ins:Permission"})}}]},
            {"role": "assistant", "content": None, "tool_calls": [
                {"id": "3", "type": "function", "function": {"name": "check_mapping", "arguments": json.dumps({"mcn": answer})}}]},
            {"role": "assistant", "content": f"Here it is.\n```mcn\n{answer}\n```"},
        ]
        self.seen = []

    def chat(self, messages, tools):
        assert {t["name"] for t in tools} >= {"teaching_pack", "check_mapping", "describe_term"}
        self.seen = messages
        return self.turns.pop(0), 1000, 100


def _config(sample: bool = True) -> Graph:
    g = Graph()
    for n, (role, path) in enumerate([(CST.SourceVocabulary, ODRL / "odrl22.ttl")] + ([(CST.SampleSource, ODRL / "trial" / "software-licence.ttl")] if sample else [])):
        doc = URIRef(f"urn:lattice:studio:ws:00000000-0000-0000-0000-000000000001:import/{n + 1}")
        g.add((doc, RDF.type, CST.ImportDocument))
        g.add((doc, CST.documentRole, role))
        g.add((doc, CST.documentContent, Literal(path.read_text(encoding="utf-8"))))
        g.add((doc, CST.documentMediaType, Literal("text/turtle")))
    return g


def test_a_proposal_calls_the_tools_and_returns_the_scheme_with_its_run_and_cost():
    answer = (ODRL / "trial" / "run-2" / "proposal.mcn").read_text(encoding="utf-8")
    model = Scripted(answer)
    times = iter([datetime(2026, 10, 30, 3, tzinfo=timezone.utc), datetime(2026, 10, 30, 3, 2, tzinfo=timezone.utc)])
    g = propose_mapping(JOB, _config(), model, "2026-10-30T03:00:00Z", clock=lambda: next(times))
    assert (JOB, CST.conforms, Literal(True)) in g
    tools = [m for m in model.seen if m["role"] == "tool"]
    assert "MORK" in tools[0]["content"] and "(law I8)" in tools[1]["content"] and json.loads(tools[2]["content"])["errors"] == 0
    artefact = next(a for a in g.objects(JOB, CST.artefact) if str(g.value(a, CST.group)) == "mapping")
    proposal = Graph().parse(data=str(g.value(artefact, CST.content)), format="turtle")
    run = URIRef(f"{JOB}:run")
    assert (run, RDF.type, URIRef(MORK + "ProposalRun")) in proposal
    assert (run, URIRef(MORK + "inputTokens"), Literal(3000, datatype=XSD.nonNegativeInteger)) in proposal
    assert proposal.value(run, PROV.endedAtTime).toPython() - proposal.value(run, PROV.startedAtTime).toPython() == timedelta(minutes=2)
    assert set(proposal.subjects(PROV.wasGeneratedBy, run)) == set(proposal.subjects(URIRef(MORK + "mappingScheme"), None)) != set()


def test_a_proposal_without_a_source_vocabulary_or_naming_the_workspace_s_nodes_is_refused():
    with pytest.raises(ValueError, match="source vocabulary"):
        propose_mapping(JOB, Graph(), Scripted(""), "2026-10-30T03:00:00Z")
    answer = (ODRL / "trial" / "run-2" / "proposal.mcn").read_text(encoding="utf-8")
    config = _config(sample=False)
    config.add((URIRef("https://example.org/lattice/odrl/mapping#Scheme"), RDF.type, URIRef(MORK + "MappingScheme")))
    with pytest.raises(ValueError, match="already holds"):
        propose_mapping(JOB, config, Scripted(answer), "2026-10-30T03:00:00Z")


# ---- a proposal that instantiates a template of a library (SVA-M2e) ----------------------------------------------------------

LIBRARIES = ROOT / "ontology" / "mork" / "examples" / "Library"
SOURCE_VOCABULARY = """@prefix owl: <http://www.w3.org/2002/07/owl#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> . @prefix src: <http://example.org/src#> .
src:Person a owl:Class ; rdfs:label "Person" . src:Employee a owl:Class ; rdfs:label "Employee" ."""
STAFF = """@b <https://example.org/proposal/staff#>
@p src=<http://example.org/src#>
@p lib=<http://example.org/profiles#>
%R Source fm mork:RDF lb "the people and employees of a source"
%X
src:Employee RE
%T Concepts in Source
EmployeeConcept C ra src:Employee
%M Staff md mork:ReviewMode lb "employees through the person template" rdl lib:Profiles sdl [src <http://example.org/src#>]
Map_Employee MD f EmployeeConcept tp lib:PersonTemplate r src:id
Map_EmployeeName M cb Map_Employee tb lib:NameChild r src:name
Map_EmployeeEmail M cb Map_Employee tb lib:EmailChild r src:mail
"""


class TemplateModel:
    """Asks for the template cards, reads the template in depth, checks its answer and gives it."""

    name = "scripted"

    def __init__(self, answer: str):
        call = lambda n, name, args: {"id": n, "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}
        self.turns = [
            {"role": "assistant", "content": None, "tool_calls": [call("1", "template_cards", {}), call("2", "describe_term", {"term": "profiles:PersonTemplate"})]},
            {"role": "assistant", "content": None, "tool_calls": [call("3", "check_mapping", {"mcn": answer})]},
            {"role": "assistant", "content": f"```mcn\n{answer}\n```"},
        ]
        self.offered, self.seen = [], []

    def chat(self, messages, tools):
        self.offered = [t["name"] for t in tools]
        self.seen = messages
        return self.turns.pop(0), 10, 1


def _staff_config(library_in_part: bool) -> tuple[Graph, Graph]:
    config = Graph()
    for n, (role, text) in enumerate([(CST.SourceVocabulary, SOURCE_VOCABULARY), (CST.SampleSource, (LIBRARIES / "profile-source.ttl").read_text(encoding="utf-8"))]):
        doc = URIRef(f"urn:lattice:studio:ws:00000000-0000-0000-0000-000000000001:import/{n + 1}")
        for p, o in ((RDF.type, CST.ImportDocument), (CST.documentRole, role), (CST.documentContent, Literal(text)), (CST.documentMediaType, Literal("text/turtle"))):
            config.add((doc, p, o))
    library = Graph().parse(LIBRARIES / "profile-library.ttl")
    if library_in_part:
        return config + library, Graph()
    return config, library  # a library the workspace depends on is read as context


@pytest.mark.parametrize("held", [True, False], ids=["the workspace holds the library", "the workspace depends on the library"])
def test_a_proposal_over_the_sample_instantiates_a_template_of_a_library_and_fills_its_slots(held):
    config, context = _staff_config(held)
    model = TemplateModel(STAFF)
    g = propose_mapping(JOB, config, model, "2026-12-02T03:00:00Z", context=context)
    assert "template_cards" in model.offered
    tools = [m["content"] for m in model.seen if m["role"] == "tool"]
    assert "profiles:PersonTemplate | template | Person" in tools[0] and "slot profiles:NameChild writes property tgt:name with the path given by the instantiation" in tools[0]
    assert "slots, each for the instantiation to give a path" in tools[1] and "%X" in tools[1]
    checked = json.loads(tools[2])
    assert checked["errors"] == 0 and checked["output_triples"] == 6 and "LibraryNotGiven" not in {f["code"] for f in checked["findings"]}
    assert (JOB, CST.conforms, Literal(True)) in g
    artefact = next(a for a in g.objects(JOB, CST.artefact) if str(g.value(a, CST.group)) == "mapping")
    proposal = Graph().parse(data=str(g.value(artefact, CST.content)), format="turtle")
    mork = lambda name: URIRef(MORK + name)
    library = URIRef("http://example.org/profiles#Profiles")
    assert (None, mork("readsLibrary"), library) in proposal
    assert (None, mork("templateMapping"), URIRef("http://example.org/profiles#PersonTemplate")) in proposal
    assert {str(o) for o in proposal.objects(None, mork("templateBinding"))} == {"http://example.org/profiles#NameChild", "http://example.org/profiles#EmailChild"}
    assert (None, RDF.type, mork("MappingLibrary")) not in proposal  # it names the library and does not write it


def test_a_proposal_that_instantiates_a_template_the_workspace_cannot_read_is_told_so_by_the_check():
    config, _ = _staff_config(False)  # the library is nowhere
    model = TemplateModel(STAFF)
    propose_mapping(JOB, config, model, "2026-12-02T03:00:00Z")
    tools = [m["content"] for m in model.seen if m["role"] == "tool"]
    assert "no template library can be read" in tools[0] and tools[1].startswith("error:")
    assert "LibraryNotGiven" in {f["code"] for f in json.loads(tools[2])["findings"]}
