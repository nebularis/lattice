<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-9, Party

**Unit:** [`improved-ontology-documentation`](../status/improved-ontology-documentation.md), slice OD-9 ([plan](../plans/improved-ontology-documentation.md)).
**Implements:** ADR-A126 for Party, and closes Party's part of TD-16.
**Built autonomously**, 2026-12-28 (MIG-Q4).

## Invariant

Party's README is in the 13-section layout and is the source of its spec and vocabulary documents. Each generated file is the same graph as at `5190675a` except for the ten lines, nine differences, in [OD-9-reconciliations.txt](OD-9-reconciliations.txt): each document's `dct:description`, `dct:creator` and their declarations, and one text change to the `fnd:utility` of `pty:delegatesFrom`. No class, property, individual or restriction changed.

## What changed

- `ontology/party/README.md`, migrated:
  - **§2:** header, prefix and creator tables, one header row for each document.
  - **§3:** the extraction contract, and the catalogue entry now naming `vocab/party-vocab.ttl`.
  - **§4 Overview:** a short account of the layer and the generated class diagram.
  - **§5 Detailed Design:** the design decisions, the old Alignments and Annotation Properties statements, and usage notes.
  - **§6:** 7 classes, 8 object properties, 2 datatype properties and 7 individuals. Every restriction row is asserted in OWL only, so Party still has no shape.
  - **§7 to §13:** shapes Not applicable, the worked examples, Not applicable twice, dependencies, release notes with a 0.8.0 entry rebuilt from commit `546d0172`, open issues.
- `ontology/party/vocab/README.md`, deleted. Its individuals are in §6.4 and its prose is in §5.1, §6.4 and §13, so there is one source.
- `ontology/party/spec/party.ttl` and `ontology/party/vocab/party-vocab.ttl`, regenerated in the extractor's layout.
- `ontology/party/projection/behaviour.ttl` is empty. An extraction contract has no projection role, so it stays written by hand (§3).

## Graph text change, for the maintainer's review

| Term | Old literal ends | New literal ends |
|---|---|---|
| `pty:delegatesFrom`, `fnd:utility` | `Each Delegation individual names exactly one (§6); the multiplicity is in there being many Delegation individuals.` | `Each Delegation individual names exactly one (§6). The multiplicity is in there being many Delegation individuals.` |

The `writing` check refuses an added line with a semicolon. The reconciliations file lists the change as the ninth difference, in two lines, one at the ref and one in the tree.

## Differences between the README and the files

No graph difference. At `5190675a` the README's `turtle-spec` blocks and `spec/party.ttl` held the same 131 triples, and the vocabulary README's blocks held the individuals of `party-vocab.ttl`, without the ontology header.

Where the two disagreed and one side changed later, or the statement was plainly wrong, these were resolved.

| Statement | Side that changed last | Winner |
|---|---|---|
| "Party imports Foundation and Quantification" | the file, `56fc0e1d` (2026-10-28), against the prose of `04f6f9ae` (2026-10-23) | file. §11 names Foundation |
| A SHACL shape constrains the role and composition-rule baselines, or will | the file, `56fc0e1d`, which deleted the shape files | file. §13 says no such constraint is built |
| `pty:RoleOccupancy`: the Utility paragraph said "set `occupiedBy` once an actor is bound", the literal says filling it is a new version and never an edit. The one pair that differs in meaning | the literal, `56fc0e1d`, against the paragraph of `692b443e` | file |
| `pty:delegatesTo`: the Utility paragraph and the literal are worded differently | the literal, `692b443e`, against the paragraph of `b052d540` | file |
| "upward references are left to the higher layer's own projection file(s) to declare" | an inherited statement, corrected on review | §11 says the higher layer declares them in its own spec or a projection file |
| Instrument's projection hangs Obligor and Obligee off an obligation's direction | an inherited statement, corrected on review, since Instrument has no projection | §5.1 names `ins:obligor` and `ins:obligee` |

## For the maintainer

For these eleven terms the README's `**Utility.**` paragraph and the `fnd:utility` literal were written in one commit and are worded differently. None changes what a term means. §6 keeps the file's literal, and the reviewer's view is that the literal is kept for all of them.

| Term | Commit |
|---|---|
| `pty:Actor`, `pty:Role`, `pty:Delegation`, `pty:Guarantor`, `pty:hasParticipant` | `692b443e` |
| `pty:ParticipationGroup`, `pty:CompositionRule`, `pty:GroupMembership`, `pty:outwardShare`, `pty:inwardShare` | `546d0172` |
| `pty:delegatesFrom` | `b052d540` |

The paragraph of `pty:Delegation` says more than its literal, naming `fnd:hasEvidence` as the authorisation and `fnd:hasTemporalScope` as the period. It could be folded into the literal if literal edits are allowed. It is not folded, and §5.2 holds it.

What any other paragraph said beyond its literal is in §5.1, §5.2 or §6.5.

## Definitions written

None. Every term already had a definition.

## Decisions taken alone, for the maintainer

1. **The vocabulary README is deleted.** The alternative keeps it as a pointer, at the cost of a second page to hold current.
2. **§1 keeps its first paragraph only**, so `dct:description` says what Party models. The imports paragraph is in §11.
3. **History sentences are restated as current facts**, for example "Earlier versions described occupancies as". Keeping them costs a README that states superseded designs.
4. **Old open items dropped:** tightening the spec document's §4 (done), and the note that the Turtle was never parsed. "Not attemptable until those documents exist" is cut from the Guarantor item, since both now exist.
5. **The vocabulary README's purpose sentence is corrected.** It said the vocabulary is provided "via Vocabulary's scheme-contract mechanism", against the design decisions of both READMEs. §6.4 says it is not bound through that mechanism.
6. **"(TD-110)" is removed from the 0.20.0 release note**, since a user-facing page names no working record. One `Unreleased` entry describes the migration.
7. **The migration paths of the 0.8.0 note** are read from the replaced and new terms, since the commit states none.

The records shared with the other migrations (the extraction test's layer list, TD-16, the mechanism register's anchors and the site page) are the coordinator's.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| OD9-T1 | the migrated README / the migration check against `5190675a` with the reconciliations / passes, 10 reconciled lines | L5 | + |
| OD9-T2 | the migrated README / the migration check without them / fails with those differences and no other | L5 | − |
| OD9-T3 | the migrated README / the extractor with `--check` / 2 artefacts and the README's regions consistent | L4 | + |

## Command

```bash
mise run check:literate-migration -- party 5190675a --reconciliations docs/developer/validation/OD-9-reconciliations.txt
```

## Results

2026-12-28, in a checkout where Wording and Behaviour were being migrated at the same time:

- **OD9-T1:** passes, 10 reconciled lines, which are the nine differences. **OD9-T2:** failed with the first 8 lines, run before the literal change. **OD9-T3:** 2 artefacts consistent.
- `check:catalogue` and `check:import-guard` pass.
- The extraction, grammar, migration-check, catalogue, import-guard, Instrument and hooks tests: 536 passed. `check:site-sections` passes.
- `check:published-decisions` fails on other layers' READMEs, 23 lines on the last run, and none of Party's.
- `check:ontology-versioning` fails, as expected before the release, on 6 changed release files.
- `tools/writing_rules.py` on the README and on this pack reports no failure.
- The suites and checks above ran before the review's changes, which touch the README, one literal and this pack.

## Deliberate non-coverage

- The class diagram was not rendered in a browser.
- The version bump and re-pins, which the one release after the migrations takes.
- Party's shapes (TD-110).
