# SPDX-License-Identifier: MPL-2.0

"""The conformance runner's own checks (ECC-1b), and the generated cases' (ECC-2). Each test copies the
corpus, breaks one thing in the copy and runs the runner or the generator's check on it. Row IDs are
the Validation Packs'."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rdflib import URIRef  # noqa: E402

from tools import conformance_cases  # noqa: E402
from tools.phase8_conformance import law_coverage, run_eligibility_cases  # noqa: E402

E1 = "eligibility-e1-undetermined"


@pytest.fixture
def corpus(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "test" / "conformance", tmp_path / "c")
    return tmp_path / "c"


@pytest.fixture
def hand_corpus(corpus: Path) -> Path:
    """The corpus without the generated cases, which the runner's tests do not need: each breaks one
    thing in a hand case, and the whole corpus runs once in the task's first command."""
    for path in [*corpus.glob("cases/eligibility-g*.ttl"), *corpus.glob("expected/eligibility-g*.ttl")]:
        path.unlink()
    manifest = (corpus / "manifest.ttl").read_text(encoding="utf-8")
    begin, end = manifest.index(conformance_cases.BEGIN), manifest.index(conformance_cases.END) + len(conformance_cases.END)
    (corpus / "manifest.ttl").write_text(manifest[:begin] + manifest[end:], encoding="utf-8")
    return corpus


@pytest.fixture(scope="module")
def generated():
    """The cases as the sweeps, the plan module and the reference evaluator give them, as ``--check`` does."""
    return conformance_cases.generate(ROOT, compiled=False)


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_ecc1b_01_the_corpus_passes(hand_corpus: Path) -> None:
    corpus = hand_corpus
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert totals["cases"] >= 4 and totals["level1"] >= 16


