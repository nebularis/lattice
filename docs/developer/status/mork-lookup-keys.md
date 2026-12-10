<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# What a MORK lookup costs in `mork_rdf` - Status

**Unit ID:** `mork-lookup-keys`
**Status:** built 2026-12-10
**Last updated:** 2026-12-09
**Plan:** [mork-lookup-keys.md](../plans/mork-lookup-keys.md)
**Sketch:** [mork-lookup-keys.md](../sketches/mork-lookup-keys.md)

## Current position

TD-278 measured that a lookup compiled by `tools/mork_rdf` costs the product of its records and its reference members in each query on Oxigraph 0.5.13, and that the unresolved check of a lexical comparison costs the records times the square of the members. The sketch put MLK-Q1 to MLK-Q6 to the maintainer. On 2026-12-09 the maintainer answered MLK-Q1 with a new unit, this one, and MLK-Q2 with its leaning, so MLK-1 reshapes the unresolved check and corrects the README's cost statements, and MLK-2, keys the run derives, is designed and held.

The maintainer also said on 2026-12-09 that the cubic check and the cast comparison's product "need fixing" and that a lookup's queries should run at the keyed form's time. Which of that and MLK-Q2's leaning governs has been asked. Until it is answered MLK-1 is built and MLK-2 is briefed only.

MLK-1 was built on 2026-12-09. The cause of the product join was read from Oxigraph's source at tag `v0.5.13`. Its optimiser leaves a variable that `BIND` gave the value of `STR`, `IF` or `STRDT` out of a join's keys, and keeps one bound through `COALESCE`. So no key is needed. Every comparison of text binds each side's text that way and joins on it, the cast binds its cast value that way, and `LookupUnresolved` subtracts the reference nodes with a `MINUS` on the shared term. A lookup's three queries at 8,000 records and 8,000 members take 0.08 to 0.11 s for every comparison, where they took 2.1 s for a term comparison, 7.8 s for a cast, 28 to 54 s for a comparison of text and hours extrapolated for its unresolved check. The rows are held equal to the earlier text's by `tools/mork_rdf/tests/test_lookup_rows.py`, on Oxigraph and on rdflib, and by `mise run check:mork-rdf-lookup-cost`, which prints the before and after. `tools/mork_rdf`'s README states the measured costs in §7.3 and §14.1. The [Validation Pack](../validation/MLK-1.md) has the figures and the probes.

MLK-2 was briefed the same day in the plan's section 4, on the leanings of MLK-Q3 to MLK-Q6, which stay open. On what MLK-1 measured, keys give no gain on Oxigraph 0.5.13. MLK-3 was added to the board for a join's conditions, which MLK-1 did not change or measure.

**Deviations from the plan.** MLK-1 was to reshape the unresolved check and look for a join with no key. It found one for every comparison, so the construct and the ambiguity check of each comparison of text and of the cast changed too, and the lookup expression's pattern in an identity.

**Adversarial probe, 2026-12-09.** The member's type test was taken out of the lexical comparison's reference pattern. `test_lookup_rows.py` failed four cases, each on a value only a node of another class matches, and passed again with the pattern restored.

**Next action:** for the maintainer, the answer on whether keys are still wanted now that a lookup runs at the keyed form's time with none, MLK-Q3 to MLK-Q6, and the four candidate findings for the triple-stores domain in the Validation Pack.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| MLK-1 | the unresolved check reshaped, any join a comparison can take with no key, the README's measured costs, a benchmark | built 2026-12-09, building 2026-12-09 |  |
| MLK-2 | keys the run derives for a lookup | briefed 2026-12-09 |  |
| MLK-3 | a join's conditions measured and given MLK-1's forms | built 2026-12-09 |  |
| MLK-4 | a lookup's three forms measured on Jena ARQ and dotNetRDF | built 2026-12-09 |  |
| MLK-5 | a join's conditions and the inverse, guarded and contextual lookups measured on the three engines | built 2026-12-10 |  |

## Log

- 2026-12-09: MLK-Q1 answered with a new unit and MLK-Q2 with its leaning. The unit opened with its plan and this record. MLK-1 picked up.
- 2026-12-09: MLK-1 built. A lookup joins on a bound term with no key, and its unresolved check is a `MINUS`. MLK-2 briefed and held. MLK-3 planned for a join's conditions.
- 2026-12-09: MLK-3 picked up. A join's conditions are captured as they compile today, then given MLK-1's forms.
- 2026-12-09: MLK-3 built. A join's conditions join on one bound term and `JoinUnmatched` is a `MINUS`, with the rows held equal by test and by the benchmark. Each query takes 0.02 to 0.09 s at 8,000 orders and 8,000 customers. TD-278 keeps the version check.
- 2026-12-09: MLK-4 picked up, to measure a lookup's before, after and keyed forms on Jena ARQ and dotNetRDF with Oxigraph as the control, before MLK-2 is decided.
- 2026-12-09: MLK-4 built. On Jena ARQ and dotNetRDF a lookup's earlier text grows like the product where it compares text and the compiled text grows like the sum. dotNetRDF returns wrong rows for the earlier unresolved check, and its keyed unresolved check is slower than the compiled one. MLK-2 stays held for the maintainer.
- 2026-12-10: MLK-3 and MLK-4 merged back. The maintainer asked that MLK-2 is decided only on every affected case on every supported engine, now PRI-87, so MLK-5 is planned for the joins and the three lookup cases MLK-4 left out.
- 2026-12-10: MLK-5 picked up, to measure every join case and the lookup cases MLK-4 left out on Oxigraph, Jena ARQ and dotNetRDF in the earlier, compiled and keyed forms (PRI-87).
- 2026-12-10: MLK-5 built. Every join case and the seven lookup cases MLK-4 left out ran on Oxigraph, Jena ARQ and dotNetRDF. Oxigraph and Jena gave equal rows. dotNetRDF gave other rows for 12 forms and refuses the cast joins that hold a sub-select. On Jena the compiled construct of a join under a comparison of text is still over 60 s at 8,000 by 8,000, and no keyed form exists for it. MLK-2 stays held for the maintainer. The [Validation Pack](../validation/MLK-5.md) has the figures' source.
- 2026-12-10: at the maintainer's ask, a keyed form of `join, lexical comparison` was written by hand (`benchmark/mork-rdf-lookup-cost/keyed_join.py`) and run on the three engines. On Jena ARQ it took 0.19 to 0.28 s at 8,000 by 8,000 where the compiled construct and `JoinAmbiguous` are over 60 s, with equal rows, so a key answers the Jena case. One text with no key was tried and was still over 60 s on Jena. The figures are in the benchmark's README.
