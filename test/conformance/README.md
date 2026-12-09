<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Shared Semantic Conformance Corpus

This corpus defines the Gate 5 comparison surface for Eligibility and Behaviour profiles.

## Purpose

The corpus does not assume a compiled evaluator. It defines a profile-neutral semantic-output projection so different realisation strategies can be compared on meaning rather than on serialisation details, evidence-node identity, timestamps, or other non-semantic metadata.

## Profiles covered

- Eligibility: `elg:E1`, `elg:E2`, `elg:E4`, `elg:E5`
- Behaviour: `bhv:B-P1`, `bhv:B-P2`
- Surface: employment index, multi-hop promotion, and crosswalk promotion

## Semantic-output projection

A conforming evaluator projects its result to one of the following tuples before comparison.

### Eligibility projection

Compare only:

- decision IRI
- profile IRI
- question IRI
- decision value IRI

Ignore:

- evidence node identity
- recording timestamp
- validation-report wrapper nodes
- storage graph name

### Behaviour transition projection

Compare only:

- execution IRI
- transition IRI
- applied effect IRI
- profile IRI

Ignore:

- evidence node identity
- execution timestamp
- engine-specific queue identifiers
- materialisation graph name

### Behaviour allowance projection

Compare only:

- account IRI
- allowance definition IRI
- opening balance literal
- consumed amount literal
- expected remaining balance literal
- absorption policy IRI
- profile IRI

Ignore:

- cache identifiers
- generated node identity for intermediate calculations
- materialisation timestamps
- projection graph name

## Cases

- [cases/eligibility-e1-undetermined.ttl](cases/eligibility-e1-undetermined.ttl)
- [cases/eligibility-e2-contained.ttl](cases/eligibility-e2-contained.ttl)
- [cases/eligibility-e3-hierarchical-exclusion.ttl](cases/eligibility-e3-hierarchical-exclusion.ttl)
- [cases/eligibility-e4-any-sufficient.ttl](cases/eligibility-e4-any-sufficient.ttl)
- [cases/eligibility-e5-stray-link.ttl](cases/eligibility-e5-stray-link.ttl)
- [cases/eligibility-e6-exclusions-without-contract.ttl](cases/eligibility-e6-exclusions-without-contract.ttl)
- [cases/eligibility-e7-exact-over-a-cycle.ttl](cases/eligibility-e7-exact-over-a-cycle.ttl)
- [cases/eligibility-e7b-hierarchical-over-a-cycle.ttl](cases/eligibility-e7b-hierarchical-over-a-cycle.ttl)
- [cases/eligibility-e8-order-of-reasons.ttl](cases/eligibility-e8-order-of-reasons.ttl)
- [cases/eligibility-e9a-candidate-kept.ttl](cases/eligibility-e9a-candidate-kept.ttl)
- [cases/eligibility-e9b-candidate-removed.ttl](cases/eligibility-e9b-candidate-removed.ttl)
- [cases/eligibility-e9c-membership-removed.ttl](cases/eligibility-e9c-membership-removed.ttl)
- [cases/eligibility-e10a-link-kept.ttl](cases/eligibility-e10a-link-kept.ttl)
- [cases/eligibility-e10b-link-removed.ttl](cases/eligibility-e10b-link-removed.ttl)
- [cases/eligibility-profile-all-required-table.ttl](cases/eligibility-profile-all-required-table.ttl)
- [cases/eligibility-profile-any-sufficient-table.ttl](cases/eligibility-profile-any-sufficient-table.ttl)
- [cases/eligibility-profile-unresolved-condition.ttl](cases/eligibility-profile-unresolved-condition.ttl)
- [cases/eligibility-profile-interval-and-concept.ttl](cases/eligibility-profile-interval-and-concept.ttl)
- [cases/eligibility-negation-set-membership.ttl](cases/eligibility-negation-set-membership.ttl)
- [cases/eligibility-negation-hierarchical.ttl](cases/eligibility-negation-hierarchical.ttl)
- [cases/eligibility-negation-in-a-profile.ttl](cases/eligibility-negation-in-a-profile.ttl)
- [cases/eligibility-interval-closed-bounds.ttl](cases/eligibility-interval-closed-bounds.ttl)
- [cases/eligibility-interval-open-bounds.ttl](cases/eligibility-interval-open-bounds.ttl)
- [cases/eligibility-interval-one-bound.ttl](cases/eligibility-interval-one-bound.ttl)
- [cases/eligibility-interval-several-ranges.ttl](cases/eligibility-interval-several-ranges.ttl)
- [cases/eligibility-interval-candidate-range.ttl](cases/eligibility-interval-candidate-range.ttl)
- [cases/eligibility-interval-units.ttl](cases/eligibility-interval-units.ttl)
- [cases/eligibility-binding-temporal-handover.ttl](cases/eligibility-binding-temporal-handover.ttl)
- [cases/eligibility-binding-open-ended.ttl](cases/eligibility-binding-open-ended.ttl)
- [cases/eligibility-binding-scope-specificity.ttl](cases/eligibility-binding-scope-specificity.ttl)
- [cases/eligibility-binding-fallback.ttl](cases/eligibility-binding-fallback.ttl)
- [cases/eligibility-binding-none-applies-exclusions-only.ttl](cases/eligibility-binding-none-applies-exclusions-only.ttl)
- [cases/eligibility-refusal-no-match-strategy.ttl](cases/eligibility-refusal-no-match-strategy.ttl)
- [cases/eligibility-refusal-no-composition-operation.ttl](cases/eligibility-refusal-no-composition-operation.ttl)
- [cases/eligibility-refusal-no-required-range-set.ttl](cases/eligibility-refusal-no-required-range-set.ttl)
- [cases/eligibility-refusal-interval-overlap.ttl](cases/eligibility-refusal-interval-overlap.ttl)
- [cases/behaviour-bp1-transition.ttl](cases/behaviour-bp1-transition.ttl)
- [cases/behaviour-bp2-sequential-allowance.ttl](cases/behaviour-bp2-sequential-allowance.ttl)

