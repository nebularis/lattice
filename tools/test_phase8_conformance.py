# SPDX-License-Identifier: MPL-2.0

"""The conformance runner's own checks (ECC-1b). Each test copies the corpus, breaks one thing in
the copy and runs the runner on it. Row IDs are the ECC-1b Validation Pack's."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest
from rdflib import URIRef

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.phase8_conformance import law_coverage, run_eligibility_cases  # noqa: E402

E1 = "eligibility-e1-undetermined"


@pytest.fixture
def corpus(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "test" / "conformance", tmp_path / "c")
    return tmp_path / "c"


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_ecc1b_01_the_corpus_passes(corpus: Path) -> None:
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert totals["cases"] >= 4 and totals["level1"] >= 16


def test_ecc1b_02_a_wrong_expectation_fails(corpus: Path) -> None:
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:Undetermined", "elg:Permitted")
    with pytest.raises(RuntimeError, match="level 1"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def test_ecc1b_03_a_manifest_breaking_the_shapes_is_refused(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", f'ecc:caseFile "cases/{E1}.ttl" ;', f'ecc:caseFile "cases/{E1}.ttl" ; ecc:surfaceContractFile "x.ttl" ;')
    with pytest.raises(RuntimeError, match="breaks the corpus shapes"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def _expect_refusal(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", f'ecc:expectedFile "expected/{E1}.ttl"', "ecc:expectsRefusal elg:L13")


def test_ecc1b_04_an_expected_refusal_that_does_not_happen_fails(corpus: Path) -> None:
    _expect_refusal(corpus)
    with pytest.raises(RuntimeError, match="expected a refusal"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def test_ecc1b_05_an_expected_refusal_that_happens_passes(corpus: Path) -> None:
    before = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    _expect_refusal(corpus)
    _edit(corpus / "cases" / f"{E1}.ttl", "elg:NoWildcard", "elg:MultiDimensionWildcard")
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert totals["refusals"] == before["refusals"] + 1 and totals["refusal_laws_not_compared"] == before["refusal_laws_not_compared"] + 1


def test_ecc1a_01_a_reason_the_sparql_reading_gives_passes(corpus: Path) -> None:
    before = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:decisionValue elg:Undetermined .", "elg:decisionValue elg:Undetermined ;\n    elg:undeterminedReason elg:MissingCandidate .")
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    # SPARQL compares, SHACL gives none
    assert totals["level2"] == before["level2"] + 1 and totals["level2_not_compared"] == before["level2_not_compared"] + 1


def test_ecc1a_02_a_wrong_reason_fails_at_level_2(corpus: Path) -> None:
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:decisionValue elg:Undetermined .", "elg:decisionValue elg:Undetermined ;\n    elg:undeterminedReason elg:SeveralCandidates .")
    with pytest.raises(RuntimeError, match="level 2"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def test_ecc1d_01_the_corpus_covers_every_semantic_law(corpus: Path) -> None:
    assert law_coverage(corpus / "manifest.ttl") == []


def test_ecc1d_02_a_case_expecting_decisions_that_names_no_law_fails(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", "ecc:tests elg:L24, elg:L25 ;", "")
    assert any("names no semantic law" in f for f in law_coverage(corpus / "manifest.ttl"))


def test_ecc1d_03_a_semantic_law_with_no_case_fails(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", "ecc:tests elg:L24, elg:L25 ;", "ecc:tests elg:L24 ;")
    assert law_coverage(corpus / "manifest.ttl") == ["https://www.nebularis.org/neuro-semantic/lattice/eligibility#L25 is a semantic law with no case"]


def test_ecc1d_04_a_case_expecting_decisions_that_names_a_static_constraint_fails(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", "ecc:tests elg:L24, elg:L25 ;", "ecc:tests elg:L24, elg:L25, elg:L13 ;")
    assert any("names a static constraint" in f for f in law_coverage(corpus / "manifest.ttl"))


def test_ecc1d_05_an_awaited_law_that_gains_a_case_fails(corpus: Path) -> None:
    # L24 has cases, so a list that still awaits it fails. The list is the test's own, since the laws the
    # runner awaits leave its list as their cases are written (L16 left with ECC-3c).
    awaiting = {URIRef("https://www.nebularis.org/neuro-semantic/lattice/eligibility#L24"): "ECC-X"}
    assert any("L24 now has a case, so it no longer awaits ECC-X" in f for f in law_coverage(corpus / "manifest.ttl", awaiting=awaiting))


def test_ecc1d_06_a_refusal_under_no_law_of_the_layer_fails(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", "ecc:expectsRefusal elg:L19", "ecc:expectsRefusal elg:L99")
    assert any("no law of Eligibility" in f for f in law_coverage(corpus / "manifest.ttl"))
