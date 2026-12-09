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

Eligibility cases are evaluated by compiling each case's admission profiles with `tools/mork_compilers` and running the profile's SPARQL query and SHACL shapes. Both must produce the expected decision for every record.

## Format

The manifest's terms are declared in [vocabulary.ttl](vocabulary.ttl) under the `ecc:` namespace, and [shapes.ttl](shapes.ttl) checks the manifest before any case runs. A case has exactly one of `ecc:caseFile` and `ecc:surfaceContractFile`. A case IRI stays in the example namespace.

An input holds the declarations, the questions and the decision nodes with their profile and question. It never holds `elg:decisionValue`, which only the expected file states. An Eligibility case that expects decisions names with `ecc:tests` the semantic laws its outcomes rest on, and no static constraint. The runner checks coverage both ways before any case runs. Every semantic law of Eligibility has a case, except those `AWAITING_CASES` in `tools/phase8_conformance.py` names with the planned slice that writes them, and a law listed there fails once it gains a case.

The runner compares at two levels and reports them apart. Level 1 is the decision value per decision node, read through the compiled SPARQL and the compiled SHACL. Level 2 applies where an expected decision states `elg:undeterminedReason`, and compares it with the reason the reading gives. A reading that gives none is reported as not compared, never as a pass.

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