### Generated cases

103 further Eligibility cases are generated and are listed only in [manifest.ttl](manifest.ttl), between the two comments that mark its generated block. Their files are named `cases/eligibility-g<n>-...` and `expected/eligibility-g<n>-...`, and no hand case takes a name that starts `eligibility-g`.

| Name | Generated from | Cases | Decisions |
|---|---|---|---|
| `eligibility-g1-` | concept matching, a flat or a chained scheme of three concepts under set membership or hierarchical match, with every required and excluded set and a candidate outside the scheme | 28 | 112 |
| `eligibility-g2-` | the hierarchy relation, one scheme walked by each of two relations and by `skos:broader`, with three required and three excluded sets | 27 | 108 |
| `eligibility-g3-` | set comparison, subset, intersects and disjoint under exact and hierarchical match, with each closure named or not and the condition negated or not, over five subjects | 48 | 240 |

`mise run build:conformance-cases` writes them from the three differential sweeps of the reference evaluator's tests, `tools/reference/eligibility/tests/test_differential.py`. Each sweep input becomes a case only where every reading agrees on every decision: the plan module's decision table where it states one, the reference evaluator, the compiled SPARQL on rdflib and on Oxigraph, and the compiled SHACL. An input the readings disagree on is no case, and the task lists it. A generated case states decisions at level 1 only and no reason. Never edit one by hand. `mise run check:conformance-corpus` fails where a committed generated file or the manifest's block differs from what the sweeps, the plan module and the reference evaluator give.

Each generated case keeps its nodes in a namespace of its own, `https://example.org/lattice/test/conformance/<name>/`, so two cases loaded into one graph share no node.

