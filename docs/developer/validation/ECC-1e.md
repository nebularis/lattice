<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1e, where the Eligibility sources disagree

**Slice:** ECC-1e
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 9 to 13

## Invariant

The plan module, the reference evaluator and the compiled SPARQL give one answer, or one refusal, for every input the five verified disagreements described. A hierarchical walk stays among the scheme's members in every reading (L9). A condition with exclusions only and no contract is refused by a shape and by every reading (L19). An Undetermined decision gives the first reason of the order the layer states beside its decision table. A cyclic scheme refuses only a condition that walks its relation. Removing the candidate, its membership, or a link on no route between it and an excluded concept never moves a decision to Permitted (L20, L21).

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1E-01 | Given a member reaching a required concept only through a non-member, when the plan compiles, then it lists the member as an exception and the compiled SPARQL decides it as the reference evaluator does | L4 | L9 in the compiled walk | `test_scheme_walk.py` passes on Oxigraph and on rdflib | positive |
| ECC1E-02 | Given an excluded concept reached only through a non-member, below and above, when decided, then the candidate is not Denied and L11 does not apply | L4 | both walks have exceptions | `test_scheme_walk.py` passes | positive |
| ECC1E-03 | Given a vocabulary whose links stay among its members, when compiled, then the query text equals that of a plan with no exceptions | L1 | a clean vocabulary compiles to today's query | `test_scheme_walk.py` passes | positive |
| ECC1E-04 | Given a stray link making 101 exceptions, when compiled, then `ExceptionListWarning` is raised, and with 100 it is not | L1 | the plan warns where rdflib's cost passes the plain walk's | `test_scheme_walk.py` passes | positive |
| ECC1E-05 | Given a scheme with a cycle, when an exact condition with exclusions only and a hierarchical condition compile, then the exact one decides and the hierarchical one is refused, in the plan and the reference evaluator | L4 | decision 12 | `test_scheme_walk.py` and `test_removal_laws.py` pass | positive and negative |
| ECC1E-06 | Given exclusions only and no contract, when the reference evaluator decides, then it raises `Refused` naming L19 | L1 | decision 10 | `test_denotation.py` passes | negative |
| ECC1E-07 | Given every acyclic scheme of four concepts, when a link on no route between the candidate and an excluded concept is removed, then no decision moves to Permitted, under every reading, and a link on a route can | L2 | L21, and its route condition is needed | `test_removal_laws.py` passes | property |
| ECC1E-08 | Given the same schemes, when the candidate or its membership is removed, then no decision moves to Permitted, negated or not | L2 | L20 | `test_removal_laws.py` passes | property |
| ECC1E-09 | Given cases e5 to e10, when the corpus runs, then every decision and reason holds on SPARQL and SHACL and the two refusals happen | L4 | the decisions are data a second implementation runs | `check:conformance-corpus` passes | positive and negative |
| ECC1E-10 | Given one tree of 3,000 members with stray links and a cycle through a non-member, when the plain walk and the walk with exceptions run on rdflib, Oxigraph, Jena and dotNetRDF, then the walk with exceptions agrees with the walk among members on every candidate | L7 | the form is right on every conformance engine | the measurement in the sketch, under ECC-Q12 | positive |

## One command

```bash
mise run check:mork-compilers && mise run check:reference-eligibility && mise run check:conformance-corpus && mise run check:formal-freshness
```

ECC1E-10 is a measurement, run from a script kept out of the repository, and its numbers are in the sketch.

## Artefacts to inspect

- `_exceptions`, `ExceptionListWarning` and the narrowed cycle refusal in `tools/mork_compilers/src/mork_compilers/eligibility_ir.py`, and `_hierarchical_decision` in `sparql_backend.py`
- `Refused` and `Scheme.is_cyclic` in `tools/reference/eligibility/src/reference_eligibility/denotation.py`
- L19, L20 and L21, `elg:ExclusionsOnlyContractShape`, the order of reasons beside the decision table and the refusals in section 5.8 of `ontology/eligibility/README.md`
- cases e5 to e10 under `test/conformance/`

## Deliberate non-coverage

- A hierarchical set comparison's walk still follows a link through a non-member (TD-275). Its exceptions are pairs of values, which were not measured.
- The reference evaluator gives no reasons and cannot say a scheme is unresolved from `decide_condition`. That is ECC-4. Level 2 compares the compiled SPARQL only.
- L20 and L21 have no Isabelle proof. The property tests cover every scheme of four concepts.
- The measurement holds for one shape of tree, so the warning's threshold is a measured point, not a bound.
- The new store finding, that the plain walk is right on every engine and the cost of the exceptions grows only on rdflib, belongs in the triple-stores domain's register, which is outside this repository.

## Changed tests

`test_flat_excluded_match_denies` now gives its exclusions-only condition a scheme, and `test_exact_match_default_inclusion` became `test_exclusions_only_with_no_contract_is_refused`. Both decided a condition with exclusions only and no contract, which ADR-A158 decision 10 now refuses. `tools/test_phase8_conformance.py` compares corpus totals as a lower bound rather than exact counts, so a new case does not break it. `tools/test_closures.py`'s helper now gives the reference evaluator the scheme a condition's contract binds.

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
