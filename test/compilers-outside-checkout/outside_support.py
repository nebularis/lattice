# SPDX-License-Identifier: MPL-2.0
"""Helpers of the compilers-outside-checkout suite: a virtual environment, a clean process environment, a command run and the staging of files."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

CATALOGUE_FILE = "repository-catalogue.md"


@dataclass(frozen=True)
class Env:
    """A virtual environment, and the command that runs a program of its scripts folder."""

    home: Path

    @property
    def bin(self) -> Path:
        return self.home / ("Scripts" if os.name == "nt" else "bin")

    @property
    def python(self) -> Path:
        return self.bin / ("python.exe" if os.name == "nt" else "python")

    def script(self, name: str) -> str:
        return str(self.bin / (name + (".exe" if os.name == "nt" else "")))


def clean_env() -> dict[str, str]:
    """The process environment without anything that points at a checkout or at another interpreter's packages."""
    drop = {"LATTICE_ROOT", "PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "PYTHONSTARTUP"}
    return {key: value for key, value in os.environ.items() if key not in drop}


def run(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """The command, its output decoded as UTF-8 and its standard error kept apart."""
    return subprocess.run(command, cwd=cwd, env=env if env is not None else clean_env(), text=True, encoding="utf-8",
                          errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def outside_a_checkout(folder: Path) -> bool:
    """True when neither the folder nor any directory above it holds the repository catalogue or a `.git`."""
    return not any((candidate / CATALOGUE_FILE).exists() or (candidate / ".git").exists() for candidate in (folder, *folder.parents))


def make_env(folder: Path, cwd: Path, packages: list[str]) -> Env:
    """A clean virtual environment of this interpreter's version, with the packages installed from paths of the exported tree."""
    env = Env(folder)
    made = run([sys.executable, "-m", "venv", str(folder)], cwd)
    assert made.returncode == 0, made.stderr
    installed = run([str(env.python), "-m", "pip", "install", "--disable-pip-version-check", "-q", *packages], cwd)
    assert installed.returncode == 0, f"pip install {packages} failed\n{installed.stdout}\n{installed.stderr}"
    return env


def stage(tree: Path, folder: Path, files: dict[str, str]) -> None:
    """Copy each file of the exported tree (the key) to `folder` under the name given (the value)."""
    for source, target in files.items():
        destination = folder / target
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tree / source, destination)
