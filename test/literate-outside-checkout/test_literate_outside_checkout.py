# SPDX-License-Identifier: MPL-2.0
"""LATTICE's literate and versioning tools, run from the exported tree of a commit over an invented project that is not LATTICE (slice OD-RC4b).

The project, under `project/`, holds a catalogue of its own with one module in the layout of ADR-A126, and states its own
licences and link template. An assertion that a later slice turns green is a strict expected failure naming its debt row,
so a fix that makes it pass fails the run until the expectation is removed. A last test holds LATTICE's own output to the
byte, from the same tree. Nothing here is skipped."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

from literate_support import git, run

pytestmark = pytest.mark.literate_outside_checkout

README = "ontology/widget/README.md"
SPEC = "ontology/widget/spec/widget.ttl"
CATALOG = "ontology/catalog-v001.xml"
REGISTER = "ontology-releases.md"
KEYS_REFUSED = "until OD-RC4d's addendum, the catalogue reader refuses the project's [conventions.licences] and [conventions.links]"


def extract(tree: Path, project: Path, readme: str = README):  # type: ignore[no-untyped-def]
    return run([str(tree / "tools" / "literate_extract.py"), readme, "--layer", "widget", "--root", "."], project)


def ok(done) -> None:  # type: ignore[no-untyped-def]
    assert done.returncode == 0, f"exit {done.returncode}\n{done.stdout}\n{done.stderr}"


# LATTICE's own output -------------------------------------------------------------------------------------------------

def test_every_literate_module_of_lattice_extracts_unchanged_from_the_tree(tree: Path, checkout: Path) -> None:
    sys.path.insert(0, str(checkout / "tools"))
    import lattice_repo_catalogue
    drifted = []
    for name, module in lattice_repo_catalogue.load(tree).modules.items():
        if not module.extract:
            continue
        readme = (module.path / "README.md").as_posix()
        extra = ["--proofs-root", "tools/proofs", "--reference-root", "tools/reference"] if "isabelle-spec" in (tree / readme).read_text(encoding="utf-8") else []
        done = run([str(tree / "tools" / "literate_extract.py"), readme, "--layer", name, "--root", ".", *extra, "--check"], tree)
        if done.returncode:
            drifted.append(f"{name}: exit {done.returncode}\n{done.stdout}{done.stderr}")
    assert not drifted, "\n".join(drifted)


# The project's licences and links (TD-275) ----------------------------------------------------------------------------

@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "TD-275. literate_extract.py writes SPDX_TTL, MPL-2.0, at the head of every extracted .ttl, whatever licence the project states"))
def test_extracted_files_carry_the_projects_data_licence(tree: Path, project: Path) -> None:
    ok(extract(tree, project))
    assert (project / SPEC).read_text(encoding="utf-8").startswith("# SPDX-License-Identifier: Apache-2.0\n")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "TD-275. literate_grammar.py's _absolute writes a relative link under REPOSITORY_BLOB, LATTICE's repository, and not under the "
    "project's [conventions.links] template"))
def test_a_relative_link_is_published_under_the_projects_template(tree: Path, project: Path) -> None:
    ok(extract(tree, project))
    spec = (project / SPEC).read_text(encoding="utf-8")
    assert "https://example.org/widgets/blob/widget-v0.1.0/repository-catalogue.md" in spec
    assert "nebularis" not in spec


# The root passed through (TD-276) -------------------------------------------------------------------------------------

@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    f"TD-276. extract_bumped.py runs ontology_catalog.py write with no root, so the catalog is written to the tool's own tree, and "
    f"ontology_releases.py writes LATTICE's register, with LATTICE's address and licence. TD-275 for the licence, and {KEYS_REFUSED}"))
def test_a_version_bump_writes_the_catalog_and_the_register_inside_the_projects_root(tree: Path, project: Path) -> None:
    ok(extract(tree, project))
    git(project, "add", "-A")
    git(project, "commit", "-qm", "extracted")
    before = {path: (tree / path).read_bytes() for path in (CATALOG, "docs/architecture/ontology-releases.md")}

    ok(run([str(tree / "tools" / "extract_bumped.py"), "--layer-target", "widget", "--increment", "patch"], project))

    assert "<https://example.org/ontologies/widget/0.1.1>" in (project / SPEC).read_text(encoding="utf-8")
    assert (project / CATALOG).is_file()
    registers = list(project.rglob(REGISTER))
    assert len(registers) == 1, registers
    assert "SPDX-License-Identifier: CC-BY-4.0" in registers[0].read_text(encoding="utf-8")
    named = [p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file() and ".git" not in p.parts
             and "nebularis" in p.read_text(encoding="utf-8", errors="replace")]
    assert not named, f"files of the project that name LATTICE's repository: {named}"
    assert {path: (tree / path).read_bytes() for path in before} == before, "the tool's own tree was written"


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "TD-276. ontology_catalog.py check fails on any root that lacks LATTICE's two KNOWN_DEFECTS, and TD-275 for the catalog's "
    f"MPL-2.0 header. Also {KEYS_REFUSED}"))
def test_the_catalog_check_passes_on_the_projects_root(tree: Path, project: Path) -> None:
    ok(extract(tree, project))
    catalog = str(tree / "tools" / "ontology_catalog.py")
    ok(run([catalog, "--root", ".", "write"], project))
    assert "SPDX-License-Identifier: Apache-2.0" in (project / CATALOG).read_text(encoding="utf-8")
    ok(run([catalog, "--root", ".", "check"], project))


# Authoring errors (TD-277) --------------------------------------------------------------------------------------------

SCAN = pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "TD-277. main() in literate_extract.py calls scan() outside its try, so the error ends in a traceback"))
PLAN = pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "TD-277. plan() raises outside main()'s try, and this error names no line"))

# Each case changes the project's README once: the text replaced, its replacement, and a piece of the line the message names.
BROKEN = [
    pytest.param('<!-- start: {"generated": "axiom-index"} -->\n', '<!-- start: {"generated": } -->\n', '{"generated": }',
                 marks=SCAN, id="a marker that does not parse"),
    pytest.param("| `wid:serial` | Datatype property | Domain `wid:Widget`. Range `xsd:string`. Functional. |\n\n<!-- end -->\n",
                 "| `wid:serial` | Datatype property | Domain `wid:Widget`. Range `xsd:string`. Functional. |\n\n",
                 '"axiom-index"', marks=SCAN, id="a region never closed"),
    pytest.param("## 13. Open Issues\n\nNone.\n", "## 13. Open Issues\n\n```turtle-example\nex:w a wid:Widget .\n", "```turtle-example",
                 marks=SCAN, id="a fence never closed"),
    pytest.param("### 6.6 Other Axioms\n\nNone.\n", '### 6.6 Other Axioms\n\n```turtle-spec\n# @output-file "spec/other.ttl"\nwid:Other a owl:Class .\n```\n',
                 "```turtle-spec", marks=PLAN, id="a block to a document section 2 does not name"),
    pytest.param("## 13. Open Issues\n", "## 13. Open Issues\n\n## 14. Appendix\n", "## 14. Appendix", id="a section not in the layout"),
]


@pytest.mark.parametrize("old, new, culprit", BROKEN)
def test_an_authoring_error_names_its_line_and_ends_in_no_traceback(tree: Path, project: Path, old: str, new: str, culprit: str) -> None:
    text = (project / README).read_text(encoding="utf-8")
    assert text.count(old) == 1, f"the case no longer matches the README: {old!r}"
    broken = text.replace(old, new)
    (project / README).write_text(broken, encoding="utf-8")
    line = next(number for number, content in enumerate(broken.splitlines(), 1) if culprit in content)

    done = extract(tree, project)

    assert done.returncode != 0, done.stdout
    assert "Traceback" not in done.stderr, done.stderr
    assert re.search(rf"\bline {line}\b", done.stderr), f"no 'line {line}' in:\n{done.stderr}"
