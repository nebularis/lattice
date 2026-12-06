<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-DOC4, the layer interactions record

**Unit:** [`improved-ontology-documentation`](../status/improved-ontology-documentation.md), slice OD-DOC4 ([plan](../plans/improved-ontology-documentation.md#brief-for-od-doc4-the-layer-interactions-record-2026-11-12)).
**Builds on:** STD-326, PRI-83 to PRI-86, MEC-104 and MEC-105, and the accepted decisions the record links.
**Built autonomously**, 2026-12-06, at the maintainer's word that the ledger's design is settled enough to document.

## Invariant

One maintained document, [layer-interactions.md](../../architecture/layer-interactions.md), says how the layers work together at design time and at runtime. It cites only Accepted and Published decisions, its import table is what the catalogue states, every file it links exists, and a question about how two layers interact is answered by one of its sections and never by a sketch.

## What changed

- `docs/architecture/layer-interactions.md`, new, in eight sections, listed in the Architecture section of the site and in its index page.
- `tools/test_layer_interactions.py`, new, run by `check:ontology-catalog`.
- `docs/developer/mechanisms.md`, MEC-122 to MEC-128, one entry for each of sections 1 to 7, with the `cross-layer-design` activity. MEC-104 and MEC-105 point at sections 4 and 6.
- `docs/developer/principles.md`, PRI-83 to PRI-86 point at sections 3, 2, 5 and 4. `docs/developer/standards.md`, STD-327 points at section 4, and STD-326 at the record, with its interim sentence about the brief's inputs removed.
- The architecture skill's layer section points at the record, in its source under `.vyvid/own` and in the composed skill.

## Decisions taken alone, for the maintainer's review

| Choice | Taken | Alternative | Cost of what was taken |
|---|---|---|---|
| Section 8 and a slice for each row | The table names the interaction, the decision and what is released. It names no slice, since the record is a site page and a site page never refers to a slice or a status record | A slice column, as the brief asked, which the publication rule refuses, or the record kept off the site | A reader of the record cannot see which unit builds a row. The mapping is in the table below, a snapshot |
| The check that every row names a slice the board knows | Not built. Six of the ten rows have no slice | The check over a developer-side table | Nothing fails when a decided interaction has no planned home |
| The kind of each register entry | Seven mechanisms, each marked as not ratified | Patterns for sections 1, 3 and 5 | A reader looking for a pattern finds a mechanism |
| The owner of each entry | The layer the section turns on most, since the register's owner names one unit | A new owner for entries that span layers, which the extractor does not declare | An entry about several layers is listed under one |
| MEC-106's pointer | Left on the balances sketch | Moved to section 8 | The record does not restate how a cut is computed, so a section of it would answer weakly |
| The insurance event's figures | The released aggregate example's, with the decided single posting described beside them | Figures from the decision's own walk-through | The table shows a state the example reaches by a posting the decision removes |
| A layer above Instrument that orders instruments | One sentence saying it is proposed, with no link | A row in section 3, which would cite a Proposed decision | The brief's "Ensemble orders instruments" is not in the record |
| The skill's pointer | Edited in the source and in the composed copy by hand, and held equal by `check:skills` | `vyd install`, which also writes hooks and rule files on this machine | None seen |
| TD-114, the import guard's source | Not taken | Moving the guard to the catalogue and deleting the retired overview | The retired overview stays, with its one live table |

## Slices for section 8's rows, read from the boards on 2026-12-06

| Row | Slice | State |
|---|---|---|
| Behaviour imports Ledger and acts on it by effects | LG-3 | planned |
| A threshold regime reads a balance | LG-3 | planned |
| An account definition derived through a projection contract | none | |
| A ledger profile | none | |
| A credit's kind, amount applied and cuts as record terms | none. LG-9 and LG-20 built the kernel and its proofs | |
| A running balance in place of a balance record | none | |
| Conversion leaves Ledger | LG-11 | planned |
| An account definition as a versioned node | none | |
| A runtime evaluator | CCS-12 | blocked |
| A promotion's rows kept current by the write | none. Proposed, not decided | |

## Tests

| ID | Given, when, then | Level | Kind |
|---|---|---|---|
| DOC4-T1 | the record's import table, when compared with each module's catalogue entry, then every substrate module and each standalone module it lists agrees in kind and imports | L1 | positive |
| DOC4-T2 | the record's relative links, when resolved from its folder, then each names a file that exists | L1 | positive |
| DOC4-T3 | `find why does Ledger not import Behaviour`, then MEC-124 and section 3 are first | L4 | positive |
| DOC4-T4 | `find who derives an account definition`, then MEC-104 and section 4 are first | L4 | positive |
| DOC4-T5 | `find where does a runtime dial belong`, then MEC-123 and section 2 are first | L4 | positive |

**One command.** `mise exec -- python -m pytest tools/test_layer_interactions.py -q`, then the three questions with `mise run graph:ask -- find "<question>"`.

**Probe.** A `behaviour` import added to Ledger's row of the table failed DOC4-T1, and the row restored passed.

## Results, 2026-12-06

| Run | Result |
|---|---|
| `tools/test_layer_interactions.py` | 2 passed |
| DOC4-T3 to DOC4-T5 | each returns the record's section first, at 0.86, 0.80 and 0.75 |
| `mise run check:skills` | 15 composed, 0 problems |
| `mise run check:site-sections` | 6 passed |

## What reading found that the record does not fix

- Instrument's README says a threshold regime's measured value is held by an applied layer's capacity model. The Capacity README says the same of its withdrawn profile. Both predate Ledger.
- Ledger's README and both examples lag the addenda of 2026-11-09 and 2026-11-16 to ADR-A131, on conversion, credit kinds, cuts, the running balance and the ceiling.
- Party's README says in prose that it imports Foundation and Quantification, and Wording's that it imports four layers. Each catalogue entry lists one more.
- The architecture skill's layer diagram has no Ledger.
- The decided evaluation order of a layer above Instrument is Proposed, while the Ensemble board lists its acceptance as a blocker.

## Deliberate non-coverage

- No layer's README is rewritten, the stale paragraphs above included.
- The platform's services, which the solution design specification holds.
- Precedence between provisions, which no released layer states.
