# SPDX-License-Identifier: MPL-2.0
"""The layer interactions record against the tree (OD-DOC4, STD-326): its import table states what the catalogue states, and every file it links exists."""

from __future__ import annotations

import re

import lattice_repo_catalogue

CATALOGUE = lattice_repo_catalogue.load()
RECORD = CATALOGUE.root / CATALOGUE.area("architecture") / "layer-interactions.md"
TEXT = RECORD.read_text(encoding="utf-8")


def test_the_import_table_agrees_with_the_catalogue() -> None:
    rows = re.findall(r"^\| ([a-z-]+) \| (substrate|standalone) \| ([a-z, -]*)\|$", TEXT, re.M)
    stated = {name: (kind, sorted(filter(None, (part.strip() for part in imports.split(","))))) for name, kind, imports in rows}
    listed = {name: (module.kind, sorted(module.imports)) for name, module in CATALOGUE.modules.items() if module.kind == "substrate" or name in stated}
    assert stated == listed


def test_every_linked_file_exists() -> None:
    links = {link.split("#")[0] for link in re.findall(r"\]\(([^)]+)\)", TEXT) if not link.startswith(("http", "#"))}
    assert links and not [link for link in sorted(links) if not (RECORD.parent / link).exists()]
