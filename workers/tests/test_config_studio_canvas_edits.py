"""The edits of the persistence canvas (SVA-P2), through the real shapes and the real compiler. The browser's unit test canvasEdit.journey.test.ts writes, for each gesture of
apps/config-studio/e2e/canvasEdits.ts, the configuration the gesture writes and the body the browser submits to compile it. This test validates each configuration against the
persistence shapes through the studio worker's `validate` job, which reads the same shapes the compile job reads, compiles it through that job with the real compiler, and keeps
the compilation in apps/config-studio/e2e/fixtures/canvas-edits.json, which the fake service of the Playwright journeys answers from. It fails when the fixture is not what the
compiler gives now, so a change to the compiler, to the sample or to the worker fails here until the fixture is written again.

    LATTICE_WRITE_CANVAS_EDITS=1 mise exec -- python -m pytest workers/tests/test_config_studio_canvas_edits.py -q

A compilation is never written by hand. The compiled profile is kept for the bases and for the edits a journey draws, and for the others what the compiler said and the number of
places of each target, which is enough to see what an edit changed."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pyshacl
import pytest
from rdflib import Graph
from rdflib.compare import isomorphic
from rdflib.namespace import RDF

from lattice_workers import config_studio_jobs as jobs
from lattice_workers.config_studio_jobs import CST, SH
from test_config_studio_facility_sample import BASELINE_FILES, JOB, NAMESPACES, ROOT, SUBMITTED, load
from test_config_studio_worker import artefacts, results

FIXTURES = ROOT / "apps" / "config-studio" / "e2e" / "fixtures"
FIXTURE = FIXTURES / "canvas-edits.json"
FACILITY_PROFILE = FIXTURES / "compiled-profile-facility.ttl"
WRITE = os.environ.get("LATTICE_WRITE_CANVAS_EDITS") == "1"
SERVED = {"facility-no-receipt", "borrower-key-claim", "shared-branch-override"}


def fixture() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def run(kind: str, body: str) -> Graph:
    """The job the browser would submit: the body it sends as the configuration, over the sample's baseline."""
    config = Graph().parse(data=body, format="turtle")
    return jobs.run_job(JOB, kind, "persistence", config, load(*BASELINE_FILES), ROOT, SUBMITTED)


def shape_violations(body: str) -> list[str]:
    """What the persistence shapes say of the configuration alone, which are the shapes the compile job reads (`_shapes`), over the layer's own vocabulary and the baseline, as the job's `_validate` reads them.
    The cross-axis rules of the compiler are not the shapes, and the compile that follows applies them."""
    config = Graph().parse(data=body, format="turtle")
    data = jobs._merge(jobs._spec(ROOT, "persistence"), load(*BASELINE_FILES), config)
    _, report, _ = pyshacl.validate(data, shacl_graph=jobs._shapes(ROOT, "persistence"), inference="none", advanced=True, allow_warnings=True)
    return sorted(
        str(report.value(r, SH.resultMessage)) for r in report.subjects(RDF.type, SH.ValidationResult) if (r, SH.resultSeverity, SH.Violation) in report
    )


def findings(g: Graph) -> list[dict]:
    return sorted(
        (
            {"severity": sev.split("#")[-1], "code": str(g.value(r, CST.code) or ""), "focus": str(g.value(r, SH.focusNode) or ""), "message": str(g.value(r, SH.resultMessage) or "")}
            for sev in (SH.Violation, SH.Warning, SH.Info)
            for r in results(g, JOB, sev)
        ),
        key=lambda f: (f["focus"], f["code"], f["message"]),
    )


def places(profile: str) -> dict[str, int]:
    """The number of `dal:GraphPlace` nodes the compiled profile states for each target, by the target's class name."""
    graph = Graph().parse(data=profile, format="turtle")
    dal = NAMESPACES["persistence"]
    nodes = [str(s) for s in graph.subjects(RDF.type, graph.resource(dal + "GraphPlace").identifier)]
    names = sorted({n.split("/compiled/")[0].rsplit("/", 1)[-1] for n in nodes})
    return {name: sum(f"/{name}/compiled/" in n for n in nodes) for name in names}


def compilation(body: str, keep: bool) -> dict:
    g = run("compile", body)
    held = artefacts(g, JOB)
    profile = held.get("compiled-profile.ttl", (None, None, None))[1]
    return {
        "conforms": str(g.value(JOB, CST.conforms)) == "true",
        "findings": findings(g),
        "places": places(profile) if profile else {},
        "profile": profile if keep else None,
    }


def entries(held: dict) -> list[tuple[str, dict, bool]]:
    return [("base", b, True) for b in held["bases"]] + [("edit", e, e["id"] in SERVED) for e in held["edits"]]


@pytest.fixture(scope="module")
def compiled() -> dict[str, dict]:
    held = fixture()
    return {f"{kind}:{entry['id']}": compilation(entry["compileBody"], keep) for kind, entry, keep in entries(held) if entry["compileBody"]}


