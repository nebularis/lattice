<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1d, the laws the cases rest on

**Slice:** ECC-1d
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decision 8

## Invariant

Every case that expects decisions names the semantic laws its outcomes rest on, and every semantic law of Eligibility has a case or a planned slice that writes one. Meaning the layer stated only in prose is now a law: L22 match by equality, L23 interval containment, L24 composition, L25 an absent candidate. Each states meaning the layer already had, so no outcome changes.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1D-01 | Given the corpus, when coverage is checked, then it finds nothing | L4 | coverage holds today | `test_ecc1d_01` passes | positive |
| ECC1D-02 | Given e1 with its `ecc:tests` removed, when checked, then it fails naming the case | L4 | a case expecting decisions names a law | `test_ecc1d_02` passes | negative |
| ECC1D-03 | Given e1 naming L24 only, when checked, then L25 is reported as a semantic law with no case | L4 | every law has a case | `test_ecc1d_03` passes | negative |
| ECC1D-04 | Given e1 naming L13 as well, when checked, then it fails as a static constraint on a case expecting decisions | L4 | only a refusal names a static constraint | `test_ecc1d_04` passes | negative |
| ECC1D-05 | Given e1 naming L16, which awaits ECC-3c, when checked, then it fails, so the list only shrinks | L4 | the awaited list stays true | `test_ecc1d_05` passes | negative |
| ECC1D-06 | Given e6 expecting a refusal under a law the layer does not declare, when checked, then it fails | L4 | a refusal names a law of the layer | `test_ecc1d_06` passes | negative |
| ECC1D-07 | Given the reference package, when the formal freshness check runs, then every new semantic law is named there, implemented or disclaimed | L0 | law coverage of the reference | `check:formal-freshness` passes | positive |

## One command

```bash
mise run check:conformance-corpus && mise run check:formal-freshness
```

## Artefacts to inspect

- L22 to L25 in section 6.6 of `ontology/eligibility/README.md`, and the law column of the decision table in 5.1
- `law_coverage` and `AWAITING_CASES` in `tools/phase8_conformance.py`
- `ecc:tests` on e1, e2 and e4 in `test/conformance/manifest.ttl`

## Deliberate non-coverage

- L15, L16 and L17 have no case until ECC-3c, and L18 until ECC-3d. The check names them and their slices.
- Static constraints are not required to have a refusal case. ECC-3f writes those.
- L22 to L25 have no Isabelle proof. L24 rests on the kernel's connectives, which are proved.

## Handoff

Built 2026-12-06 and ready for the maintainer to commit. `mise run --continue-on-error check` ran on macOS over the staged change, and every task passed but `check:ontology-versioning`, which reports the substrate's release unbumped until the merge into `main`, and `check:ontology-catalog`, whose one failure is mended below and which then passed alone.

| Check | Result |
|---|---|
| `check:mork-compilers` | 205 passed, 39 subtests |
| `check:reference-eligibility` | 96 passed |
| `check:conformance-corpus` | 14 Eligibility cases, 2 refusals, 70 level 1 values and 9 reasons held, then 13 passed |
| `check:ontology-catalog` | 1 failed, then 1327 passed alone after the mend |
| `check:python-root` | 356 tests OK |
| `check:mork` | 506 passed |
| `check:mork-rdf` | 394 passed |
| `check:persistence` | 4981 passed |
| `check:workers` | 414 passed |
| `check:knowledge` | 30 passed |
| `check:frontend` | 842, 65 and 21 passed |
| `check:java` | build success |
| the pre-commit hook over the staged change | all checks ok |

The failure was `tools/test_closures.py`'s `test_hq6a1_07_trial_every_value`. Its helper decided the trial example's exclusions-only condition with no scheme, which the reference evaluator now refuses (L19), although the example declares a contract. The helper now passes the scheme the contract binds.

## Results

Filled at verification.
