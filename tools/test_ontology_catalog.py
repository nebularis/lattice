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


# OD-RC6: every input from the repository catalogue ---------------------------------------------------------------------

FENCE = "```"
SKOS = "http://www.w3.org/2004/02/skos/core"


def catalogued(root: Path, modules: tuple[str, ...], conventions: str = "", extends: str = "") -> Path:
    """Gives a tree a repository catalogue of its own that lists the modules, each with a README entry."""
    (root / "repository-catalogue.md").write_text(
        f'{FENCE}toml repository-catalogue\n[conventions]\nroles = ["spec"]\n[conventions.kinds]\nown = "a module"\n'
        f'[conventions.licences]\ndata = "Apache-2.0"\ndocuments = "CC-BY-4.0"\n{conventions}\n'
        f"[catalogue]\nschema = 1\nmodules = {list(modules)!r}\n{extends}\n{FENCE}\n".replace("'", '"'), encoding="utf-8")
    for module in modules:
        (root / "ontology" / module / "README.md").write_text(f'{FENCE}toml repository-catalogue\n[module]\nkind = "own"\nroles = ["spec"]\n{FENCE}\n', encoding="utf-8")
    return root


def root_catalog(root: Path) -> str:
    return (root / "ontology/catalog-v001.xml").read_text(encoding="utf-8")


def test_rc6_01_the_documents_are_those_of_the_listed_modules_and_a_stray_one_is_a_problem(tree: Path) -> None:
    before = root_catalog(tree)
    catalogued(tree, ("a", "b"))
    write(tree)
    assert root_catalog(tree) == before.replace("MPL-2.0", "Apache-2.0").replace("".join(
        line + "\n" for line in before.splitlines() if "External imports" in line or "www.w3.org" in line or "w3id.org" in line), "")
    assert check(tree) == []
    (tree / "ontology/loose.ttl").write_text(ontology("https://example.org/loose"), encoding="utf-8")
    write(tree)
    assert "loose" not in root_catalog(tree)
    assert check(tree) == ["ontology/loose.ttl: declares an ontology and is in no module that repository-catalogue.md lists, so it has no catalog entry"]


def test_rc6_02_an_ontology_held_outside_is_named_by_the_catalogue(tree: Path) -> None:
    (tree / "ontology/b/spec/b.ttl").write_text(ontology("https://example.org/b", (SKOS,)), encoding="utf-8")
    catalogued(tree, ("a", "b"))
    write(tree)
    assert check(tree) == [f"ontology/b/spec/b.ttl: imports {SKOS}, which no document under ontology/ declares"]
    catalogued(tree, ("a", "b"), f'[conventions.external-ontologies]\n"{SKOS}" = "https://example.org/skos.rdf"')
    write(tree)
    assert f'<uri name="{SKOS}" uri="https://example.org/skos.rdf"/>' in root_catalog(tree) and check(tree) == []


UP = "https://example.org/up"
REGISTER = (
    "| Name | Version | Tag | Version IRI | Files |\n|---|---|---|---|---|\n"
    f"| up | 1.0.0 | up-v1.0.0 | <{UP}/1.0.0> | [up-spec-v1.0.0.ttl](https://example.org/raw/up-v1.0.0/ontology/up/spec/up.ttl) · [shapes](https://example.org/raw/up-v1.0.0/x.ttl) |\n"
    f"| up | 1.10.0 | up-v1.10.0 | <{UP}/1.10.0> | [up-spec-v1.10.0.ttl](https://example.org/raw/up-v1.10.0/ontology/up/spec/up.ttl) |\n"
    f"| up | 1.9.0 | up-v1.9.0 | <{UP}/1.9.0> | [up-spec-v1.9.0.ttl](https://example.org/raw/up-v1.9.0/ontology/up/spec/up.ttl) |\n"
)


