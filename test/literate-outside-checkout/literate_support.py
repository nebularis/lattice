# SPDX-License-Identifier: MPL-2.0
"""Helpers of the literate-outside-checkout suite: a clean process environment, a command run, a git command and the test for a checkout above a folder."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

CATALOGUE_FILE = "repository-catalogue.md"


def clean_env() -> dict[str, str]:
    """The process environment without anything that points at a checkout or at another interpreter's packages."""
    drop = {"LATTICE_ROOT", "PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"}
    return {key: value for key, value in os.environ.items() if key not in drop}


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess:
    """The command with this interpreter, its output decoded as UTF-8 and its standard error kept apart."""
    return subprocess.run([sys.executable, *command], cwd=cwd, env=clean_env(), text=True, encoding="utf-8", errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def git(folder: Path, *args: str) -> None:
    done = subprocess.run(["git", "-c", "user.name=fixture", "-c", "user.email=fixture@example.org", *args], cwd=folder,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert done.returncode == 0, done.stderr


def outside_a_checkout(folder: Path) -> bool:
    """True when neither the folder nor any directory above it holds a repository catalogue or a `.git`."""
    return not any((candidate / CATALOGUE_FILE).exists() or (candidate / ".git").exists() for candidate in (folder, *folder.parents))
