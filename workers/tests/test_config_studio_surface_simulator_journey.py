"""The frames the Playwright journeys of the surface simulator (SVA-S3) are answered with, for the requests the studio's Python worker answers, the projection steps. The fake
service of the studio's end-to-end suite cannot run the worker, so it answers each request of the journeys from
`apps/config-studio/e2e/fixtures/surface-simulator-journey.json`, which holds the body of each request the browser builds and the frames a worker gave for that body. This test runs
each projection body through the worker over the compile job of the facility sample's surface part, as `test_config_studio_projection_step.py` does, and fails when the frames it
publishes are not the fixture's, so the fixture cannot drift from what the worker does. The persistence and surface bodies are answered by the run worker, which
`SurfaceSimulatorJourneyTest` keeps current. The bodies are checked against what the browser builds by `simulator.journey.test.ts`. Written with
`LATTICE_WRITE_JOURNEY_FIXTURE=1`, and never by hand.

    LATTICE_WRITE_JOURNEY_FIXTURE=1 mise exec -- python -m pytest workers/tests/test_config_studio_surface_simulator_journey.py -q
"""

from __future__ import annotations

import json
import os
from datetime import timedelta

from lattice_workers.config_studio_runs import Message, Outcome, RdfRunWorker
from test_config_studio_facility_sample import JOB, ROOT
from test_config_studio_projection_step import compiled_job  # noqa: F401  (a fixture of that module)
from test_config_studio_runs import NOW, Sink, headers, parts, validate_run

FIXTURE = ROOT / "apps" / "config-studio" / "e2e" / "fixtures" / "surface-simulator-journey.json"
WRITE = os.environ.get("LATTICE_WRITE_JOURNEY_FIXTURE") == "1"


def frames_of(compiled, body: str) -> list[dict]:
    sink = Sink()
    h = headers(job=str(JOB), kind="simulate", target="projection", deadline=NOW + timedelta(seconds=15))
    outcome = RdfRunWorker(lambda iri: compiled, lambda: NOW).handle(Message(1, False, h, "application/trig", body.encode("utf-8")), sink)
    assert outcome is Outcome.ACK
    frames = sink.frames()
    validate_run(frames)
    return frames


def test_the_frames_of_the_projection_steps_of_the_journeys_are_what_the_studio_worker_gives_for_the_bodies_the_browser_builds(compiled_job):
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    steps = fixture["steps"]
    assert steps, "the fixture holds the journeys' requests. Run simulator.journey.test.ts with UPDATE_JOURNEY=1 to write their bodies"
    answered = 0
    for step in steps:
        if step["run"] != "projection":
            continue
        answered += 1
        frames = frames_of(compiled_job, step["body"])
        assert frames[-1]["status"] == "succeeded", f"{step['label']}: {frames[-1].get('message')}"
        if WRITE:
            step["frames"] = frames
        else:
            assert step["frames"] == frames, f"the frames of {step['label']} are not what the worker gives. Run with LATTICE_WRITE_JOURNEY_FIXTURE=1"
    if WRITE:
        FIXTURE.write_text(json.dumps(fixture, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    assert answered > 0


WORLD = ROOT / "contracts" / "config-studio" / "samples" / "facility-world.trig"
RESERVED = "urn:lattice:studio:step"


def test_the_world_file_holds_no_graph_a_request_reserves_and_a_projection_step_over_it_finds_the_branches_it_holds(compiled_job):
    """The world file of the facility sample against the rules of a step in the contract: no reserved graph and no derived partition, and the second carrier of the join found in it."""
    from rdflib import Dataset

    ds = Dataset()
    ds.parse(WORLD, format="trig")
    names = {str(g.identifier) for g in ds.graphs() if len(g)}
    assert not [n for n in names if n.startswith(RESERVED) or n.startswith("urn:lattice:studio:promoted:")]
    assert {"urn:g:dataset", "urn:g:vocabulary"} <= names
    assert len([n for n in names if n.startswith("urn:g:borrower/")]) == 2 and len([n for n in names if n.startswith("urn:g:branch/")]) == 2
    text = WORLD.read_text(encoding="utf-8")
    body = "\n".join(
        [
            "@prefix cst: <https://www.nebularis.org/neuro-semantic/lattice/config-studio#> .",
            "@prefix ex: <https://example.org/lending#> .",
            "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
            text,
            '<urn:lattice:studio:step> { <urn:lattice:studio:step> a cst:SimulationStepRequest ; cst:forPart cst:Surface ; cst:transactionTime "2026-01-15T09:00:00Z"^^xsd:dateTime . }',
            "<urn:lattice:studio:step/added/urn%3Ag%3Afacilities> { ex:facility-1 a ex:Facility ; ex:bookingBranchCode \"LDN\" ; ex:borrower ex:acme-foods ; ex:margin 3.25 ; ex:commitment 1.0 . }",
        ]
    )
    frames = frames_of(compiled_job, body)
    assert frames[-1]["status"] == "succeeded", frames[-1].get("message")
    delta = next(json.loads(t) for p, t in parts(frames) if p["role"] == "delta")
    join = next(c for c in delta["contracts"] if c["key"] == "facility-branch")
    assert [g["asserted"] for g in join["graphs"]] == [["<https://example.org/lending#facility-1> <https://example.org/lending#bookedAt> <https://example.org/lending#branch-london> ."]]
