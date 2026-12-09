<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Formal Methods, Track H: Status

**Unit ID:** `formal-methods-track-h` (phase, within the `formal-methods` epic)
**Status:** built 2026-11-01. In progress. H1 (FMH-1.1 to FMH-1.5, with FMH-1.4c), the aggregate-ownership slices FMH-HO0 to FMH-HO9 and FMH-2.0 to FMH-2.3 are merged to `main` and signed off (H1 and HO 2026-10-10, FMH-2.0 to FMH-2.3 2026-10-12). FMH-2.4a and FMH-2.4b are built and reviewed, and every decision in their Validation Packs is taken (2026-10-13), awaiting the maintainer's merge with the triple-store record. ADR-A123 is accepted with five addenda, ADR-A124 and ADR-A125 are accepted. FMH-2.5 and FMH-2.6 are built (2026-10-13). Every decision of FMH-2.5 is taken, and the maintainer approved FMH-2.6 on 2026-10-13 with three design questions open (RQ4 to RQ6), awaiting the merge. FMH-2.6b's event half is built, approved and merged to `main` (2026-10-14), with its six regenerated expected profiles re-approved and the change to `test_ho6_t14` countersigned. Its ADR-A123 addendum is a draft. Its patch-log half is held (H-D33).
**Last updated:** 2026-12-09 (FMH-2.13 briefed, FMH-Q1 to FMH-Q8 open)
**Plan:** [formal-methods-track-h.md](../plans/formal-methods-track-h.md)
**Sketches:** [formal-methods-track-h.md](../sketches/formal-methods-track-h.md) (main),
[formal-methods-track-h-protocols.md](../sketches/formal-methods-track-h-protocols.md),
[formal-methods-track-h-specification.md](../sketches/formal-methods-track-h-specification.md),
[persistence-aggregate-ownership.md](../sketches/persistence-aggregate-ownership.md) (normative for FMH-HO0 to FMH-HO9),
[formal-methods-track-h-typed-ir.md](../sketches/formal-methods-track-h-typed-ir.md) (FMH-2's brief)
**Aggregate ownership:** the exploration note [persistence-aggregate-ownership.md](../notes/persistence-aggregate-ownership.md)
and its spike [`spikes/persistence-aggregate-ownership`](../../../spikes/persistence-aggregate-ownership/README.md),
reviewed in [persistence-aggregate-ownership-review.md](../notes/persistence-aggregate-ownership-review.md),
which records our decisions (H-D14) and the findings the HO slices act on
**Epic status:** [formal-methods.md](formal-methods.md)
**Decided by:** [ADR-A-FM4](../../architecture/decisions/ADR-A-FM4-persistence-formal-methods-home-and-scope.md)
(accepted, 2026-10-10, H-D1)

## Current position

As of 2026-10-10, H1 and the aggregate-ownership work (FMH-HO0 to FMH-HO9) are merged to `main`, which signs
off every slice on the branch. ADR-A122 is accepted, and the release tags `persistence-v0.3.0`,
`persistence-shapes-v0.3.0` and `persistent-foundation-v0.2.0` exist on `main` and on the remote. FMH-2
is briefed in the [typed IR sketch](../sketches/formal-methods-track-h-typed-ir.md).

The background, as written when the track began: this track is new, drafted 2026-10-08 directly from an independent, exhaustive review
(`docs/developer/notes/rdf-engine/persistence-fml.md`) applying this epic's own techniques to the
Persistence layer. The review itself was read in full, cross-checked
section by section against the epic's own existing track structure (B, C, E) before this track's
plan and sketches were written, so that it connects to, rather than duplicates, what those tracks
already established (the claim/gate discipline, the Isabelle and Alloy homes, the epic's own
rolling-wave discipline for scoping a first slice).

**Why Persistence, briefly** (full argument in the main sketch §1): it is a structurally different
pilot from Eligibility (tracks B/C/E's only target so far), specifically because its own recorded
defect history (three remediation passes, documented in the review's own calibration table) is
dominated by concurrency and protocol defects — a class none of this epic's existing techniques
(reference semantics, Alloy, Isabelle) reach at all. This track's FMH-5 slice is the epic's first use
of rung T4 (TLA+/Quint model checking), named in the epic sketch since its first draft but never
yet attempted.

**Explicitly out of scope, for this entire track:** any relational or SQL-compilation work (a
separate, independent review, `sql-feedback.md`, names its own different formal-methods
programme). See the main sketch §2 and ADR-A-FM4 decision 1.

`ADR-A-FM4`, which decides this track's home (mechanised theories under `tools/proofs/persistence/`,
design-time models, Alloy and TLA+/Quint, under `tools/models/`) and its scope (RDF/SPARQL only, no
relational work), was accepted on 2026-10-10 (H-D1). The current next action is the
section below.

## Next action

Every planned FMH-2 slice is built and committed on this branch, not pushed: FMH-2.6c to H2.6g, W-65, AIR-66, FMH-2.7, H2.8a to FMH-2.8c, FMH-2.9,
FMH-2.11a and FMH-2.11b, with the follow-ups of 2026-10-21 (enumerations closed, the class diagram in parts) and the test work of FMH-TS-1 and
FMH-TS-2. The review tranche R1 to R10 was answered on 2026-10-20 (History). Versioning is ignored on this branch (TD-64), so
`check:ontology-versioning` fails with `UNBUMPED`, as expected.

### For the maintainer's review

| # | What | Where |
|---|---|---|
| Q1 | FMH-2.9's decisions D-43 and D-45 to D-49 (D-42 and D-44 approved), and the 77 removed test cases and changed tests for countersignature | [FMH-2.9](../validation/FMH-2.9.md) |
| Q2 | FMH-2.11a's decisions D-50 to D-58 and D-60 to D-64 (D-59 decided), the 85 drafted definitions and 21 rewritten comments, and the release notes' effect classes (D-62) | [FMH-2.11a](../validation/FMH-2.11a.md) |
| Q3 | FMH-2.11b's decisions D-65 to D-67 | [FMH-2.11b](../validation/FMH-2.11b.md) |
| Q4 | the follow-ups' decisions D-68 to D-73, among them closing the three enumerations of one member (D-68) | FMH-2.11b, "Follow-ups of 2026-10-21" |
| Q5 | FMH-TS-1's decisions and changed tests, among them the session-wide translate-once cache that tests running SPARQL directly on rdflib now go through | [FMH-TS-1](../validation/FMH-TS-1.md) |
| Q6 | 26 stale anchors outside Persistence whose right target is not clear, mostly `#phase-N` links in `docs/developer/INDEX.md` | FMH-2.11b, D-72 |

### Before the merge into `main`

Done 2026-10-21:

- **TD-63**, closed: the history and versioning sketch's §4.2 and §9 are restated from LATTICE's own layers.
- **The minor version bump** (TD-64's rule for this branch): `mise run release:prepare -- 0.19.0`, and the applied modules that pin the
  release take their own minor, `applied-capacity-execution` 0.17.0, `applied-classification` and its vocab 0.4.0, `insurance-common` and its
  vocab 0.8.0, `insurance-exposure` and its vocab 0.3.0 (AIR-66) with its shapes 0.2.0, and `insurance-peril`, its intensity and its vocab
  0.7.0. Each changed README has its release notes. `check:ontology-versioning --base-ref origin/main` finds no unbumped change.
- **The expected profiles**, approved by the maintainer 2026-10-21.
- **`docs/developer/INDEX.md`**, Track H's rows brought up to date.

Left for the maintainer:

1. **Countersignature:** done. FMH-2.9, FMH-TS-1 and `test_c8b_09` were countersigned on 2026-10-21.
2. **The merge**, once the conformance run below is accepted. `mise run check:persistence-conformance` passed on the merge candidate on
   2026-10-21 (4353 passed, 1 xfailed), and `mise run check:full-sweep` passed every check.
3. **After the merge**, then the release tags it prints, `ontologies-v0.19.0` and the applied tags among them.

### Owed later

- The idealised in-place benchmark once TD-42 is fixed (recorded on TD-42).
- `python-test-melting` TM9 to TM12, every other suite on the test defaults (planned 2026-10-21).

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| FMH-2.12 | the rows replace, selected by capability, LR-Q1 to LR-Q4 | built 2026-11-01, awaiting the maintainer's review. [Validation Pack](../validation/FMH-2.12.md), [plan §4.20](../plans/formal-methods-track-h.md#420-h212-the-rows-replace-selected-by-capability-planned-2026-11-01) |  |
| FMH-2.13 | the members read bounded by a checkpoint's stretch, TD-277 | briefed 2026-12-09, [sketch](../sketches/persistence-members-read.md), [plan §4.21](../plans/formal-methods-track-h.md#421-h213-the-members-read-bounded-by-a-checkpoints-stretch-briefed-2026-12-09-td-277) | FMH-Q1 to FMH-Q8 |
| FMH-1.1 | prefix antichain and overlap check | verified 2026-10-09, [Validation Pack](../validation/FMH-1.1.md) |  |
| FMH-1.2a | witness harness, audit witnesses, measured gap list | verified 2026-10-09, [Validation Pack](../validation/FMH-1.2.md) |  |
| FMH-1.2b | witnesses for the refusals and warnings | verified 2026-10-09, [Validation Pack](../validation/FMH-1.2b.md) |  |
| FMH-1.2c | witnesses for the 13 remaining shapes | verified 2026-10-09, [Validation Pack](../validation/FMH-1.2c.md) |  |
| FMH-1.2d | refuse a multi-valued single-valued property, TD-25 | merged 2026-10-10, [Validation Pack](../validation/FMH-1.2d.md) |  |
| FMH-1.3 | static template checks S-3 and S-4 | merged 2026-10-10, [Validation Pack](../validation/FMH-1.3.md) |  |
| FMH-1.4a | refuse a composite boundary with several node properties, H-D4 | merged 2026-10-10, [Validation Pack](../validation/FMH-1.4a.md) |  |
| FMH-1.4b | the declaration/implementation gap report | merged 2026-10-10, [Validation Pack](../validation/FMH-1.4b.md) |  |
| FMH-1.4c | a declaration the compiler cannot honour is a warning or a refusal | merged 2026-10-10, [Validation Pack](../validation/FMH-1.4c.md) |  |
| FMH-1.5 | stable labels | merged 2026-10-10, [Validation Pack](../validation/FMH-1.5.md) |  |
| FMH-HO0 | correct the ownership note and its spike | merged 2026-10-10, [Validation Pack](../validation/FMH-HO0.md) |  |
| FMH-HO1 | composite replace: payload to the default graph, linear sweep, TD-39, TD-36 | merged 2026-10-10, [Validation Pack](../validation/FMH-HO1.md) |  |
| FMH-HO2 | draft ADR-A122, Proposed | built 2026-10-10, [ADR-A122](../../architecture/decisions/ADR-A122-aggregate-ownership.md), accepted |  |
| FMH-HO3 | `dal:` vocabulary 0.3.0: `dal:ownership`, reference data | merged 2026-10-10, [Validation Pack](../validation/FMH-HO3.md). Release tags created on `main` |  |
| FMH-HO4 | ownership tree and path compiler, added beside the old walk | merged 2026-10-10, [Validation Pack](../validation/FMH-HO4.md) |  |
| FMH-HO5 | switch the compiler to the tree, TD-03, TD-35, TD-37, TD-40 | merged 2026-10-10, [Validation Pack](../validation/FMH-HO5.md) |  |
| FMH-HO6 | ownership refusals and the roots-only warning | merged 2026-10-10, [Validation Pack](../validation/FMH-HO6.md) |  |
| FMH-HO7 | composite create and tombstone delete, TD-04 | merged 2026-10-10, [Validation Pack](../validation/FMH-HO7.md) |  |
| FMH-HO8 | injective graph naming within and across families, TD-38 | merged 2026-10-10, [Validation Pack](../validation/FMH-HO8.md) |  |
| FMH-HO9 | ownership documentation and close-out | merged 2026-10-10, [Validation Pack](../validation/FMH-HO9.md) |  |
| FMH-2.0 | ADR-A123 | built 2026-10-10, [Validation Pack](../validation/FMH-2.0.md). A123 accepted, ADR-A79 addendum applied | merged and signed off 2026-10-12 |
| FMH-2.1 | the typed IR and its renderer | built 2026-10-12lt and reviewed** 2026-10-10, five defects fixed. [Validation Pack](../validation/FMH-2.1.md). Its four decisions confirmed. Its suite ran at `1875 passed, 1 xfailed` (2026-10-12) | merged and signed off 2026-10-12 |
| FMH-2.2 | equivalence harness, `bootstrap-version-row` and `append-event` ported | built 2026-10-12lt and reviewed** 2026-10-12, two review findings fixed. [Validation Pack](../validation/FMH-2.2.md). TD-34 closed for these operations | merged and signed off 2026-10-12 |
| FMH-2 | typed IR | **briefed** 2026-10-10, split into FMH-2.0 to FMH-2.9 ([typed IR sketch §7](../sketches/formal-methods-track-h-typed-ir.md#7-slices)) |  |
| FMH-2.3 | named-graph row writers | built 2026-10-12lt and reviewed** 2026-10-12, one review fix. [Validation Pack](../validation/FMH-2.3.md). [Plan §4.1](../plans/formal-methods-track-h.md#41-h23-the-named-graph-row-writers-planned-2026-10-12). Countersignature items signed 2026-10-12. TD-34 closed for its operations | merged and signed off 2026-10-12 |
| FMH-2.4a | the composite ports | built 2026-10-13lt and reviewed** 2026-10-12. [Validation Pack](../validation/FMH-2.4a.md). [Plan §4.2](../plans/formal-methods-track-h.md#42-h24-the-composite-family-and-what-each-store-does-planned-2026-10-12) | the maintainer's merge |
| FMH-2.4b | Oxigraph, probes, benchmark | built 2026-10-13lt** 2026-10-12, reviewed 2026-10-13. [Validation Pack](../validation/FMH-2.4b.md). Decision 1 decided (option D, built in FMH-2.5), and the corrected P1 test countersigned | the maintainer's merge |
| FMH-2.5 | key claims, audits, guard D, the `SELECT` fragment | built 2026-10-23lt** 2026-10-13, autonomously, in six gates. [Validation Pack](../validation/FMH-2.5.md). [Plan §4.3](../plans/formal-methods-track-h.md#43-h25-key-claims-the-audits-and-the-self-calibrating-guard-planned-2026-10-13-built-2026-10-13). TD-34 closed. every decision taken | the maintainer's merge |
| FMH-2.6 | expected compiled profiles, paper check | **built 2026-10-13 and approved by the maintainer 2026-10-13.** [Validation Pack](../validation/FMH-2.6.md). [Plan §4.4](../plans/formal-methods-track-h.md#44-h26-the-expected-compiled-profile-examples-first-and-the-paper-check-planned-2026-10-13-built-2026-10-13). Five of eight review questions answered (H-D24 to H-D28), three open ([write-up](../notes/track-h-h26-review-questions.md)). `mise run build:persistence-expected-profiles` and a check in `check:persistence` | the maintainer's merge. FMH-2.7 waits for RQ4 to RQ6 |
| FMH-2.6b | event slots, patch-log half held, H-D33 | verified 2026-10-14, the event half, approved by the maintainer and complete. The patch-log half is held. Six expected profiles re-approved, `test_ho6_t14` countersigned. [Validation Pack](../validation/FMH-2.6b.md), [plan §4.6](../plans/formal-methods-track-h.md#46-h26b-the-event-and-patch-content-slots-planned-). The patch-log half is held (H-D33) | the merge |
| FMH-2.6c | write disciplines | **built 2026-10-20, awaiting the maintainer's review.** [Validation Pack](../validation/FMH-2.6c.md), [plan §4.9](../plans/formal-methods-track-h.md#49-h26c-the-write-disciplines-planned-2026-10-20). `check:persistence` 2869 passed, 1 xfailed. `check:persistence-oxigraph` 225 passed | the review tranche below |
| FMH-2.6d | patch log for in-place families | planned 2026-10-20, [plan §4.10](../plans/formal-methods-track-h.md#410-h26d-the-patch-log-for-in-place-families-the-link-between-versions-no-receipt-planned-2026-10-20-revised-the-same-day) | FMH-2.6c's review |
| FMH-2.8c | edges once, faster `members`, record classes, member parts | verified 2026-10-20, with decisions, expected profiles and changed tests approved. [Validation Pack](../validation/FMH-2.8c.md), [plan §4.18](../plans/formal-methods-track-h.md#418-h28c-the-follow-ups-of-the-h26-and-h28-reviews-planned-). TD-68 closed, TD-67 narrowed | the merge |
| FMH-2.9 | Mustache retired, D-12 (a), goldens keyed by operation | **built 2026-10-21, awaiting the maintainer's review.** [Validation Pack](../validation/FMH-2.9.md), [plan §4.15](../plans/formal-methods-track-h.md#415-h29-mustache-retired-planned-2026-10-20). No expected profile changed. D-42 to D-49 for ratification | the review |
| FMH-2.11a | the Persistence README as a literate specification, graph for graph | **built 2026-10-21, awaiting the maintainer's review.** [Validation Pack](../validation/FMH-2.11a.md), [plan §4.19](../plans/formal-methods-track-h.md#419-h211-the-persistence-readme-as-a-literate-specification-planned-2026-10-20). 137 reconciled differences, `check:persistence` 4258 passed, 1 xfailed, `check:persistence-oxigraph` 368 passed. TD-01 closed. D-50 to D-64 for ratification | the review |
| FMH-2.11b | the narrative, the pictures, the gotchas | **built 2026-10-21, awaiting the maintainer's review.** [Validation Pack](../validation/FMH-2.11b.md), [plan §4.19](../plans/formal-methods-track-h.md#419-h211-the-persistence-readme-as-a-literate-specification-planned-2026-10-20). No graph changed, 49 diagrams render in two themes. D-65 and D-66 for ratification | the review, and D-59's split |
| FMH-2.7 | vocabulary and emission | **planned** 2026-10-14, [plan §4.7](../plans/formal-methods-track-h.md#47-h27-the-vocabulary-and-the-compilers-emission-planned-2026-10-14) | H2.7-Q1 to Q4, and FMH-2.6b's merge |
| FMH-2.8 | typed payload, caller checks | **planned** 2026-10-14, [plan §4.8](../plans/formal-methods-track-h.md#48-h28-the-typed-payload-and-the-caller-side-checks-planned-2026-10-14) | H2.8-Q1 to Q3, and FMH-2.7's merge |
| FMH-3 | specification registry | planned, outlined in the plan | FMH-2 preferred first (smaller, more self-contained), not a hard blocker |
| FMH-4 | exhaustive cross-axis validation, BDD/SMT | planned, outline only | FMH-3 |
| FMH-5 | capability-record extension, TLA+/Quint toolchain spike, protocol models A-D | planned, outline only | FMH-2 (read/write sets from the IR). ADR-A-FM4 is accepted |
| FMH-6 | Isabelle theories: Resolution, Positions, Encoding, Outcomes | planned, outline only | H1, FMH-5 for `Outcomes.thy` |
| FMH-7 | protocol models E-J | planned, outline only | FMH-5, FMH-6 |
| FMH-8 | protocol models K-N, grounding | planned, outline only | FMH-7 |
| FMH-9 | detection-coverage closure, generated audits | planned, outline only | FMH-3, FMH-4 |
| FMH-10 | runtime monitors | planned, outline only | FMH-9 |
| FMH-1.2 |  | built 2026-10-09 |  |
| FMH-2.6e |  | built 2026-10-23 |  |
| FMH-2.6f |  | built 2026-10-23 |  |
| FMH-2.6g |  | built 2026-10-23 |  |
| FMH-2.8a |  | built 2026-10-23 |  |
| FMH-2.8b |  | built 2026-10-23 |  |
| FMH-W65 |  | built 2026-10-23 |  |

## Open questions

| # | Question | Owner |
|---|---|---|
| H-D1 | accept, revise or reject ADR-A-FM4 | **decided 2026-10-10**: accepted, including decision 3 |
| H-D2 | TLA+ or Quint | deferred to FMH-5's own toolchain spike |
| H-D3 | ADR-A79 addendum vs a fresh ADR for FMH-2/H3's design | **decided 2026-10-10 for FMH-2**, left to us by the maintainer: a new ADR-A123 and a dated addendum to ADR-A79 ([typed IR sketch §6](../sketches/formal-methods-track-h-typed-ir.md#6-the-adrs)). FMH-3's when it is briefed |
| H-D4 | fix the composite-boundary soundness gap now (a refusal) or wait for FMH-2's typed IR | decided 2026-10-09: left as a documented, refused combination until FMH-2's typed IR makes the fix structural. H1.4 carries the refusal. Its exact condition needs care, because the shipped composite example nests one property inside another (`lineItem` then `sku`) and TD-03 concerns sibling properties |
| H-D5 | feed track A's ledger once it exists, or keep an independent record permanently | recommend: feed track A once it starts |
| H-D6 | FMH-1.1 reads "antichain" per scope kind. Nested `dal:graphPrefix` values are a **violation** only when the scopes cover a common class (each graph-pattern scope is its own target, so disjoint classes cannot collide). Nested `dal:iriPrefix` values are a **warning**, because the resolver ranks by `dal:priority`. The plan says only "antichain", so this narrows it | agreed 2026-10-09 |
| H-D8 | H1.2 is delivered in three parts (a, b, c), because the first run found 55 of 83 rules unwitnessed and closing them together breaks the slice-sizing rule. The plan's H1.2 validation ("every existing rule either has a witness or is listed as a gap") is met by part a. The plan's metric "vacancy rate closed" is then measured as the shrinkage of `known-gaps.txt` | agreed 2026-10-09 |
| H-D9 | the rule inventory is read from the package's own source (refusals and warnings by syntax, shapes from `constraints.ttl`, audits from the template names), not from a hand-kept list, so a new rule cannot dodge the check. A rule is keyed by its `CrossAxisViolation` kind, or by exception class name for the four refusals that carry no kind | agreed 2026-10-09 |
| H-D10 | how to close TD-25 (a multi-valued functional property is resolved by triple order, law L1). Refuse it in the resolver, run the structural shapes inside `compile`, or add a hygiene check. See the FMH-1.2c Validation Pack for the consequences of each | decided 2026-10-09: refuse it in the resolver. Done in FMH-1.2d |
| H-D11 | S-3 treats a `$name` variable as bound by the caller, read from the template text, since the compiled profile lists no request-time parameters | **decided 2026-10-09**: keep option A, let FMH-2's typed IR settle it. [Walkthrough](../plans/formal-methods-track-h.md#133-h-d11-how-does-the-check-know-which-variables-the-caller-supplies) |
| H-D12 | S-3 treats a `BIND` over bound inputs as binding its variable, though an expression can fail and leave it unbound | **decided 2026-10-09**: keep option A, record the limitation here and in TD-34, take option D (a required-parameter guard) in H2. [Walkthrough](../plans/formal-methods-track-h.md#134-h-d12-does-a-bind-count-as-giving-its-variable-a-value) |
| H-D13 | FMH-1.4a also changes what is bound for a shape with exactly one node property, from the first path to the node property, and puts the boundary closure in path order. The old binding could pick a plain property and depended on triple order. See the FMH-1.4a Validation Pack | **decided 2026-10-10**: Option 1, as a stop-gap. Its unchecked precondition (the bound property is owned) is TD-35 and is reported by H1.4b. FMH-HO5 supersedes it |
| H-D14 | the aggregate-ownership questions AO-Q1 to AO-Q12 | **decided 2026-10-10**: every leaning in the [review §6](../notes/persistence-aggregate-ownership-review.md#6-the-twelve-questions-answered), and no compatibility kept, since nobody else uses `persistence` |
| H-D15 | AO-Q13, naming a named graph from its root | **decided 2026-10-10**: option a (`ENCODE_FOR_URI` of the whole root IRI), on condition that an over-long IRI is very unlikely, which the review shows ([§7](../notes/persistence-aggregate-ownership-review.md#7-one-new-question-ao-q13)) |
| H-D16 | FMH-HO5 touches four Python modules and FMH-HO4 three, beyond the slice-sizing rule read per file | **decided 2026-10-10: option A**, FMH-HO4 and FMH-HO5 stay one slice each. A split of FMH-HO5 was possible with a temporary shim, and was not worth its churn (plan §8) |
| H-D17 | AO-Q14, which graph a composite aggregate lives in (review F10: today's composite template relies on the default graph, against static check S-1) | **decided 2026-10-10: option a**, a mandatory named data graph `dal:dataGraph`. No decision is open |
| H-D18 | how many slices FMH-2 needs | **decided 2026-10-10**: as many as it needs. Ten proposed |
| H-D19 | the IR replaces the Mustache templates (A) or adds declarations checked against them (B) | **decided 2026-10-10: option A** |
| H-D20 | how far the payload is typed | **decided 2026-10-10**: designed in full for the maintainer's review, weighed by the configuration it asks of a user ([typed IR sketch §4](../sketches/formal-methods-track-h-typed-ir.md#4-the-typed-payload)) |
| H2-Q1 to H2-Q5 | typed payload option, a named-graph family with no boundary shape, closed-shape payloads, where the parameter guard runs, what the compiled profile carries | **answered 2026-10-10**: PL-B (PL-D later, as an SDK, [sketch](../sketches/persistence-client-sdk.md)), (a) and (b), (a), (c), (a) on condition it keeps the relational realisation open ([typed IR sketch §1](../sketches/formal-methods-track-h-typed-ir.md#1-decisions-already-taken-2026-10-10)) |
| H2-Q2 reading | (a) and (b) read as informational by default, a warning under a compile option, no new `dal:` term | **confirmed 2026-10-10** by the maintainer |
| H2-Q6 | the compiled profile's declarations name logical resources (a) or SPARQL graph roles (b) | **decided 2026-10-10: (a)** ([typed IR sketch §3.1](../sketches/formal-methods-track-h-typed-ir.md#31-the-operation-contract-and-the-sparql-realisation-h2-q6)) |
| H-D21 | FMH-2.3 as one slice, beyond the slice-sizing rule (H2.3-Q4) | **decided 2026-10-12**: one slice, about 25 test cases, approved by the maintainer |
| H2.3-Q1, H2.3-Q3 | the value guard's default graph, the patch-log parameters | **decided 2026-10-12: (a) for both**. TD-43 records the value guard |
| H2.3-Q2 | a `GRAPH ?g` inside an inner group, `?g` bound outside it | **decided 2026-10-12**: (a) by default, the rule follows the join. (c), a caller-named `$g`, as an override the caller chooses, checked against the naming rule while guards are on. ADR-A123 addendum |
| H2-Q7 | reopen H2-Q5: should the IR be stored | **decided 2026-10-12: (A)**. H2-Q5 stands, and a stored IR is decided with PDD-06's ADR, so the stored IR is the semantic one. Rules SI-1 to SI-6 keep it possible ([typed IR sketch §9](../sketches/formal-methods-track-h-typed-ir.md#9-toward-a-stored-ir-h2-q7-decided-2026-10-12)). ADR-A123's third addendum |
| H-D22 | FMH-2.5 and FMH-2.6 in parallel or in turn | **decided 2026-10-13**: in turn, on the cloud agent, FMH-2.5 first ([plan §4.5](../plans/formal-methods-track-h.md#45-order-h25-then-h26-then-h27-one-at-a-time-on-the-cloud-agent)) |
| H-D23 | FMH-2.5 split or one slice | **decided 2026-10-13**: one slice, about 40 cases, six ordered gates |
| H-D24 | the names of the new `dal:` terms of the expected profiles (FMH-2.6 review question 1) | **decided 2026-10-13**: the proposed names are fine. FMH-2.7 settles any change when it writes the vocabulary |
| H-D25 | whether `dal:templateId` keeps the `.mustache` suffix (FMH-2.6 review question 2) | **decided 2026-10-13**: drop it. The builder's identity is the operation id. The expected profiles already show it, and the base-profile test allows that one change to today's `compile` output. FMH-2.7 emits it, and FMH-2.9 retires the files |
| H-D26 | whether `Event`, `MergeRecord` and `KeyQuarantine` are folded into another resource (FMH-2.6 review question 3) | **decided 2026-10-13**: kept apart, since each has its own key in both realisations |
| H-D27 | whether the gaps of the paper check are recorded in the relational note (FMH-2.6 review question 7) | **decided 2026-10-13**: yes, as [lattice-sql.md §9.1](../notes/rdf-engine/lattice-sql.md#91-gaps-found-by-the-paper-check-of-formal-methods-h26-2026-10-13) |
| H-D28 | the type of `$oldValue` and `$newValue` of the value guard (FMH-2.6 review question 8) | **decided 2026-10-13**: `IriOrLiteral` for now. TD-43 settles it |
| H-D29 | FMH-2.6-RQ4, the pinned head | **decided 2026-10-14: A**, part of `Receipt`, as built. Reopened if a retention job becomes a generated operation |
| H-D30 | FMH-2.6-RQ5, the digest of `append-event` | **decided 2026-10-14: B.** An event carries domain triples, so the append gains a payload slot of event triples, and the digest's payload part covers that slot like any other write. A change to the operation, in its own slice with FMH-2.8's payload check (see the [write-up](../notes/track-h-h26-review-questions.md#h26-rq5-the-digest-of-append-event)). Its open points: one event or several per request (the guide's example appends three), what bounds an event's triples (its subject, or a shape), and where `opSeq` comes from when the query assigns it |
| H-D31 | FMH-2.6-RQ6, the patch content of a patch log | **decided 2026-10-14: B**, recorded in the same update, built in FMH-2.6b |
| H-D32 | the order of the remaining FMH-2 slices | **decided 2026-10-14**: FMH-2.6b, FMH-2.7, FMH-2.8, on the cloud agent |
| H-D33 | FMH-2.6b's patch-log half, and H2.10 | **decided 2026-10-14**: held for the [history and versioning sketch](../sketches/persistence-history-and-versioning.md). FMH-2.6b ships its event half |
| H-D34 | whether FMH-2.7 waits for the history and versioning sketch | **decided 2026-10-14**: FMH-2.7 waits for VH-Q1, VH-Q3 and VH-Q5, so the `persistence` vocabulary is published once |
| H2.6b-Q1 to Q5 | which writes log patches, who names the delta graphs, the snapshot model, events per request, the digest parts | **decided** 2026-10-14, (a) for Q1 to Q3 and Q5, (c) for Q4, the guide's batch. Q3's warning covers both receipt models while the patch log is held (H-D33). Q1 and Q2 are held with the patch-log half |
| H2.7-Q1 to Q5, H2.8-Q1 to Q3 | the remaining questions of the plans (plan §4.7, §4.8). Q5, how FMH-2.7 is released under ADR-A129, added 2026-10-20 | **decided 2026-10-20 at our leanings (a)**, for the maintainer's review. Q5: versioning ignored on this branch until its merge (TD-64) |
| VH-P1 | how §4.1, §4.2 and §9 of the history and versioning sketch are re-authored | **decided 2026-10-20: (c)**, left as they are, TD-63 before the merge. **Done 2026-10-21:** §4.2 and §9 restated from LATTICE's own layers, and TD-63 removed. §4.1 is a persistence cost case and stays |
| ADR-A123 addendum, 2026-10-14 | the event slots and the digest parts | **accepted 2026-10-20** |
| EX-Q1 to EX-Q3, FS-Q1 to FS-Q7 (decided 2026-10-20: EX-Q1 (b), the rest at their leanings) | which examples, how deep, how costed, and the strategy menu's shape, granularity, guidance, streams, projections and retention ([sketch §10](../sketches/persistence-history-and-versioning.md#10-questions-for-the-examples-and-the-strategy-menu-2026-10-20)) | **decided 2026-10-20** |
| VH-Q1 to VH-Q7 | history, versions and the receipt models ([sketch §8](../sketches/persistence-history-and-versioning.md#8-questions-for-the-maintainer)) | **decided 2026-10-20 at our leanings**, for the maintainer's review (sketch §11 and its closing table, VH-D1 and VH-D2) |
| H2.5-Q1 to Q3, H2.6-Q1 to Q4, NQ1 to NQ7 | the design review's questions and the plans' own ([track-h-feedback.md](../notes/track-h-feedback.md)) | **decided 2026-10-13**: the closed `SELECT` fragment with four type rules and three fragment limits, a `Literal` kind for `$now`, one FMH-2.5 slice, `test/expected-profiles/`, nine expected profiles, the value guard hand-declared, the model proposed now, the pinned head a realisation of receipts, a digest contract, minted IRIs, a strict caller check (FMH-2.8). NQ5 waits for FMH-2.5's `MIN` finding, NQ7 was answered by the template (merge relations go to the keys graph). Recorded in plan §4.3 and §4.4 and ADR-A123's fourth and fifth addenda |
| H-D7 | H1's checks live in one new module, `persistence.hygiene`, behind one `hygiene` subcommand, and run under `check:persistence`. No new `mise` task until H1's closing slice | agreed 2026-10-09 |

## Log

- 2026-10-08: sketch (main, protocols, specification), plan and status record written, following a
  full read of `persistence-fml.md` and a cross-check against the epic's own existing track
  structure (B, C, E) and conventions (ADR-A-FM2, ADR-A-FM3, track C's `tools/models/` home). ADR
  `ADR-A-FM4` drafted, Proposed, deciding this track's own home and scope, including the explicit
  exclusion of all relational/SQL-compilation work (the separate `sql-feedback.md` review). No
  code written yet; H1 is ready to start as the next action.
- 2026-10-08: H1 split into FMH-1.1 to FMH-1.5 as one slice each, since the plan's five items together
  exceed the slice-sizing rule. FMH-1.1 authored: `persistence.hygiene.check_prefix_antichain`, the
  `hygiene` subcommand and 13 test cases (44 with the per-example parameter). The existing suite is
  at 778 passed before the slice. Adversarial probes run and recorded in the Validation Pack. No
  finding against any shipped example. Working agreement for Track H changed: each slice
  is completed, committed, pushed and debriefed in turn. The sign-off in `validation/LOG.md`
  stays the maintainer's.
- 2026-10-08: an intermittent failure was reported in
  `test_identity_minting_m1.py::test_export_recipes_writes_each_recipe_and_refuses_a_tampered_one`.
  It predates FMH-1.1 and is unrelated to it. The test tampered with an arbitrary recipe node by
  replacing `urn:` with `urx:`, and the `AdoptedIdentity` recipe contains no `urn:`, so one run in
  seven the edit changed nothing and no error was raised (11 failures in 60 runs before the fix).
  The test now chooses a node deterministically and asserts the edit took effect (0 in 60 after).
  The assertion it protects is unchanged, so this does not weaken the test.
- 2026-10-09: FMH-1.1 signed off. FMH-1.2a authored: `persistence.witness`, the `witness`
  subcommand, ten audit witness datasets, `known-gaps.txt` and 20 test cases. First measurement: 28
  of 83 rules witnessed (refusals 10/34, warnings 3/11, shapes 10/33, audits 5/5), 55 listed as gaps.
  All five audits fire on a violating dataset and stay silent on a clean one, so no audit defect was
  found. Six refusals are named by no test and are the first targets of H1.2b. `check:persistence`
  is at 842 passed. An architecture test (only `persistence.render` may import `chevron`) caught a
  first draft of the harness, which now fills the request-time slot by plain substitution.
- 2026-10-09: FMH-1.2a signed off, and H-D6 to H-D9 confirmed. FMH-1.2b authored: 33 witness
  fixtures, a patch format for them, a drift check, and `known-gaps.txt` reduced to the 13 shapes.
  Refusals are 36 of 36 witnessed and warnings 11 of 11, shapes 20 of 33, audits 5 of 5 (72 of 85).
  Correction to FMH-1.2a's harness: its source scan missed two refusals whose kind reaches `fail`
  through a helper parameter. It now follows parameters and reports any kind it cannot determine.
  Two defects found and entered in the technical debt register as TD-23 (a class named only by
  `dal:coversClass` is never compiled) and TD-24 (the CLI suggests a `--target-class` option that
  does not exist). `check:persistence` is at 849 passed.
- 2026-10-09: FMH-1.2b signed off. An interim fix, at our request: `witness --verbose` prints
  WITNESSED lines green and GAP lines red on a terminal (`6bd91a8`). FMH-1.2c authored: 13 shape
  witnesses, one conforming fixture, and a stricter rule for shapes (a shape is witnessed only if some
  fixture makes it report and some fixture has data it accepts, prompted by a probe in which a
  shape that fires on everything counted as witnessed). `known-gaps.txt` is now empty, 85 of 85 rules
  are witnessed (refusals 36, warnings 11, shapes 33, audits 5). H1.2 is complete. New finding TD-25,
  asserted with TD-23 as strict expected failures in `tests/test_known_defects.py`, and recorded as
  the open decision H-D10. `check:persistence` is at 857 passed and 2 xfailed.
- 2026-10-09: FMH-1.2c signed off. We decided H-D10: the compiler refuses a multi-valued
  single-valued property in the resolver. FMH-1.2d authored: `persistence.functional.functional_value`
  and 66 `dal:` reads converted, the refusal `MultiValuedFunctionalProperty`, target discovery wrapped
  so the CLI reports it, an architecture test against bare `Graph.value`, and a witness. TD-25 is
  closed and removed from the register, TD-15 reworded. The first run of the change failed with a raw
  exception because scope priorities are read during target discovery, outside the per-target error
  handling. `check:persistence` is at 869 passed and 1 xfailed (TD-23).
- 2026-10-09: FMH-1.3 authored: `persistence.templatecheck` (S-3 unbound INSERT variables and S-4 blank
  nodes, over rdflib's parsed algebra), the `hygiene` command now compiles and checks the generated
  operations, and 23 test cases. Result on the real templates: no blank node anywhere, and the
  previous-revision variable is the only one left unbound (8 templates), deliberately, for the first
  write to a row or stream. Recorded as reviewed allowances that are checked for staleness. Three of
  the 24 templates were never generated by any fixture, so two fixtures were added and a test now
  requires every template to be reached. No template defect found. `check:persistence` is at 894
  passed and 1 xfailed.
- 2026-10-09: we asked for walkthroughs of H-D11 and H-D12 and decided H-D4. The walkthroughs
  are [plan §13](../plans/formal-methods-track-h.md#13-walkthrough-the-two-assumptions-behind-check-s-3-h-d11-and-h-d12),
  written from experiments on the real templates. They found one new hazard, TD-34: an update run
  without a required `$parameter` writes a partial record and advances the counter, with no error.
  `main` was merged into the branch (`f7c72d9`), with no conflicts.
- 2026-10-09: we decided H-D11 and H-D12 (option A for both, remedies in FMH-2). Recorded in the
  plan (§8 and §13.5), in TD-34, and in the `templatecheck.py` docstring. No code behaviour changed.
- 2026-10-09: H-D11 and H-D12 recorded. The TD-34 demonstration was re-run on Oxigraph and corrected (see
  the 2026-10-10 entry for what the correction itself got wrong). H1.4 is split into FMH-1.4a and H1.4b. FMH-1.4a authored: a composite boundary
  whose shape reaches other nodes through more than one property is refused
  (`CompositeBoundaryMultipleProperties`), the bound property is the node property and no longer the
  first path found, and the closure no longer depends on triple order. Findings: the shipped
  composite example is sound (one node property, `sku` is a plain property), and the old binding
  was both incomplete and order-dependent. The plan's expectation that the shipped example would
  show the gap was wrong. 87 of 87 rules witnessed. `check:persistence` was at 905 passed, 3 skipped and 1 xfailed
  (see the 2026-10-10 entry).
- 2026-10-10: we asked for the Oxigraph work to be kept. It is now
  [`spikes/persistence-oxigraph`](../../../spikes/persistence-oxigraph/README.md), a spike that names
  no interface and is not a store SPI. Doing so exposed that **my 2026-10-09 correction was itself
  wrong**. I had said rdflib's `update` applies deletes lazily and so is not a safe engine. It is
  not lazy (rdflib materialises the solutions first), and the two disagreements I saw came from two
  bugs in my own scratch scripts: one counted revision records in the default graph only, and one
  loaded an IRI as a literal. With those fixed, rdflib and Oxigraph agree on all six scenarios. The
  claim is withdrawn from the plan, the register, the FMH-1.4a Validation Pack and a test's skip reason.
  The two data-level composite tests now run on rdflib, so they no longer skip and need no extra
  dependency. The substantive findings stand and are unchanged: the TD-34 partial write (a missing
  parameter advances the counter and leaves a permanent gap at the earlier sequence) and the
  composite-boundary gap. `check:persistence` is at 908 passed and 1 xfailed.
- 2026-10-10: we asked for a review of the exploration note
  [persistence-aggregate-ownership.md](../notes/persistence-aggregate-ownership.md) and its spike, and
  agreed with all of it. The review is [persistence-aggregate-ownership-review.md](../notes/persistence-aggregate-ownership-review.md).
  Recorded: H-D13 decided (Option 1, stop-gap), H-D14 (AO-Q1 to AO-Q12, decided), H-D15 (AO-Q13,
  open), H-D16 (FMH-HO5's size, open). Written: the design sketch
  [persistence-aggregate-ownership.md](../sketches/persistence-aggregate-ownership.md) and plan
  §3.5 (FMH-HO0 to FMH-HO9, with tests and commands). The technical debt register gains TD-35 to TD-38, its
  duplicated numbers are resolved (see the next-but-two entry for the numbers after merging `main`), and
  TD-03, TD-04 and TD-39 now name their HO slice. References to TD-26 in this record, the plan,
  `templatecheck.py` and `spikes/persistence-oxigraph` now read TD-34. We also agreed that
  nobody uses `persistence` outside this stream, so the HO slices keep no compatibility. No code
  behaviour changed (two docstrings were renumbered). Nothing was run.
- 2026-10-10: we asked whether option a of AO-Q13 could produce a graph IRI over a maximum
  length, preferring option c if so. No standard limits IRI length, encoding minted ASCII roots grows
  them by about a fifth, and an over-long IRI would fail loudly where c fails silently. H-D15 is
  decided as option a, and FMH-HO8 now waits only for ADR-A122. Recorded in the review §7, the sketch §9
  and §13, the plan and TD-38.
- 2026-10-10: we decided H-D16 (option A, FMH-HO4 and FMH-HO5 as planned) and H-D1 (ADR-A-FM4
  accepted, recorded in the ADR and the catalogue). ADR-A122 drafted from the sketch's §13, Proposed,
  and listed in the catalogue, so FMH-HO2 is done and FMH-HO0 to FMH-HO9 can run end to end. The maintainer
  accepts ADR-A122 with the work package at the close. We also confirmed that
  `validation/LOG.md` is retired on `main`, where the merge is the sign-off, so FMH-1.5 no longer waits
  on FMH-1.4a's gate. This branch must merge `main` to pick up that skill text. No decision is open.
- 2026-10-10: merged `origin/main` into this branch (`af2eb89`), at our request. No textual
  conflict in the merge itself. `main` had assigned TD-32 and TD-33 to other rows, so this track's rows
  are renumbered: the missing-parameter row (TD-26 originally) is TD-34, and the composite payload row
  (TD-32 originally) is TD-39. `main`'s TD-33, the flaky recipe-tamper test, is removed from the
  register, since its fix `2e729c3` is on this branch. The `insure-o` row was fixed on `main`. Every
  reference in this record, the plan, the sketches, the review, ADR-A122, `templatecheck.py` and the
  two spikes now uses the new numbers. The merge brings `main`'s `lattice-lifecycle` skill, so step 0
  of the next action is done.
- 2026-10-10: we asked whether the ownership design affects Track H's later phases. Traced
  through the plan, the three Track H sketches, the source review and the epic's documents. Tracks A
  to G do not change. In Track H, FMH-1.4b, FMH-2, FMH-3, FMH-4, FMH-5, FMH-6, FMH-8, FMH-9 and FMH-10 do, recorded in the
  [ownership sketch §15](../sketches/persistence-aggregate-ownership.md#15-effect-on-the-later-track-h-slices)
  and mirrored in the plan's outlines, with a new law L16 (ownership is a partition of members) and a
  milestone FMH-O. Two new findings, in the [review](../notes/persistence-aggregate-ownership-review.md):
  F10, composite operations rely on the default graph against the source review's static check S-1
  (TD-40, new question AO-Q14, H-D17, open), and F11, encoding the root is injective within a
  named-graph family but not across families, closed by two rules FMH-HO8 now adds
  (`GraphIriTemplateOverlap` and a suffix rule in `GraphIriTemplateInvalid`). ADR-A122 decisions 3
  and 8 updated to match.
- 2026-10-10: we decided H-D17, AO-Q14 option a. A composite family's aggregates live in one named
  graph, the profile's mandatory `dal:dataGraph`, since LATTICE's patterns guide (§14.3 and its
  checklist) already requires every graph to be named, SPARQL leaves the default graph's contents to
  the store, and holding application data in named graphs is ordinary practice (review §7.1).
  Recorded in ADR-A122 decision 3, the sketch (§3, §7, §10), the plan (FMH-HO3, FMH-HO5) and TD-40, which now
  closes at HO5. No decision is open. Also adopted the team voice: `AGENTS.md` gains a writing rule,
  the skills say "the maintainer" for the ratifying role, `.github/copilot-instructions.md` was
  rebuilt (`check:agent-guidance` passes), and every passive attribution of a decision
  ("decided by", "agreed by" and the like) is reworded across the repository.
- 2026-10-10: we asked to proceed with the plan. FMH-HO0 authored (the note and the spike corrected,
  18 spike checks, one probe). FMH-HO1 authored: both composite replace templates sweep with one
  `OPTIONAL { $root <p>* ?s . ?s ?p ?o }` and write the payload to the default graph, closing TD-39 and
  TD-36. H1.4a-T10 and T11 failed as predicted before they were run (their helper ran the update with
  `templatecheck`'s payload stand-in, which now lands in the default graph). We chose to remove the
  stand-in from the helper's input, taken from `templatecheck._SLOT_STAND_INS`, and not to filter
  the result, so their assertions are unchanged. Nine new test items. `check:persistence` at 917 passed
  and 1 xfailed. Probes recorded in the Validation Pack. The Oxigraph comparison was not run (not
  installed here) and we decided it is not mandatory. Working agreement confirmed for this cloud
  session: every slice is committed and pushed to `claude/nice-bohr-pmj43u` only, since the
  maintainer cannot otherwise review a large change set. The maintainer merges.
- 2026-10-10: FMH-1.4b authored. `persistence gaps` lists, per compiled target, eleven kinds of
  declaration/implementation gap with whose obligation each is, the register row and the slice that
  removes it. A separate informational subcommand (we chose this over folding it into `compile` or
  `hygiene`, see the Validation Pack). 13 test items, `check:persistence` at 930 passed and 1 xfailed.
  Three probes recorded in the Validation Pack. FMH-HO5, FMH-HO7 and FMH-HO8 remove their rules and expectations in
  the same commit as their change.
- 2026-10-10: FMH-1.5 authored. Every blank node of a compiled profile has a label derived from its
  target, so the same configuration writes the same bytes, across compiles, load order and processes
  with different hash seeds (all four examples tried differed before). TD-09 removed. A probe showed no
  example compiles with a capability spec, so the check node was untested, and T5b was added. No golden
  file is committed. `check:persistence` at 994 passed and 1 xfailed.
- 2026-10-10: FMH-HO3 authored. `ontology/persistence` 0.3.0 with `dal:ownership`, the three ownership kinds,
  `dal:ReferenceData`, `dal:ownsReferenceData` and `dal:dataGraph`, three shapes, and no
  `dal:maxTraversalDepth`. The shapes directory goes to 0.3.0 and `persistent-foundation` to 0.2.0 (a
  re-pinned import). Five small deviations from the sketch are listed in the Validation Pack, the main one
  being that `dal:coversClass` loses its `rdfs:domain`. The compiler does not read the new terms yet.
  `check:persistence` at 1003 passed and 1 xfailed, `check:full-sweep` all 14 passed. Tags can only be made
  on `main`, so they remain the build warning on this branch.
- 2026-10-10: FMH-HO4 authored. `walk_ownership` reads a boundary shape as a classified tree and `paths.py`
  compiles its owned edges to one property path by state elimination, rendered through `PropertyPath`. The
  reference fixture of sketch §10 is added. 200 seeded random shapes and datasets agree with a
  breadth-first search of the automaton. Nothing calls it from the compiler yet. `check:persistence` at
  1216 passed and 1 xfailed.
- 2026-10-10: FMH-HO5 authored. The compiler uses the classified tree: the composite replace sweeps `$root <path> ?s`
  with one path over every owned edge, inside the profile's data graph, and the default graph is not touched. A
  shape with several owned edges, a recursion and an inverse edge now compiles, and the project fixture's delete
  set is exactly its 28 triples on both rdflib and Oxigraph. TD-03, TD-35, TD-37 and TD-40 closed. The FMH-1.4a
  refusal and its witness, `BoundaryCycleError` and its witness, and four FMH-1.4a tests are removed, each with a
  replacement listed in the Validation Pack for the maintainer to countersign. Four deviations are recorded
  there, chiefly `CompositeBoundaryWithoutOwnedEdges` pulled forward from FMH-HO6, and the plan's HO5-T8 example
  being unable to fail. `check:persistence` at 1227 passed and 1 xfailed. Oxigraph, run in a Python 3.13
  environment, passes 7 checks.
- 2026-10-10: FMH-HO6 authored. Five refusals (`ComplexBoundaryPath`, `UnclassifiedBoundaryEdge`,
  `OwnershipOnValueProperty`, `OwnedReferenceData`, `OverlappingOwnership`) and the warning
  `ReferenceToOwnedClass`, each witnessed (96 of 96), plus the checks for a named-graph profile that names a
  shape. Messages name a shape and a predicate and never a blank node, so a compiled profile stays
  byte-identical (FMH-1.5). `check:persistence` at 1252 passed and 1 xfailed. Probes in the Validation Pack.
- 2026-10-10: FMH-HO7 authored. A composite family gets `create-if-absent-composite` (which also asks that nothing of
  the root is in the data graph) and `tombstone-delete-composite`, each with a dataset-guard variant. The
  tombstone removes the project fixture's 28 delete-set triples and tombstones the row, on both rdflib and
  Oxigraph. TD-04 closed and the last composite gap rule removed. `check:persistence` at 1333 passed and 1 xfailed.
- 2026-10-10: FMH-HO8 authored. A named graph is the template's prefix, the whole root IRI percent-encoded with
  `ENCODE_FOR_URI`, and the template's suffix, in all seven templates that name one. `GraphIriTemplateInvalid` and
  `GraphIriTemplateOverlap` refuse a template that is not injective, within a family and across families
  (98 of 98 rules witnessed). TD-38 closed. The `dal:graphIriTemplate` comment is edited within the unreleased
  0.3.0. `check:persistence` at 1356 passed and 1 xfailed.
- 2026-10-10: FMH-HO9 authored, closing the aggregate-ownership work package. `aggregate-boundaries.md` is rewritten
  from the sketch and the README's boundary sections follow it, recommending a named graph per aggregate for new
  deployments. The legacy sketch's Part 4 points at ADR-A122. The gap report (`persistence gaps`) now lists no
  composite or graph-naming entry. ADR-A122 is rechecked against `origin/main` and every remote branch, and it is
  the same file on `main`, so the number is ours. Nothing is left open in the plan's HO rows. ADR-A122 awaits
  the maintainer's acceptance.
- 2026-10-10: the maintainer accepted ADR-A122. Its status is Accepted in the ADR and the catalogue, and the
  indexes follow. The maintainer merged `main` into this branch (`b0fce2a`). On the open question of whether
  `compile` should fail on gaps, we chose option C: the gap rules for a declaration the compiler ignores become
  compile diagnostics or refusals (see the entry that follows).
- 2026-10-10: option C carried out ([FMH-1.4c](../validation/FMH-1.4c.md)). A declaration the compiler cannot
  honour is a compile warning or a refusal, never a gap. An unconditional write for a boundary with no named graph is
  now refused (`UnconditionalWriteRequiresNamedGraph`, TD-02 reworded), the shard-count gap rule duplicated an
  existing warning and is gone, and the gap report keeps four standing entries and is informational only. Open for
  the maintainer: whether `ShardingNotHonoured` should be a refusal. This checkout's `.venv` was new after the
  merge of `main`, so `mise run bootstrap` ran first (`ensurepip` was needed on this machine). `check:persistence`
  at 1360 passed and 1 xfailed.
- 2026-10-10: bootstrap repaired after a pytest `ImportError` in the maintainer's worktree. Two causes. `mise run
  bootstrap` ran about ten pip installs in parallel into one `.venv`, and `workers` capped `pytest<9` while every
  other package asked for `pytest>=8.0`, so two pytest versions were written into the same `_pytest` directory.
  `bootstrap` now depends on `bootstrap:python`, which installs every Python package in one pip resolve, and every
  Python `bootstrap:*` task depends on `bootstrap:pip` (a `uv`-made `.venv` has no pip). The `<9` cap had no
  recorded rationale (it arrived with the AIR-2.1 commit) and workers, minting, authoring-stage and the sweep pass on
  pytest 9.1.1, so it is lifted. `tools/test_python_requirements.py` fails if the `pytest` or `pytest-xdist`
  specifier differs between packages. Not changed: the CI workflows still call several per-package `bootstrap:*`
  tasks in one command, so they can still run in parallel. The repair for an existing worktree is
  `rm -rf .venv && mise run bootstrap`.
- 2026-10-10: the maintainer merged the branch into `main` (`44a5f48`), created the release tags
  `persistence-v0.3.0`, `persistence-shapes-v0.3.0` and `persistent-foundation-v0.2.0` on it and pushed
  them. Every slice on the branch is signed off. The maintainer decided H-D18 to H-D20 and left H-D3 to
  us. We took a new ADR-A123 with an ADR-A79 addendum. FMH-2 is briefed in the
  [typed IR sketch](../sketches/formal-methods-track-h-typed-ir.md): the IR, the typed payload (options
  PL-A to PL-D, leaning PL-B, which asks no new configuration of a composite user), ten slices, and
  questions H2-Q1 to H2-Q5. One hypothesis is recorded there to measure in H2.4, not yet a finding:
  a composite replace may build its payload once per stored triple of the aggregate.
- 2026-10-10: the maintainer answered H2-Q1 (PL-B, with generated code per language kept for a
  published SDK, sketched in [persistence-client-sdk.md](../sketches/persistence-client-sdk.md) for
  the end of Track H), H2-Q2 ((a) and (b), our reading to confirm), H2-Q3 (a), H2-Q4 (c) and H2-Q5 (a),
  the last on condition that it keeps the relational realisation of `notes/rdf-engine/lattice-sql.md`
  open. Read against that note and `sql-feedback.md`, FMH-2 does not change the resolved profile the
  relational compiler reads. The choice that matters is whether the new declarations name logical
  resources or SPARQL graph roles, raised as H2-Q6. The typed IR sketch now also says plainly that a
  caller outside the Python package runs one extra local query for the payload check.
- 2026-10-10: the maintainer decided H2-Q6 (a), a logical operation contract with the SPARQL graph roles
  kept in the builders, and confirmed our reading of H2-Q2. Every FMH-2 question is answered. FMH-2.0, drafting
  ADR-A123 Proposed with the ADR-A79 addendum, is ready to branch from `main`.
- 2026-10-10: four points settled in the work package, in the [typed IR sketch](../sketches/formal-methods-track-h-typed-ir.md).
  (1) The equivalence harness is defined (§7.1): exact equality of normalised algebra, the parameter guard
  removed from the `Operation` value and checked on its own, mutation probes for non-vacuity, and "a port
  changes nothing, a change ports nothing". (2) The quadratic payload hypothesis is measured on rdflib 7.6.0
  with a scratch script and holds (5.6 s at M = N = 1000), recorded as TD-42. rdflib's code applies an update
  per solution, not in the specification's order, and today's form is correct under both orders because every
  solution re-inserts the whole payload. §4.3 draws the three forms (today's, two operations, one `UNION`
  operation) and the store properties each needs, `snapshotUpdateSemantics` (new, added to the main sketch's
  capability record) and `atomicUpdateRequest`, for the later tranches that model each platform. H2.4 ports
  today's form unchanged, commits the benchmark and probes, and stops only if Oxigraph shows today's form to
  be wrong. (3) `INFO` and its warning option get witnesses in FMH-2.8, and the witness harness learns the new
  family, since it records only `WARNING` diagnostics today (§7.3). (4) The paper check of the logical
  resources against `lattice-sql.md` §9 moves to FMH-2.6 (§7.2).
- 2026-10-10: FMH-2.0 built ([FMH-2.0](../validation/FMH-2.0.md)). [ADR-A123](../../architecture/decisions/ADR-A123-typed-operation-ir.md)
  is drafted Proposed and catalogued. A123 was free on every remote branch. The ADR-A79 addendum is drafted at the foot of
  A123 and applied on acceptance, since an accepted ADR should not carry text for a decision not yet taken.
- 2026-10-10: FMH-2.1 built ([FMH-2.1](../validation/FMH-2.1.md)). `persistence.ir` (the values) and
  `persistence.ir_render` (26 named refusals, rendering, derived read and write sets). Nothing calls them yet.
  `check:persistence` at 1849 passed and 1 xfailed (489 added). The property test of adversarial literals
  found a defect in the existing `Literal.encode`: a value holding a backslash before `u` was written so that
  SPARQL's whole-text `\u` escape processing broke it (rdflib raises). Fixed in `terms.py` (outside the slice's
  module list, listed for the maintainer's review). Probes: seven mutations caught, and an eighth, a duplicated
  path-in-template check, was an equivalent mutant, so the duplicate was removed. Decisions for the maintainer
  are in the Validation Pack.
- 2026-10-10: the maintainer accepted ADR-A123, and we applied the dated ADR-A79 addendum and catalogued both. The
  maintainer confirmed the four decisions of FMH-H2-1. A review of FMH-2.1 found five defects and fixed each with a test
  ([FMH-2.1, Review](../validation/FMH-2.1.md#review-2026-10-10)). The serious one: the required-parameter guard
  rendered as a top-level `FILTER`, which applies after the group's patterns, so a replace with no `$root` bound
  `$root` from the data and wrote every matching aggregate. The guard is now its own group, and ADR-A123 decision 5
  says so, corrected before acceptance. The others: prefix compaction changed a literal that looked like an IRI, an
  optional parameter counted as always bound, a graph block's scope ignored the enclosing group, and `Const` accepted
  an IRI built without its encoder that held a `\u` escape. Two questions are open, R1 (refuse an operation without
  its guard) and R2 (type-test `Iri` parameters with `isIRI`). The probes ran on rdflib in a scratch script. The suite
  was not run after the fixes. Its expected total is in the Validation Pack.
- 2026-10-12: we talked F1 to F5 through with the maintainer. F2, F3 and F5 are agreed. F4 was wrong as first fixed:
  SPARQL evaluates an inner group on its own, so a `BIND` inside a nested group, `GRAPH` block, `OPTIONAL` or `UNION`
  branch does not see outer variables, and only `NOT EXISTS` does (checked on rdflib). The `GRAPH` block code was
  right, the first fix is reverted, and the other three scopes now start empty, with engine tests (T29). On F1 the
  maintainer decided that guards are optional and on by default, since input checking normally belongs in the access
  layer, recorded as an [ADR-A123 addendum](../../architecture/decisions/ADR-A123-typed-operation-ir.md#addendum-2026-10-12-parameter-guards-are-optional-and-are-type-tests).
  Guards are now type tests (`isIRI`, `DATATYPE`, `LANG`) in their own group, which catch a missing parameter, a
  mistyped one (R2) and survive text substitution, where `BOUND` became a syntax error. An operation carries the guard
  or `GUARDS_OFF`, never none (R1). Measured on rdflib, the guard in its own group costs nothing, where the top-level
  form cost about 60% on a 20,000-triple sweep. The maintainer also raised a SPARQL semantic IR for a later phase,
  recorded as PDD-06 and plan §5.1, with an interim rule that every semantic rule the checker encodes gets an engine
  test. The suite was not run (1,876 cases collected).
- 2026-10-12: ran the FMH-2.1 one command after pulling. `check:persistence` gave 4 failures, all in T29
  (`a_bind_sees_only_its_own_group`). The query selected only `?b`, and rdflib 7.6.0 drops a row whose projected
  variables are all unbound, so the expected `[None]` came back empty. The queries now select `?a ?b` and read `?b`,
  which asserts the same scope rule. The expected values are unchanged. `check:persistence` then gave
  `1875 passed, 1 xfailed`.
- 2026-10-12: FMH-2.2 built ([FMH-2.2](../validation/FMH-2.2.md)). The equivalence harness (`tests/equivalence.py`) holds a
  builder to its template as normalised rdflib algebra, with the guard off, and `bootstrap-version-row` and
  `append-event` (each with its dataset-guard variant) are ported in `persistence.builders`. The harness caught my
  first port of `append-event` at once: I had put an `epoch` triple in the non-dataset `INSERT` that the template does
  not have. `instantiate` now renders the four ported operations from their builders with the required-parameter guard,
  and `--no-parameter-guards` leaves it out. TD-34 is closed for these operations, with the unbound-`$stream` case (F1)
  run on rdflib as a test. `Kind.IRI_OR_LITERAL` (first named `TERM`) is new, for `$occurredAt`. `check:persistence` gave `1915 passed, 1 xfailed`.
  Six implementation probes were caught. Three decisions are listed for the maintainer in the Validation Pack.
- 2026-10-12: the maintainer agreed to rename the new parameter kind from `Term` to `IriOrLiteral`, because a term
  includes blank nodes, `Term` means something else in `instrument`, and the kind is not an ontology class. Done in the
  IR, the builder, the tests and the Validation Pack. We keep it untyped as to datatype. Typing `$occurredAt` as
  `xsd:dateTime` would refuse `xsd:date`, `xsd:gYear`, `xsd:dateTimeStamp`, an IRI for an instant and untyped strings,
  and no query uses the type. The maintainer agreed to leave the stricter check until later. A datatype taken from the family's declared valid-time property is possible in H2.7.
- 2026-10-12: a review of FMH-2.2 ran `check:persistence` at `1915 passed, 1 xfailed` and found two gaps, both fixed the same
  day. A builder chose each graph's role itself, and nothing checked it: the transaction graph labelled `META` passed every
  test, though the derived read and write sets would carry the wrong role. `GRAPH_ROLES` now gives every role by binding
  or variable name, and T20 and T21 check it. And `Bindings.const` guessed a binding's type from its text, which would have
  read H2.4's `ownedPath` as an IRI. `operation_context` now wraps each binding by its declared `dal:paramType`, with T22 to
  T24. Both fixes were probed by breaking them. `check:persistence` then gave `1920 passed, 1 xfailed`. The record also had
  a duplicated FMH-2.2 row and a stale status line, both corrected.
- 2026-10-12: FMH-2.3 planned in [plan §4.1](../plans/formal-methods-track-h.md#41-h23-the-named-graph-row-writers-planned-2026-10-12).
  Reading its templates found two things. `cas-replace-value-guard` reads and writes the default graph, which the IR cannot
  express and S-1 forbids (TD-43, H2.3-Q1). And the scope rule corrected in F4 refuses the sweep `OPTIONAL { GRAPH ?g {
  ... } }` after an outer `BIND ?g`, which three templates use. F4 is right for a `BIND` and wrong for a pattern, whose
  result is joined on `?g` afterwards (H2.3-Q2). Four questions are open for the maintainer.
- 2026-10-12: the maintainer decided H2.3-Q1 (a), the value guard stays unported until FMH-2.7 (TD-43), H2.3-Q3 (a),
  `$assertGraph` and `$retractGraph` stay optional until FMH-2.7, and H2.3-Q4 (b): **FMH-2.3 is one slice, and the maintainer
  approved exceeding the slice-sizing rule for it** (H-D21). H2.3-Q2 is open, with its options explained in diagrams.
- 2026-10-12: the maintainer decided H2.3-Q2. By default the query names the graph and the scope rule follows the join
  (option a). A caller can override it and name the graph itself as `$g` (option c), which a text-substituting caller
  turns into a constant graph. We added that, while guards are on, the guard group checks `$g` against ADR-A122's naming
  rule, so a wrong `$g` writes nothing. Recorded as the second ADR-A123 addendum of 2026-10-12 and as step 8 of the FMH-2.3
  plan. FMH-2.3 is ready to branch.
- 2026-10-12: clarified for the FMH-2.3 implementer. The plan's "no guard of any kind" for `unconditional-write` meant no
  version or concurrency guard, which the profile's `dal:ProvidedConcurrency` or `dal:LockingConcurrency` already rules out
  and the port keeps. The parameter guard applies as to every operation, `ISIRI($root)` while guards are on. The plan row
  now says so. Nothing decided in FMH-2 removes a concurrency or version protection.
- 2026-10-12: for the FMH-2.3 implementer, on step 8's name check. Rather than a builder passing extra guard conjuncts, which
  would put unchecked expressions into a guard that `check` only compares with the derived one (R1), the check is declared
  on the parameter (`Param(..., equals=...)`), derived by `ParameterGuard.derive` and validated by `check` as a guard
  expression. The plan's step 8 says so.

- 2026-10-12: FMH-2.3 built ([FMH-2.3](../validation/FMH-2.3.md)), autonomously on this branch. The create, replace and
  tombstone builders, each with its dataset-guard variant, and the unconditional write are ported, and the harness compares 90
  operations, all equal to their templates. The scope rule follows the join (H2.3-Q2) with an engine test. `Param.equals`
  carries the naming check of the caller-named graph, as the maintainer directed, so a builder never writes a guard
  conjunct, and `InvalidEquals` is a new rule beside the ones he named. `instantiate --caller-graph-names` selects the
  caller-named form. Two findings. A probe that swapped the metadata and transaction roles in `GRAPH_ROLES` was not caught,
  because the role test asked the same table, so T32 states the roles apart from it. And three FMH-HO8 tests bound `$epoch` as
  an `xsd:integer`, which the guard now refuses, so their input is `xsd:long`. rdflib also writes a root-less
  unconditional write into a blank-node graph, where the specification skips the quad (recorded in T8). `check:persistence`
  gave `2003 passed, 1 xfailed`. Eight implementation probes, seven caught first time.
- 2026-10-12: a review of FMH-2.3 ran `check:persistence` at `2003 passed, 1 xfailed`, matching FMH-H2-3. The ports, the
  scope rule, `Param.equals` and the caller-named form match the plan and both ADR-A123 addenda, and probes of the scope
  rule at its edges behaved as the join rule says. Fixed: an unknown `graph_names` is now refused by every builder, not only
  those that name a graph. Recorded: on rdflib a template triple whose graph variable is unbound is written to a new
  blank-node graph (TD-44), which matters only with guards off. The status line, which still described FMH-2.2, is corrected.
- 2026-10-12: the maintainer countersigned both FMH-2.3 items, the removed FMH-2.1 refusal case and FMH-HO8's test input made
  `xsd:long`. FMH-2.0 to FMH-2.3 are marked ready for the maintainer's merge. FMH-2.2's decisions 2 and 3 remain unconfirmed,
  recommended for acceptance.
- 2026-10-12: the maintainer accepted FMH-2.2's decisions 2 (`instantiate` renders the ported operations from their
  builders now) and 3 (the harness corpus is every fixture that compiles). No decision is open in FMH-2.0 to H2.3.
- 2026-10-12: FMH-2.0 to FMH-2.3 are merged to `main`, and `main` is merged back into this branch (`361b25e`). H2.4 planned in
  [plan §4.2](../plans/formal-methods-track-h.md#42-h24-the-composite-family-and-what-each-store-does-planned-2026-10-12):
  the six composite templates, and the probes and benchmark that measure what rdflib and Oxigraph do (TD-42, TD-44, the
  cost note of H2.3-Q2). Four questions are open, on the `OwnershipTree` reference of ADR-A123 decision 4, where Oxigraph
  runs, where the benchmark lives, and whether to split the slice.
- 2026-10-12: the maintainer decided H2.4-Q2 (Oxigraph as a test-support package at `tools/testing/oxigraph`, not a backend),
  H2.4-Q3 (the benchmark as a check run on demand, in a new root `benchmark/persistence-composite-cost`) and H2.4-Q4 (split
  into FMH-2.4a and FMH-2.4b). Both new directories need an accepted ADR under AGENTS.md, so FMH-2.4b starts by drafting ADR-A124.
  H2.4-Q1 is open, with the reason it drifted: the typed IR brief wrote that the IR holds the `OwnershipTree` without
  checking that `instantiate`, which builds the IR, sees only the compiled profile and so only the path. An agent confirmed
  `pyoxigraph` 0.5.11 has a native Python 3.14 wheel, so the spike's README caveat is out of date.
- 2026-10-12: the maintainer asked whether H2-Q5 should be reversed so the IR is stored, for richer options. Raised as
  H2-Q7, open, with three options and a leaning to keep H2-Q5 until PDD-06's ADR decides what a stored IR is, since storing
  today's syntax IR would publish a format PDD-06 plans to replace. H2.4-Q1's answer waits on it. FMH-2.4a does not.
- 2026-10-12: the maintainer decided H2.4-Q1 (a) and H2-Q7 (A). The compiled path is the IR's reference to the
  `OwnershipTree`, and the IR is not stored until PDD-06's ADR decides a stored IR, so that the semantic IR is the one
  published. Written up as the [typed IR sketch §9](../sketches/formal-methods-track-h-typed-ir.md#9-toward-a-stored-ir-h2-q7-decided-2026-10-12)
  (gains, costs, options, six rules SI-1 to SI-6 that keep a clean stored IR possible, and what PDD-06's ADR must decide),
  ADR-A123's third addendum and PDD-06. One rule does not hold today: a `Path` holds rendered text, not the path's structure.
  FMH-2.4a gains a test of SI-1 and SI-2. The maintainer agreed a `benchmark/` root and a `tools/testing/` directory, and
  confirmed the benchmark's pass criterion. Drafted ADR-A124 and ADR-A125, Proposed. Both numbers were free on every branch.
- 2026-10-12: `main` merged into this branch (`40ddf2e`), bringing CCS's new eligibility, instrument and wording versions.
  `check:ontology-versioning` lists no pending release tag. The maintainer accepted ADR-A124 (`benchmark/`) and ADR-A125
  (`tools/testing/`). Both numbers were rechecked after the merge and are free. AGENTS.md's table of roots, the root README,
  the Copilot copy (`build:agent-guidance`, then `check:agent-guidance` with 0 problems) and an addendum to ADR-A77 name both.

- 2026-10-12: FMH-2.4a built ([FMH-2.4a](../validation/FMH-2.4a.md)), autonomously on this branch. The six composite templates are
  ported, and the harness, binding, guard and role cases cover them. A replace with no `$root` over two aggregates writes nothing
  guarded, and unguarded rdflib sweeps both aggregates, writes the payload once and moves both rows (T3). SI-1 and SI-2 have
  tests: every ported operation encodes structurally and back, builds equal twice, and builds with the file, clock and
  environment closed (T8 to T11). The lifecycle tests of FMH-HO1, FMH-HO5 and FMH-HO7 bound `$epoch` as an `xsd:integer`, which the guard
  refuses, so their request and stored epochs are `xsd:long`, assertions unchanged (listed for countersignature). `check:persistence`
  gave `2035 passed, 1 xfailed`. Six probes, all caught.
- 2026-10-12: FMH-2.4b built ([FMH-2.4b](../validation/FMH-2.4b.md)), autonomously on this branch, after H2.4a. The packages `tools/testing/oxigraph` and
  `benchmark/persistence-composite-cost` are created per ADR-A125 and ADR-A124, and six test modules run on rdflib and on Oxigraph. **R0 is right on
  Oxigraph, so the plan's stop did not arise.** Findings, none a wrong result: (1) Oxigraph 0.5.11 stores `"1"^^xsd:long` as `xsd:integer`, so the parameter
  guard's datatype test can never pass there (TD-45, **decision 1 is open**, with options A to C and a leaning); (2) R0 needs memory quadratic in the
  aggregate on Oxigraph and does not finish at M = N = 10,000 under 8 GB, where rdflib takes 983 s (TD-42 has the figures); (3) rdflib applies an update in
  the specification's order and Oxigraph applies each solution in turn, the reverse of what the typed IR sketch §4.3 assumed, so R2 is safe on rdflib and
  unsafe on Oxigraph and R1 the other way round (P1 and P2), corrected in the sketch, (4) the spike's own checks had been failing since FMH-2.2, and are repaired.
  `check:persistence` gave `2111 passed, 1 xfailed`. Five implementation probes, all caught.
- 2026-10-13: began [docs/architecture/triple-store-discovery.md](../../architecture/triple-store-discovery.md), the project's record of how each triple store behaves (TSD-01 to TSD-14), with skill `lattice-probing` and pointers from AGENTS.md, the testing, toolchain and design skills, the docs site and the plugin marketplace. Writing it found that FMH-2.4b's P1 was wrong about rdflib: rdflib applies an update one solution at a time, in an order that follows `PYTHONHASHSEED` (`evalJoin` puts the solutions in a Python `set`), so the probe's answer changed by process and its test failed `check:persistence` in 2 of 3 runs. The test now sweeps seeds in child processes and passes on every run, listed for countersignature in FMH-H2-4b. The Validation Pack, the sketch's §4.3 note and TD-42 are corrected. Oxigraph's findings were re-run directly and hold, and Oxigraph's source (`eval_delete_insert`) confirms it collects every mutation in a `Vec` before applying them in order. `check:persistence-oxigraph` gave 66 passed.
- 2026-10-13: the maintainer decided FMH-2.4b decision 1, option D, a self-calibrating datatype test
  (`DATATYPE($p) = DATATYPE("0"^^xsd:long)`), recorded as ADR-A123's fourth addendum and built in FMH-2.5, and countersigned the corrected P1
  test. Planned FMH-2.5 (the ten remaining ports, a sub-select in the IR, guard D, engine tests for `MIN` over IRIs, counts of numeric terms
  and `GROUP_CONCAT`'s order) and FMH-2.6 (expected compiled profiles for eight examples covering every operation kind, an agreement test with
  the builders, and the paper check). They can run in parallel by plan §4.5. While planning: no template reads `registryGraph`, so FMH-2.5
  needs no new graph role, and an expected profile cannot sit in `examples/`, which three tools compile as configurations.
- 2026-10-13: a design review of the FMH-2.5 and FMH-2.6 plans, kept at [docs/developer/notes/track-h-feedback.md](../notes/track-h-feedback.md),
  found seven blocking issues. Checked against the code, two were partly handled already: the IR has a top-level `Select`, though nothing
  enforces its rules and the property test covers only updates, and the pinned, retention and quarantine roles exist. FMH-1.5 had already made
  compiled profiles byte-stable, and the persistence README's sentence saying otherwise is corrected. The templates answered two of its
  questions: merge relations are written to the keys graph, and quarantine is idempotent. The guide answered a third: `pat:retiredAt` has
  range `xsd:dateTime`. The maintainer agreed every leaning, chose a `Literal` kind for `$now`, and decided the slices run in turn on the
  cloud agent, not in parallel. FMH-2.5 goes first, so FMH-2.6 derives every operation from a builder. Plan §4.3 to §4.5, ADR-A123 (a fifth
  addendum and a point in the fourth), the typed IR sketch's §7 and §9.4, and five open questions in the triple-store record (TSD-Q6 to
  Q10) are updated. FMH-2.5 is ready to branch.
- 2026-10-13: FMH-2.5 built ([FMH-2.5](../validation/FMH-2.5.md)), autonomously on the branch, in the six gates of plan §4.3. Guard D and the
  extended probe P5 (no divergence, so no stop), the `SELECT` fragment with four new rules and the boundness table, ten builders (every
  template but `cas-replace-value-guard` is now ported), and behaviour tests on both engines with the guards on and off. Running the audits
  found three differences between the stores that change results, now TSD-16 (rdflib's `MIN` over IRIs returns a literal), TSD-17 (Oxigraph groups
  `a - b + c` from the right, which made the gap scan report every complete stream) and TSD-15 (rdflib lets an outer binding into a sub-select),
  with TSD-18 to TSD-20 beside them. TSD-17 is worked around in the renderer. TSD-16 needs a decision (Validation Pack, decision 1). TD-34 is
  closed and TD-45's guard part is done. Seven adversarial probes were run and each was caught. `check:persistence` and
  `check:persistence-oxigraph` ran and passed here.
- 2026-10-13: the maintainer decided FMH-2.5 decision 1, option B (the canonical owner of a merge is `IRI(MIN(STR(?owner)))`), and that decision 3
  (the fragment-limit fields) is fine for now. Option B is built in the template and the builder, with the checker allowing an aggregate inside a scalar
  function of a projection. Decision 2, how the builder and the template agree about arithmetic, is open with a leaning to parenthesise the template as well.
- 2026-10-13: the maintainer decided FMH-2.5 decision 2, option B, and approved the rest. The gap-scan template now says `(?S - ?L) + 1`, the harness
  normalisation for arithmetic chains is removed, and FMH-2.5 has no open decision.
- 2026-10-13: FMH-2.6 built ([FMH-2.6](../validation/FMH-2.6.md)), autonomously on the branch, and stopped for the maintainer's review. The contract of an
  operation is derived in production code (`persistence.contract`: kinds, access modes, the role-to-resource mapping, builder versions), with the checker
  giving each access a mode. Ten files in `ontology/persistence/test/expected-profiles/` (the eight examples, the caller-named variant, and the
  enumerations) are held to the builders, to `compile` and to a golden check on builder versions by 114 new cases. Mapping findings: only the keys graph
  holds two resources (by predicate), and the pinned graph is a realisation of `Receipt`. Paper check against `lattice-sql.md`: every resource is logical
  or realisation only, and the gaps are in §9 (the transaction claim, the retention mark, tombstone, `ProvidedConcurrency`) and in the contract (the
  patch content of a patch log, the digest input of an append). One intended difference (the patch-log parameters), which FMH-2.7 closes.
- 2026-10-13: the maintainer approved FMH-2.6 and answered its review questions (H-D24 to H-D28): the proposed names are fine, `dal:templateId` loses its
  `.mustache` suffix (the expected profiles now show it, and the base-profile test allows that one change), `Event`, `MergeRecord` and `KeyQuarantine` stay
  apart, `$oldValue` and `$newValue` stay `IriOrLiteral`, and the gaps of the paper check are added to the relational note as §9.1. Questions 4 to 6 (the pinned head,
  the append's digest, the patch content) need a write-up first, now [track-h-h26-review-questions.md](../notes/track-h-h26-review-questions.md), with options,
  consequences and a leaning each. A mise task regenerates the expected profiles (`build:persistence-expected-profiles`) and a check of them is part of
  `check:persistence`, with `build:persistence-builder-goldens` for the builder versions. The class diagram of the Validation Pack did not render (a colon in
  a relationship label) and is fixed, and every diagram of the new documents was loaded in Mermaid.
- 2026-10-14: the maintainer decided FMH-2.6-RQ4 (A, the pinned head stays part of `Receipt`) and RQ5 (B: an event must carry domain triples, so
  the append gains a payload slot, in a slice of its own with FMH-2.8's payload check). On RQ6 the maintainer asked whether rdflib is the only
  store without request atomicity. From the stores' documentation, it is not: SPARQL 1.1 Update only recommends atomicity, Virtuoso's
  recommended update mode commits each operation as it runs, and Jena TDB2 and Neptune appear atomic. Added to TSD-06 as documented evidence,
  with TSD-Q13 to probe them. That favours RQ6 option B. RQ6 awaits the maintainer.
- 2026-10-14: the maintainer chose FMH-2.6-RQ6 B (H-D31) and the order FMH-2.6b, FMH-2.7, FMH-2.8 (H-D32), with `main` merged into this branch. Planned all
  three. Planning FMH-2.6b found that `dal:PatchLog`, which the validator requires for every composite family, is honoured only by the named-graph
  replace, which names its delta graphs and never fills them, and that `dal:SnapshotPerRevision` is never honoured, with no warning for either
  (TD-46). FMH-2.6b comes before FMH-2.7 so the vocabulary is published once against the final slots. Twelve questions are open, every leaning (a).
- 2026-10-14: the maintainer decided H2.6b-Q1 to Q3, each (a), and asked for the snapshot model on the roadmap, now H2.10 (plan §5). Reading
  guide §10.1 showed it already answers H2.6b-Q4. Several events go in one commit with one receipt, ordered by caller-supplied `opSeq`, so the
  earlier claim that they need ordered rows (TSD-01) was wrong. Q4 is re-presented with options (a) to (c), leaning (c), and plan §4.6 gains the
  patch-log invariants and worked space and time costs. Skill `lattice-design` now asks for diagrams and quantified costs by default.
- 2026-10-14: the maintainer decided H2.6b-Q4 (c), several events in one commit ordered by `opSeq`. Asked about retention, we found that
  nothing declares a retention window and nothing prunes, recorded as TD-47.
- 2026-10-14: the maintainer asked why a patch log keeps its added triples. Going back from the current graph needs them, since a pure addition
  has no old value to log. Working this through showed that the guide's as-of read replays forward and loses triples once old buckets are
  pruned, where a backward read does not. Recorded as TD-48.
- 2026-10-14: the maintainer and we discussed how deep a patch tracks a change, with a broker's tower and a carrier's requote as the case.
  Persistence keeps history without reference to Foundation's versioning, and a composite replace deletes an old version ADR-A67 keeps.
  The maintainer placed quotes in a `NegotiationThread` aggregate, not the tower's. H-D33: FMH-2.6b ships its event half only, with
  `ReceiptModelNotHonoured` for both receipt models, and its patch-log half and H2.10 are held for a new sketch,
  [persistence: history, versions and the receipt models](../sketches/persistence-history-and-versioning.md), VH-Q1 to VH-Q7, including
  whether Behaviour's versioning differs for a reason.
- 2026-10-14: the maintainer decided H2.6b-Q5 (a) and confirmed `ReceiptModelNotHonoured` for both receipt models. Plan §4.6 now briefs the
  event half on its own: events as `VALUES` rows in an `eventRows` slot, event data in an `eventTriples` slot, the digest's payload and
  event parts, and the warning. FMH-2.8's checks no longer name the add and del graphs. FMH-2.6b is ready to branch once the planning documents
  are on `main`.
- 2026-10-14: FMH-2.6b's event half built autonomously on the branch ([FMH-2.6b](../validation/FMH-2.6b.md)). An append takes `{{{eventRows}}}` and
  `{{{eventTriples}}}`, the contract declares the event digest part, and `compile` warns `ReceiptModelNotHonoured` for both models, so six expected
  profiles changed. TSD-21 recorded. The patch-log half, FMH-2.7 and FMH-2.8 are not built.
- 2026-10-14: reviewed FMH-2.6b's event half. It is built as briefed, and the pack reports honestly that the plan's `VALUES`-in-a-group probe
  could not fail. Three review points, recorded in the documents: the ADR-A123 draft said the checker refuses a nested `RowValues`, which it
  does not, corrected. A row with `UNDEF` for `?event` writes a receipt and claim with no event, and two rows may name one event, so FMH-2.8's
  caller check now refuses both. The rows slot is the first request-time slot inside an update's `WHERE`, where untyped text can change the
  guards, so FMH-2.8 gains a `Rows` type beside `Payload`.
- 2026-10-14: the maintainer approved FMH-2.6b's event half and marked it complete, re-approved its six regenerated expected profiles and
  countersigned the change to `test_ho6_t14` under the non-weakening rule. The ADR-A123 addendum stays a draft until accepted.
- 2026-10-14: the maintainer decided FMH-2.7 waits for VH-Q1, Q3 and Q5 (H-D34), and asked for the VH-Q7 research on Behaviour's versioning,
  on this branch.
- 2026-10-14: VH-Q7 researched ([sketch §6.1](../sketches/persistence-history-and-versioning.md#61-research-2026-10-14)). Behaviour has three
  disciplines, each with a reason: versions for authored configuration, immutable records for what happened, derived artefacts for what is
  computed. A balance is computed per stimulus-log position (evaluation-context sketch, law B3), and its read set crosses accounts, which
  succession cannot carry. Leaning (a). The account record is under-keyed: not typed a derived artefact, no owner, no position. Persistence
  needs three write disciplines, not two.
- 2026-10-14: at the maintainer's request, widened VH-Q7 to the roadmap ([sketch §6.4](../sketches/persistence-history-and-versioning.md#64-the-roadmap-2026-10-14)).
  The account's identity and keying belong to the evaluation-context sketch's EC-Q2, which comes back at CCS C12 and AIR Phase 5, and
  capacity's Phase 0 needs the same answer. So no change to Behaviour in Track H. Capacity's `capx:ExecutableBalance` is an in-place
  current balance with its own version token, a projection beside Behaviour's records. AIR-6.1 pins an exposure set version as evidence,
  which refines VH-Q2. CCS C16b already decides "point, do not copy" for generated meaning. Nothing decided.
- 2026-10-14: cross-referenced the placement vision papers (outside the repository) with LATTICE's layers and the plans under way
  (CCS, AIR, the evaluation context, capacity, Surface, insurml-alignment), as
  [sketch §9](../sketches/persistence-history-and-versioning.md#9-what-lattice-records-about-history-and-the-data-an-instrument-makes-2026-10-14-restated-2026-10-21).
  Most of the papers' ideas have a home. Four departures to test: state read from acts rather than authored, binding by assent rather
  than copy, versioning chosen per family, the words' history in Wording's amendments. A quote carrying wording and meaning costs about
  5,000 triples a version copied, about 270 under C7c's rules, and about 5 to 20 a requote with sharing (judgement). Eight strategies
  listed for the examples to exercise.
- 2026-10-20: re-oriented after `main` moved (ADR-A126 to A129, AIR-4.2a to 4.4, the claims plan). Plan §4.7 and §4.8 aligned with
  ADR-A129 (one release, H2.7-Q5 added) and ADR-A128. Next action rewritten. New open decisions: VH-P1, the ADR-A123 addendum, and the
  examples and strategy questions EX-Q1 to EX-Q3 and FS-Q1 to FS-Q7 (sketch §10).
- 2026-10-20: the maintainer decided VH-P1 (c), accepted the ADR-A123 addendum, confirmed VH-Q7, took EX-Q1 (b) and every other
  example and strategy leaning, and set this branch to ignore versioning until its merge (TD-64). TD-63 recorded.
- 2026-10-20: the maintainer asked us to proceed at our own leanings and review at the end. VH-Q1 to VH-Q6, H2.7-Q1 to Q4 and
  H2.8-Q1 to Q3 decided at their leanings, and VH-D1 and VH-D2 from the examples' open points.
- 2026-10-20: the examples E1 to E8 drafted by four agents in parallel, merged into the sketch (§10.1 to §10.9), every diagram
  rendered. Their open points decided at our leanings (EP-1 to EP-11), with TD-65 (Wording values), TD-66 (AIR exposure versions) and
  PDD-11 (entry into force per holder, the life of an offer). FMH-2.6c planned (plan §4.9) and building, FMH-2.6d planned (§4.10).
- 2026-10-20: FMH-2.6c built by an agent, reviewed, checks re-run (2869 passed, 1 xfailed, Oxigraph 225 passed) and committed. Paused
  for the maintainer's review of the tranche R1 to R10.
- 2026-10-20: the maintainer reviewed the tranche. Approved VH-Q1, VH-Q3, VH-Q4, VH-Q6, VH-D1, R2 (a), R4 to R8. VH-Q2 settled as a
  default with a per-edge override. VH-Q5 (2) and (3) yes, (1) became VH-Q5a. VH-D2 revised into a per-family choice. R9 and R10 put
  to the maintainer in full. Follow-ups: FMH-2.6c's link to the prior version moves off `fnd:supersededBy` (R2), TD-65 fixed for VH-Q1's
  shared cost.
- 2026-10-20: the maintainer approved VH-Q5a, H2.7-Q1 (a), H2.7-Q4 (b) isomorphism, H2.8-Q1 (b) with an ADR for library code, and R10
  as amended, the persistence link named `pat:previousVersion`. H2.7-Q2, H2.7-Q3, H2.8-Q2 and H2.8-Q3 asked back. Implementation waits
  for the maintainer's rules once planning is done.
- 2026-10-20: the maintainer decided H2.7-Q2 (a), H2.7-Q3 (a), H2.8-Q2 (c) with (b) as an optional tightening, and H2.8-Q3 (c).
- 2026-10-20: planned FMH-2.6d (revised), H2.6e, H2.6f, W-65, AIR-66, FMH-2.7 and FMH-2.8 (revised), FMH-2.9, and the order (plan §4.10 to
  §4.16). H2.10 dropped. ADR-A132 drafted as Proposed, and the event-subject rule as a proposed addendum to ADR-A123.
- 2026-10-20: the maintainer approved every slice of plan §4.10 to §4.16, agreed H2.10 dropped, and accepted ADR-A132 and ADR-A123's
  addendum on the subjects of an event append. We proceed autonomously, committing locally without pushing. Every decision we take
  alone is recorded in its slice's Validation Pack and listed in the decisions log below, for ratification.

### Decisions log, for ratification

| # | Slice | Decision taken alone | Where |
|---|---|---|---|

| D-1 | AIR-66 | `tools/exposure_derivations.py` follows the identity ranges (resolves through the set's own versions). Not exercised by a test | FMH-AIR-66 |
| D-2 | AIR-66 | the set-level shapes are violations, and also refuse a set listing two versions of one identity, which AIR-4.2a had left uncovered | FMH-AIR-66 |
| D-3 | AIR-66 | `aeo:presenceLocation`, `aeo:assesses`, `aeo:interestIn`, `aeo:partOf` and the zone and loss links still name versions, deliberate non-coverage | FMH-AIR-66 |
| D-4 | W-65 | a value still belongs to at least one assembled wording (minimum kept), so a value in no wording is reported | FMH-W65 |
| D-5 | W-65 | the endorsement example asserts `ex:sec-2 fnd:supersededBy ex:sec-2-v2`, and the new section version repeats `ex:sec-2`'s object id and rank key | FMH-W65 |
| D-6 | W-65 | one changed test, the Wording example count, for countersignature. No law yet checks that two wordings sharing a value are versions of one identity | FMH-W65 |
| D-7 | FMH-2.6d | a receipt names a delta graph only where the write fills it: a create `pat:asserts`, a tombstone `pat:retracts`, a replace both | FMH-2.6d |
| D-8 | FMH-2.6d | the IR's one-payload-slot rule dropped, since a replace under a patch log has three slots | FMH-2.6d |
| D-9 | FMH-2.6d | under `dal:NoReceipt` the tombstone drops `$cause` and `$actor`, the gap scan and receipt-side fork audits are not generated, and a composite family may declare it though `dal:ReceiptOnly` is refused for composites. To ratify or refuse | FMH-2.6d |
| D-10 | FMH-2.6d | a patch log declared on a family that never writes one (an append discipline, an append-only concurrency, an unconditional or value-guarded write) has no warning, following the brief. A warning is a small follow-up if wanted | FMH-2.6d, TD-46 |
| D-11 | FMH-2.6d | a no-receipt family needs its own meta shard, since another family's gap scan would read its rows. Documented, not checked | FMH-2.6d |
| D-12 | FMH-2.6d | the receipt-only composite templates are reachable only through the snapshot model, candidates for removal in FMH-2.9 | FMH-2.6d |
| D-13 | H2.6e | the profile records every node-leading edge, the default mode stated, and the payload contract carries them too, so they are stated twice | FMH-2.6e |
| D-14 | H2.6e | a pinned value property is refused, and an unknown mode is refused at compile, not by a shape | FMH-2.6e |
| D-15 | H2.6e | the evidence warning reads the source shape's target class. "A class the profile names as a record" is not built, since a profile cannot name one (TD-67) | FMH-2.6e, TD-67 |
| D-16 | H2.6f | the caller passes the full list and `pat:checkpoint true` on the first version and every `checkpointEvery`th, and the member slots otherwise. A version with no checkpoint before it has no members. Checkpoints found by their marker, not by seq | FMH-2.6f |
| D-17 | H2.6f | the member slots reuse the digest's add and del parts, and the membership property is a parameter of the members read | FMH-2.6f |
| D-18 | H2.6f | the members read keeps its correct but slow form (98.6 s for 100 versions on rdflib, 1.7 s on Oxigraph). A sub-select form was fast on rdflib but returned wrong results. **Corrected 2026-10-20 by TSD-34:** parameters in a sub-select are applied. The cause is rdflib evaluating a `NOT EXISTS` with no `GRAPH` against the default graph after the first solution. TD-68 to be corrected the same way | FMH-2.6f, TD-68 |
| D-19 | TSD-34 follow-up | every template with a `NOT EXISTS` inside a `GRAPH` block and no `GRAPH` of its own, for example the deleted-row guard, is probed over a seed sweep on rdflib (TSD-Q19) after FMH-2.7, and given its own `GRAPH` where it can be wrong. Planned as H2.6g | TSD-34 |
| D-20 | FMH-2.7 | `GeneratedOperation.template_id` keeps its suffix in memory until FMH-2.9, only the profile drops it | FMH-2.7 |
| D-21 | FMH-2.7 | `dal:templateVersion` moves to the generated operation, and `dal:boundaryShape` and `dal:referenceEdge` lose their `rdfs:domain`, since the contract is a second use | FMH-2.7 |
| D-22 | FMH-2.7 | `MissingDataGraph` applies only where the value guard is generated. The value guard's resource is `dal:PropertyValue`, keyed by root, builder version 2 | FMH-2.7 |
| D-23 | FMH-2.7 | declaration IRIs include the deployment where there is one. `dal:HandDeclared` kept as an escape hatch | FMH-2.7 |
| D-24 | FMH-2.7 | five FMH-2.6 tests removed and two replaced by the isomorphism test, for countersignature. The `pat:` terms checked against the guide's Appendix A by hand, since a test reading `docs/architecture` breaks the catalogue's reach rule | FMH-2.7 |

| D-25 | H2.6g | all 29 operations with the shape name their graph, not only those the defect could affect (none could), so the checker rule has no exception. 15 builder versions bumped | FMH-2.6g |
| D-26 | H2.6g | a test asserts rdflib's context sharing still holds, so an rdflib change prompts a TSD-34 review. No seed-sweep test fails on removing a `GRAPH`, since no outcome depends on it: the text scan, the harness and the checker are the guards | FMH-2.6g |
| D-27 | H2.8a | the digest hashes each content part as one component, `enc([kind, target, expected, enc(part 1), enc(part 2), ...])`, where guide §15.2 has one flat list, which cannot tell the parts apart. The guide's text is TD-69 | FMH-2.8a, TD-69 |
| D-28 | H2.8a | canonical N-Triples: lines sorted by UTF-8 bytes, duplicates dropped, four characters escaped, `xsd:string` plain, language tags lower-cased. The kind is `dal:operationKind`, the target hashed without angle brackets | FMH-2.8a |
| D-29 | H2.8a | a payload has two texts, canonical N-Triples for the digest and SPARQL-encoded for the slot. `bootstrap:persistence` installs the library, which is on no index | FMH-2.8a |
- 2026-10-20: the maintainer approved W-65's decisions (D-4 to D-6), and decided D-10 (add a warning), D-11 (a compile-time check)
  and D-24 (a test, with persistence's catalogue reach widened, coverage before narrow scope). All three are added to H2.8b. D-9, D-12
  and D-15 asked back. AIR-66 handed over into the AIR Phase 4 plan.
| D-30 | H2.8b | the library walks the contract's edges in Python rather than running the payload-check query, held equal to it on both engines over random payloads | FMH-2.8b |
| D-31 | H2.8b | the contract gains `dal:edgeTargetShape` and the payload contract the boundary shape. An append of versions roots its payload at `newVersion` | FMH-2.8b |
| D-32 | H2.8b | an empty `logGraphs` is refused by default, with a flag that reports nothing examined. The outcome is two contract properties and a library derivation, not a result column. Fixed-graph audits report clean over an empty graph (TD-72) | FMH-2.8b, TD-72 |
| D-33 | H2.8b | reference modes are checked only where the caller supplies which nodes are versions (TD-67 narrowed). The delta and patch-log slots are not bounded (TD-70), and event-type shapes have no hook yet (TD-71) | FMH-2.8b |
| D-34 | H2.8b | the caller check is strict: an unknown parameter is refused, a digest must be 64 lower-case hex | FMH-2.8b |
- 2026-10-20: the maintainer decided D-9 (allow `dal:NoReceipt` on composites, with a later warning for record classes), D-15 (b), a
  profile term naming record classes, and D-12 (a), the receipt-only composite templates deleted in FMH-2.9 and `dal:SnapshotPerRevision`
  refused on in-place composites. Approved FMH-2.6d's twelve, H2.6e's except (2), asked back, H2.6f's except (1), (8), (11) and (12),
  asked back, and FMH-2.7's fifteen, (12) explained. Paused after H2.8b, at the maintainer's request.
- 2026-10-20: the maintainer took the middle ground for H2.6e (2), agreed H2.6f (1), accepted the reused part names with good documentation
  (H2.6f (8)), deferred the idealised in-place benchmark to TD-42's fix, asked to adopt the faster members form if it proves correct
  (H2.6f (12)), and approved FMH-2.7 (12). Planned FMH-2.8c (plan §4.18) and added D-12, the goldens and the template id to H2.9. Paused.
- 2026-10-20: the maintainer asked for a slice bringing the Persistence README into the literate specification v2 layout, with narrative,
  pictures and gotchas drawn from the tested examples. Sketched (RL-Q1 to RL-Q7) and planned as FMH-2.11a and FMH-2.11b (plan §4.19), after H2.9.
- 2026-10-20: RL-Q1 (a) two slices, RL-Q2 (a) the shipped examples, RL-Q3 as leaned (publish the accepted ADRs, stop citing the proposed),
  RL-Q4 (a) one README generates both documents as Behaviour's does (ADR-A120), RL-Q5 (a), RL-Q6 (b) for now with a split if it cannot be
  read, RL-Q7 (a).
- 2026-10-20: at the maintainer's request, ADR-A78, A79, A80, A114, A122, A123 and A132 are published. Working references and the
  citations of superseded or proposed decisions (A51, A71, A74, A75, A82, A84) moved into each ADR's Provenance section, and ADR-A51's
  rules are cited through the IRI and identity patterns. The wording changes beyond dropped references are for the maintainer's review.
| D-35 | FMH-2.8c | the profile's edges are minted `<target>/compiled/profile#edge-NN`, under a reserved `profile` segment. **Approved 2026-10-20** | FMH-2.8c |
| D-36 | FMH-2.8c | record classes are named for the whole configuration, with asserted subclasses, as `dal:ReferenceData` is. **Approved 2026-10-20** | FMH-2.8c |
| D-37 | FMH-2.8c | the library reads record classes and refuses nothing on them. **Ratified 2026-10-20**, TD-67 narrowed and not closed | FMH-2.8c, TD-67 |
| D-38 | FMH-2.8c | a compiled profile states only the record classes its family touches. **Approved 2026-10-20** | FMH-2.8c |
| D-39 | FMH-2.8c | `NoReceiptForRecord` is a warning and fires for a versioned target too. **Approved 2026-10-20** | FMH-2.8c |
| D-40 | FMH-2.8c | the note on the add and del parts sits on `dal:AddPart` and `dal:DelPart`, not on each emitted part. **Approved 2026-10-20** | FMH-2.8c |
| D-41 | FMH-2.8c | the random-history sweep runs its 16 child processes side by side (test code). **Approved 2026-10-20** | FMH-2.8c |
- 2026-10-20: FMH-2.8c built autonomously ([FMH-2.8c](../validation/FMH-2.8c.md)). Each edge stated once by the profile, the faster `members` form
  adopted after a 16-seed sweep and both engines agreed with the reference model (TD-68 closed, read of version 100 from 98.6 s to 1.28 s on
  rdflib), `dal:recordClass` and `NoReceiptForRecord` (TD-67 narrowed), and the member parts documented. The maintainer approved D-35 to D-41.
  Three Oxigraph tests fail on pyoxigraph 0.5.12, before and after FMH-2.8c, and pass on 0.5.11.
- 2026-10-20: the maintainer approved FMH-2.8c's four expected profiles and four changed tests, and chose to record pyoxigraph 0.5.12 rather
  than pin 0.5.11. 0.5.12 applies a `DELETE`/`INSERT WHERE` in the specification's order and groups arithmetic from the left (its release
  notes, its source and our probes, run R-H). TSD-01 and TSD-17 record both, with 0.5.11's behaviour kept. `lattice_testing_oxigraph` gains
  `VERSION`, `SNAPSHOT_UPDATES` and `LEFT_GROUPED_ARITHMETIC`, held to the installed version's behaviour by `test_ox_t6`, and the three tests
  that failed read them, so they pass on 0.5.11 and on 0.5.12. Two were renamed, for countersignature. TD-73 closed. Paused.
| D-42 | FMH-2.9 | the tests that reached the receipt-only composite writes through `receipt_only.py` are ported to the patch-log variants with every assertion unchanged, not removed, since their subject is the sweep, the lifecycle and the guard. The helper and the snapshot witnesses are removed | FMH-H2-9. Approved by the maintainer 2026-10-21 |
| D-43 | FMH-2.9 | `CompositeBoundarySnapshotNotBuilt` is raised for a composite boundary with `dal:SnapshotPerRevision`, optimistic concurrency and no append discipline, the configurations that selected the deleted writes | FMH-2.9 |
| D-44 | FMH-2.9 | the builder goldens use one canonical context. 48 of 52 digests changed once and were re-recorded by a one-time run that skipped the changed-text refusal, after the old keying was shown to match the old record for all 52 | FMH-H2-9. Approved by the maintainer 2026-10-21 |
| D-45 | FMH-2.9 | `fill_slots` and `slot_marker` live in `ir_render`, one pass, and `REQUEST_TIME_SLOTS` is gone | FMH-2.9 |
| D-46 | FMH-2.9 | `instantiate` and the command line lose the template library override, with no deprecation | FMH-2.9 |
| D-47 | FMH-2.9 | the `hygiene` message still says `templates:`, since two existing tests assert it | FMH-2.9 |
| D-48 | FMH-2.9 | the injection corpus counts the operations a value yields, where it asserted `True` after a parse, and adds a literal corpus | FMH-2.9 |
| D-49 | FMH-2.9 | the caller library gets its own slot-filling corpus, which reads the values back from a store | FMH-2.9 |
| D-50 | FMH-2.11a | no Utility paragraph is added where none exists, so one term has one. About 320 utilities are authoring work, not conformance | FMH-2.11a |
| D-51 | FMH-2.11a | the 18 individuals with no comment keep none, and are listed as an open issue in the README | FMH-2.11a |
| D-52 | FMH-2.11a | the catalogue entry has no `imports` line, since `test_rc1_t4` allows it for substrate modules only (ADR-A121). The Foundation import is in §2, §3 and §11 | FMH-2.11a |
| D-53 | FMH-2.11a | two comments lose their backticks, since the plain-text rules cannot give them back and a datatyped literal is a different RDF term | FMH-2.11a |
| D-54 | FMH-2.11a | the old Validation section is Detailed Design 5.10, and its paragraph on the shapes over a compiled profile is in 7.2 | FMH-2.11a |
| D-55 | FMH-2.11a | old §1 is the Overview whole, and the new §1, the `dct:description` of both documents, is new and shorter | FMH-2.11a |
| D-56 | FMH-2.11a | old 7.10.1 is 5.6.11, old §11 is §8, old 14.3 is 8.6, and every `§` reference is mapped by one table | FMH-2.11a |
| D-57 | FMH-2.11a | 6.4 is 43 tables in one `output-file` region, and the 15 individuals with a logical key or a Unicode version are two 6.6 blocks | FMH-2.11a |
| D-58 | FMH-2.11a | 6.1 to 6.3 follow the old file's topic order, not the alphabet | FMH-2.11a |
| D-59 | FMH-2.11a | the class diagram is kept whole and collapsed, and is 16,210 by 1,460 pixels, too wide to read. A split is proposed, a generator filter, and no tool was changed | FMH-H2-11a. Decided by the maintainer 2026-10-21, the generator draws parts, and Persistence has eight |
| D-60 | FMH-2.11a | the sketch and the two proposed decisions leave the cross references, and each sentence that cited one keeps its meaning | FMH-2.11a |
| D-61 | FMH-2.11a | comments in the two hidden shape blocks are edited, which changes no graph, and the generated shapes files open with the SPDX header | FMH-2.11a |
| D-62 | FMH-2.11a | the release notes class each change by its effect on a graph valid under the previous release, with the branch's changes in one "Unreleased" entry | FMH-2.11a |
| D-63 | FMH-2.11a | the README's Open Issues lists seven items, none naming a debt row or a working document | FMH-2.11a |
| D-64 | FMH-2.11a | `ontology/persistence/docs/*.md` still link the sketches, and the README links both. **Closed in FMH-2.11b**, the links are rewritten out | FMH-2.11a, FMH-2.11b |
| D-65 | FMH-2.11b | a sequence diagram carries the palette as translucent `rect` phases, a class diagram as `style` lines, and every subgraph box has no fill, since mermaid has no class for them and the default cluster fill would read as the receipts colour | FMH-2.11b |
| D-66 | FMH-2.11b | the new subsections are 5.13 and 5.14 and the cross references moved to 5.15, since nothing cites 5.13 | FMH-2.11b |
| D-67 | FMH-2.11b | two §6 definitions still described the Mustache templates FMH-2.9 retired (`dal:GeneratedOperation`, `dal:ParameterBinding`), and the compiler diagram of §4 had a "select named templates" step. Both definitions are rewritten to name the builder, as four reconciliation lines in a fourth group of the FMH-2.11a file (141 in all), and the diagram step reads "select a builder per operation". Three stale anchors in `tools/persistence/README.md` are repointed to §5.6.1, §5.6.10 and §5.6.11 | FMH-2.11b |
| D-68 | follow-ups of 2026-10-21 | every class with individuals in the spec is closed with `owl:oneOf`, 43 in all, and no class with individuals is left open. That includes three with one member (`dal:Rule`, `dal:PayloadEncoding`, `dal:BoundaryShapeAbsence`), since the compiler reads each by name and a new member would need new code | FMH-2.11b |
| D-69 | follow-ups of 2026-10-21 | `dal:sourcedFrom` keeps its `sh:in ( dal:RegistryGraph )`, although `dal:Source` also has `dal:NoSource`, since no source is the absence of the property. The new test names this one exception | FMH-2.11b |
| D-70 | follow-ups of 2026-10-21 | the missing `sh:in` lists are one `<Class>EnumerationsShape` for each domain class, in a second hidden block at the end of 7.2, and not edits to the shapes that exist. Each is SHACL Core and targets one class | FMH-2.11b |
| D-71 | follow-ups of 2026-10-21 | 6.4 gains a table for `dal:ResourceKind` and one for the Unicode pipelines (type `owl:NamedIndividual`), and 6.6 keeps only the 15 `dal:logicalKey` and `dal:unicodeVersion` statements. The Axiom Index is collapsed in a `<details>` as the class diagram is | FMH-2.11b |
| D-72 | follow-ups of 2026-10-21 | a link fragment is changed where the target heading is the same heading under a new slug (the TSD-01 and TSD-18 slugs, which drop `/` and parentheses, and headings that gained a suffix), and 26 others are listed in the Pack for the maintainer | FMH-2.11b |
| D-73 | follow-ups of 2026-10-21 | the enumerations are not a reconciliation group of the migration. The migration was proven at `a1df48b7` (141 differences against `f25008b2`). Against `a1df48b7` the follow-ups add 833 triples and remove none, all the `owl:oneOf`, `owl:AllDifferent` and `sh:in` axioms. The class diagram is eight parts (D-59) | FMH-2.11b |
| D-74 | second review of 2026-10-21 | `dal:minConcurrencyLevel` takes `dal:Linearizable` and `dal:BestEffort` only, with an exception in `test_enumerations.py` as for `dal:sourcedFrom`. A family that needs no guarantee declares no level, since `dal:Optimistic` already needs `dal:BestEffort`, and `dal:NoConcurrencyGuarantee` is a level a store provides. Approved by the maintainer 2026-10-23 |
| D-75 | second review of 2026-10-21 | `dal:Quarantine` is typed `dal:OperationKind` and `dal:ViolationPolicy` and loses its `owl:NamedIndividual` type, and its definition says both. Its 6.4 row stays in the table of `dal:OperationKind`, and the table of `dal:ViolationPolicy` lists `dal:Reject` and `dal:Merge` with a sentence naming `dal:Quarantine`. `dal:Merge` and `dal:Reject` clash with no enumeration. Approved by the maintainer 2026-10-23 |
| D-76 | second review of 2026-10-21 | `dal:requiresCas` changes with `dal:providesCas`, and `dal:requiresUniquenessLevel` and `dal:minEnforcementLevel` range over `dal:UniquenessEnforcementLevel`. The compiler holds a level as its IRI string, ranks it by `_CAS_RANK` keyed by IRI, emits `dal:requiresCas` as an IRI, and a spec that names no level provides `dal:NoConcurrencyGuarantee`. Three library fixtures under `packages/persistence/python/tests/data/` and eight expected profiles change. Approved by the maintainer 2026-10-23 |
| D-77 | second review of 2026-10-21 | by the maintainer's change of scope, `dal:providesCommitValidation` ranges over the new `dal:CommitValidationLevel` = { `dal:NoCommitValidation`, `dal:ShaclCoreValidation`, `dal:ShaclSparqlValidation`, `dal:CustomRulesValidation` }. None of the four names clashes with an existing term, and no requirement mirrors the property. Property shapes are in new `dal:CapabilitySpecEnumerationsShape` and `dal:CapabilityRequirementEnumerationsShape` and `dal:UniquenessConstraintEnumerationsShape`, and the structural `dal:CapabilitySpecShape` keeps `sh:maxCount 1`. Approved by the maintainer 2026-10-23 |
- 2026-10-21: FMH-2.9 built autonomously ([FMH-2.9](../validation/FMH-2.9.md)). The templates, `render.py`, `chevron` and the equivalence harness are gone, every
  operation is rendered from its builder, the template id has no suffix in memory, the goldens are keyed by operation, the receipt-only composite writes are
  deleted and `dal:SnapshotPerRevision` is refused on an in-place composite family (TD-46 narrowed), S-3 reads the declared parameters, and the injection corpus
  runs over the builders and the library's slot filling. ADR-A123 has an addendum and ADR-A79's addenda are updated. No expected profile changed. D-42 to D-49
  and the changed and removed tests are for the maintainer. Paused.
- 2026-10-21: FMH-2.11a built autonomously ([FMH-2.11a](../validation/FMH-2.11a.md)). The Persistence README is in the 13-section layout and is the one
  source of `spec/persistence.ttl`, `spec/persistent-foundation.ttl`, `shapes/constraints.ttl` and `shapes/persistent-foundation.ttl`, each the same graph as at
  `f25008b2` but for 137 reconciled differences (the header, 85 drafted definitions, 21 rewritten comments). It cites only published decisions and no working
  document, and a changed domain makes the migration check fail naming the triple. TD-01 is closed. The class diagram is too wide to read (D-59). D-50 to D-64
  are for the maintainer. Paused.
- 2026-10-21: FMH-2.11b built autonomously ([FMH-2.11b](../validation/FMH-2.11b.md)). The Persistence README has a running case in eight steps, pictures of each
  kind of write, a race, a retry and a stale seq, 14 gotchas and one palette on all 49 diagrams, each rendered with mermaid 10.9.1 in both themes. No graph changed
  (137 reconciled differences as before), D-64 is closed, and D-65 and D-66 are for the maintainer. Paused.
- 2026-10-21: the maintainer approved D-42 (the receipt-only composite tests ported to the patch-log variants, not removed) and D-44 (the builder
  goldens re-recorded once from one canonical context), and asked us to carry on with FMH-2.11a and H2.11b.
- 2026-10-21: in our review of FMH-2.11b, two definitions that still named the retired templates are rewritten (D-67), so the migration check now
  reconciles 141 differences against `f25008b2`. Every check passes and all 50 diagrams render in the light and dark themes. Track H's planned
  FMH-2 slices are built. Paused for the maintainer's review.
- 2026-10-21: at the maintainer's request, the follow-ups of H2.11. The 6.6 individuals sit in their 6.4 tables, 43 enumerations are closed
  in OWL (`owl:oneOf`, with 40 `owl:AllDifferent`) and in SHACL (26 more `sh:in`), held equal by `test_enumerations.py`, the Axiom Index
  is collapsed, 20 stale anchors are fixed. The generator draws the class diagram in parts (D-59, decided), drawn left to right, and
  Persistence has eight. ADR-A126 has a drafted addendum for the maintainer. D-68 to D-73 are for review.
- 2026-10-21: `check:persistence` runs in parallel (`-n auto --dist loadgroup`) and translates each query text once per session, among
  other changes ([FMH-TS-1](../validation/FMH-TS-1.md)). 4m12s became 1m40s (4346 passed, 1 xfailed), measured on a loaded machine. The
  three sixteen-seed sweeps set the floor. No assertion changed. Reaching 60 s needs fewer seeds in `check` with the full sweep on demand,
  a decision for the maintainer.
- 2026-10-21: at the maintainer's decision, Oxigraph is the default engine of the persistence tests and conformance runs on its own
  ([FMH-TS-2](../validation/FMH-TS-2.md)). `check:persistence` runs each engine test once, on Oxigraph, and leaves out 27 tests marked
  `conformance` (57 cases). `check:persistence-conformance` runs every engine, on demand and before a merge, and replaces
  `check:persistence-oxigraph`. Together they cover every test that ran before. `tools/testing/mem_check` gives the worker count from the
  memory available, two when the default count does not fit, and the persistence suite uses it. ADR-A125 has a drafted addendum. The
  skills `lattice-testing` and `lattice-lifecycle` make the fast techniques and conformance before a merge the defaults, and
  `python-test-melting` is reopened for TM9 to TM12, every other suite on them. TSD-35 records that Oxigraph refuses a literal as a graph.
- 2026-10-21: the maintainer accepted the ADR-A125 addendum and the FMH-TS-2 decisions, and chose the graduated rule: `mem_check` gives as
  many workers as fit, never fewer than two. The check tasks no longer install their test packages on every run. `mise run bootstrap`
  installs `tools/testing/oxigraph` and `tools/testing/mem_check` (pyoxigraph 0.5.11 joins the lock file), and a check task that finds one
  missing stops and names the task to run, where a run by hand still skips the Oxigraph cases. The ADR-A126 addendum gains the left to
  right drawing of a part, and is still drafted, for the maintainer to accept.
- 2026-10-21: the maintainer accepted the ADR-A126 addendum (class diagram parts, `**All different.**`, the 6.6 split) and countersigned
  the change to `test_h2_4b_t12`, whose child process now runs without `PERSISTENCE_ENGINES_REQUIRED`.
- 2026-10-21: the maintainer approved every expected profile and asked us to complete everything up to merge readiness. TD-63 is closed,
  release 0.19.0 is prepared with the applied modules' own bumps and release notes, and the developer index is current. `party` and `spc`
  report extraction drift on `main` as well as here, which this branch does not cause.
- 2026-10-21: the extraction drift of Party and SPC is fixed, at the maintainer's request. Both READMEs had fallen behind their tracked
  documents, which were edited directly. Party's README now states the ontology header the document carries (imports of Foundation and
  Quantification, which its prose also now says), `owl:inverseOf` on `pty:hasParticipant` and the disjoint classes in the document's
  order, so the regenerated document is the same graph. SPC's README had a subject-less `rdfs:comment` line, which the document had
  commented out by hand, and still spelt `Behavior` where the released document has used `Behaviour` since 2026-09-20. It now follows the
  document, with its version IRI, and its comments drop the capitals a blanket rename left. The regenerated document differs only in those
  22 comments (no effect). `tools/spc/python/src/spc/ontologies/spc.owl.ttl`, a copy inside the SPC tool, still spells `Behavior`.
- 2026-10-21: the maintainer confirmed ADR-A129 as recorded: the substrate and standalone modules take one release tag,
  `ontologies-vX.Y.Z`, and the applied modules keep their own versions and tags under ADR-A86. The maintainer creates the tags
  `mise run build:ontology-releases` lists once the branch is merged into `main`.
- 2026-10-21: the maintainer countersigned the changed and removed tests of FMH-2.9 and FMH-TS-1.
- 2026-10-21: second review of FMH-2.11b built autonomously (D-74 to D-77). Four classes close the seven individuals without a class
  and the commit validation strings, `dal:providesCas`, `dal:requiresCas` and `dal:providesCommitValidation` are object properties,
  eight expected profiles and three library fixtures are regenerated, and the 0.19.0 release notes record the changes
  ([FMH-2.11b](../validation/FMH-2.11b.md)).
- 2026-10-21: the maintainer countersigned `test_c8b_09` and answered the review: Q1 (FMH-2.9), Q3 (FMH-2.11b), Q4 (the enumeration follow-ups)
  and Q5 (FMH-TS-1) approved, and of Q2 (FMH-2.11a) D-53, D-54 and the rest approved, with these changes:
  - D-50: a utility is written only where it serves a purpose. None is added.
  - D-51: the 18 individuals with no comment gain a definition, saying what each does (done, 18 comments, no other graph change).
  - D-52: the Foundation import is needed, by `persistent-foundation`, so the rule widens. A standalone module now declares `imports`,
    the import guard holds its documents' imports to that list (ADR-A121, addendum of 2026-10-21), and Persistence, MORK and Surface
    declare theirs.
  - D-63: the README's open issues each have a home: the version in force at a date is TD-74 (new), natural keys from the mixin is
    FU-F1b (computable-contract-substrate plan), declared shard counts are TD-06 and TD-41, infrastructure graph IRIs TD-05, and snapshot
    per revision TD-46. The issues on utilities and on individuals without a definition are closed by D-50 and D-51.
  - Q6: 24 stale anchors are fixed. The three left in `docs/_includes/theory/` are correct on the published theory page, where kramdown
    sets those ids.
- 2026-10-23: the maintainer approved the second review's follow-ups: the eight regenerated expected profiles (only `dal:requiresCas` as
  an IRI) and the three library fixtures, decisions D-74 to D-77, and the changed tests of FMH-2.11b's "second review" section.
- 2026-10-23: TD-23 fixed at the maintainer's request, before the merge. `discover_targets` (`persistence.scopes`) takes its classes from
  `dal:targetClass` and from the `dal:coversClass` of every `dal:GraphPatternScope`, never of a `dal:ReferenceData`, so a class a
  graph-pattern scope covers is compiled and the shipped example's `MixedReceiptModel` warning leaves `compile`. The strict expected failure
  in `test_known_defects.py` passed, as designed, and moved to `test_validator.py` as an ordinary test. `test_mixed_receipt_model_is_a_warning_not_an_error`
  no longer passes its classes in by hand, and a comment in `test_h1_2_t23` follows, both countersigned by the maintainer 2026-10-23. No expected profile changed.
  Reverting the fix fails both tests. TD-23 is removed from the register. `check:persistence` has no expected failure left.
- 2026-10-23: the maintainer countersigned TD-23's test changes. Nothing on the branch awaits review.
- 2026-11-01: H2.12 built autonomously on `claude/persistence-linear-replace`, off the studio's branch, from the linear replace sketch's answers (LR-Q1 R2 by capability, LR-Q2 ahead of H5, LR-Q3 R0 for an undeclared store with the operator's opt-in kept, LR-Q4 the caller withholds an empty delta, STD-309). Ten rows builders, the field `dal:providesSnapshotUpdateSemantics`, the opt-in `dal:replaceForm`, the encoding `dal:TripleRows`, both caller libraries, the example `replace-form-rows`, and the benchmark on the generated form ([FMH-2.12](../validation/FMH-2.12.md)). LR-Q5, R1′ as H5's slice for a store with request atomicity and no snapshot semantics, is open.
- 2026-11-01, later: the maintainer kept the `replaceForm` node in every expected profile, had the opt-in's refusal against a declared false stated in the ADR-A123 addendum as its fourth decision, and set the order of what follows. The branch waits. The delta replace unit ([sketch](../sketches/persistence-delta-replace.md), DR-Q1 to DR-Q8) comes next, the studio's deployment declares the field in that unit's studio slice, and H5 is briefed after it, with R1′ as its slice (LR-Q5).
- 2026-11-02: `main` merged in, with the work board. H2.12 is FMH-2.12 on the board and its pack is FMH-2.12.md.
- 2026-11-04: the code-generation spike on `fml/isabelle-layers`, called H3.1 there, is homed on the formal-methods epic's board as FM-CG1, since this plan's H3 is the specification registry (plan work-board, WB-7).
- 2026-12-09: FMH-2.13 raised from TD-277 and picked up for its brief, on a branch cut from the eligibility-conformance unit's, which measured the read in ECC-1l. The slice is this unit's since the code is `tools/persistence`, and its row is here (STD-300). The brief settles the facts, measures a history with a fork and the append's own write, and puts the form to the maintainer. No production code changes before the answers.
- 2026-12-09, later: FMH-2.13 briefed in the [members read sketch](../sketches/persistence-members-read.md). A root's versions are one chain unless isolation is broken, and the append does nothing special at a fork. A read with the lost writer's version beside the chain was run by five forms on Oxigraph and rdflib, and only the form that compares positions is wrong there, from the fork to the next checkpoint. A read bounded by fixed-length paths stores nothing, needs no change to the append and stays at 0.012 s on Oxigraph at an interval of 16, and costs 0.13 s at 32 and 1.9 s at 64. The two derived forms were written by the append's own update, at 2 and 8.5 triples a version. Nothing checks a caller's checkpoint against the interval (TD-280). FMH-Q1 to FMH-Q8 wait for the maintainer, with leanings to the bounded read at the default interval. Jena and dotNetRDF were not run.
