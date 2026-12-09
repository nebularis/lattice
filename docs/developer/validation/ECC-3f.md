<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-3f, hand cases for refusals

**Slice:** ECC-3f
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decisions 5, 6 and 8

## Invariant

An input that breaks a static constraint of Eligibility is refused before any decision is recorded, and the case names the constraint with `ecc:expectsRefusal`. The corpus states that as data for four constraints beside the two it held, L19 and L9: a condition with no match strategy (L1), an admission profile with no composition operation (L2), an interval containment condition with no required range set (L4) and a condition matching by interval overlap (L5). Each input is otherwise well formed and holds a question and a decision node, so a reading that admits it would record a decision.

## Test cases

Each case is an entry of `test/conformance/manifest.ttl` under the comment `ECC-3f`, with no expected file.

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC3F-01 | Given `eligibility-refusal-no-match-strategy`, a condition with a required concept and no match strategy, when compiled, then it is refused | L4 | L1 | the runner counts a refusal. Witness `test_mork_compilers.py`, `test_wrong_match_strategy_is_refused` | negative |
| ECC3F-02 | Given `eligibility-refusal-no-composition-operation`, a profile of one condition with no composition operation, when compiled, then it is refused | L4 | L2 | the runner counts a refusal. Witness `eligibility_ir.py`, which refuses an operation that is neither all required nor any sufficient | negative |
| ECC3F-03 | Given `eligibility-refusal-no-required-range-set`, an interval containment condition with no required range set, when compiled, then it is refused | L4 | L4 | the runner counts a refusal. Witness `eligibility_ir.py`, "has no elg:requiredRangeSet" | negative |
| ECC3F-04 | Given `eligibility-refusal-interval-overlap`, an interval condition matching by interval overlap, when compiled, then it is refused | L4 | L5 | the runner counts a refusal. Witness `test_wrong_match_strategy_is_refused` | negative |
| ECC3F-05 | Given ECC3F-01's input with a match strategy added, when the runner runs, then it fails, since the case compiled and ran | L4 | the case is refused because of the missing strategy | the probe below | negative |

## One command

```bash
mise run check:conformance-corpus
```

## Artefacts to inspect

- the four inputs `test/conformance/cases/eligibility-refusal-*.ttl`
- the `ECC-3f` block of `test/conformance/manifest.ttl`

## Probe

`elg:matchStrategy elg:ExactMatch` was added to the condition of `eligibility-refusal-no-match-strategy`. The runner failed with "expected a refusal, and the case compiled and ran". Restored from a copy, and the runner passed.

## Findings kept out of the corpus

Each input below breaks a static constraint, and the compiler admits it and both readings record a decision. Run on 2026-12-09 through the runner's two readings. Whether each is a refusal case depends on who refuses it (ECC-Q32), so none is a case.

| Input | Constraint | Compiled SPARQL and SHACL |
|---|---|---|
| a condition with two match strategies, exact match and set membership | L1 | Permitted |
| a condition with exact match and hierarchical match | L1 | Denied |
| a profile with two composition operations | L2 | Permitted |
| a condition that declares a composition operation | L2 | Permitted |
| a condition with no wildcard policy | L3 | Permitted |
| a condition with two wildcard policies | L3 | Permitted |
| an exact condition whose excluded concept is none of its required concepts | L13 | Permitted for a required candidate |
| a hierarchical condition whose excluded concept is under no required concept, or above one | L13 | a decision, Undetermined for the candidate asked, which was outside the scheme |

## Deliberate non-coverage

- **A refusal under a law of Vocabulary has no case.** A conflict between two bindings (V3) and a contract with nothing to resolve to are refused by the compiler, and the coverage check accepts only a law of Eligibility (ECC-Q30). The slice's row stays at building with that question in its Blocked on cell.
- **A refusal that breaks no law has no case.** The compiler refuses more than the laws name, for example a wildcard policy other than no wildcard, a range with no bound, or a range set on no value space (ECC-Q33).
- **A refusal on a bound subject's condition has no case.** Several evidence bindings for one condition, a gap in a binding's step indexes, a reading on another value space and a closure with no licence all need an evidence binding (ECC-Q29).
- **Static constraints the compiler does not refuse**, the table above, and those about a decision record, L6, L7 and L8, which a case could break only in a decision node.
- **The diagnostic is not compared.** A refusal is level 1 by its law alone, and the compiler's message is not part of the expectation.
- **A refusal has no reason for ECC-4 to add.**

## Handoff

Eligibility-law refusals delivered 2026-12-09. The row stays at building until ECC-Q30 is answered.

| Check | Result |
|---|---|
| `mise exec -- python -m tools.phase8_conformance` | 36 Eligibility cases, 6 of them refusals, 270 level 1 comparisons held, 4 of them this slice's refusals, 9 reasons held and 9 not compared, 6 refusal diagnostics not compared, L15, L17 and L18 awaited |
| `mise exec -- python -m pytest tools/test_phase8_conformance.py -q -n 4` | 13 passed in 138 s, over the two minutes a run is meant to stay under |
| `mise run work:normalise -- --apply` and `mise run build:work` | nothing rewritten, the register regenerated |
| `mise run build:knowledge` and `mise run check:identifiers` | the index built with 131049 quads and no note or finding about this unit, and the identifier check passed with 0 unresolved and 0 defined twice |

Not run: the whole `mise run check`, and every other suite. The slice changes no tool and no ontology.

## Results

Filled at verification.

## After ECC-4

Added 2026-12-09, when this slice's branch was merged with ECC-2's and ECC-4's. The questions this pack cites were renumbered then, ECC-Q29 to ECC-Q35. A refusal states no reason, so nothing was added. The shape for L13 is a warning and walks `skos:broader` whatever relation a condition names (TD-282), which bears on ECC-Q32.
