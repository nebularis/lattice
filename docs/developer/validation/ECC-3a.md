<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-3a, hand cases for admission profiles

**Slice:** ECC-3a
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 5, 6 and 8

## Invariant

An admission profile combines its conditions' decisions by strong Kleene conjunction under all required and by strong Kleene disjunction under any sufficient, and a condition a record does not answer counts as Undetermined (L24). The corpus states that as data for every pair of outcomes two conditions can give, for a condition whose scheme does not resolve (L9), and for conditions of two kinds in one profile (L23, L22). No input holds a decision value, and each case names the semantic laws its outcomes rest on.

## Test cases

Each case is an entry of `test/conformance/manifest.ttl` under the comment `ECC-3a`, with its input under `cases/` and its decisions under `expected/`. The witness is the Python test whose table the expected decisions were checked against.

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC3A-01 | Given `eligibility-profile-all-required-table`, a hierarchical condition with an exclusion and a set membership condition, and ten records giving Permitted, Denied, Undetermined or no answer to each, when the profile is decided, then each record has the conjunction of its two outcomes | L4 | L24 under all required, over outcomes L9, L10, L11 and L22 give | 10 decisions on SPARQL and on SHACL. Witness `test_profiles.py`, `EXPECTED["all-arm"]`, r1 to r6 and r8 | positive |
| ECC3A-02 | Given `eligibility-profile-any-sufficient-table`, the same conditions and records under any sufficient, when decided, then each record has the disjunction | L4 | L24 under any sufficient | 10 decisions on both readings. Witness `EXPECTED["any-arm"]` | positive |
| ECC3A-03 | Given `eligibility-profile-unresolved-condition`, a hierarchical condition whose contract has one binding that ended before the resolution time, when a profile over it and a second condition is decided, then the unresolved condition counts as Undetermined, so all required is Undetermined or Denied and any sufficient Permitted or Undetermined | L4 | L9's unresolved scheme under L24 | 4 decisions on both readings. Witness `test_hierarchy_relation.py`, `test_a_profile_over_an_unresolved_condition_is_undetermined`, which tests the plan only | positive |
| ECC3A-04 | Given `eligibility-profile-interval-and-concept`, an interval condition and an exact condition under all required, when decided, then each condition is decided by its own law and the profile combines them | L4 | L24 over L23 and L22 | 5 decisions on both readings. Witness `test_profiles.py`, `test_interval_profile_compiles_and_evaluates`, for a profile over an interval condition | positive |
| ECC3A-05 | Given the corpus with one expected decision of ECC3A-01 changed, when the runner runs, then it fails at level 1 on both readings | L4 | a case does not pass for the wrong reason | the probe below | negative |

## One command

```bash
mise run check:conformance-corpus
```

A pass prints the count of Eligibility cases and of level 1 comparisons, then the runner's own tests. With this slice alone the corpus holds 18 Eligibility cases and 128 level 1 comparisons, 58 of them this slice's, 29 decisions on two readings.

## Artefacts to inspect

- the four inputs `test/conformance/cases/eligibility-profile-*.ttl` and their expected files
- the `ECC-3a` block of `test/conformance/manifest.ttl`
- the coverage table of the [sketch](../sketches/eligibility-conformance.md), section 2, whose profile row is corrected

## Probe

`decision-pa-r4`, Undetermined and Denied under all required, was changed from Denied to Undetermined in the expected file. The runner failed with `level 1` for `_sparql_decisions` and for `_shacl_decisions` on `eligibility-profile-all-required-table`. The file was restored and the runner passed.

## Deliberate non-coverage

- **A profile whose conditions are bound by evidence bindings is not covered.** A bound subject has no question and no decision node, and the runner's SHACL reading lists no record for one. How an expected file states such a decision is ECC-Q29 in the status record, and ECC-3b waits on it. Seven of the sixteen inline tests the sketch counted for this row are of that kind.
- **A record that answers no condition is not a case.** L7 gives every decision at least one question, so the witness's record with no question at all has no valid input. Record r7 offers a concept outside the scheme instead (ECC-Q34).
- **A question that offers no candidate is not used.** Its outcome rests on L25, and the runner's test `test_ecc1d_03` needs e1 to be the only case naming L25 (ECC-Q31).
- **No reason is stated.** Decisions are stated at level 1 only. Once ECC-4 lands, the Undetermined decisions of ECC3A-01 and ECC3A-02 gain a reason where one condition gives it, r3 `elg:AboveExclusion` and r7 `elg:OutsideScheme` under all required, and ECC3A-03's two gain `elg:NoApplicableBinding`. Which reason a profile gives when one condition is Undetermined and another unanswered is for ECC-4 to say before a case states it.
- **The reference evaluator does not run these cases.** It decides one condition from Python values and has no profile and no reader of a case graph. The readings compared are the compiled SPARQL and the compiled SHACL, on rdflib, as the runner has them.
- **Profiles of three or more conditions, and a record with two questions for one condition, have no inline witness and no case.**
- **The refusals of a profile**, an unknown composition operation and a profile mixing bound and asked conditions, are ECC-3f's to weigh.

## Handoff

Built 2026-12-09. Checks run on macOS on the slice's branch.

| Check | Result |
|---|---|
| `mise run check:conformance-corpus` | 18 Eligibility cases, 2 of them refusals, 128 level 1 comparisons held, 9 reasons held and 9 not compared, then 13 passed in 112 s |
| `mise run work:normalise -- --apply` and `mise run build:work` | nothing rewritten, the register regenerated |

Not run: the whole `mise run check`, and every other suite, since the slice changes no tool and no ontology. The runner's tests copy and run the corpus once or twice each, so their time grows with every case, 49 s before this slice and 112 s after it on a machine three other sessions shared.

## Results

Filled at verification.

## After ECC-4

Added 2026-12-09, when this slice's branch was merged with ECC-2's and ECC-4's. The questions this pack cites were renumbered then, ECC-Q29 to ECC-Q35. The expected files now state a reason for eight of the eleven Undetermined decisions, where the compiled SPARQL and the reference evaluator give the same one: `elg:AboveExclusion` once and `elg:MissingCandidate` twice in each of the two tables, and `elg:NoApplicableBinding` twice in `eligibility-profile-unresolved-condition`. Three state none. `decision-pa-r7` and `decision-pb-r7` have two Undetermined conditions, and the layer states no order for a profile yet (ECC-Q20). Both readings give `elg:MissingCandidate` there, which is not relied on. `decision-pi-light-only` sits in a profile with an interval condition, which the reference evaluator does not read, so only the compiled SPARQL gives its reason, `elg:MissingCandidate`. The `elg:MissingCandidate` reasons stated are for a condition no question of the decision answers, which rests on the option ECC-4 took for ECC-Q21.
