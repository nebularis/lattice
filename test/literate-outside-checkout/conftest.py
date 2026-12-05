# SPDX-License-Identifier: MPL-2.0
"""Fixtures of the literate-outside-checkout suite: the exported tree of the commit, and a copy of the invented project with no checkout above it."""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

from literate_support import CATALOGUE_FILE, git, outside_a_checkout

PROJECT = "test/literate-outside-checkout/project"


def pytest_configure(config) -> None:  # type: ignore[no-untyped-def]
    config.addinivalue_line("markers", "literate_outside_checkout: runs the literate and versioning tools of an exported tree over a project that is not LATTICE, on demand only (`mise run check:literate-outside-checkout`)")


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
    """The tree of the current commit, exported to a folder outside the repository. It stands in for a fetched release."""
    folder = tmp_path_factory.mktemp("exported-tree")
    assert outside_a_checkout(folder), f"{folder} has a checkout above it, so pass --basetemp outside the repository"
    done = subprocess.run(["git", "-C", str(checkout), "archive", "--format=tar", "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    with tarfile.open(fileobj=io.BytesIO(done.stdout)) as archive:
        archive.extractall(folder, filter="data")
    return folder


@pytest.fixture
def project(tree: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The invented project, copied from the exported tree to a folder of its own and committed in a repository of its own, as a project keeps its sources."""
    folder = tmp_path_factory.mktemp("project") / "widgets"
    assert outside_a_checkout(folder.parent), f"{folder} has a checkout above it, so pass --basetemp outside the repository"
    shutil.copytree(tree / PROJECT, folder)
    git(folder, "init", "-q")
    git(folder, "add", "-A")
    git(folder, "commit", "-qm", "the project's sources")
    return folder
