# SPDX-License-Identifier: MPL-2.0

"""Tests for ``tools/ontology_catalog.py`` (ADR-A88)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from rdflib import Namespace
from rdflib.namespace import OWL, RDF

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ontology_catalog  # noqa: E402
from ontology_catalog import Catalog, CatalogError, check, closure, expected_files, scan, write  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ROOT_CATALOG = ROOT / "ontology" / "catalog-v001.xml"
LATTICE = "https://www.nebularis.org/neuro-semantic/lattice/"


def version_iri(relative: str) -> str:
    """The version IRI a repository document declares, read from the tree so
    the tests do not pin a version number."""
    document = next(d for d in scan(ROOT).documents if d.path == relative)
    return document.names[1]


def ontology(iri: str, imports: tuple[str, ...] = (), body: str = "") -> str:
    clauses = "".join(f" ; owl:imports <{target}>" for target in imports)
    return (
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        f"<{iri}> a owl:Ontology ; owl:versionIRI <{iri}/1.0.0>{clauses} .\n{body}"
    )


@pytest.fixture()
def tree(tmp_path: Path) -> Path:
    """Two published documents, a importing b, in a git repository, since the
    tool reads only files git tracks or would track."""
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "ontology/a/spec").mkdir(parents=True)
    (tmp_path / "ontology/b/spec").mkdir(parents=True)
    (tmp_path / "ontology/a/spec/a.ttl").write_text(ontology("https://example.org/a", ("https://example.org/b/1.0.0",)))
    (tmp_path / "ontology/b/spec/b.ttl").write_text(
        ontology("https://example.org/b", body="<https://example.org/b#Term> a owl:Class .\n")
    )
    write(tmp_path)
    return tmp_path


def test_repository_catalog_is_consistent() -> None:
    problems = check(ROOT)
    assert problems == []


def test_fixture_tree_is_consistent_and_its_closure_loads(tree: Path) -> None:
    assert check(tree) == []
    graph = closure(Catalog(tree / "ontology/a/spec/catalog-v001.xml"), "https://example.org/a/1.0.0")
    assert (Namespace("https://example.org/b#").Term, RDF.type, OWL.Class) in graph


def test_removed_entry_is_reported(tree: Path) -> None:
    catalog = tree / "ontology/catalog-v001.xml"
    text = catalog.read_text()
    catalog.write_text("\n".join(line for line in text.splitlines() if "b/1.0.0" not in line) + "\n")
    problems = check(tree)
    assert any("differs from a fresh generation" in p for p in problems)
    with pytest.raises(CatalogError):
        closure(Catalog(catalog), "https://example.org/a/1.0.0")


def test_entry_pointing_at_the_wrong_file_is_reported(tree: Path) -> None:
    catalog = tree / "ontology/catalog-v001.xml"
    catalog.write_text(catalog.read_text().replace('uri="b/spec/b.ttl"', 'uri="a/spec/a.ttl"'))
    problems = check(tree)
    assert any("which does not declare it" in p for p in problems)


def test_hand_edited_stub_is_reported_as_drift(tree: Path) -> None:
    stub = tree / "ontology/a/spec/catalog-v001.xml"
    stub.write_text(stub.read_text().replace("../../catalog-v001.xml", "../catalog-v001.xml"))
    problems = check(tree)
    assert problems == ["ontology/a/spec/catalog-v001.xml: differs from a fresh generation, run: python tools/ontology_catalog.py write"]


def test_unresolved_import_is_reported(tree: Path) -> None:
    (tree / "ontology/a/spec/a.ttl").write_text(ontology("https://example.org/a", ("https://example.org/missing",)))
    write(tree)
    problems = check(tree)
    assert problems == ["ontology/a/spec/a.ttl: imports https://example.org/missing, which no document under ontology/ declares"]


def test_iri_declared_twice_is_refused(tree: Path) -> None:
    (tree / "ontology/b/spec/copy.ttl").write_text(ontology("https://example.org/b"))
    with pytest.raises(CatalogError):
        scan(tree).declared()


def test_ignored_build_output_is_not_catalogued(tree: Path) -> None:
    (tree / ".gitignore").write_text("**/execution/*\n")
    (tree / "ontology/b/execution").mkdir()
    (tree / "ontology/b/execution/generated.ttl").write_text(ontology("https://example.org/generated", ("https://example.org/gone",)))
    assert check(tree) == []
    assert "generated" not in (tree / "ontology/catalog-v001.xml").read_text()


def test_generation_is_deterministic() -> None:
    assert expected_files(ROOT) == expected_files(ROOT)


def test_behaviour_closure_reaches_every_layer_below_it() -> None:
    """ADR-A01 as its 2026-10-01 addendum amends it: Behaviour sits below Instrument."""
    graph = closure(Catalog(ROOT_CATALOG), version_iri("ontology/behaviour/spec/behaviour.ttl"))
    subjects = {str(s) for s in graph.subjects()}
    for layer in ("foundation", "vocabulary", "quantification", "party", "eligibility", "behaviour"):
        assert any(s.startswith(f"{LATTICE}{layer}#") for s in subjects), layer
    assert not any(s.startswith(f"{LATTICE}instrument#") for s in subjects)


def test_applied_ontology_chains_to_lattice_catalog(tmp_path: Path) -> None:
    eligibility = version_iri("ontology/eligibility/spec/eligibility.ttl")
    (tmp_path / "applied.ttl").write_text(ontology("https://example.org/applied", (eligibility,)))
    relative = Path(os.path.relpath(ROOT_CATALOG, tmp_path)).as_posix()
    (tmp_path / "catalog-v001.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">\n'
        '    <uri name="https://example.org/applied/1.0.0" uri="applied.ttl"/>\n'
        f'    <nextCatalog catalog="{relative}"/>\n'
        "</catalog>\n"
    )
    graph = closure(Catalog(tmp_path / "catalog-v001.xml"), "https://example.org/applied/1.0.0")
    assert (Namespace(f"{LATTICE}eligibility#").Condition, RDF.type, OWL.Class) in graph


# ---- OD-RC4e: the root from the catalogue reader ---------------------------------------------------------------

OWN_CATALOGUE = '```toml repository-catalogue\n[conventions.licences]\ndata = "Apache-2.0"\ndocuments = "CC-BY-4.0"\n```\n'


def test_rc4e_the_default_root_is_the_one_the_reader_finds(tree: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tree / "repository-catalogue.md").write_text(OWN_CATALOGUE, encoding="utf-8")
    monkeypatch.delenv("LATTICE_ROOT", raising=False)
    monkeypatch.chdir(tree / "ontology/a")
    assert ontology_catalog.main(["write"]) == 0
    assert "SPDX-License-Identifier: Apache-2.0" in (tree / "ontology/catalog-v001.xml").read_text(encoding="utf-8")
    assert ontology_catalog.main(["check"]) == 0


def test_rc4e_a_root_with_no_licence_ends_in_one_line(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tree / "repository-catalogue.md").write_text("```toml repository-catalogue\n[catalogue]\nschema = 1\n```\n", encoding="utf-8")
    for command in ("write", "check"):
        assert ontology_catalog.main(["--root", str(tree), command]) == 1
        err = capsys.readouterr().err
        assert err.startswith("CATALOGUE no data licence: state it under [conventions.licences] in ") and err.count("\n") == 1
