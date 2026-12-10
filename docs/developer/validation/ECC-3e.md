<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-3e, hand cases for scheme bindings by time and scope

**Slice:** ECC-3e
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 5, 6 and 8

## Invariant

A condition constrained by a scheme contract is decided against the scheme the contract resolves to at the question's resolution time and active scopes. A binding applies when its period holds the time and every scope it names is active, the binding naming strictly more scopes takes precedence, and the contract's bound scheme is the scheme where no binding applies (V1, V2, V4). A candidate outside the scheme in force is Undetermined, and so is every candidate where the contract does not resolve (L9, L12). The corpus states that as data, with the resolution time and scopes on each question.

## Test cases

Each case is an entry of `test/conformance/manifest.ttl` under the comment `ECC-3e`. A condition is declared once for each resolution context, in a profile of its own (ECC-Q35).

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC3E-01 | Given `eligibility-binding-temporal-handover`, two editions of a scheme bound by period, when asked before the handover, at its instant and after it, then the first edition decides before and the second from the instant on | L4 | V1, a period includes its start and not its end, and L9 | 6 decisions on SPARQL and on SHACL. Witness `tools/vocabulary/tests/test_resolver.py`, `test_temporal_handover_selects_the_edition_in_force` | positive |
| ECC3E-02 | Given `eligibility-binding-open-ended`, one binding with a start and no end and no bound scheme, when asked before the start, at it and long after, then the first is Undetermined and the others decided | L4 | V1 and V4, and L9 where the contract does not resolve | 3 decisions on both readings. Witness `test_open_ended_binding_remains_eligible_after_start` and `test_no_applicable_binding_and_no_fallback_raises` | positive |
| ECC3E-03 | Given `eligibility-binding-scope-specificity`, a binding for one scope and a binding for that scope and another, when asked with the one scope and with both, then the binding naming both takes precedence where both apply | L4 | V1 and V2, and L9 | 6 decisions on both readings. Witness `test_conjunctive_scope_requires_every_named_scope` and `test_strict_superset_precedence` | positive |
| ECC3E-04 | Given `eligibility-binding-fallback`, scoped bindings and a bound scheme, when asked with no scope, with a scope only one binding names beside another, and before any binding starts, then the bound scheme decides each | L4 | V4 and V1, and L9 | 9 decisions on both readings. Witness `test_fallback_used_when_no_binding_applies` | positive |
| ECC3E-05 | Given `eligibility-binding-none-applies-exclusions-only`, a condition with exclusions only whose contract has one binding and no bound scheme, when asked while the binding applies and before it starts, then it admits every member not excluded in the first and is Undetermined for every candidate in the second | L4 | L12 over L22 | 4 decisions on both readings. No inline test decides exclusions only under a contract that does not resolve | positive |
| ECC3E-06 | Given ECC3E-01's input with the resolution time of the questions at the handover moved before it, when the runner runs, then it fails at level 1 on both readings | L4 | the case passes because of the time | the probe below | negative |

## One command

```bash
mise run check:conformance-corpus
```

## Artefacts to inspect

- the five inputs `test/conformance/cases/eligibility-binding-*.ttl` and their expected files
- the `ECC-3e` block of `test/conformance/manifest.ttl`, and its new `voc:` prefix

## Probe

The resolution time of the two questions asked at the handover in `eligibility-binding-temporal-handover` was moved from 2026-07-01 to 2026-03-01. The runner failed with `level 1` for `_sparql_decisions` and `_shacl_decisions`. Restored from a copy, and the runner passed.

## Deliberate non-coverage

- **A conflict between two bindings of equal specificity, V3, has no case.** The compiler refuses it, and the coverage check accepts a refusal only under a law of Eligibility (ECC-Q30). The inline witness is `test_equal_specificity_conflict_raises`.
- **A contract with no binding and no bound scheme has no case.** The compiler refuses it, while a contract whose bindings do not apply is Undetermined, as ECC3E-02 states. Which of the two V4 means for the first is part of ECC-Q30.
- **Resolution under a named context, V6, has no case.** Neither reading reads `voc:resolvedUnder`, so a case would test nothing.
- **A case names a Vocabulary law with `ecc:tests` beside the Eligibility law.** The coverage check counts only Eligibility's laws, so nothing yet fails when a Vocabulary law has no case.
- **One resolution context for each profile.** The runner takes a profile's time and scopes from its first question that states a time, so a case never asks one profile at two times (ECC-Q35).
- **No reason is stated.** Once ECC-4 lands, a candidate outside the scheme in force gains `elg:OutsideScheme`, in ECC3E-01, ECC3E-03 and ECC3E-04, and a decision under a contract that does not resolve gains `elg:NoApplicableBinding`, in ECC3E-02 and ECC3E-05, by the names the readings give today.
- **The reference evaluator does not run these cases.** It has no reader of a case graph, and the resolver's own tests are named as witnesses above.

## Handoff

Built 2026-12-09. Checks run on macOS on the slice's branch.

| Check | Result |
|---|---|
| `mise exec -- python -m tools.phase8_conformance` | 32 Eligibility cases, 2 of them refusals, 266 level 1 comparisons held, 56 of them this slice's, 9 reasons held and 9 not compared, L15, L17 and L18 awaited |
| `mise exec -- python -m pytest tools/test_phase8_conformance.py -q -n 4` | 13 passed in 139 s, over the two minutes a run is meant to stay under, since each test copies and runs the whole corpus |
| `mise run work:normalise -- --apply` and `mise run build:work` | nothing rewritten, the register regenerated |

The two commands are the two halves of `mise run check:conformance-corpus`, the second with four workers, as in ECC-3d. Not run: the task itself, the whole `mise run check`, and every other suite. The slice changes no tool and no ontology.

## Results

Filled at verification.

## After ECC-4

Added 2026-12-09, when this slice's branch was merged with ECC-2's and ECC-4's. The questions this pack cites were renumbered then, ECC-Q29 to ECC-Q35. The expected files now state a reason for all sixteen Undetermined decisions, each given alike by the compiled SPARQL and the reference evaluator: `elg:OutsideScheme` three times in the handover, four in scope specificity and six in the fallback, and `elg:NoApplicableBinding` once in `eligibility-binding-open-ended` and twice in `eligibility-binding-none-applies-exclusions-only`.
