# SPDX-License-Identifier: MPL-2.0
"""The design-time compilers, installed from the exported tree of a commit into a clean environment and run in a folder with no LATTICE checkout above it (slice DN-0p).

Each test runs one compiler outside, runs the same compile inside the checkout, and asserts the two outputs are byte-equal.
A compiler that fails outside a checkout is a strict expected failure that names the assumption it meets, so the failure
is recorded and a fix that makes it pass fails the run until the expectation is removed. Nothing here is skipped."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from outside_support import Env, run, stage

pytestmark = pytest.mark.compilers_outside_checkout

PERSISTENCE = {
    "ontology/persistence/spec/persistence.ttl": "persistence.ttl",
    "ontology/persistence/examples/baseline-single-class.ttl": "baseline-single-class.ttl",
}
MINTING = {
    "ontology/persistence/spec/persistence.ttl": "persistence.ttl",
    "ontology/persistence/examples/identity-minting-anchors.ttl": "identity-minting-anchors.ttl",
}
SURFACE = "ontology/surface/examples/employment-job-family.ttl"
ELIGIBILITY = "ontology/eligibility/examples/interval-containment.ttl"
CONDITION = "https://example.org/lattice/eligibility/minimum-credit-condition"
VOCABULARY = "ontology/vocabulary/examples/temporal-handover.ttl"
MORK_MAPPING = "tools/mork_rdf/tests/fixtures/catalogue-mapping.ttl"
MORK_VOCABULARY = "tools/mork_rdf/tests/fixtures/catalogue-vocabulary.ttl"
NOW = "2026-01-01T00:00:00Z"

RESOLVE = """
import sys
from datetime import datetime, timezone
from rdflib import Graph, URIRef
from vocabulary.resolver import resolve
graph = Graph().parse(sys.argv[1])
contract = URIRef("https://example.org/lattice/vocabulary/examples#handover-contract")
print(resolve(graph, contract, at=datetime(2026, 8, 1, tzinfo=timezone.utc)).scheme)
"""

# `layer` is "default", MORK's own specification and shapes as `layer.load()` finds them in a checkout, or a folder that
# holds `mork/spec`, `mork/shapes` and `foundation/spec`, the project's copy of the same files.
MORK_COMPILE = """
import sys
from datetime import datetime, timezone
from pathlib import Path
from rdflib import Graph
from mork_rdf import MorkLayer, compile_scheme
mapping, vocabulary, layer = sys.argv[1], sys.argv[2], sys.argv[3]
shapes = None
if layer != "default":
    def parse(*folders):
        graph = Graph()
        for folder in folders:
            for path in sorted((Path(layer) / folder).glob("*.ttl")):
                graph.parse(path, format="turtle")
        return graph
    shapes = MorkLayer(spec=parse("mork/spec", "foundation/spec"), shapes=parse("mork/shapes"))
compiled = compile_scheme(Graph().parse(mapping), "http://example.org/mapping#Catalogue", base="http://example.org/out/",
                          at=datetime(2026, 10, 29, tzinfo=timezone.utc), target_vocabulary=Graph().parse(vocabulary), shapes=shapes)
sys.stdout.buffer.write(compiled.text().encode("utf-8"))
"""


def files_of(folder: Path) -> dict[str, bytes]:
    """Every file under the folder, by its path from the folder, with its bytes."""
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file()}


def ok(done) -> None:  # type: ignore[no-untyped-def]
    assert done.returncode == 0, f"exit {done.returncode}\n{done.stdout}\n{done.stderr}"


def inside(checkout: Path) -> dict[str, str]:
    """The environment of a run in the checkout, where `tools/` is on the path as the repository's own tests put it."""
    return {**os.environ, "PYTHONPATH": str(checkout / "tools")}


def persistence_outside(env: Env, tree: Path, outside: Path, files: dict[str, str]):  # type: ignore[no-untyped-def]
    stage(tree, outside, files)
    return run([env.script("persistence"), "compile", *files.values(), "--out", "out/compiled.ttl"], outside)


# Persistence ---------------------------------------------------------------------------------------------------------

