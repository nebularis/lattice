<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# What a MORK lookup costs in `mork_rdf` - Status

**Unit ID:** `mork-lookup-keys`
**Status:** building 2026-12-09
**Last updated:** 2026-12-09
**Plan:** [mork-lookup-keys.md](../plans/mork-lookup-keys.md)
**Sketch:** [mork-lookup-keys.md](../sketches/mork-lookup-keys.md)

## Current position

TD-278 measured that a lookup compiled by `tools/mork_rdf` costs the product of its records and its reference members in each query on Oxigraph 0.5.13, and that the unresolved check of a lexical comparison costs the records times the square of the members. The sketch put MLK-Q1 to MLK-Q6 to the maintainer. On 2026-12-09 the maintainer answered MLK-Q1 with a new unit, this one, and MLK-Q2 with its leaning, so MLK-1 reshapes the unresolved check and corrects the README's cost statements, and MLK-2, keys the run derives, is designed and held.

The maintainer also said on 2026-12-09 that the cubic check and the cast comparison's product "need fixing" and that a lookup's queries should run at the keyed form's time. Which of that and MLK-Q2's leaning governs has been asked. Until it is answered MLK-1 is built and MLK-2 is briefed only.

**Next action:** build MLK-1.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| MLK-1 | the unresolved check reshaped, any join a comparison can take with no key, the README's measured costs, a benchmark | building 2026-12-09 |  |
| MLK-2 | keys the run derives for a lookup | planned |  |

## Log

- 2026-12-09: MLK-Q1 answered with a new unit and MLK-Q2 with its leaning. The unit opened with its plan and this record. MLK-1 picked up.
