<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-3c, hand cases for negation

**Slice:** ECC-3c
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 5, 6 and 8

## Invariant

A negated condition is evaluated as it stands and its outcome is then swapped, Permitted to Denied and Denied to Permitted, while Undetermined stays Undetermined (L16). The corpus states that as data for a condition asked by a question, under set membership, under hierarchical match with an exclusion, and inside a profile. L16 has a case, so the runner no longer awaits it. The slice's name also covers set readings and closures, L15 and L17, which have no case and stay awaited, since both need a subject bound by an evidence binding (ECC-Q29).

## Test cases

Each case is an entry of `test/conformance/manifest.ttl` under the comment `ECC-3c`.

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC3C-01 | Given `eligibility-negation-set-membership`, a negated set membership condition, when asked with the required concept and with another, then the first is Denied and the second Permitted | L4 | L16 over L22 | 2 decisions on SPARQL and on SHACL. Witness `test_set_readings.py`, `test_negated_question_condition_swaps_decided_outcomes`, and the reference evaluator's `test_negation_swaps_permitted_and_denied` | positive |
| ECC3C-02 | Given `eligibility-negation-hierarchical`, a negated hierarchical condition with an exclusion, when asked with a concept below the required one, the excluded one, a member elsewhere, the required one above the exclusion and a concept outside the scheme, then the three decided outcomes are swapped and the two Undetermined ones kept | L4 | L16 over L9, L10 and L11 | 5 decisions on both readings. Witness `test_negated_bound_condition_swaps_decided_outcomes`, for the same condition read through a binding, and the reference evaluator's `test_negation_keeps_undetermined` | positive |
| ECC3C-03 | Given `eligibility-negation-in-a-profile`, an exact condition and a negated set membership condition under all required, when decided, then the negated condition is swapped before the profile combines, and an unanswered negated condition is Undetermined | L4 | L16 under L24 | 4 decisions on both readings. Witness `test_all_required_over_a_set_read_and_a_negated_condition`, for a profile read through bindings | positive |
| ECC3C-04 | Given ECC3C-01's input with `elg:negated true` taken out, when the runner runs, then it fails at level 1 on both readings | L4 | the case passes because of the negation | the first probe below | negative |
| ECC3C-05 | Given the runner's list of awaited laws with L16 put back, when the runner runs, then the coverage check fails, since L16 has a case | L3 | the list only shrinks | the second probe below | negative |
| ECC1D-05, changed | Given a list that awaits L24, which has cases, when coverage is checked, then it fails naming the awaited law and its slice | L3 | an awaited law that gains a case fails | `test_ecc1d_05_an_awaited_law_that_gains_a_case_fails` passes | negative |

## One command

```bash
mise run check:conformance-corpus
```

## Artefacts to inspect

- the three inputs `test/conformance/cases/eligibility-negation-*.ttl` and their expected files
- the `ECC-3c` block of `test/conformance/manifest.ttl`
- `AWAITING_CASES` in `tools/phase8_conformance.py`, and `test_ecc1d_05` in `tools/test_phase8_conformance.py`

## Probes

- `elg:negated true` was taken out of `eligibility-negation-set-membership`'s input. The runner failed with `level 1` for `_sparql_decisions` and `_shacl_decisions`. Restored, and the runner passed.
- L16 was put back into `AWAITING_CASES`. The runner failed with "L16 now has a case, so it no longer awaits ECC-3c". Taken out again, and the runner passed.

## Non-weakening: one earlier test changed

`test_ecc1d_05`, of ECC-1d, proved that an awaited law which gains a case fails by adding L16 to case e1 and reading the runner's own list. L16 now has cases and has left that list, as the list was built to allow, so the test as written would fail for a reason that is no defect. It now passes the coverage check a list of its own that awaits L24, a law with cases, and asserts the failure names L24 and the list's slice. It proves the same rule, on the same function, and no longer depends on which laws the runner still awaits, so a later slice need not change it again. No assertion was loosened: the old one matched "no longer awaits ECC-3c" and the new one matches the whole message. That an awaited law with no case passes is still `test_ecc1d_01`, and that a law neither awaited nor covered fails is still `test_ecc1d_03`. The change is for the maintainer to countersign at the gate.

## Deliberate non-coverage

- **Set readings, L15, and closures, L17, have no case.** A value reading and a closure are stated on an evidence binding, and a bound subject has no decision the runner can compare (ECC-Q29). The inline tests wait there: nine reading tests, the closure tables of five examples, and the negated set readings of `test_set_readings.py`. L15 and L17 stay in `AWAITING_CASES`, and the slice's row keeps the question in its Blocked on cell for them.
- **A negated condition with no candidate is not a case.** Its Undetermined rests on L25, which one case alone may name today (ECC-Q31). The inline witness asserts it, `q-absent` of `test_negated_question_condition_swaps_decided_outcomes`.
- **A negated interval condition, and a negated condition with exclusions only, have no inline witness and no case.**
- **No reason is stated.** Once ECC-4 lands, ECC3C-02's two Undetermined decisions gain `elg:AboveExclusion` and `elg:OutsideScheme`, the reasons L16 says a negated condition keeps, and ECC3C-03's unanswered record gains the reason ECC-4 gives a profile for a condition with no question.
- **The reference evaluator does not run these cases**, as in ECC-3a. Its own tests of negation are named as witnesses above.

## Handoff

Negation delivered 2026-12-09. The row stays at building until L15 and L17 have their cases. Checks run on macOS on the slice's branch.

| Check | Result |
|---|---|
| `mise run check:conformance-corpus` | 21 Eligibility cases, 2 of them refusals, 150 level 1 comparisons held, 22 of them this slice's, 9 reasons held and 9 not compared, L15, L17 and L18 awaited, then 13 passed in 134 s |
| `mise run work:normalise -- --apply` and `mise run build:work` | nothing rewritten, the register regenerated |

Not run: the whole `mise run check`, and every other suite. The slice changes one constant of the runner and one of its tests, both run by the command above, and no ontology.

## Results

Filled at verification.

## After ECC-4

Added 2026-12-09, when this slice's branch was merged with ECC-2's and ECC-4's. The questions this pack cites were renumbered then, ECC-Q29 to ECC-Q35. The expected files now state the three reasons this pack named, `elg:AboveExclusion` and `elg:OutsideScheme` in `eligibility-negation-hierarchical` and `elg:MissingCandidate` in `eligibility-negation-in-a-profile`, each given alike by the compiled SPARQL and the reference evaluator. The merged runner awaits L15 only. L17 has cases among ECC-2's generated set comparisons, which state a bound subject's decision by the option ECC-2 took for ECC-Q25, and no hand case for L15 or L17 is written yet.
