# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""MSA-F19. The ``persistence`` command starts with its declared dependencies alone. ``pyshacl`` is in the ``test`` extra, and only the
``witness`` subcommand, an internal check that runs in a LATTICE checkout, needs it."""

from __future__ import annotations

import subprocess
import sys

import pytest

# A None entry in sys.modules makes `import pyshacl` raise ImportError, as on an install without the test extra.
WITHOUT_PYSHACL = "import sys; sys.modules['pyshacl'] = None; from persistence.cli import main; sys.exit(main(sys.argv[1:]))"


def _run(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", WITHOUT_PYSHACL, *arguments], capture_output=True, text=True, timeout=120)


@pytest.mark.parametrize("subcommand", ["compile", "instantiate", "export-recipes", "hygiene", "gaps"])
def test_msa_f19_t1_each_subcommand_but_witness_starts_without_pyshacl(subcommand):
    done = _run(subcommand, "--help")
    assert done.returncode == 0, done.stderr
    assert "usage: persistence " + subcommand in done.stdout


def test_msa_f19_t2_the_witness_subcommand_is_the_one_that_needs_pyshacl():
    """The negative of T1, so that T1 passing shows the import is deferred and not that the block does nothing."""
    done = _run("witness")
    assert done.returncode != 0
    assert "pyshacl" in done.stderr
