# SPDX-License-Identifier: MPL-2.0

"""The conformance runner's own checks (ECC-1b). Each test copies the corpus, breaks one thing in
the copy and runs the runner on it. Row IDs are the ECC-1b Validation Pack's."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.phase8_conformance import run_eligibility_cases  # noqa: E402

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
    assert totals["cases"] == 4 and totals["level1"] == 16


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
    _expect_refusal(corpus)
    _edit(corpus / "cases" / f"{E1}.ttl", "elg:NoWildcard", "elg:MultiDimensionWildcard")
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert totals["refusals"] == 1 and totals["refusal_laws_not_compared"] == 1


def test_ecc1a_01_a_reason_the_sparql_reading_gives_passes(corpus: Path) -> None:
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:decisionValue elg:Undetermined .", "elg:decisionValue elg:Undetermined ;\n    elg:undeterminedReason elg:MissingCandidate .")
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert totals["level2"] == 1 and totals["level2_not_compared"] == 1  # SPARQL compares, SHACL gives none


def test_ecc1a_02_a_wrong_reason_fails_at_level_2(corpus: Path) -> None:
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:decisionValue elg:Undetermined .", "elg:decisionValue elg:Undetermined ;\n    elg:undeterminedReason elg:SeveralCandidates .")
    with pytest.raises(RuntimeError, match="level 2"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)