@pytest.fixture()
def extending(tmp_path: Path) -> Path:
    """A project whose module a imports a released version of an ontology of the catalogue it extends, beside that tree."""
    up, down = tmp_path / "up", tmp_path / "down"
    for root in (up, down):
        root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    (up / "ontology/up/spec").mkdir(parents=True)
    (up / "ontology/up/spec/up.ttl").write_text(ontology(UP).replace("1.0.0", "1.10.0"), encoding="utf-8")
    (up / "releases.md").write_text(REGISTER, encoding="utf-8")
    catalogued(up, ("up",), f'[conventions.register]\npath = "releases.md"\nraw = "https://example.org/raw/{{tag}}/{{path}}"\n[conventions.external-ontologies]\n"{SKOS}" = "https://example.org/skos.rdf"')
    write(up)
    (down / "ontology/a/spec").mkdir(parents=True)
    (down / "ontology/a/spec/a.ttl").write_text(ontology("https://example.org/a", (f"{UP}/1.9.0", UP, SKOS)), encoding="utf-8")
    return catalogued(down, ("a",), extends='[catalogue.extends]\nup = "../up"')


def test_rc6_03_an_extended_catalogues_ontologies_go_to_their_release_tags(extending: Path) -> None:
    write(extending)
    text = root_catalog(extending)
    for version in ("1.0.0", "1.9.0", "1.10.0"):
        assert f'<uri name="{UP}/{version}" uri="https://example.org/raw/up-v{version}/ontology/up/spec/up.ttl"/>' in text
    assert f'<uri name="{UP}" uri="https://example.org/raw/up-v1.10.0/ontology/up/spec/up.ttl"/>' in text, "the ontology's own IRI is its latest release"
    assert f'<uri name="{SKOS}" uri="https://example.org/skos.rdf"/>' in text, "what the extended catalogue holds outside is carried"
    assert "../up" not in text and str(extending.parent) not in text, "the committed catalog names no path of this machine"
    assert check(extending) == []
    (extending / "ontology/a/spec/a.ttl").write_text(ontology("https://example.org/a", (f"{UP}/2.0.0",)), encoding="utf-8")
    write(extending)
    assert check(extending) == [f"ontology/a/spec/a.ttl: imports {UP}/2.0.0, which no document under ontology/ declares"]


def test_rc6_04_next_catalog_chains_to_the_extended_trees_own_catalog(extending: Path) -> None:
    (extending / "ontology/a/spec/a.ttl").write_text(ontology("https://example.org/a", (f"{UP}/1.10.0",)), encoding="utf-8")
    catalogued(extending, ("a",), '[conventions.xml-catalog]\nextended = "next-catalog"', '[catalogue.extends]\nup = "../up"')
    write(extending)
    text = root_catalog(extending)
    assert '<nextCatalog catalog="../../up/ontology/catalog-v001.xml"/>' in text and "example.org/raw" not in text
    assert check(extending) == []
    graph = closure(Catalog(extending / "ontology/catalog-v001.xml"), "https://example.org/a")
    assert (EX_UP, RDF.type, OWL.Ontology) in graph, "the closure follows the chain into the extended tree"


EX_UP = Namespace(UP)[""]


def test_rc6_05_writing_without_the_extended_tree_ends_in_one_line(extending: Path, capsys: pytest.CaptureFixture[str]) -> None:
    catalogued(extending, ("a",), extends='[catalogue.extends]\nup = "../absent"')
    for command in ("write", "check"):
        assert ontology_catalog.main(["--root", str(extending), command]) == 1
        err = capsys.readouterr().err
        assert err.startswith("CATALOGUE the extended catalogue 'up' is not at ") and err.count("\n") == 1


def test_rc6_06_lattices_catalog_names_what_the_tool_named() -> None:
    """The five ontologies held outside moved from a constant in the tool to LATTICE's catalogue, and the catalog did not change."""
    assert len(ontology_catalog.catalogue_of(ROOT).external_ontologies) == 5
    assert expected_files(ROOT)["ontology/catalog-v001.xml"] == ROOT_CATALOG.read_text(encoding="utf-8")
