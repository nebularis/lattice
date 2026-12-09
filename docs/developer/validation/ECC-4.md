<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-4, reasons for Undetermined from the reference evaluator

**Slice:** ECC-4
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 2, 6 and 11
**Design:** [sketch](../sketches/eligibility-conformance.md), ECC-Q4 and ECC-Q14, with ECC-Q20 to ECC-Q23 open

## Invariant

An Undetermined decision gives one reason, the first that holds in the order Eligibility states beside its decision table, the resolution of the scheme before the candidates (decision 11). The reference evaluator gives that reason from the order and from each reason's definition, never from the compiled query's column, so it and the compiled SPARQL are two readings of a reason (decision 2). The corpus runner compares each expected reason with both at level 2, apart from level 1 (decision 6), and an expected file states a reason only where the two agree. A reading that gives no reason is counted as not compared. A reference evaluator that reads a decision and finds another value, another reason or a refusal fails level 2.

## Test cases

ECC4-01 to ECC4-10 are `TestReasons` in `tools/reference/eligibility/tests/test_denotation.py`, ECC4-11 to ECC4-13 `TestReasonsAgree` in `tests/test_differential.py` beside it, and ECC4-14 to ECC4-19 in `tools/test_phase8_conformance.py`.

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC4-01 | Given the reference evaluator's order, when it is read, then it is the layer's list, and several reasons give the first of it | L1 | the order is stated once in code | `test_ecc4_01` passes | positive |
| ECC4-02 | Given one candidate outside the scheme, above an exclusion, in a scheme with no hierarchy, admitted and excluded, when decided, then each Undetermined one gives its reason and the others none | L1 | a reason by its definition | `test_ecc4_02` passes | positive |
| ECC4-03 | Given a contract whose bindings resolve to no scheme, when a hierarchical or exclusions-only condition is decided with no, one or two candidates, then the reason is `NoApplicableBinding`, and an exact condition with a required concept decides | L1 | the scheme before the candidates | `test_ecc4_03` passes | positive |
| ECC4-04 | Given ECC-1e's row 3b, exclusions only over an unresolved scheme, when `decide_condition` decides, then it is Undetermined | L1 | the reference evaluator can say a scheme is unresolved | `test_ecc4_04` passes | negative |
| ECC4-05 | Given no candidate, two candidates and one outside a scheme with no hierarchy, when decided, then the reasons follow the order | L1 | candidates, then membership, then place | `test_ecc4_05` passes | positive |
| ECC4-06 | Given a set reading, when it is left Undetermined, then it gives a value's reason, the first of the order where values differ, else `MissingCandidate` for no value, else `NoClosureLicence` | L1 | L15 and L17's reasons | `test_ecc4_06` passes | positive |
| ECC4-07 | Given an unresolved scheme and a closed reading of no value, when decided, then it is Undetermined with `NoApplicableBinding` | L1 | no reading decides over an unresolved scheme (ECC-Q23) | `test_ecc4_07` passes | negative |
| ECC4-08 | Given a negated condition, when its outcome is Undetermined, then the reason is kept | L1 | L16 | `test_ecc4_08` passes | positive |
| ECC4-09 | Given a set comparison, when it is left Undetermined, then it gives the reason of its reading, and `NoApplicableBinding` over an unresolved scheme | L1 | L18's reasons | `test_ecc4_09` passes | positive |
| ECC4-10 | Given a profile's conditions, when composed, then the decision is the strong Kleene one and the reason the first of the order among its Undetermined conditions | L1 | L24, and ECC-Q20 as taken | `test_ecc4_10` passes | positive |
| ECC4-11 | Given the hierarchical fixture with an exclusion and questions offering none, one and two candidates, when both readings decide, then decision and reason agree on each | L4 | two readings of a reason | `test_ecc4_11` passes, five distinct outcomes seen | positive |
| ECC4-12 | Given the 28 generated schemes and conditions, each asked with every member, an outsider, no candidate and two, when both readings decide, then decision and reason agree on each | L4 | the same over every small case | `test_ecc4_12` passes, six distinct outcomes seen | property |
| ECC4-13 | Given the set comparison sweep, 48 fixtures of five subjects, when both readings decide, then decision and reason agree on each | L4 | the same for L18 | `test_ecc4_13` passes | property |
| ECC4-14 | Given the corpus as committed, when the runner runs, then the compiled SPARQL and the reference evaluator each compare every stated reason and the compiled SHACL none | L5 | level 2 by two readings, reported apart | `test_ecc4_14` passes, 12 by each reading | positive |
| ECC4-15 | Given e8 with `MissingCandidate` expected where the scheme did not resolve, when the runner runs, then it fails at level 2 on both readings | L5 | a seeded wrong reason fails | `test_ecc4_15` passes | negative |
| ECC4-16 | Given a reference evaluator that is never told a scheme is unresolved, when the runner runs, then it fails at level 2 by the reference evaluator alone | L5 | the second reading is compared on its own | `test_ecc4_16` passes | negative |
| ECC4-17 | Given a reference evaluator that finds a decision Permitted where a reason is expected, when the runner runs, then it fails at level 2 | L5 | a reason is compared only on an Undetermined decision | `test_ecc4_17` passes | negative |
| ECC4-18 | Given a reference evaluator that refuses a case expecting decisions, when the runner runs, then it fails at level 2 | L5 | a refusal is no reason | `test_ecc4_18` passes | negative |
| ECC4-19 | Given an interval profile, a decision with two questions for one condition, and a contract with bindings and no resolution time, when the reference evaluator reads them, then it gives no outcome | L4 | what it does not read is not compared | `test_ecc4_19` passes | positive |

## One command

Run from the repository root.

