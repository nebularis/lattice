# SPDX-License-Identifier: MPL-2.0
"""Fixtures of the compilers-outside-checkout suite. The suite creates virtual environments and installs packages, so `check` never collects it."""

from __future__ import annotations

import io
import os
import subprocess
import tarfile
from pathlib import Path

import pytest

from outside_support import CATALOGUE_FILE, Env, make_env, outside_a_checkout


def pytest_configure(config) -> None:  # type: ignore[no-untyped-def]
    config.addinivalue_line("markers", "compilers_outside_checkout: installs the compilers from an exported tree and runs them outside a checkout, on demand only (`mise run check:compilers-outside-checkout`)")


@pytest.fixture(scope="session")
def checkout() -> Path:
    """The repository root, found as the catalogue reader finds it: `LATTICE_ROOT`, then the nearest directory at or above the working directory that holds the catalogue file."""
    if os.environ.get("LATTICE_ROOT"):
        return Path(os.environ["LATTICE_ROOT"]).resolve()
    here = Path.cwd().resolve()
    for candidate in (here, *here.parents):
        if (candidate / CATALOGUE_FILE).is_file():
            return candidate
    raise RuntimeError(f"no {CATALOGUE_FILE} at or above {here}: run from inside the repository")


@pytest.fixture(scope="session")
def tree(checkout: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The tree of the current commit, exported to a folder outside the repository. It stands in for the tree at a release tag."""
    folder = tmp_path_factory.mktemp("exported-tree")
    assert outside_a_checkout(folder), f"{folder} has a checkout above it, so pass --basetemp outside the repository"
    done = subprocess.run(["git", "-C", str(checkout), "archive", "--format=tar", "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    with tarfile.open(fileobj=io.BytesIO(done.stdout)) as archive:
        archive.extractall(folder, filter="data")
    return folder


@pytest.fixture(scope="session")
def bare_env(tree: Path, tmp_path_factory: pytest.TempPathFactory) -> Env:
    """The persistence compiler and its caller library with the dependencies their `pyproject.toml` files declare, and no extra."""
    return make_env(tmp_path_factory.mktemp("env-bare") / "venv", tree, ["./packages/persistence/python", "./tools/persistence"])


@pytest.fixture(scope="session")
def env(tree: Path, tmp_path_factory: pytest.TempPathFactory) -> Env:
    """The compilers a project needs, with the persistence compiler's `test` extra, which holds `pyshacl`, the package its command imports and never declares."""
    packages = ["./packages/persistence/python", "./tools/persistence[test]", "./tools/vocabulary", "./tools/surface",
                "./tools/mork_compilers", "./tools/mork_rdf"]
    return make_env(tmp_path_factory.mktemp("env-all") / "venv", tree, packages)


@pytest.fixture
def outside(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A folder of the project's own, with no LATTICE checkout above it."""
    folder = tmp_path_factory.mktemp("project")
    assert outside_a_checkout(folder), f"{folder} has a checkout above it, so pass --basetemp outside the repository"
    return folder
