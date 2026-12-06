# SPDX-License-Identifier: MPL-2.0
"""The repository catalogue reader, for a script under `tools/` (ADR-A121 decisions 4 and 8).

The reader is the package `lattice-repo-catalogue`, under `packages/`. This module runs that package's source from the
tree this file is in as its own, so a tool run from a checkout or from a fetched tree reads with its own
tree's reader, whichever version an environment has installed, and needs no install to do so. The command line is the
package's.

    python tools/lattice_repo_catalogue.py check
"""

from __future__ import annotations

from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "packages" / "lattice-repo-catalogue" / "python" / "src" / "lattice_repo_catalogue.py"

# Run in this module's own namespace, so it holds the reader under whatever name it was loaded by, and as a script.
exec(compile(SOURCE.read_text(encoding="utf-8"), str(SOURCE), "exec"))