```bash
mise run check:reference-eligibility && mise run check:conformance-corpus
```

A pass prints `109 passed`, then `Level 2 (reasons): 24 compared and held, 12 by the compiled SPARQL and 12 by the reference evaluator, 12 not compared, the reading gives none`, then `19 passed`.

## Artefacts to inspect

- `REASON_ORDER`, `first_reason`, the `_with_reason` functions and `decide_profile` in `tools/reference/eligibility/src/reference_eligibility/denotation.py`, read against section 5.1 of `ontology/eligibility/README.md`
- `_reference_condition`, `_reference_outcomes` and the level 2 loop of `run_eligibility_cases` in `tools/phase8_conformance.py`
- the expected files of e1, e3 and e4 under `test/conformance/expected/`, and the Format section of `test/conformance/README.md`
- ECC-Q20 to ECC-Q23 in the sketch

## What each reading gives for the existing cases

Run on 2026-12-09. Each row is a decision the expected file states as Undetermined. Every other decision of e1 to e10b is Permitted or Denied in both readings, with no reason, and the reference evaluator does not read e2, an interval condition.

| Decision | Compiled SPARQL | Reference evaluator | Expected reason |
|---|---|---|---|
| e1 | `MissingCandidate` | `MissingCandidate` | stated in this slice |
| e3, engineering | `AboveExclusion` | `AboveExclusion` | stated in this slice |
| e4, c | `MissingCandidate` | `MissingCandidate` | stated in this slice, resting on ECC-Q21 |
| e5, root | `AboveExclusion` | `AboveExclusion` | stated since ECC-1e |
| e5, bridge-below | `OutsideScheme` | `OutsideScheme` | stated since ECC-1e |
| e7, unlisted | `OutsideScheme` | `OutsideScheme` | stated since ECC-1e |
| e8, binding | `NoApplicableBinding` | `NoApplicableBinding` | stated since ECC-1e |
| e8, scheme | `OutsideScheme` | `OutsideScheme` | stated since ECC-1e |
| e9b | `MissingCandidate` | `MissingCandidate` | stated since ECC-1e |
| e9c | `OutsideScheme` | `OutsideScheme` | stated since ECC-1e |
| e10a, root | `AboveExclusion` | `AboveExclusion` | stated since ECC-1e |
| e10b, root | `AboveExclusion` | `AboveExclusion` | stated since ECC-1e |

No existing case has a decision the two readings disagree on. They disagree outside the corpus, on a profile with two Undetermined conditions, which ECC-Q20 records with the two profiles run.

## Deliberate non-coverage

- A reason for a profile with several Undetermined conditions is stated by no case until ECC-Q20 is answered, since the two readings differ there.
- The reference evaluator decides no interval, so `ValueSpaceMismatch` and `qnt:NoBoundInUnit` come from the compiled SPARQL alone, and a case that states one is compared by one reading.
- The runner's reader for the reference evaluator covers concept conditions offered their candidates by questions. A condition bound to evidence, a set reading and a set comparison are decided by the reference evaluator from values (ECC4-06, ECC4-09, ECC4-13) and are not yet read from a corpus case, which ECC-3b to ECC-3d's cases will need before they state a reason.
- No sweep holds a set whose values give different reasons, so ECC-Q22's order among values is compared with the compiled query nowhere. ECC4-06 and ECC4-09 hold it in the reference evaluator.
- The runner resolves a contract's bindings with Vocabulary's reference resolver, which the plan module also calls, so which scheme resolves is one reading, and the reason given for it two.
- The compiled SHACL gives no reason. Level 2 counts it as not compared.
- The reference evaluator is not compared at level 1. Where it reads a decision that states a reason, level 2 fails on a decision value that is not Undetermined.
- The refusal cases e6 and e7b are not read by the reference evaluator in the runner. Its refusals are tested in its own suite since ECC-1e, which also added its cycle check, so this slice adds none.
- No layer term, law or reason individual changed, and no version moves.

## Changed tests

`test_ecc1a_01` and `test_ecc1a_02` in `tools/test_phase8_conformance.py` seeded a reason into e1's expected file, which now states it. The first now removes the reason from its copy, runs, restores it and compares the totals, and requires one more comparison than before, by the reference evaluator. The second replaces the stated reason with a wrong one and still requires a level 2 failure. Neither is loosened.

## Handoff

Built 2026-12-09. Checks run on macOS on this branch, each read in full.

| Check | Result |
|---|---|
| `mise run check:reference-eligibility` | 109 passed, 96 before this slice |
| `mise run check:conformance-corpus` | 14 Eligibility cases, 2 refusals, 70 level 1 values held, 24 reasons held, 12 by each reading, 12 not compared, then 19 passed, 13 before this slice |
| `mise run check:reference-eligibility-conformance:rdflib` | 109 passed |
| `tools/test_closures.py`, `tools/test_peril_vocabulary.py` and `mork_compilers/test_scheme_walk.py`, the other importers of the reference evaluator | 69 passed |
| `mise run check:import-guard` | 0 violations |
| `mise run check:catalogue` | 22 modules and 19 tool packages agree with the tree |

Probes, each restored. With the unresolved scheme tested after the candidates in the reference evaluator, ECC4-03, ECC4-04 and ECC4-07 failed and the runner failed on e8 by the reference evaluator alone, naming `MissingCandidate` where `NoApplicableBinding` was expected. With `first_reason` reading the order backwards, ECC4-01, ECC4-06, ECC4-09 and ECC4-10 failed.

Not run: the whole `mise run check`, the Jena and dotNetRDF runs of the differential tests, `check:mork-compilers` and `check:ontology-catalog` beyond the three files above, since no compiler and no ontology file changed, and anything in Isabelle.

## Results

Filled at verification.