Eligibility cases are evaluated by compiling each case's admission profiles with `tools/mork_compilers` and running the profile's SPARQL query and SHACL shapes. Both must produce the expected decision for every record. The reference evaluator reads the same cases for the reason of an Undetermined decision (Format, below).

## Format

The manifest's terms are declared in [vocabulary.ttl](vocabulary.ttl) under the `ecc:` namespace, and [shapes.ttl](shapes.ttl) checks the manifest before any case runs. A case has exactly one of `ecc:caseFile` and `ecc:surfaceContractFile`. A case IRI stays in the example namespace.

An input holds the declarations, the questions and the decision nodes with their profile and question. It never holds `elg:decisionValue`, which only the expected file states. Where a profile's conditions are bound to a class of subjects, a compiled reading decides each subject and there is no candidate to offer, so the question and the decision node each name their subject with `elg:aboutSubject`, and the expected file states the decision value on that decision node as for a question. Eligibility does not declare `elg:aboutSubject` yet. An Eligibility case that expects decisions names with `ecc:tests` the semantic laws its outcomes rest on, and no static constraint. The runner checks coverage both ways before any case runs. Every semantic law of Eligibility has a case, except those `AWAITING_CASES` in `tools/phase8_conformance.py` names with the planned slice that writes them, and a law listed there fails once it gains a case.

The runner compares at two levels and reports them apart. Level 1 is the decision value per decision node, read through the compiled SPARQL and the compiled SHACL. Level 2 applies where an expected decision states `elg:undeterminedReason`, and compares it with the reason each reading gives. Two readings give one, the compiled SPARQL and the reference evaluator (`tools/reference/eligibility`), which the runner reports apart. A reading that gives none is reported as not compared, never as a pass. The compiled SHACL gives none.

The reference evaluator reads a case from its own statements and never from a compiled plan. It reads a profile whose conditions match by `elg:ExactMatch`, `elg:SetMembership` or `elg:HierarchicalMatch` with no wildcard, offered their candidates by questions. It does not read an interval condition, a nested profile, a set comparison, a condition bound to evidence, or a decision with two questions for one condition, and a reason there is not compared by it. Where it reads a decision that states a reason and does not find it Undetermined, or refuses its condition, level 2 fails.

An expected file states a reason only where the two readings agree on it. Every Undetermined decision of cases e1 to e10b states one, and so does every Undetermined decision of the hand cases for profiles, negation and scheme bindings but five. Two, in the two profile tables, have two Undetermined conditions. Three hold an interval condition, which the reference evaluator does not read, one in `eligibility-profile-interval-and-concept` and two in `eligibility-interval-units`, so only the compiled SPARQL gives their reason and none is stated. An Undetermined decision gives one reason, the first that holds in the order the Eligibility README states beside its decision table. For a profile with several Undetermined conditions the layer states no order yet, and the two readings differ there, so no case states a reason for one.

A case carries its schemes and no graph derived from them. A reading that decides a hierarchical condition from the member links graph of a scheme version, as the compiled SPARQL does, derives that graph from the case's statements before it decides, which the runner does by running Vocabulary's publication update for each scheme version a query reads.

A case with `ecc:caseFile` and `ecc:usesProfile` has exactly one of `ecc:expectedFile` and `ecc:expectsRefusal`. A refusal case has no expected file, names the law or rule its input breaks, and may name the diagnostic with `ecc:expectsDiagnostic`. It passes when the compiler refuses the input with `IRCompileError`. The law and the diagnostic are not yet compared, since the compiler's refusals do not name them.

Surface cases are declared in [manifest.ttl](manifest.ttl) with `ecc:surfaceContractFile` and `ecc:surfaceContractKey`. They use the Surface source graph as the oracle and compare generated assertions through the R2 parity harness.

## Expected outputs

