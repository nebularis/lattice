<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1a, reasons, the resolution context and Vocabulary's laws

**Slice:** ECC-1a
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 2 and 3

## Invariant

A reason for an Undetermined decision is a term of the layer that defines the decision, so a consumer that never compiles reads it without MORK. `elg:UndeterminedReason` holds eight reasons and Quantification's `qnt:NoBoundInUnit`, MORK states that each is an `exe:Diagnostic` and deprecates its own nine copies, and the compilers emit the Eligibility reasons, `exe:RefusedOperation` alone staying MORK's. A reason appears only on an Undetermined decision. The resolution time and scopes are Vocabulary's terms, and a case states them on its question. ADR-A85's resolution rules are Vocabulary's laws V1 to V6.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1A-01 | Given e1, whose question offers no candidate, when its expected decision states `elg:MissingCandidate`, then the runner compares the reason at level 2 and passes | L4 | the SPARQL reading gives the Eligibility reason | `test_ecc1a_01` passes with one level 2 comparison | positive |
| ECC1A-02 | Given e1 with an expected reason `elg:SeveralCandidates`, when the runner runs, then it fails at level 2 | L4 | a wrong reason is caught | `test_ecc1a_02` passes | negative |
| ECC1A-03 | Given the compilers' tests, when they run, then every diagnostic they declare is an `elg:UndeterminedReason` individual or `exe:RefusedOperation` | L3 | the closed set moved whole | `check:mork-compilers` passes | positive |
| ECC1A-04 | Given the reference evaluator's differential tests, when they run against the compiled readings, then they agree | L4 | no decision changes | `check:reference-eligibility` passes | positive |
| ECC1A-05 | Given every extracted document, when the literate check and the OWL profile check run, then they agree with their READMEs and nothing new is out of profile | L0 | nothing is hand-edited | the pre-commit hook and `check:owl-profile` pass | positive |
| ECC1A-06 | Given the studio's contract, when its tests run, then they pass | L3 | the studio reads the diagnostic by local name, unchanged | `tools/test_config_studio_contract.py` passes | positive |

## One command

```bash
mise run check:conformance-corpus && mise run check:mork-compilers && mise run check:mork && mise run check:vocabulary && mise run check:reference-eligibility && mise run check:python-root && mise run check:owl-profile
```

## Artefacts to inspect

- the reasons and the two shapes in `ontology/eligibility/README.md`, and the extracted `spec`, `vocab` and `shapes`
- `voc:resolutionTime`, `voc:resolutionScope` and laws V1 to V6 in `ontology/vocabulary/README.md`
- the deprecations and the subclass axiom in `ontology/mork/README.md`, extracted to `spec/Executable.ttl`
- `tools/mork_compilers/src/mork_compilers/sparql_backend.py` and `shacl_backend.py`, and `_reasons` and `_context` in `tools/phase8_conformance.py`

## Deliberate non-coverage

- No corpus case states a reason, since a case states one only once two readings agree (ECC-4), and the order of reasons waits on ECC-Q14. `elg:undeterminedReason` is not functional until that answer.
- No corpus case states a resolution time, so the runner's `_context` is exercised first by ECC-3e.
- Cases for Vocabulary's laws V1 to V6 are ECC-3e.
- Versions are not moved. They move at the merge into `main`.

## Handoff

Built 2026-12-06 and ready for the maintainer to commit. Checks run on macOS on this branch.

| Check | Result |
|---|---|
| `check:conformance-corpus` | 16 level 1 comparisons held, then 7 passed |
| `check:mork-compilers` | 195 passed, 39 subtests |
| `check:mork` | 506 passed |
| `check:vocabulary` | 17 passed |
| `check:reference-eligibility` | 81 passed |
| `check:python-root` | 356 tests OK |
| `check:formal-freshness` | 3 artefacts consistent, and it expects no law coverage for Vocabulary |
| `check:owl-profile` | 5 passed, nothing new |
| `check:import-guard` | 0 violations |
| `check:ontology-catalog` | 1327 passed |
| `tools/test_config_studio_contract.py` | 50 passed |
| the pre-commit hook over the staged change | all checks ok |

Not run: `check:frontend`, since no file under `apps/` changed, and the full `mise run check`.

## Results

Filled at verification.