def test_ecc1b_02_a_wrong_expectation_fails(hand_corpus: Path) -> None:
    corpus = hand_corpus
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:Undetermined", "elg:Permitted")
    with pytest.raises(RuntimeError, match="level 1"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def test_ecc1b_03_a_manifest_breaking_the_shapes_is_refused(hand_corpus: Path) -> None:
    corpus = hand_corpus
    _edit(corpus / "manifest.ttl", f'ecc:caseFile "cases/{E1}.ttl" ;', f'ecc:caseFile "cases/{E1}.ttl" ; ecc:surfaceContractFile "x.ttl" ;')
    with pytest.raises(RuntimeError, match="breaks the corpus shapes"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def _expect_refusal(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", f'ecc:expectedFile "expected/{E1}.ttl"', "ecc:expectsRefusal elg:L13")


def test_ecc1b_04_an_expected_refusal_that_does_not_happen_fails(hand_corpus: Path) -> None:
    corpus = hand_corpus
    _expect_refusal(corpus)
    with pytest.raises(RuntimeError, match="expected a refusal"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def test_ecc1b_05_an_expected_refusal_that_happens_passes(hand_corpus: Path) -> None:
    corpus = hand_corpus
    before = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    _expect_refusal(corpus)
    _edit(corpus / "cases" / f"{E1}.ttl", "elg:NoWildcard", "elg:MultiDimensionWildcard")
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert totals["refusals"] == before["refusals"] + 1 and totals["refusal_laws_not_compared"] == before["refusal_laws_not_compared"] + 1


def test_ecc1a_01_a_reason_the_sparql_reading_gives_passes(hand_corpus: Path) -> None:
    corpus = hand_corpus
    before = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:decisionValue elg:Undetermined .", "elg:decisionValue elg:Undetermined ;\n    elg:undeterminedReason elg:MissingCandidate .")
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    # SPARQL compares, SHACL gives none
    assert totals["level2"] == before["level2"] + 1 and totals["level2_not_compared"] == before["level2_not_compared"] + 1


def test_ecc1a_02_a_wrong_reason_fails_at_level_2(hand_corpus: Path) -> None:
    corpus = hand_corpus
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
    _edit(corpus / "manifest.ttl", "ecc:tests elg:L24, elg:L25 ;", "ecc:tests elg:L24, elg:L25, elg:L16 ;")
    awaiting = {URIRef("https://www.nebularis.org/neuro-semantic/lattice/eligibility#L16"): "ECC-3c"}
    assert any("no longer awaits ECC-3c" in f for f in law_coverage(corpus / "manifest.ttl", awaiting=awaiting))


def test_ecc1d_06_a_refusal_under_no_law_of_the_layer_fails(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", "ecc:expectsRefusal elg:L19", "ecc:expectsRefusal elg:L99")
    assert any("no law of Eligibility" in f for f in law_coverage(corpus / "manifest.ttl"))


G1 = "eligibility-g1-chain-hierarchical-req-c0-exc-c2"
G3 = "eligibility-g3-subset-exact-tested-closed-reference-closed"


def test_ecc2_01_the_committed_cases_are_the_generated_ones(corpus: Path, generated) -> None:
    files, block, counts, disagreements = generated
    assert conformance_cases.differences(corpus, files, block) == []
    assert (counts, disagreements) == ({1: 28, 2: 27, 3: 48}, [])


def test_ecc2_02_a_changed_generated_file_is_found(corpus: Path, generated) -> None:
    _edit(corpus / "expected" / f"{G1}.ttl", "elg:Denied", "elg:Permitted")
    assert conformance_cases.differences(corpus, *generated[:2]) == [f"expected/{G1}.ttl differs from the generated case"]


def test_ecc2_03_a_missing_or_a_stray_generated_file_is_found(corpus: Path, generated) -> None:
    (corpus / "cases" / f"{G1}.ttl").rename(corpus / "cases" / "eligibility-g1-by-hand.ttl")
    assert conformance_cases.differences(corpus, *generated[:2]) == [
        f"cases/{G1}.ttl is missing",
        "cases/eligibility-g1-by-hand.ttl is named as a generated case and the generator gives none of that name",
    ]


def test_ecc2_04_a_changed_manifest_block_is_found_and_written_again(corpus: Path, generated) -> None:
    before = (corpus / "manifest.ttl").read_text(encoding="utf-8")
    _edit(corpus / "manifest.ttl", f'ecc:tests elg:L9, elg:L10, elg:L11 ;\n    ecc:caseFile "cases/{G1}.ttl"', f'ecc:tests elg:L9 ;\n    ecc:caseFile "cases/{G1}.ttl"')
    assert conformance_cases.differences(corpus, *generated[:2]) == ["manifest.ttl's block of generated cases differs from the generated one"]
    conformance_cases.write(corpus, *generated[:2])
    assert (corpus / "manifest.ttl").read_text(encoding="utf-8") == before  # the hand cases above the block are untouched


@pytest.mark.parametrize("seed", ["1", "2"])
def test_ecc2_05_generation_does_not_depend_on_the_hash_seed(seed: str) -> None:
    # PRI-58: a set's order moves with the seed, so two seeds giving the committed bytes is the repeat and the permutation
    run = subprocess.run(
        [sys.executable, "-m", "tools.conformance_cases", "--check"], cwd=ROOT, env={**os.environ, "PYTHONHASHSEED": seed},
        capture_output=True, text=True, encoding="utf-8",
    )
    assert run.returncode == 0, run.stdout + run.stderr


def test_ecc2_06_no_input_holds_a_decision_value_and_no_expected_file_a_reason(generated) -> None:
    files = generated[0]
    assert len(files) == 2 * 103
    for relative, text in files.items():
        assert ("elg:decisionValue" in text) == relative.startswith("expected/"), relative
        assert "undeterminedReason" not in text, relative  # level 1 only, reasons wait on ECC-4


def _one_generated_case(hand_corpus: Path, name: str) -> None:
    """Add one generated case back to the hand corpus, its two files and its manifest entry."""
    manifest = (ROOT / "test" / "conformance" / "manifest.ttl").read_text(encoding="utf-8")
    entry = re.search(rf"ex:{name} a ecc:ConformanceCase ;.*?\.ttl\" \.\n", manifest, re.DOTALL).group(0)
    for folder in ("cases", "expected"):
        shutil.copy(ROOT / "test" / "conformance" / folder / f"{name}.ttl", hand_corpus / folder / f"{name}.ttl")
    with (hand_corpus / "manifest.ttl").open("a", encoding="utf-8") as out:
        out.write(entry)


def test_ecc2_07_a_bound_subject_is_compared_through_its_decision_node(hand_corpus: Path) -> None:
    before = run_eligibility_cases(hand_corpus / "manifest.ttl", hand_corpus)
    _one_generated_case(hand_corpus, G3)
    totals = run_eligibility_cases(hand_corpus / "manifest.ttl", hand_corpus)
    assert totals["level1"] == before["level1"] + 2 * 5  # five subjects, by SPARQL and by SHACL
    _edit(hand_corpus / "expected" / f"{G3}.ttl", "ex:d-s-in elg:decisionValue elg:Permitted", "ex:d-s-in elg:decisionValue elg:Denied")
    with pytest.raises(RuntimeError, match=f"{G3}.*level 1"):
        run_eligibility_cases(hand_corpus / "manifest.ttl", hand_corpus)


def test_ecc2_08_an_input_two_readings_disagree_on_is_no_case_and_is_listed(monkeypatch) -> None:
    # the seeded fault: a reference evaluator that permits everything disagrees with the plan module's table
    monkeypatch.setattr(conformance_cases, "decide_concept_match", lambda *args, **kwargs: conformance_cases.PERMITTED)
    files, _, counts, disagreements = conformance_cases.generate(ROOT, compiled=False)
    assert counts[1] < 28 and counts[3] == 48
    assert any(line.startswith("concept matching, g1-chain-hierarchical-req-c0-exc-c2, d-c2: ") for line in disagreements)
    assert f"cases/{G1}.ttl" not in files
