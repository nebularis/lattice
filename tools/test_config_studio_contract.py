# SPDX-License-Identifier: MPL-2.0
"""Tests the Configuration Studio's contract for runs, `contracts/config-studio` (ADR-A154, slice SVA-R1).

A frame of a run is one wire type, used both as the body of a `run.frame` event and as an element of a `wait=true`
response, so one schema holds both. The two queues of runs are in the topology beside the transforms queue.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, RDFS, SH

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lattice_repo_catalogue  # noqa: E402

ROOT = lattice_repo_catalogue.find_root()
CONTRACT = ROOT / lattice_repo_catalogue.load(ROOT).area("contracts") / "config-studio"
CST = Namespace("https://www.nebularis.org/neuro-semantic/lattice/config-studio#")
MAX_TEXT_BYTES = 49152
MAX_FRAMES = 128
EXAMPLES = ["run-frames.example.json", "run-frames-failed.example.json"]

SCHEMA = json.loads((CONTRACT / "run-frame.schema.json").read_text(encoding="utf-8"))
VALIDATOR = Draft202012Validator(SCHEMA)
RUN = "urn:lattice:studio:run:3f2b8c1e-5a47-4d0e-9b1a-6c7d8e9f0a1b"


def example(name: str) -> list[dict]:
    return json.loads((CONTRACT / "samples" / name).read_text(encoding="utf-8"))


def test_the_schema_is_a_valid_2020_12_schema() -> None:
    Draft202012Validator.check_schema(SCHEMA)
    assert SCHEMA["properties"]["text"]["maxLength"] == MAX_TEXT_BYTES


@pytest.mark.parametrize("name", EXAMPLES)
def test_each_example_frame_validates_against_the_schema(name: str) -> None:
    frames = example(name)
    assert frames
    for frame in frames:
        assert list(VALIDATOR.iter_errors(frame)) == [], frame


def test_the_deadline_example_validates_and_has_a_gap_before_the_services_failed_frame() -> None:
    frames = example("run-frames-deadline.example.json")
    for frame in frames:
        assert list(VALIDATOR.iter_errors(frame)) == [], frame
    assert [f["seq"] for f in frames] == [0, 1, 3, 4]
    assert [f["last"] for f in frames] == [False, False, False, True]
    assert frames[-1]["status"] == "failed"
    assert {f["run"] for f in frames} == {frames[0]["run"]}


@pytest.mark.parametrize("name", EXAMPLES)
def test_an_example_is_a_whole_run(name: str) -> None:
    frames = example(name)
    assert len(frames) <= MAX_FRAMES
    assert [f["seq"] for f in frames] == list(range(len(frames)))
    assert {f["run"] for f in frames} == {frames[0]["run"]}
    assert [f["last"] for f in frames] == [False] * (len(frames) - 1) + [True]
    assert [f["part"]["index"] for f in frames if "part" in f] == list(range(sum("part" in f for f in frames)))
    for f in frames:
        assert len(f.get("text", "").encode("utf-8")) <= MAX_TEXT_BYTES


def test_the_parts_of_the_sample_run_read_back_as_rdf() -> None:
    parts: dict[int, dict] = {}
    current = -1
    for f in example("run-frames.example.json"):
        if "part" in f:
            current = f["part"]["index"]
            parts[current] = {"part": f["part"], "text": ""}
        parts[current]["text"] += f.get("text", "")
    assert [p["part"]["role"] for p in parts.values()] == ["report", "artefact"]
    report = Graph().parse(data=parts[0]["text"], format="turtle")
    assert len(report) == 2
    artefact = Graph().parse(data=parts[1]["text"], format="nt")
    assert len(artefact) == 2


def last(**changes) -> dict:
    """A last frame that is good, with `changes` applied, and a key set to None removed."""
    frame = {"run": RUN, "seq": 3, "last": True, "status": "succeeded"}
    frame.update(changes)
    return {k: v for k, v in frame.items() if v is not None}


def middle(**changes) -> dict:
    """A frame that is not last and is good, with `changes` applied, and a key set to None removed."""
    frame = {"run": RUN, "seq": 1, "last": False, "text": "x"}
    frame.update(changes)
    return {k: v for k, v in frame.items() if v is not None}


PART = {"index": 0, "role": "report", "mediaType": "text/turtle"}

BAD = {
    "a last frame with no status": last(status=None),
    "a failed frame with no message": last(status="failed"),
    "a succeeded frame with a message": last(message="why"),
    "a failed frame with conforms": last(status="failed", message="why", conforms=True),
    "a frame that is not last, with a status": middle(status="succeeded"),
    "a last frame that says the part continues": last(more=True),
    "an unknown status": last(status="done"),
    "a negative seq": last(seq=-1),
    "a seq that is not a whole number": last(seq=1.5),
    "an extra property": last(extra=1),
    "no run": last(run=None),
    "a run that is not a run IRI": last(run="urn:lattice:studio:job:3f2b8c1e-5a47-4d0e-9b1a-6c7d8e9f0a1b"),
    "an unknown role": middle(part={**PART, "role": "summary"}),
    "a part with no media type": middle(part={"index": 0, "role": "report"}),
    "a part with no role": middle(part={"index": 0, "mediaType": "text/turtle"}),
    "a part with no index": middle(part={"role": "report", "mediaType": "text/turtle"}),
    "a part with a negative index": middle(part={**PART, "index": -1}),
    "a part with an extra property": middle(part={**PART, "x": 1}),
    "a part with a negative step": middle(part={**PART, "role": "artefact", "step": -1}),
    "text over 49,152 characters": middle(text="x" * (MAX_TEXT_BYTES + 1)),
}


@pytest.mark.parametrize("name", sorted(BAD))
def test_a_bad_frame_is_refused(name: str) -> None:
    assert list(VALIDATOR.iter_errors(BAD[name])), name


def test_text_of_exactly_the_limit_is_accepted() -> None:
    assert list(VALIDATOR.iter_errors(middle(text="x" * MAX_TEXT_BYTES))) == []


def test_each_role_of_a_part_is_accepted() -> None:
    for role in ("check", "request", "report", "artefact", "delta", "outcome"):
        assert list(VALIDATOR.iter_errors(middle(part={**PART, "role": role}))) == [], role


def test_the_three_run_queues_sit_in_the_topology_with_the_transforms_queues_settings() -> None:
    queues = {q["name"]: q for q in json.loads((CONTRACT / "amqp-topology.json").read_text(encoding="utf-8"))["queues"]}
    transforms = queues["lattice.studio.transforms"]
    for name in ("lattice.studio.runs.interactive", "lattice.studio.runs", "lattice.studio.runs.rdf"):
        assert queues[name] == {"name": name, "routingKey": name, "bindsTo": transforms["bindsTo"], "deadLettersTo": transforms["deadLettersTo"]}
    assert transforms["deadLettersTo"] is None


def test_the_vocabulary_declares_a_run_and_its_two_kinds() -> None:
    g = Graph().parse(CONTRACT / "studio-vocabulary.ttl")
    assert (CST.Run, RDF.type, OWL.Class) in g
    assert (CST.Run, RDFS.subClassOf, CST.Job) in g
    for kind in (CST.SampleRun, CST.SimulationStep):
        assert (kind, RDF.type, CST.JobKind) in g
        assert g.value(kind, RDFS.comment) is not None
    assert (CST.deadline, RDFS.domain, CST.Run) in g
    assert CST.Sample != CST.SampleRun


def test_the_contract_states_the_limits_the_schema_holds() -> None:
    readme = (CONTRACT / "README.md").read_text(encoding="utf-8")
    assert "run-frame.schema.json" in readme
    for text in ("49,152", "128 frames", "lattice.studio.runs.interactive", "lattice.studio.runs", "lattice.studio.runs.rdf"):
        assert text in readme, text


def test_the_runs_section_says_which_worker_answers_which_run_and_names_the_engine_without_a_working_document() -> None:
    readme = (CONTRACT / "README.md").read_text(encoding="utf-8")
    runs = readme[readme.index("\n## Runs\n"):readme.index("\n## Promotions\n")]
    assert "### Which worker answers a run" in runs
    for text in ("`lattice.studio.runs.rdf`", "`text/turtle`", "`application/n-triples`", "mork_rdf", "Oxigraph", "`cst:engine`", "wrong worker"):
        assert text in runs, text
    # The README is user-facing, so no slice, question or register identifier is in the section (ADR-A127).
    assert not re.search(r"\b(SVA-[A-Z0-9]+|PRI-\d+|STD-\d+|TD-\d+|BL-\d+|[A-Z]{2,4}-Q\d+)\b", runs)


def test_the_vocabulary_declares_the_engine_of_a_report_and_says_what_it_is() -> None:
    g = Graph().parse(CONTRACT / "studio-vocabulary.ttl")
    assert (CST.engine, RDF.type, OWL.DatatypeProperty) in g
    assert (CST.engine, RDFS.domain, SH.ValidationReport) in g
    assert g.value(CST.engine, RDFS.comment) is not None


# --- the persistence step (SVA-P3) -------------------------------------------------------------------------

STEP_GRAPH = "urn:lattice:studio:step"
STEP_SAMPLES = ["facility-step-create.trig", "facility-step-replace.trig"]
STEP_TERMS = ["SimulationStepRequest", "forClass", "forDeployment", "operation", "transactionTime", "parameter", "StepParameter", "parameterName", "parameterValue"]


def step_sample(name: str):
    from rdflib import Dataset

    dataset = Dataset()
    dataset.parse(CONTRACT / "samples" / name, format="trig")
    return dataset


def test_the_vocabulary_declares_the_terms_of_a_persistence_step_and_each_has_a_comment() -> None:
    g = Graph().parse(CONTRACT / "studio-vocabulary.ttl")
    for term in STEP_TERMS:
        assert (CST[term], RDF.type, None) in g, term
        assert g.value(CST[term], RDFS.comment) is not None, term
    assert (CST.SimulationStepRequest, RDF.type, OWL.Class) in g
    assert (CST.forClass, RDFS.domain, CST.SimulationStepRequest) in g
    assert (CST.transactionTime, RDFS.range, None) in g
    assert (CST.forClass, RDF.type, OWL.ObjectProperty) in g, "the class is named by an IRI"
    assert (CST.forClass, RDF.type, OWL.FunctionalProperty) in g
    assert (CST.target, RDFS.range, CST.Target) in g, "cst:target keeps naming a part, so a step does not reuse it"


@pytest.mark.parametrize("name", STEP_SAMPLES)
def test_a_step_sample_holds_one_step_with_declared_terms_and_a_payload_graph_the_contract_names(name: str) -> None:
    from rdflib import URIRef
    from rdflib.namespace import XSD

    dataset = step_sample(name)
    vocabulary = Graph().parse(CONTRACT / "studio-vocabulary.ttl")
    graphs = {str(g.identifier): g for g in dataset.graphs()}
    step = graphs[STEP_GRAPH]
    requests = list(step.subjects(RDF.type, CST.SimulationStepRequest))
    assert requests == [URIRef(STEP_GRAPH)]
    request = requests[0]
    for term in ("forClass", "operation", "transactionTime"):
        assert len(list(step.objects(request, CST[term]))) == 1, term
    assert next(step.objects(request, CST.transactionTime)).datatype == XSD.dateTime
    assert next(step.objects(request, CST.transactionTime)).toPython().tzinfo is not None, "rdflib writes Z as +00:00 (TSD-63), and the time has a zone"
    names = [str(step.value(p, CST.parameterName)) for p in step.objects(request, CST.parameter)]
    assert len(names) == len(set(names)) and "requestDigest" not in names
    for predicate in {p for _, p, _ in step if str(p).startswith(str(CST))}:
        assert (predicate, RDF.type, None) in vocabulary, predicate
    reserved = [g for g in graphs if g.startswith(STEP_GRAPH + "/")]
    assert reserved and all(g == STEP_GRAPH + "/payload" or g.startswith(STEP_GRAPH + "/payload/") for g in reserved), reserved
    assert len(graphs[STEP_GRAPH + "/payload"]) > 0


def test_the_contract_defines_the_persistence_step_and_its_four_parts() -> None:
    readme = (CONTRACT / "README.md").read_text(encoding="utf-8")
    assert "### A persistence step" in readme
    for text in ("urn:lattice:studio:step/payload", "cst:transactionTime", "NOW()", "`check`", "`request`", "`delta`", "`outcome`", "unplaced", "ENCODE_FOR_URI",
                 "lostRace", "facility-step-create.trig", "facility-step-replace.trig"):
        assert text in readme, text


# --- the surface step (SVA-S2) -----------------------------------------------------------------------------

SURFACE_STEP_SAMPLES = sorted(p.name for p in (CONTRACT / "samples").glob("facility-surface-step-*.trig"))


def test_the_vocabulary_declares_the_part_a_surface_step_names_and_says_what_it_is() -> None:
    g = Graph().parse(CONTRACT / "studio-vocabulary.ttl")
    assert (CST.forPart, RDF.type, OWL.ObjectProperty) in g and (CST.forPart, RDF.type, OWL.FunctionalProperty) in g
    assert (CST.forPart, RDFS.domain, CST.SimulationStepRequest) in g and (CST.forPart, RDFS.range, CST.Target) in g
    assert g.value(CST.forPart, RDFS.comment) is not None
    assert (CST.Surface, RDF.type, CST.Target) in g


@pytest.mark.parametrize("name", SURFACE_STEP_SAMPLES)
def test_a_surface_step_sample_holds_one_step_and_an_edit_in_the_graphs_the_contract_names(name: str) -> None:
    from urllib.parse import unquote

    from rdflib import URIRef
    from rdflib.namespace import XSD

    dataset = step_sample(name)
    vocabulary = Graph().parse(CONTRACT / "studio-vocabulary.ttl")
    graphs = {str(g.identifier): g for g in dataset.graphs()}
    step = graphs[STEP_GRAPH]
    requests = list(step.subjects(RDF.type, CST.SimulationStepRequest))
    assert requests == [URIRef(STEP_GRAPH)]
    request = requests[0]
    assert list(step.objects(request, CST.forPart)) == [CST.Surface]
    assert not list(step.objects(request, CST.forClass))
    time = list(step.objects(request, CST.transactionTime))
    assert len(time) == 1 and time[0].datatype == XSD.dateTime and time[0].toPython().tzinfo is not None
    for predicate in {p for _, p, _ in step if str(p).startswith(str(CST))}:
        assert (predicate, RDF.type, None) in vocabulary, predicate
    reserved = sorted(g for g in graphs if g.startswith(STEP_GRAPH + "/"))
    assert reserved, "an edit of nothing is not a sample"
    for graph in reserved:
        side, _, edited = graph[len(STEP_GRAPH) + 1:].partition("/")
        assert side in ("added", "removed"), graph
        assert not edited or unquote(edited).startswith("urn:"), graph
    assert any(g.startswith(STEP_GRAPH + "/removed") or g.startswith(STEP_GRAPH + "/added") for g in reserved)


def test_the_contract_defines_the_surface_step_and_its_parts() -> None:
    readme = (CONTRACT / "README.md").read_text(encoding="utf-8")
    assert "### A surface step" in readme
    section = readme[readme.index("### A surface step"):readme.index("### Delivery to the tab")]
    for text in ("cst:forPart", "cst:Surface", "urn:lattice:studio:step/added", "urn:lattice:studio:step/removed", "ENCODE_FOR_URI", "cst:transactionTime", "NOW()",
                 "maintenance/manifest.json", "maintenance/partition-clear.rq", "-fill-all.rq", "-read-set.rq", "`artefact`", "`delta`", "`outcome`", "readSetTouched",
                 "srf:InstanceGraphSource", "rows-before.trig", "rows-after.trig", *SURFACE_STEP_SAMPLES):
        assert text in section or text in readme, text
    assert "not yet defined" not in readme
    assert ";" not in section, "the contract's prose has no semicolons"
    for identifier in ("SVA-", "TD-", "STD-", "PRI-", "ADR-", "BL-"):
        assert identifier not in section, identifier


# --- the projection step (SVA-S2c) -------------------------------------------------------------------------


def test_the_vocabulary_declares_the_projection_target_a_projection_run_names() -> None:
    g = Graph().parse(CONTRACT / "studio-vocabulary.ttl")
    assert (CST.Projection, RDF.type, CST.Target) in g and g.value(CST.Projection, RDFS.comment) is not None
    assert "cst:Projection" in g.value(CST.SimulationStep, RDFS.comment)


def test_the_contract_defines_the_projection_step_and_its_parts() -> None:
    readme = (CONTRACT / "README.md").read_text(encoding="utf-8")
    assert "### A projection step" in readme
    section = readme[readme.index("### A projection step"):readme.index("### Delivery to the tab")]
    for text in ("lattice.studio.runs.rdf", "projections/manifest.json", "`artefact`", "`report`", "`delta`", "`outcome`", "rows-before.trig", "rows-after.trig",
                 "facility-surface-step-projection.trig", "wrong worker", "`engine`", "UTF-8 bytes"):
        assert text in section or text in readme, text
    assert ";" not in section, "the contract's prose has no semicolons"
    for identifier in ("SVA-", "TD-", "STD-", "PRI-", "ADR-", "BL-"):
        assert identifier not in section, identifier
    assert "| `simulate` | `projection` |" in readme
    assert "cst:Projection" in readme
    assert (CONTRACT / "samples" / "facility-surface-step-projection.trig").is_file()
