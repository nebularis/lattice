"""The template library journey of mapping mode (SVA-M2d), through the real validation and the real compiler. The browser's unit test `libraries.journey.test.ts` writes, for each
recorded state of the journey in `apps/config-studio/e2e/libraries.ts`, the bodies the browser submits to validate and to compile the workspace. This test runs each through the
studio worker's `validate` and `compile` jobs and keeps what they gave in `apps/config-studio/e2e/fixtures/libraries.json`, which the fake service of the Playwright journeys
answers from. It fails when the fixture is not what the worker gives now, so a change to the compiler, to MORK's shapes or to the worker fails here until the fixture is written
again.

    LATTICE_WRITE_LIBRARIES=1 mise exec -- python -m pytest workers/tests/test_config_studio_libraries.py -q

What the worker gave is never written by hand."""

from __future__ import annotations

import json
import os

import pytest
from rdflib import Graph, URIRef

from lattice_workers import config_studio_jobs as jobs
from lattice_workers.config_studio_jobs import CST, SH
from test_config_studio_canvas_edits import findings
from test_config_studio_worker import artefacts

ROOT = jobs.find_root()
FIXTURE = ROOT / "apps" / "config-studio" / "e2e" / "fixtures" / "libraries.json"
WRITE = os.environ.get("LATTICE_WRITE_LIBRARIES") == "1"
JOB = URIRef("urn:lattice:studio:job:00000000-0000-4000-8000-000000000001")
SUBMITTED = "2026-11-20T10:00:00Z"
UNREADY = "run libraries.journey.test.ts with UPDATE_LIBRARIES=1 to write the bodies"


def load() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def save(data: dict) -> None:
    FIXTURE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def run(kind: str, state: dict) -> Graph:
    """The job the browser would submit: a validation is sent every part merged and a compilation the mapping part, over the workspace's baseline and its other parts as context."""
    body = state["validateBody" if kind == "validate" else "compileBody"]
    return jobs.run_job(
        JOB, kind, "mapping", Graph().parse(data=body, format="turtle"), Graph().parse(data=state["baseline"], format="turtle"), ROOT, SUBMITTED,
        Graph().parse(data=state["context"], format="turtle"),
    )


def given(g: Graph) -> dict:
    return {"conforms": str(g.value(JOB, CST.conforms)) == "true", "findings": findings(g)}


def compiled(g: Graph) -> dict:
    held = artefacts(g, JOB)
    rows = [{"path": path, "mediaType": media, "group": group, "content": content} for path, (media, content, group) in held.items()]
    return {**given(g), "artefacts": sorted(rows, key=lambda r: (r["group"], r["path"]))}


@pytest.fixture(scope="module")
def worked() -> dict[str, dict]:
    data = load()
    assert data["states"] and all(s["compileBody"] for s in data["states"]), UNREADY
    out = {}
    for state in data["states"]:
        out[state["id"]] = {"validated": given(run("validate", state)), "compiled": compiled(run("compile", state))}
    if WRITE:
        for state in data["states"]:
            state.update(out[state["id"]])
        save(data)
    return out


def test_each_state_s_validation_and_compilation_are_what_the_worker_gives_for_the_bodies_the_browser_submits(worked):
    for state in load()["states"]:
        assert state["validated"] == worked[state["id"]]["validated"], f"the validation of {state['id']} is not what the worker gives. Write it with LATTICE_WRITE_LIBRARIES=1"
        assert state["compiled"] == worked[state["id"]]["compiled"], f"the compilation of {state['id']} is not what the compiler gives. Write it with LATTICE_WRITE_LIBRARIES=1"


def codes(state: dict, key: str = "compiled") -> list[tuple[str, str]]:
    return [(f["code"], f["focus"]) for f in state[key]["findings"]]


def test_a_template_child_that_states_no_path_is_reported_for_the_slot_a_scheme_leaves_empty_and_never_for_one_it_gives(worked):
    ROOT_MAPPING = "http://example.org/staff/Map_Person"
    EMAIL = "http://example.org/staff/Email"
    NAME = "http://example.org/staff/Name"
    unbound = {s: [f for f in worked[s]["compiled"]["findings"] if f["code"] == "TemplateChildNotBound"] for s in worked}
    # Before the scheme uses the template, there is no instantiation to leave a slot empty.
    assert unbound["library"] == []
    # Used and given nothing, both slots are empty. Given a path for the name, only the email slot is.
    assert sorted(f["message"].split("<")[1].split(">")[0] for f in unbound["used"]) == [EMAIL, NAME]
    assert [(f["focus"], f["severity"]) for f in unbound["given"]] == [(ROOT_MAPPING, "Warning")]
    assert f"<{EMAIL}>" in unbound["given"][0]["message"] and f"<{NAME}>" not in unbound["given"][0]["message"]


def test_a_template_with_no_definition_is_warned_of_with_the_library_as_the_focus_and_the_template_in_the_message(worked):
    EMAIL = "http://example.org/staff/Email"
    LIBRARY = "http://example.org/staff/ProfileTemplates"
    warned = [f for f in worked["library"]["compiled"]["findings"] if "skos:definition" in f["message"]]
    assert [(f["focus"], f["severity"]) for f in warned] == [(LIBRARY, "Warning")]
    assert EMAIL in warned[0]["message"]
    assert not [f for f in worked["library"]["compiled"]["findings"] if "skos:prefLabel" in f["message"]]


def test_the_scheme_compiles_with_the_template_merged_in_and_the_library_compiles_to_nothing_of_its_own(worked):
    final = worked["given"]["compiled"]
    assert final["conforms"]
    names = [a["path"] for a in final["artefacts"]]
    assert any(n.endswith(".compiled.ttl") for n in names) and any(n.endswith(".rq") for n in names)
    assert not any("ProfileTemplates" in n or "Profile" in n for n in names)
