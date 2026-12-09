<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-3d, hand cases for intervals

**Slice:** ECC-3d
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 5, 6 and 8

## Invariant

Under interval containment a candidate satisfies a condition when a range of the required range set contains it and does not when none does, and a candidate with no required range in its unit leaves the condition Undetermined (L23). The corpus states that as data for a condition asked by a question: at and around closed and open bounds, for a range with one bound, for a range set of two ranges, for a candidate that is itself a range, and for a limit stated in two units. The slice's name also covers set comparison, L18, which has no case and stays awaited, since a comparison reads a subject through two evidence bindings (ECC-Q29).

## Test cases

Each case is an entry of `test/conformance/manifest.ttl` under the comment `ECC-3d`. A candidate is a range set of one range whose two ends are stated, one point where they are equal.

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC3D-01 | Given `eligibility-interval-closed-bounds`, a range from 8 to 12 with both bounds closed, when asked with 7, 8, 10, 12 and 13, then the ends and the inside are Permitted and the outside Denied | L4 | a closed bound contains the value at it | 5 decisions on SPARQL and on SHACL. Witness `test_mork_compilers.py`, `test_query_binds_the_declared_bounds`, which tests the comparison written and no decision | positive |
| ECC3D-02 | Given `eligibility-interval-open-bounds`, a range above 2 and below 8 with both bounds open, when asked with 2, 2.1, 7.9 and 8, then the ends are Denied and the inside Permitted | L4 | an open bound does not contain the value at it | 4 decisions on both readings. Witness `test_open_bound_uses_strict_comparison`, which tests the comparison written | positive |
| ECC3D-03 | Given `eligibility-interval-one-bound`, a range with a lower bound only and a range with an upper bound only, when asked far beyond the side with no bound, at the bound and past it, then only the value past the bound is Denied | L4 | the side with no bound is unlimited | 6 decisions on both readings. Witness `test_set_readings.py`, `test_interval_read_every_value`, whose range has a lower bound only | positive |
| ECC3D-04 | Given `eligibility-interval-several-ranges`, a range set of two ranges, when asked with a value in each, a value between them and a range from one into the other, then the values in a range are Permitted and the other two Denied | L4 | one range of the set contains the whole candidate | 4 decisions on both readings. Witness `sparql_backend.containment_expression`, a disjunction over the required ranges. No inline test decides over two ranges | positive |
| ECC3D-05 | Given `eligibility-interval-candidate-range`, a required range from 10 to 20, when asked with ranges within it, equal to it, over its end, before its start and around it, then the first two are Permitted and the rest Denied | L4 | a range is contained when both its ends are | 5 decisions on both readings. Witness case e2 and `ontology/eligibility/examples/interval-containment.ttl`, a candidate equal to the required range | positive |
| ECC3D-06 | Given `eligibility-interval-units`, an upper bound of 23 in one unit with an alternative bound of 50 in another, when asked in each unit, in a third unit and in none, then each candidate is compared in its own unit and the last two are Undetermined | L4 | L23's last sentence, no conversion | 6 decisions on both readings. Witness `test_alternative_bounds.py`, `EXPECTED`, row for row | positive |
| ECC3D-07 | Given ECC3D-02's input with its lower bound closed, when the runner runs, then it fails at level 1 on both readings | L4 | the case passes because the bound is open | the probe below | negative |

## One command

```bash
mise run check:conformance-corpus
```

## Artefacts to inspect

- the six inputs `test/conformance/cases/eligibility-interval-*.ttl` and their expected files
- the `ECC-3d` block of `test/conformance/manifest.ttl`

## Probe

The lower bound of `eligibility-interval-open-bounds` was changed from open to closed. The runner failed with `level 1` for `_sparql_decisions` and `_shacl_decisions`, since the value at the bound became Permitted. Restored, and the runner passed.

## Findings kept out of the corpus

Both readings gave the same answer for each input below, so the runner would pass either way. They are kept out because the answer may not be what L23 means by containment "as Quantification defines" it, which is for the maintainer to say. Each was run on 2026-12-09 through the runner's two readings.

| Input, asked by a question | Compiled SPARQL | Compiled SHACL | What the law may mean instead |
|---|---|---|---|
| a candidate range above 2 and below 8, both ends open, against the same required range | Denied | Denied | Permitted, since every value of the candidate is in the required range. Both readings compare the candidate's end values and never read the candidate's own `qnt:boundClosure` |
| a candidate on another value space, with a value inside the required range | Permitted | Permitted | Undetermined, as a bound subject's value on another space is (`elg:ValueSpaceMismatch`). Neither reading tests the candidate's space for a question |
| a candidate range with a lower end and no upper end | Undetermined, `elg:MissingCandidate` | Undetermined | Denied against a required range with an upper bound, since an unlimited range is not within it |
| a candidate range set of two ranges, one within and one outside | Denied | Denied | L23 speaks of "a candidate value or range", and a set of several is not defined by it |

## Deliberate non-coverage

- **Set comparison, L18, has no case.** A comparison relates the values two evidence bindings read from one subject, and a bound subject has no decision the runner can compare (ECC-Q29). L18 stays in `AWAITING_CASES`, and the slice's row keeps the question in its Blocked on cell. The inline tests that wait are those of `test_set_comparisons.py` and the reference evaluator's.
- **An interval condition read through an evidence binding is not covered**, for the same reason: a literal or a quantity read from a subject, a value on another space, several values.
- **An interval question with no candidate is not a case.** Its Undetermined rests on L25 (ECC-Q31).
- **No reason is stated.** Once ECC-4 lands, ECC3D-06's two Undetermined decisions gain `qnt:NoBoundInUnit`.
- **The reference evaluator does not run these cases.** It decides concept conditions and has no interval containment.
- **Bounds are compared as decimals.** No case holds a value of another datatype, or a bound and a candidate of different datatypes.

## Handoff

Intervals delivered 2026-12-09. The row stays at building until L18 has its cases.

| Check | Result |
|---|---|
| `mise exec -- python -m tools.phase8_conformance` | 27 Eligibility cases, 2 of them refusals, 210 level 1 comparisons held, 60 of them this slice's, 9 reasons held and 9 not compared, L15, L17 and L18 awaited |
| `mise exec -- python -m pytest tools/test_phase8_conformance.py -q -n 4` | 13 passed in 111 s |
| `mise run work:normalise -- --apply` and `mise run build:work` | nothing rewritten, the register regenerated |

The two commands above are the two `mise run check:conformance-corpus` runs, the second with four workers. The task as written took 134 s at ECC-3c on a machine other sessions shared, since each of the runner's tests copies and runs the whole corpus, and it grows with every case. Four workers took 111 s, so workers do not buy the time back. Not run: the task itself, the whole `mise run check`, and every other suite. The slice changes no tool and no ontology.

## Results

Filled at verification.

## After ECC-4

Added 2026-12-09, when this slice's branch was merged with ECC-2's and ECC-4's. The questions this pack cites were renumbered then, ECC-Q29 to ECC-Q35. No reason is stated for the two Undetermined decisions of `eligibility-interval-units`. The compiled SPARQL gives `qnt:NoBoundInUnit` for both, and the reference evaluator reads no interval condition, so the two readings do not agree and the corpus README's rule keeps the reason out. Were it stated, the runner would count it held by the compiled SPARQL and not compared by the reference evaluator. L18 is no longer awaited, since ECC-2's generated set comparisons name it. No hand case for it is written yet.