def test_the_fixture_holds_a_body_for_each_base_and_each_edit():
    held = fixture()
    assert [b["id"] for b in held["bases"]] == ["facility", "shared"]
    assert WRITE or all(e["compileBody"] for e in held["edits"] if "refused" not in e), "run canvasEdit.journey.test.ts with UPDATE_CANVAS_EDITS=1"


def test_every_written_configuration_conforms_to_the_persistence_shapes(compiled):
    """A gesture never writes what the shapes refuse. The shapes are the ones the validate job reads, as the compile job reads them."""
    for kind, entry, _ in entries(fixture()):
        if not entry["compileBody"]:
            continue
        assert shape_violations(entry["compileBody"]) == [], entry["id"]


def test_the_bases_compile_and_the_facility_base_is_the_sample_as_the_compiler_gives_it(compiled):
    held = fixture()
    assert compiled["base:facility"]["conforms"] and compiled["base:shared"]["conforms"]
    assert compiled["base:facility"]["profile"] == FACILITY_PROFILE.read_text(encoding="utf-8")
    assert compiled["base:facility"]["places"] == {"Borrower": 5, "Branch": 4, "Facility": 7}
    # The shared profile wins the receipt model of the borrower and the branch and changes nothing the canvas draws.
    assert compiled["base:shared"]["places"] == compiled["base:facility"]["places"]
    assert [b["id"] for b in held["bases"]] == ["facility", "shared"]


def test_what_each_edit_does_to_the_places_of_its_targets(compiled):
    facility = compiled["base:facility"]["places"]
    shared = compiled["base:shared"]["places"]
    got = {e["id"]: compiled[f"edit:{e['id']}"] for e in fixture()["edits"]}
    # The facility without a receipt loses the receipt, the patch logs and the retention mark.
    assert got["facility-no-receipt"]["conforms"] and got["facility-no-receipt"]["places"]["Facility"] < facility["Facility"]
    # A composite boundary refuses a receipt that cannot say what a closure sweep changed, and the compiler says so, never the browser.
    assert not got["facility-receipt-only"]["conforms"]
    assert any(f["code"] == "CrossAxisViolation" and "CompositeBoundaryReceiptConflict" in f["message"] for f in got["facility-receipt-only"]["findings"])
    # The edits of one value that the compiler takes change no place.
    for edit in ("facility-min-level", "facility-no-level", "borrower-provided", "facility-row-level-guard", "facility-data-graph", "borrower-template"):
        assert got[edit]["conforms"], (edit, got[edit]["findings"])
        assert got[edit]["places"] == facility, edit
    assert any(f["code"] == "RowLevelGuardOnly" for f in got["facility-row-level-guard"]["findings"])
    # A key claim is a place of its own, and the keys graph is one place for all of a target's claims, so the number of graph places stays.
    for edit in ("borrower-key-claim", "facility-key-claim"):
        assert got[edit]["conforms"], (edit, got[edit]["findings"])
        assert got[edit]["places"] == facility, edit
    assert "borrower-legal-name-unique" in got["borrower-key-claim"]["profile"] or "BorrowerLegalNameUnique" in got["borrower-key-claim"]["profile"]
    # A key that quarantines a duplicate adds the quarantine graph to its place, and one that is removed takes its claim place with it.
    assert got["facility-key-quarantine"]["conforms"] and got["facility-key-quarantine"]["places"] == {**facility, "Facility": facility["Facility"] + 1}
    assert got["facility-key-removed"]["conforms"] and got["facility-key-removed"]["places"] == {**facility, "Facility": facility["Facility"] - 1}
    # An override of the branch's receipt model gives the branch a patch log and leaves the borrower as it was. In place it gives the borrower one too.
    assert got["shared-branch-override"]["conforms"] and got["shared-branch-override"]["places"] == {**shared, "Branch": shared["Branch"] + 2}
    assert got["shared-branch-in-place"]["places"]["Branch"] == shared["Branch"] + 2
    assert got["shared-branch-in-place"]["places"]["Borrower"] > shared["Borrower"]


def test_the_fixture_is_what_the_compiler_gives_for_each_body(compiled):
    """Written with `LATTICE_WRITE_CANVAS_EDITS=1`. Without it the checked-in compilations must equal what the job gives now."""
    held = fixture()
    for kind, entry, _ in entries(held):
        if not entry["compileBody"]:
            continue
        now = compiled[f"{kind}:{entry['id']}"]
        if WRITE:
            entry.update(now)
    if WRITE:
        FIXTURE.write_text(json.dumps(held, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        return
    for kind, entry, _ in entries(held):
        if not entry["compileBody"]:
            continue
        now = compiled[f"{kind}:{entry['id']}"]
        assert {k: entry[k] for k in ("conforms", "findings", "places")} == {k: now[k] for k in ("conforms", "findings", "places")}, entry["id"]
        # The order the compiler lists the operations of two constraints of one target in is not the same from one process to the next, so a profile is compared as a graph, which the canvas reads it as.
        assert (entry["profile"] is None) == (now["profile"] is None), entry["id"]
        if now["profile"] is not None:
            assert isomorphic(Graph().parse(data=entry["profile"], format="turtle"), Graph().parse(data=now["profile"], format="turtle")), entry["id"]