def test_persistence_compile_and_instantiate_match_the_checkout(env: Env, tree: Path, checkout: Path, outside: Path, tmp_path: Path) -> None:
    ok(persistence_outside(env, tree, outside, PERSISTENCE))
    ok(run([env.script("persistence"), "instantiate", "out/compiled.ttl", "--out", "out/sparql"], outside))
    made = files_of(outside / "out" / "sparql")
    assert made, "no SPARQL file was written"
    assert all(b"SELECT" in text or b"INSERT" in text or b"DELETE" in text for text in made.values())

    ok(run([sys.executable, "-m", "persistence", "compile", *PERSISTENCE, "--out", str(tmp_path / "compiled.ttl")], checkout, os.environ.copy()))
    ok(run([sys.executable, "-m", "persistence", "instantiate", str(tmp_path / "compiled.ttl"), "--out", str(tmp_path / "sparql")], checkout, os.environ.copy()))
    assert (outside / "out" / "compiled.ttl").read_bytes() == (tmp_path / "compiled.ttl").read_bytes()
    assert made == files_of(tmp_path / "sparql")


def test_persistence_hygiene_and_gaps_run_outside(env: Env, tree: Path, outside: Path) -> None:
    stage(tree, outside, PERSISTENCE)
    ok(run([env.script("persistence"), "hygiene", *PERSISTENCE.values()], outside))
    ok(run([env.script("persistence"), "gaps", *PERSISTENCE.values()], outside))


def test_persistence_export_recipes_match_the_checkout(env: Env, tree: Path, checkout: Path, outside: Path, tmp_path: Path) -> None:
    ok(persistence_outside(env, tree, outside, MINTING))
    ok(run([env.script("persistence"), "export-recipes", "out/compiled.ttl", "--out", "out/recipes"], outside))
    made = files_of(outside / "out" / "recipes")
    assert made, "no recipe was written"

    command = [sys.executable, "-m", "persistence"]
    ok(run([*command, "compile", *MINTING, "--out", str(tmp_path / "compiled.ttl")], checkout, os.environ.copy()))
    ok(run([*command, "export-recipes", str(tmp_path / "compiled.ttl"), "--out", str(tmp_path / "recipes")], checkout, os.environ.copy()))
    assert made == files_of(tmp_path / "recipes")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "persistence/witness.py:47 imports pyshacl at the top, and cli.py:54 imports witness, so every subcommand fails to start where pyshacl is "
    "missing. tools/persistence/pyproject.toml declares pyshacl in the test extra only"))
def test_persistence_command_starts_with_its_declared_dependencies(bare_env: Env, tree: Path, outside: Path) -> None:
    ok(persistence_outside(bare_env, tree, outside, PERSISTENCE))


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "persistence export-recipes --vectors imports lattice_minting (recipes.py:279), which packages/minting/python provides and "
    "tools/persistence/pyproject.toml does not declare"))
def test_persistence_recipe_vectors(env: Env, tree: Path, outside: Path) -> None:
    ok(persistence_outside(env, tree, outside, MINTING))
    ok(run([env.script("persistence"), "export-recipes", "out/compiled.ttl", "--vectors", "--out", "out/recipes"], outside))


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "persistence witness reads the specification, shapes, examples and witnesses of the checkout from witness.py:60-66, which counts "
    "the parents of __file__ (PACKAGE_DIR.parents[3]), so an installed copy looks for them above its site-packages folder. "
    "A limit we keep and no fault. The subcommand checks the compiler's own fixtures and is for a LATTICE checkout alone"))
def test_persistence_witness_coverage(env: Env, tree: Path, outside: Path) -> None:
    ok(run([env.script("persistence"), "witness"], outside))


# Vocabulary ----------------------------------------------------------------------------------------------------------