- [expected/eligibility-e1-undetermined.ttl](expected/eligibility-e1-undetermined.ttl)
- [expected/eligibility-e2-contained.ttl](expected/eligibility-e2-contained.ttl)
- [expected/eligibility-e3-hierarchical-exclusion.ttl](expected/eligibility-e3-hierarchical-exclusion.ttl)
- [expected/eligibility-e4-any-sufficient.ttl](expected/eligibility-e4-any-sufficient.ttl)
- [expected/eligibility-e5-stray-link.ttl](expected/eligibility-e5-stray-link.ttl)
- [expected/eligibility-e7-exact-over-a-cycle.ttl](expected/eligibility-e7-exact-over-a-cycle.ttl)
- [expected/eligibility-e8-order-of-reasons.ttl](expected/eligibility-e8-order-of-reasons.ttl)
- [expected/eligibility-e9a-candidate-kept.ttl](expected/eligibility-e9a-candidate-kept.ttl)
- [expected/eligibility-e9b-candidate-removed.ttl](expected/eligibility-e9b-candidate-removed.ttl)
- [expected/eligibility-e9c-membership-removed.ttl](expected/eligibility-e9c-membership-removed.ttl)
- [expected/eligibility-e10a-link-kept.ttl](expected/eligibility-e10a-link-kept.ttl)
- [expected/eligibility-e10b-link-removed.ttl](expected/eligibility-e10b-link-removed.ttl)
- [expected/eligibility-profile-all-required-table.ttl](expected/eligibility-profile-all-required-table.ttl)
- [expected/eligibility-profile-any-sufficient-table.ttl](expected/eligibility-profile-any-sufficient-table.ttl)
- [expected/eligibility-profile-unresolved-condition.ttl](expected/eligibility-profile-unresolved-condition.ttl)
- [expected/eligibility-profile-interval-and-concept.ttl](expected/eligibility-profile-interval-and-concept.ttl)
- [expected/eligibility-negation-set-membership.ttl](expected/eligibility-negation-set-membership.ttl)
- [expected/eligibility-negation-hierarchical.ttl](expected/eligibility-negation-hierarchical.ttl)
- [expected/eligibility-negation-in-a-profile.ttl](expected/eligibility-negation-in-a-profile.ttl)
- [expected/eligibility-interval-closed-bounds.ttl](expected/eligibility-interval-closed-bounds.ttl)
- [expected/eligibility-interval-open-bounds.ttl](expected/eligibility-interval-open-bounds.ttl)
- [expected/eligibility-interval-one-bound.ttl](expected/eligibility-interval-one-bound.ttl)
- [expected/eligibility-interval-several-ranges.ttl](expected/eligibility-interval-several-ranges.ttl)
- [expected/eligibility-interval-candidate-range.ttl](expected/eligibility-interval-candidate-range.ttl)
- [expected/eligibility-interval-units.ttl](expected/eligibility-interval-units.ttl)
- [expected/eligibility-binding-temporal-handover.ttl](expected/eligibility-binding-temporal-handover.ttl)
- [expected/eligibility-binding-open-ended.ttl](expected/eligibility-binding-open-ended.ttl)
- [expected/eligibility-binding-scope-specificity.ttl](expected/eligibility-binding-scope-specificity.ttl)
- [expected/eligibility-binding-fallback.ttl](expected/eligibility-binding-fallback.ttl)
- [expected/eligibility-binding-none-applies-exclusions-only.ttl](expected/eligibility-binding-none-applies-exclusions-only.ttl)
- [expected/behaviour-bp1-transition.ttl](expected/behaviour-bp1-transition.ttl)
- [expected/behaviour-bp2-sequential-allowance.ttl](expected/behaviour-bp2-sequential-allowance.ttl)

## Interpretation

Gate 5 is satisfied when every accepted evaluator profile for a case produces a semantic-output projection identical to the expected output for that case, modulo the excluded non-semantic metadata listed above. The current automated Surface gate is:

```bash
mise run check:conformance-corpus
```

This corpus fixes the comparison contract so later automation does not invent it implicitly.
