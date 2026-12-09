<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Plan: what a MORK lookup costs in `mork_rdf`, and the keys a run may derive for it

**Unit ID:** `mork-lookup-keys` (MLK)
**Prefix:** MLK
**Unit type:** multi-slice unit, validation gate per slice
**Status:** planned 2026-12-09, MLK-Q1 and MLK-Q2 answered, MLK-Q3 to MLK-Q6 open
**Sketch:** [mork-lookup-keys.md](../sketches/mork-lookup-keys.md)
**Status record:** [mork-lookup-keys.md](../status/mork-lookup-keys.md)
**ADR:** none yet. MLK-2 drafts a Proposed addendum to ADR-A23 if it is built
**Takes on:** TD-278
**Depends on:** nothing unbuilt. `tools/mork_rdf` as `config-studio` and `studio-visual-authoring` left it

## 1. Goal and acceptance

A lookup compiled by `tools/mork_rdf` costs on its runner's engine what its README says it costs, with each figure measured and reproducible, and no query of a lookup costs more than the product of its records and its reference members. Accepted when each slice's Validation Pack passes, TD-278 names only what a later slice holds, and the rows of every lookup are what they were.

## 2. Decisions

The sketch's section 4. MLK-Q1 was answered on 2026-12-09 with a new unit, this one. MLK-Q2 was answered the same day with its leaning, so the absence check is reshaped and the README's cost statements corrected now, and keys are designed and held. MLK-Q3 to MLK-Q6 are open with their leanings, and MLK-2 is briefed on those leanings.

## 3. Slices

| Slice | What | Done when | Estimate |
|---|---|---|---|
| MLK-1 | the compiled `LookupUnresolved` check in a shape that costs no more than the lookup's own join, any comparison that needs no key and no stored triple to join on an index, `mork_rdf`'s README with measured costs, and a benchmark of the before and after | the rows of every lookup kind equal the earlier text's on unresolved, resolved and ambiguous records, `mise run check:mork-rdf` passes, and the benchmark prints both at 500, 2,000 and 8,000 | 60k tokens |
| MLK-2 | keys the run derives, the sketch's option C, on the leanings of MLK-Q3 to MLK-Q6 | held until the maintainer says so. Briefed in section 4 | section 4 |

## 4. MLK-2, the brief

Written when MLK-1 is built, since it starts from what MLK-1 leaves.