def test_vocabulary_resolution_matches_the_checkout(env: Env, tree: Path, checkout: Path, outside: Path) -> None:
    stage(tree, outside, {VOCABULARY: "temporal-handover.ttl"})
    here = run([str(env.python), "-I", "-c", RESOLVE, "temporal-handover.ttl"], outside)
    ok(here)
    assert here.stdout.strip().endswith("handover-scheme-v2")
    there = run([sys.executable, "-c", RESOLVE, VOCABULARY], checkout, os.environ.copy())
    ok(there)
    assert here.stdout == there.stdout


# Surface -------------------------------------------------------------------------------------------------------------

def test_surface_compile_matches_the_checkout(env: Env, tree: Path, checkout: Path, outside: Path, tmp_path: Path) -> None:
    stage(tree, outside, {SURFACE: "employment-job-family.ttl"})
    ok(run([env.script("surface"), "compile", "--contracts", "employment-job-family.ttl", "--out", "out", "--verify-determinism", "--parity", "--now", NOW], outside))
    made = files_of(outside / "out")
    assert {Path(name).name for name in made} >= {"core.ttl", "manifest.ttl"}

    ok(run([sys.executable, "-m", "surface", "compile", "--contracts", SURFACE, "--out", str(tmp_path), "--verify-determinism", "--parity", "--now", NOW], checkout, os.environ.copy()))
    assert made == files_of(tmp_path)


# Eligibility, the MORK compilers -------------------------------------------------------------------------------------

def test_eligibility_condition_compile_matches_the_checkout(env: Env, tree: Path, checkout: Path, outside: Path, tmp_path: Path) -> None:
    stage(tree, outside, {ELIGIBILITY: "interval-containment.ttl"})
    ok(run([str(env.python), "-m", "mork_compilers.cli", "compile-condition", "--declarations", "interval-containment.ttl",
            "--condition", CONDITION, "--backend", "sparql", "--backend", "shacl", "--backend", "swrl", "--out", "artefact.ttl"], outside))
    ok(run([sys.executable, "-m", "mork_compilers.cli", "compile-condition", "--declarations", ELIGIBILITY, "--condition", CONDITION,
            "--backend", "sparql", "--backend", "shacl", "--backend", "swrl", "--out", str(tmp_path / "artefact.ttl")], checkout, os.environ.copy()))
    assert (outside / "artefact.ttl").stat().st_size > 0
    assert (outside / "artefact.ttl").read_bytes() == (tmp_path / "artefact.ttl").read_bytes()


# MORK mappings to SPARQL ---------------------------------------------------------------------------------------------

def stage_mork(tree: Path, outside: Path) -> None:
    stage(tree, outside, {MORK_MAPPING: "mapping.ttl", MORK_VOCABULARY: "vocabulary.ttl"})
    for folder, name in (("ontology/mork/spec", "mork/spec"), ("ontology/mork/shapes", "mork/shapes"), ("ontology/foundation/spec", "foundation/spec")):
        for path in sorted((tree / folder).glob("*.ttl")):
            stage(tree, outside, {f"{folder}/{path.name}": f"{name}/{path.name}"})


def test_mork_rdf_compile_with_the_projects_own_layer_matches_the_checkout(env: Env, tree: Path, checkout: Path, outside: Path) -> None:
    stage_mork(tree, outside)
    here = run([str(env.python), "-I", "-c", MORK_COMPILE, "mapping.ttl", "vocabulary.ttl", "."], outside)
    ok(here)
    assert here.stdout
    there = run([sys.executable, "-c", MORK_COMPILE, MORK_MAPPING, MORK_VOCABULARY, "default"], checkout, inside(checkout))
    ok(there)
    assert here.stdout == there.stdout


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "mork_rdf.compile_scheme validates against MORK's shapes through layer.load() unless it is given a MorkLayer (compile.py:1085, "
    "layer.py:26-32), and load() imports lattice_repo_catalogue, a module of the checkout's tools/ folder that no package provides, then "
    "reads the checkout's ontology/mork and ontology/foundation"))
def test_mork_rdf_compile_with_the_default_layer(env: Env, tree: Path, outside: Path) -> None:
    stage_mork(tree, outside)
    ok(run([str(env.python), "-I", "-c", MORK_COMPILE, "mapping.ttl", "vocabulary.ttl", "default"], outside))
