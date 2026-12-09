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

from rdflib import Graph  # noqa: E402

from tools import phase8_conformance  # noqa: E402
from tools.phase8_conformance import law_coverage, run_eligibility_cases  # noqa: E402

E1 = "eligibility-e1-undetermined"
E8 = "eligibility-e8-order-of-reasons"
EX = "https://example.org/lattice/test/conformance/"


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
    # e1 states its reason since ECC-4, so the copy first loses it
    stated = "elg:decisionValue elg:Undetermined ;\n    elg:undeterminedReason elg:MissingCandidate ."
    _edit(corpus / "expected" / f"{E1}.ttl", stated, "elg:decisionValue elg:Undetermined .")
    before = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:decisionValue elg:Undetermined .", stated)
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    # SPARQL compares, SHACL gives none, and since ECC-4 the reference evaluator compares too
    assert totals["level2_sparql"] == before["level2_sparql"] + 1 and totals["level2_not_compared"] == before["level2_not_compared"] + 1
    assert totals["level2"] == before["level2"] + 2 and totals["level2_reference"] == before["level2_reference"] + 1


def test_ecc1a_02_a_wrong_reason_fails_at_level_2(corpus: Path) -> None:
    _edit(corpus / "expected" / f"{E1}.ttl", "elg:undeterminedReason elg:MissingCandidate .", "elg:undeterminedReason elg:SeveralCandidates .")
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
    assert any("no longer awaits ECC-3c" in f for f in law_coverage(corpus / "manifest.ttl"))


def test_ecc1d_06_a_refusal_under_no_law_of_the_layer_fails(corpus: Path) -> None:
    _edit(corpus / "manifest.ttl", "ecc:expectsRefusal elg:L19", "ecc:expectsRefusal elg:L99")
    assert any("no law of Eligibility" in f for f in law_coverage(corpus / "manifest.ttl"))


# ECC-4, the reference evaluator as a second reading of a reason. Row IDs are the ECC-4 Validation Pack's.


def _only(corpus: Path, case_name: str) -> None:
    """Cut the copy's manifest down to one case, so a test that needs one case runs one."""
    manifest = corpus / "manifest.ttl"
    blocks = manifest.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n\n")
    kept = [block for block in blocks if "ecc:ConformanceCase" not in block or f'"cases/{case_name}.ttl"' in block]
    assert len(kept) < len(blocks) and any(case_name in block for block in kept)
    manifest.write_text("\n\n".join(kept), encoding="utf-8")


def test_ecc4_14_both_readings_compare_every_stated_reason(corpus: Path) -> None:
    totals = run_eligibility_cases(corpus / "manifest.ttl", corpus)
    stated = sum(path.read_text(encoding="utf-8").count("elg:undeterminedReason") for path in (corpus / "expected").glob("eligibility-*.ttl"))
    # every Undetermined decision of e1 to e10b, twelve, is compared by both. A later case may state a reason the
    # reference evaluator does not read, so its count is a lower bound
    assert stated >= 12 and totals["level2_sparql"] == stated and 12 <= totals["level2_reference"] <= stated
    assert totals["level2"] == totals["level2_sparql"] + totals["level2_reference"]
    assert totals["level2_not_compared"] == stated + (stated - totals["level2_reference"])


def test_ecc4_15_a_wrong_reason_fails_on_both_readings(corpus: Path) -> None:
    # the seeded wrong reason, the candidates put before the resolution of the scheme (case e8, ADR-A158 decision 11)
    _only(corpus, E8)
    _edit(corpus / "expected" / f"{E8}.ttl", "elg:undeterminedReason elg:NoApplicableBinding", "elg:undeterminedReason elg:MissingCandidate")
    with pytest.raises(RuntimeError) as failed:
        run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert "(_sparql_decisions) level 2" in str(failed.value) and "(reference) level 2" in str(failed.value)
    assert "(_shacl_decisions) level 2" not in str(failed.value)


def test_ecc4_16_a_reference_that_cannot_say_a_scheme_is_unresolved_fails_alone(corpus: Path, monkeypatch) -> None:
    # the reference evaluator as it stood before ECC-4, which the compiled SPARQL does not share
    real = phase8_conformance._reference_condition

    def blind(case, condition, context):
        read = real(case, condition, context)
        return read and {**read, "unresolved": False}

    monkeypatch.setattr(phase8_conformance, "_reference_condition", blind)
    _only(corpus, E8)
    with pytest.raises(RuntimeError) as failed:
        run_eligibility_cases(corpus / "manifest.ttl", corpus)
    assert "(reference) level 2" in str(failed.value) and "decision-e8-binding" in str(failed.value)
    assert "_sparql_decisions" not in str(failed.value)


def test_ecc4_17_a_reference_decision_that_is_not_undetermined_fails_level_2(corpus: Path, monkeypatch) -> None:
    monkeypatch.setattr(phase8_conformance.denotation, "decide_profile", lambda outcomes, operation: (phase8_conformance.denotation.PERMITTED, None))
    _only(corpus, E8)
    with pytest.raises(RuntimeError, match=r"\(reference\) level 2: .* got Permitted with None"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def test_ecc4_18_a_refusal_by_the_reference_fails_level_2(corpus: Path, monkeypatch) -> None:
    def refuse(outcomes, operation):
        raise phase8_conformance.denotation.Refused("L9", "seeded")

    monkeypatch.setattr(phase8_conformance.denotation, "decide_profile", refuse)
    _only(corpus, E8)
    with pytest.raises(RuntimeError, match="the reference evaluator refused the case"):
        run_eligibility_cases(corpus / "manifest.ttl", corpus)


def test_ecc4_19_what_the_reference_does_not_read_is_not_compared(corpus: Path) -> None:
    from rdflib import URIRef

    def outcomes(case_name: str, profile: str, edit=None) -> dict:
        path = corpus / "cases" / f"{case_name}.ttl"
        if edit:
            _edit(path, *edit)
        return phase8_conformance._reference_outcomes(Graph().parse(path), URIRef(EX + profile), None)

    assert outcomes("eligibility-e2-contained", "profile-e2") == {}  # an interval condition
    assert len(outcomes("eligibility-e4-any-sufficient", "profile-e4")) == 3
    # a decision with two questions for one condition is left out, and the others stay
    two = ("elg:hasQuestion ex:q-e4-c-tier ;", "elg:hasQuestion ex:q-e4-c-tier , ex:q-e4-a-tier ;")
    assert len(outcomes("eligibility-e4-any-sufficient", "profile-e4", two)) == 2
    # a contract with bindings and no resolution time cannot be read
    assert outcomes(E8, "profile-e8-binding") == {}
