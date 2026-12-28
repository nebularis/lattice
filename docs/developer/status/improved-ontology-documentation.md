<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Improved Ontology Documentation: Status

**Unit ID:** `improved-ontology-documentation` (absorbs `repository-catalogue`)
**Status:** built 2026-12-28. In progress. OD-0 accepted. OD-1, OD-RC1, OD-RC2, OD-2 and OD-3 done. OD-4 and OD-5 built autonomously and committed locally, not pushed.
**Last updated:** 2026-10-16
**Plan:** [improved-ontology-documentation.md](../plans/improved-ontology-documentation.md)
**Sketches:** [improved-ontology-documentation.md](../sketches/improved-ontology-documentation.md),
[repository-catalogue.md](../sketches/repository-catalogue.md), [literate-tools-in-other-projects.md](../sketches/literate-tools-in-other-projects.md)

## Current position

The plan was rewritten on 2026-10-16 after two days of design discussion. It now covers three things: one
README layout whose normative sections compile to Turtle and SHACL from a markdown grammar, the repository
catalogue with each module's entry in its README, and a sources discipline for user-facing documents built
on published ADRs. Decisions OD-D1 to OD-D24 and the answers to RC-Q1 to RC-Q8 are in the plan. No code or
ontology file has changed.

## Next action

1. The maintainer squash-merges the branch into `main`.
2. On `main`, the maintainer creates the tags `mise exec -- python tools/ontology_releases.py check` lists:
   `ontologies-v0.18.0` and the applied modules' ten.
3. The [release bundles sketch](../sketches/release-bundles.md) is discussed.

**Versions are consistent again.** Release 0.18.0 brought every substrate and standalone document to one number,
and the versioning check passes against `main`.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| OD-0 | ADRs, the AGENTS.md rule, the conventions document | verified 2026-10-17, committed, [Validation Pack](../validation/OD-0.md) |  |
| OD-RC1 | catalogue and reader | built 2026-10-17, tests pass, choices agreed 2026-10-18, [Validation Pack](../validation/OD-RC1.md) |  |
| OD-RC2 | consumers use the reader | verified 2026-10-18, and committed, [Validation Pack](../validation/OD-RC2.md) |  |
| OD-RC3 | roots, AGENTS.md table, bypass scan | verified 2026-10-19, after the `reaches` audit, committed locally, [Validation Pack](../validation/OD-RC3.md) |  |
| OD-1 | scanner and markers | verified 2026-10-17, choices agreed, [Validation Pack](../validation/OD-1.md) | the maintainer's merge |
| OD-2 | sections 1 to 3 | built 2026-10-18 autonomously 2026-10-18, committed locally (`8947e696`), [Validation Pack](../validation/OD-2.md) |  |
| OD-3 | section 6 to OWL | built 2026-10-18 autonomously 2026-10-18, committed locally, [Validation Pack](../validation/OD-3.md) |  |
| OD-4 | section 6 to SHACL | built 2026-10-18 autonomously 2026-10-18, committed locally, [Validation Pack](../validation/OD-4.md) | the maintainer's review of six decisions taken alone |
| OD-5 | generated regions | built 2026-10-18 autonomously 2026-10-18, committed locally, [Validation Pack](../validation/OD-5.md) | the maintainer's review of six decisions taken alone |
| OD-6 | Eligibility pilot | built 2026-10-20 autonomously 2026-10-18, committed locally, [Validation Pack](../validation/OD-6.md) | the maintainer's review of seven decisions, 32 definitions and two changed tests |
| OD-7 | Vocabulary | verified 2026-10-20, committed locally, [Validation Pack](../validation/OD-7.md) |  |
| OD-8 | Foundation migrated | briefed 2026-12-06 | MIG-Q4, the eligibility conformance unit's changes to Foundation, Quantification and Surface merged, and `main` paused |
| OD-9 | Party migrated, closing TD-16 | built 2026-12-28, building 2026-12-28, briefed 2026-12-06 |  |
| OD-10 | Quantification migrated | briefed 2026-12-06 | OD-8 |
| OD-11 | Wording migrated | built 2026-12-28, building 2026-12-28, briefed 2026-12-06 |  |
| OD-12 | Behaviour migrated | built 2026-12-28, building 2026-12-28, briefed 2026-12-06 |  |
| OD-13a | Instrument's first spec document migrated | briefed 2026-12-06 | ADR-A82 accepted or no longer cited |
| OD-13b | Instrument's second spec document migrated | briefed 2026-12-06 | OD-13a |
| OD-14 | Surface migrated | briefed 2026-12-06 | OD-13b |
| OD-15 | SPC migrated | briefed 2026-12-06 | OD-14, ADR-A62 accepted or no longer cited |
| OD-DOC1 | published decisions | verified 2026-10-19, committed locally, [Validation Pack](../validation/OD-DOC1.md) |  |
| OD-DOC2 | site sections | merged 2026-10-20, [Validation Pack](../validation/OD-DOC2.md) |  |
| OD-DOC3 | tutorial and Field Guide review | planned | OD-DOC2, `lattice-tutorial` merged |
| OD-DOC4 | the layer interactions record, with its register entries and STD-326 | built 2026-12-06, building 2026-12-06, [Validation Pack](../validation/OD-DOC4.md) | the maintainer's review of nine choices taken alone |
| OD-RC4 | downstream extension | built 2026-12-06, building 2026-12-06, [Validation Pack](../validation/OD-RC4.md) |  |
| OD-RC4a | the sketch and plan for the literate and versioning tools in a project that is not LATTICE, with the maintainer's decisions | built 2026-12-05 |  |
| OD-RC4b | a fixture project with its own catalogue, and a test that runs the tools over it from an exported tree | built 2026-12-05 |  |
| OD-RC4c | every authoring error the extractor finds reported as a message with the README's line, never a traceback (TD-277) | built 2026-12-06 | OD-RC4b |
| OD-RC4d | the licence and the link base read from the root's catalogue conventions (TD-275) | built 2026-12-06 | OD-RC4b, an addendum to ADR-A121 |
| OD-RC4e | the root passed through to the catalog and the release register, and no list of LATTICE's own defects (TD-276) | built 2026-12-06 | OD-RC4b |
| OD-RC4f | the debt rows closed, the guides and an index entry for a project that is not LATTICE | built 2026-12-06 | OD-RC4c, OD-RC4d, OD-RC4e |
| OD-RC4g | the version check reads the catalogue of the root it checks, never one loaded at import (TD-276) | built 2026-12-06 | OD-RC4e |
| OD-RC5 | package promotion | built 2026-12-06, building 2026-12-06, [Validation Pack](../validation/OD-RC5.md) |  |
| OD-RC6 | XML catalogue folded in | built 2026-12-06, building 2026-12-06, [Validation Pack](../validation/OD-RC6.md) |  |
| OD-ELC1 | composition operation | verified 2026-10-19, committed locally, [Validation Pack](../validation/OD-ELC1.md) |  |
| OD-MC1 | migration check labels | verified 2026-10-20, committed locally, [Validation Pack](../validation/OD-MC1.md) |  |
| OD-VER1 | one release for the substrate | verified 2026-10-20, committed locally, [Validation Pack](../validation/VER1.md) |  |
| OD-DOC2b | working documents out of published pages | built 2026-10-20 autonomously 2026-10-20, committed locally, [Validation Pack](../validation/OD-DOC2b.md) |  |
| OD-REL1 | first release, 0.18.0 | verified 2026-10-20, committed locally, [Validation Pack](../validation/OD-REL1.md) | the tags, on `main` after the merge |

## Open questions

- **BUN-Q1 to BUN-Q7**, in the [release bundles sketch](../sketches/release-bundles.md).

## Coordination with other units

| Unit | Relationship |
|---|---|
| `computable-contract-substrate` | C6 merged on 2026-10-04 without markers, so the Instrument README migrates here. Still planned and touching migrated READMEs: CCS-9b.3 and CCS-9b.4 (Eligibility), C8a, C9c and C9d (Instrument), C16c (Party). Whichever lands second adopts the other's format. HQ-6a.2, in flight, changes no README |
| `repository-catalogue` | Absorbed. Its sketch's questions are answered in this plan |
| TD-16 | Vocabulary reconciled in OD7. Foundation and Party wait for their part |
| TD-20 | Runs when convenient. A migrated README states each term once |
| TD-50 | Added by this unit: move the site assembly to a Pages workflow later |
| `lattice-tutorial` | On branch `tutorial/guide`. Its pages join the Tutorial section in OD-DOC2, its `<!-- source: ... -->` marker joins the conventions document, and OD-DOC3 reviews it against the Field Guide once it merges |
| `formal-methods-track-e` | The Formalisation section carries its `isabelle-spec` blocks. `check_formal_freshness.py` moves to the reader in OD-RC2 |

## Log

- 2026-11-12: OD-DOC4 added and planned on `docs/placement-vehicles-structure`, the layer interactions record, at the maintainer's request after a design discussion on Ledger, Behaviour and Surface had to rebuild the cross-layer narrative from eleven documents. STD-326 is in the register from today, and the brief keeps a list of inputs until the slice is built.
- 2026-10-14: branch `docs/literate-v2` and its worktree created from `main`. Sketch reviewed, first plan
  and this record written. Measured: prose, annotation and Turtle sizes per layer, and README-only commits
  since 2026-09-15 (36 of 84).
- 2026-10-15: the maintainer walked through the Vocabulary and Eligibility READMEs and proposed a fixed
  layout with section 6 compiled from a markdown grammar. Decisions on tracking, layout, generated views,
  OWL and SHACL, `output-file`, examples, Dublin Core, alignments and first regeneration. Measured: about
  2,700 axiom statements in the literate layers' spec and vocab files, of which 28 fall outside simple
  tables, and per layer the OWL cardinality restrictions against SHACL counts (76 OWL only, 176 SHACL only).
- 2026-10-15: an OWL-only escape for the 76, markers reduced to exclude, hide and `output-file`, extra
  annotations as labels, contributors by IRI with no legal name without permission, and section 3 as the
  module's catalogue entry, with the catalogue built in the same tranche.
- 2026-10-16: Manchester syntax for class expressions, after finding eight expressions beyond simple
  restrictions, one of which SPC's own comment already writes in Manchester syntax. RC-Q1 option C and
  RC-Q2 TOML.
- 2026-10-16: RC-Q3 (C), RC-Q4 (A), RC-Q5 (C, per-worktree `.venv`, pinnable downstream), RC-Q6 and RC-Q7
  (yes), RC-Q8 (`repository-catalogue.md`). Plain text with tag links, sorted output, sections by title with
  a numeral warning, "None." for empty subsections, Canonicalisation and Formalisation as optional normative
  sections, Release Notes mandatory, no top-level sections of a layer's own. The sources rule for
  user-facing documents and a published decisions ADR added, with slices OD-DOC1 and OD-DOC2, and OD-RC6 to fold in
  the XML catalogue. CCS C6 found already merged (2026-10-04), so Instrument migrates here. Plan rewritten.
- 2026-10-16: OD-Q14 answered (a), recorded as OD-D25. For OD-Q15 the site was surveyed: GitHub Pages
  builds all of `docs/` with no workflow, so the 111 ADR files and 334 developer documents are live as
  unstyled pages with no title, beside eight styled entry pages. The branch `tutorial/guide` (unit
  `lattice-tutorial`, TUT-0 to TUT-4) adds a tutorial page with chapters as includes and an excerpt check
  using `<!-- source: ... -->` comments.
- 2026-10-16: OD-Q16 answered: release notes checked, not extracted (OD-D26), no slice references in notes,
  and fixed section numbers with "Not applicable." for an absent optional section (OD-D27).
- 2026-10-16: OD-Q15 answered: durable developer guidance may be linked (OD-D28), site sections declared in the
  root catalogue and copied into `docs/` (OD-D29, with TD-50 for a Pages workflow later), declared sections only
  with a Contributing section (OD-D30), and the section list with a tutorial and Field Guide review after the
  tutorial merges (OD-D31, OD-DOC3). Every design question is answered.
- 2026-10-16: OD-D28 amended at the maintainer's request: the sources check reads HTML comments and hidden
  blocks too. The one comment on any branch that cites a working document, the tutorial spine's authoring note,
  is repointed in DOC2.
- 2026-10-16: OD-0 authored. ADR-A121, ADR-A126 and ADR-A127 drafted as Proposed and listed in the catalogue
  (numbers checked free on every local and remote branch), the AGENTS.md rule of OD-D21 and OD-D28 added, and
  `docs/architecture/literate-specifications.md` started. Six drafting choices are listed in the Validation
  Pack for the maintainer. Links and the boundaries search checked while drafting. `build:agent-guidance`
  not yet run.
- 2026-10-17: the maintainer agreed the six drafting choices and accepted ADR-A121, ADR-A126 and ADR-A127,
  and committed OD0. Their Status lines and the catalogue rows now say Accepted, 2026-10-17. ADR-A120 and
  ADR-A01 gained their addenda, the catalogue's convention lists the Published status, and the AGENTS.md rule
  no longer marks ADR-A127 Proposed. The Copilot copy needs `build:agent-guidance` again.
- 2026-10-17: OD-1 authored, not yet run. A scan of all 22 module READMEs first showed no nested tagged
  fence, no tagged fence inside a comment and no marker-like comment, so the new scanner leaves every
  extraction unchanged (OD1-T1 tests it). `tools/test_literate_extract.py`, which no task ran, joins
  `check:ontology-catalog`. Three implementation choices are listed in the Validation Pack.
- 2026-10-17: the maintainer ran OD-1's tests, which pass, and agreed its three implementation choices. No
  adversarial probe was run at the gate. OD-RC1 started.
- 2026-10-17: OD-RC1 authored, not yet run. `repository-catalogue.md` at the root lists 19 modules, each README
  holds its entry, and `tools/lattice_repo_catalogue.py` reads and checks them (`check:catalogue`, in
  `check`). The extraction contracts were taken from what each README generates, by the extractor's
  `plan()` in memory, and the substrate imports from `import_guard.ALLOWED`, and tests hold both. Eight
  implementation choices and two deviations are in the Validation Pack.
- 2026-10-17: the maintainer committed OD-RC1 (`be612df5`). Its results and choices are not yet recorded.
- 2026-10-17: OD-RC2 authored, not yet run. The extractor reads shape targets from the catalogue and `--shapes`
  is removed. The import guard, the versioning check and the freshness check read their constants from it.
  Every extractor command for people or CI drops `--shapes` and goes through `mise exec`, CI's two Surface
  steps included. RC1-T4 now compares the catalogue with ADR-A01's order written out in the test.
- 2026-10-18: the maintainer merged `main` into the branch (`74989f04`, with `mise.toml` taking main's
  `check:ontology-catalog` plus our two test modules) and ran OD-RC2's checks: the import guard, versioning,
  freshness and catalogue checks pass, and `check:ontology-catalog` passes with 974 tests and 7 skips (the
  reasoning tests without their jar). OD-RC1's tests pass in the same run.
- 2026-10-18: RC1-C1 to RC1-C8 and RC2-C2 agreed as implemented, RC2-C1 changed to option (c): the extractor
  finds the catalogue above its README, from any working directory. Implemented with RC2-T7. On RC1-C5, a
  migrated README holds its entry in section 3, which OD-2's layout check will enforce. RC2-C2's move to
  option (b), every extraction checked against its entry, is planned in RC4.
- 2026-10-18: the maintainer committed and pushed OD-RC2, and asked for OD-2 and OD-3 to be built without stopping
  for decisions, with local commits only. OD-2 built: `tools/literate_grammar.py` compiles sections 1 and 2 of
  a README in the layout into each document's opening, and the layout check requires the catalogue entry in
  section 3. Eight decisions taken alone are listed in its Validation Pack. Its tests, the catalogue tests,
  the per-layer extraction tests and the freshness check were run and pass.
- 2026-10-18: OD-3 built: the Manchester parser and the section 6 compiler in `tools/literate_grammar.py`. Ten
  decisions taken alone are listed in its Validation Pack. The grammar states two of SPC's axioms exactly as
  SPC's file does (OD3-T7). Its tests, the extractor and catalogue tests, the per-layer extraction tests, and
  the freshness and catalogue checks were run and pass. Committed locally, not pushed.
- 2026-10-18: the maintainer answered OD-2's and OD-3's decisions. All agreed but OD-2's decision 5, changed to
  order a document's blocks by their text and refuse prefixes in a migrated README's blocks (OD2-Q5, option
  b), with a later move to a version check on graph content (TD-51). Multilingual support recorded as PDD-10,
  and OD-3's unsupported forms in the plan's unplanned backlog. The maintainer ran every test suite and
  all pass. The change and its tests (OD2-T10, OD2-T11) pass and are committed locally.
- 2026-10-18: the maintainer agreed OD-4's four leanings and asked for OD-4 and OD-5 to be built autonomously,
  with local commits. OD-4 built: restriction rows checked in SHACL become `shapes/structural.ttl`, generated
  whole, and rows for one property and message share a property shape. The grammar states Eligibility's
  `EligibilityDecisionShape` exactly as its file does (OD4-T7). Six decisions taken alone are listed in its
  Validation Pack. Its tests and the neighbouring suites pass.
- 2026-10-18: OD-5 built: the Axiom Index and the Overview's class diagram are generated from the compiled
  section 6 into required regions of the README, rewritten by extraction and reported as drift by `--check`.
  The generated diagram renders under mermaid 10.9.1. Six decisions taken alone are listed in its Validation
  Pack. Its tests and the neighbouring suites pass. Committed locally, not pushed.
- 2026-10-18: OD-4's decisions 2 to 6 and OD-5's decisions 1 and 3 to 6 agreed. OD-4's decision 1 (merging rows
  into one property shape) and OD-5's decision 2 (the README as an output) agreed after explanation. Every OD-4
  and OD-5 decision is settled.
- 2026-10-18: the planning round answered (OD-D32 to OD-D40): merge before the pilot and continue on this branch,
  a reusable migration check, enumeration in the grammar for OWL enumerated classes and SHACL `sh:in`, individuals
  with extra statements whole in 6.6 blocks, the maintainer named as creator with permission for the display name,
  unpublished ADRs hidden by a Jekyll default, the first publication pass limited to what Eligibility cites, a
  Described in field, and AGENTS.md's table generated with its columns unchanged. TD-52 (ADR metadata as a table)
  and TD-53 (most of `docs/` unpublished by default, for a website sketch) added. Briefs for OD-6, OD-DOC1 and OD-RC3
  written into the plan.
- 2026-10-18: RC3-Q2 answered (b), recorded as OD-D41: the bypass scan's exceptions in a file beside the reader,
  with one technical debt row giving their count. Every planning question is answered.
- 2026-10-18: OD-6 started. Enumeration in the grammar and the migration check written, with their tests, which
  pass. Two findings stopped the migration for a decision: 32 of Eligibility's 52 terms have no definition, and
  any migration changes a layer's graphs (Dublin Core in the header), so each needs a version that cascades
  through 11 documents in 5 modules. Answered: definitions are drafted and reviewed (OD-D42), and versions are
  left inconsistent on this branch until one release slice, OD-REL1, bumps and re-pins everything before the merge
  (OD-D43). The maintainer asked for a sketch on changing how imports pin, and authorised OD-6 to continue
  autonomously with local commits.
- 2026-10-18: OD-6 finished. Eligibility's README is in the layout, and the migration check against `dab1c790`
  passes with 40 reconciled differences, the 32 drafted definitions and each document's Dublin Core. No axiom
  or shape changed. `check_formal_freshness.py` now reads only the Isabelle blocks, and OD1-T1 and RC1-T3 were
  adjusted for a migrated README. Two gaps found and left as the README's open issues: L1 to L8 name no
  register, and 14 individuals have no definition.

- 2026-10-18: OD-6 reviewed. The definitions agreed with three changes, applied and reconciled. L1 to L8's
  register goes to OD-REL. OD6-Q7 opened on renaming `elg:CompatibilityOperation`.
- 2026-10-19: OD6-Q7 answered. `elg:CompatibilityOperation` becomes `elg:CompositionOperation`, declared on
  admission profiles only (OD-D44), and `elg:DimensionConsistent` is retired with `elg:E6` (OD-D45). Slice ELC
  briefed, to land before OD-REL.
- 2026-10-19: ELC-Q1 and Q2, DOC1-Q4 to Q7 and RC3-Q3 to Q5 answered (OD-D46 to OD-D53). The maintainer
  authorised ELC, OD-DOC1 and OD-RC3 to be built autonomously, committed locally and not pushed.
- 2026-10-19: ELC built. `elg:CompositionOperation` on profiles only, `elg:DimensionConsistent` and `elg:E6`
  removed, 42 graphs rewritten and checked graph to graph, and Instrument's warranty carve-back typed as the
  profile it is. The migration check now escapes line breaks, and TD-55 records its whole-file blank node
  labels. OD-RC3 runs in a separate worktree.
- 2026-10-19: OD-DOC1 built. The published decisions list and the sources check run in `mise run check`, the
  twelve ADRs Eligibility cites are published under the maintainer's advance approval (OD-D50), and the site
  shows only those. The local site build showed Jekyll's `published: false` default hides nothing, so the site
  excludes ADRs and includes each published one by name.
- 2026-10-19: OD-RC3 built in a separate worktree and cherry-picked onto this branch, without the main checkout's own
  commit it was cut from. Its bypass scan found OD-DOC1's new list tool building `docs/` paths, which now asks the
  reader for the architecture area instead. ADR-A121's addendum keeps its slice reference in Provenance.

- 2026-10-19: ELC, OD-DOC1 and OD-RC3 approved. OD-RC3's `reaches` audited and now checked by RC3-T17. Two entries
  corrected, and TD-56 records SPC's pipeline script writing into a missing directory.
- 2026-10-19: next slices proposed (OD-MC1, OD-7, OD-DOC2, OD-REL1). NX-Q1 answered (a), the branch is cut after OD-REL.
  The import pinning checks were run, and the maintainer asked to rethink versioning first. The
  [release model sketch](../sketches/ontology-release-model.md) proposes one release for every ontology,
  REL-Q1 to REL-Q6 open.
- 2026-10-19: REL-Q1 to REL-Q6 and NX-Q3 to NX-Q5 answered (OD-D54 to OD-D62). One release for the substrate,
  starting at 0.18.0, with the data class of every change in its notes. Briefs written for OD-MC1, OD-7, VER1, OD-DOC2
  and OD-REL. The check REL-Q2 asked for found three standalone modules depending on the substrate (REL-Q2a). The
  release bundles sketch opened BUN-Q1 to BUN-Q7.
- 2026-10-19: REL-Q2a answered (a), OD-D63. The maintainer authorised the slices to run autonomously.
- 2026-10-19: OD-MC1 built. Blank nodes are labelled by their subtree, ELC's reconciliations shrink from 126 to 102,
  and TD-55 is closed. OD-DOC2 runs in its own worktree, `docs/literate-v2-doc2`.
- 2026-10-19: OD-7 built. Vocabulary's README is the source of its spec and three shape files, the same graphs
  but for four Dublin Core triples, and its part of TD-16 is closed.
- 2026-10-19: VER1 built. ADR-A129 Proposed, the release number in the catalogue, the versioning check and register
  by release, and `release:prepare`. `Executable.ttl` imports Eligibility. `.build/site` untracked, committed by
  mistake with DOC1.
- 2026-10-19: OD-DOC2 built by a Sonnet sub-agent in its own worktree and merged. Site sections declared in the
  catalogue, working documents off the site, which shrinks from 836 files to 96. Stray notes in `docs/` left for
  the maintainer.
- 2026-10-20: OD-REL1 built. Release 0.18.0 made with `release:prepare`, L1 to L8 given their register, the applied
  modules bumped in two rounds, release notes with each change's data class, and tests reading the release
  number. The full sweep passes, all 15 checks.
- 2026-10-20: OD-MC1, OD-7, VER1, OD-DOC2 and OD-REL1 approved, and ADR-A129 accepted. OD-DOC2's decision 5 stands on condition
  that TD-60's cleaning happens before the merge.
- 2026-10-20: OD-DOC2b built, the stray notes moved or retired as the maintainer decided, and ADR-A129 published,
  so the 0.18.0 release notes cite it. The full sweep passes all 17 checks.
- 2026-10-20: `docs/GOVERNANCE.md` and `docs/validation-and-test-plan.md` retired at the maintainer's decision. The
  order of authority moves to the ontology architecture's §2, and every link is repointed. The branch is ready for
  the maintainer's squash merge into `main`, after which the maintainer creates the release tags.
- 2026-12-05: OD-RC4a picked up on `claude/literate-tools-for-projects`. The maintainer placed the work closing TD-275 to TD-277 in this unit, as slices OD-RC4a to OD-RC4f beside OD-RC4, whose qualified names and `extends` chain they leave alone.
- 2026-12-05: OD-RC4a built, the sketch and the briefs read by the maintainer, who asked for OD-RC4b. OD-RC4b picked up.
- 2026-12-05: OD-RC4b authored, the fixture project under `test/literate-outside-checkout/project/`, the suite and the task `check:literate-outside-checkout`, with its [Validation Pack](../validation/OD-RC4b.md). Not yet run.
- 2026-12-05: OD-RC4b built. The maintainer ran `mise run check:literate-outside-checkout` on `5477421e` and it passed. OD-RC4c picked up.
- 2026-12-05: OD-RC4c authored, every author's mistake the extractor refuses is an `AuthoringError` that `main()` prints as one line with the README's path and the line of the block that caused it, and a section 2 version mismatch names its row, with its [Validation Pack](../validation/OD-RC4c.md). Not yet run.
- 2026-12-06: OD-RC4c built. The maintainer ran `mise run check:literate-outside-checkout` on `2cb34c38`, 6 passed and 4 xfailed, and `mise run check:ontology-catalog`, 1252 passed, 79 skipped and 1 failed. The failure was `test_rc3_t16`, on `main` since DN-0k listed a fourteenth exception of the bypass scan and left the test's count at 13. The entry stands, as the Jena kit's does, TD-54 now says fourteen, and the test no longer repeats a count the scan already checks. Not rerun since.
- 2026-12-06: OD-RC4d picked up. OD-RC5's brief gained the three installed packages on the bypass scan's list.
- 2026-12-06: OD-RC4d authored, the licences and the link template stated under `[conventions]` in the root's catalogue and read by the extractor, the grammar, the catalog and the release register, the tag rule written once in the reader, and the ADR-A121 addendum proposed, with its [Validation Pack](../validation/OD-RC4d.md). Not yet run.
- 2026-12-06: OD-RC4e picked up, with OD-RC4d authored and waiting on its runs.
- 2026-12-06: OD-RC4e authored, `ontology_catalog.py` and `ontology_releases.py` take their root from the catalogue reader and `extract_bumped.py` passes its root to both, the release register's path and address stated under `[conventions.register]` in the root's catalogue, the two MORK examples import the Mork ontology IRI and `KNOWN_DEFECTS` is gone, and TD-278 records the register's header. The proofs and reference roots wait on the maintainer, since the catalogue names neither. With its [Validation Pack](../validation/OD-RC4e.md). Not yet run.
- 2026-12-06: OD-RC4e stays building on one open question for the maintainer. The catalogue has no entry that names `tools/proofs` or `tools/reference`, so `extract_bumped.py` still passes both to a README with an `isabelle-spec` block. The options are a conventions table naming the two directories, the reference root inferred from a `reference/<module>` tool package, a root entry with no row, or no change. The table `[conventions.register]` and its keys are also new and wait on the maintainer with the addendum. TD-278 is taken on another branch too, so one of the two rows is renumbered at the merge.
- 2026-12-06: OD-RC4f picked up for what does not wait on OD-RC4d's and OD-RC4e's runs, the guides, the index entry and TD-277.
- 2026-12-06: OD-RC4f authored in part, the developer guide's section for a project that is not LATTICE, a pointer in the getting-started guide, CAP-111, and TD-277 removed as OD-RC4c closed it, with its [Validation Pack](../validation/OD-RC4f.md). Not yet run. TD-275 and TD-276 stay until OD-RC4d's and OD-RC4e's suites pass and the maintainer answers OD-RC4e's question, and the sketch's answers are promoted then.
- 2026-12-06: OD-RC4g added and picked up at the maintainer's word. `ontology_version_check.py` loads the catalogue at import from the working directory, so a project's files are judged by whichever catalogue sits above the directory a tool was run from, and a writer run with `--root` from a directory with no catalogue above it ends in a traceback.
- 2026-12-06: OD-RC4g authored, `ontology_version_check.py` reads no catalogue at import and takes the versioned and artefact directories from the catalogue of the root it checks, with the README layout's directories where a root states none, with its [Validation Pack](../validation/OD-RC4g.md). Not yet run. The catalogue reader keeps a loaded catalogue while the files it read are unchanged, so the per-file read costs a few stats.
- 2026-12-06: the maintainer accepted the 2026-12-06 addendum of ADR-A121, answered OD-RC4e's open question with a `[conventions.formal]` table naming the proofs and reference roots, kept the README layout's directories as the default for a root that states none, and ratified STD-348's reworded problem shape. The table is built, the extractor reads it when no flag is given, `extract_bumped.py`, the literate hook and `check_formal_freshness.py` write neither path, and `check_formal_freshness.py` left the bypass list, which holds 12 (TD-54). Not yet run as suites.
- 2026-12-06: the maintainer ran the suites of OD-RC4d to OD-RC4g and all passed, so the four slices are built. TD-275 and TD-276 are removed, the first closed by the licences and link template of OD-RC4d and the convention the developer guide states, the second by OD-RC4e and OD-RC4g. The answers RC4-Q1 to RC4-Q4 of the sketch name ADR-A121, whose addendum holds them. TD-278, the release register's header, stays open.
- 2026-12-06: the maintainer asked for the unit's remaining slices to be built autonomously, stopping only for a design decision that is in real doubt. OD-RC5 picked up first, since it needs nothing of OD-RC4's `extends` chain, so its board row no longer waits on OD-RC4. Each decision taken alone is listed in its slice's Validation Pack for the maintainer's review.
- 2026-12-06: OD-RC5 built and run. The reader is the package `lattice-repo-catalogue` under `packages/`, the module under `tools/` runs its source from its own tree, and the Jena kit, the dotNetRDF kit and the transform engines depend on it and left the bypass scan's list, which now holds nine files (TD-54). The plan's three questions were answered alone and are listed in the [Validation Pack](../validation/OD-RC5.md) for the maintainer's review. RC3-T17 now sees a root asked for by name, and four packages' entries gained the reaches it found.
- 2026-12-06: OD-RC4 picked up, the `extends` table and qualified names of ADR-A121 decision 7, and the extractor holding a README's generated files to its catalogue entry (RC2-C2 option b).
- 2026-12-06: OD-RC4 built and run. `[catalogue.extends]` names the directory of each catalogue a project extends, a qualified name such as `lattice:instrument` is answered as a module with paths into that tree, and the extended catalogue is read only when asked for. The extractor refuses a README whose generated spec, vocabulary and shape files differ from its entry (RC2-C2 option b), and all 22 of LATTICE's modules pass it. Tried against a copy of Open CBAA's layout in a scratch directory. The second 2026-12-06 addendum of ADR-A121 is Proposed, and its six choices are in the [Validation Pack](../validation/OD-RC4.md).
- 2026-12-06: the autonomous run stopped after OD-RC5 and OD-RC4. OD-RC6 was not built, since it has no brief and needs a decision that supersedes parts of ADR-A88, and its three questions, RC6-Q1 to RC6-Q3, are in the plan. OD-DOC3 waits on `lattice-tutorial`, which is still building. OD-8 onward belongs on later branches (OD-D61), and OD-DOC4 was left for a branch of its own, since neither is part of the work this branch carries to `main`.
- 2026-12-06: the maintainer answered RC6-Q1 (a), RC6-Q2 (b) with (c) on request, and RC6-Q3 (a). OD-RC6 picked up.
- 2026-12-06: OD-RC6 built and run. The XML catalog's generator takes the listed modules, the outside ontologies (`[conventions.external-ontologies]`) and the extended catalogues from the repository catalogue, sends an extended catalogue's ontologies to their release tags, or chains to its tree with `next-catalog`, and fails on an ontology document in no listed module. LATTICE's catalog did not change. `bump_version.py` and `ontology_release.py` no longer name LATTICE's register path or a tool path under the root. ADR-A159 is Proposed, and its decision 2 and four other choices are in the [Validation Pack](../validation/OD-RC6.md).
- 2026-12-06: the maintainer accepted ADR-A159 and the second 2026-12-06 addendum to ADR-A121, with the choices taken alone in OD-RC4, OD-RC5 and OD-RC6. The maintainer's run of each Validation Pack is still due.
- 2026-12-06: the checks due before the branch's merge were run. `mise run hooks:merge` passed its 13 checks. `mise run check` passed every task but `check:tutorial-snippets` and `check:portability`, which fail the same way on `main` at `e1828ad9` and are recorded as TD-280 and under TD-154. With the Jena, dotNetRDF and transform kits built, `check:testing-jena` (14 passed), `check:testing-dotnetrdf` (15 passed), `check:mork-transforms` (8 passed), `check:literate-outside-checkout` (13 passed) and every task of `check:conformance` passed, `check:persistence-conformance` with 6206 passed, 40 skipped and 120 expected failures on the four engines.
- 2026-12-06: OD-8 to OD-15, the remaining migrations, briefed in the plan with the layers measured and four questions, MIG-Q1 to MIG-Q4. The row that read OD-8 onward is now one row a slice.
- 2026-12-06: OD-DOC4 picked up at the maintainer's word, on this branch, the ledger's design being settled enough to document.
- 2026-12-06: OD-DOC4 built and run. `docs/architecture/layer-interactions.md` holds eight sections on how the layers work together, MEC-122 to MEC-128 point at sections 1 to 7, seven older entries moved their pointers from a sketch to it, and a test holds its import table to the catalogue. Section 8 names no slice, since the record is a site page, and six of its ten rows have no slice on any board.
- 2026-12-06: `vyvid.toml` and CAP-09 name the catalogue reader at its package path, and the maintainer trusted the project again. `check:ontology-catalog` passed with the layer interactions check in it, 1401 passed.
- 2026-12-07: TD-281 removed and TD-280 cut down, after reading every branch. The portability failures are TD-154's, and the calls and both tutorial excerpts are already corrected on branches not yet merged, so no branch is cut for them.
- 2026-12-07: MIG-Q1 to MIG-Q3 answered and recorded in the plan. One branch and one release with `main` paused, the more mature of a README and its file wins, and a superseded citation moves to its successor. Every branch was read for ontology changes `main` lacks, and one unmerged unit changes Foundation, Quantification and Surface, so OD-8 waits on its merge.
- 2026-12-28: MIG-Q4 answered, autonomous. The maintainer accepted the eligibility conformance decision, to be recorded where that decision lives, and asked for one release for its terms and the migrations. Party, Wording and Behaviour go first and together, which amends OD-D61's order.
- 2026-12-28: OD-9, OD-11 and OD-12 picked up together on this branch.
- 2026-12-28: OD-9 built. Party's README is in the layout and is the source of its spec and vocabulary documents, the graphs are the same as before but for nine listed differences, and a second developer read the slice's choices before the handoff. Waiting on the maintainer's reading of [its Validation Pack](../validation/OD-9.md), for one utility literal changed, a rebuilt 0.8.0 release note whose migration path is inferred, and eleven terms whose paragraph and literal are worded differently.
- 2026-12-28: OD-11 built. Wording's README is in the layout, its four files extract from it, and the graphs are the same as before but for the document metadata and three literals that lost a stale or working reference. A second developer read the slice's choices before the handoff. Waiting on the maintainer's reading of [its Validation Pack](../validation/OD-11.md), chiefly the choice to keep every shape hand-written, and on the publication pass for the five Accepted decisions it cites.
- 2026-12-28: OD-12 built. Behaviour's README is in the layout and its six files extract from it. The graphs differ from before by 90 listed lines, all annotation text and document metadata, of which 45 are definitions written for terms that had none, read and in thirteen cases corrected by a second developer. `projection/party.ttl` lost the range of `bhv:forSubject`, which the spec dropped on 2026-10-01. Waiting on the maintainer's reading of [its Validation Pack](../validation/OD-12.md), on PDD-28 and TD-284, and on the publication pass for the nine Accepted decisions it cites. TD-283 records a defect the review found that the slice does not fix.
- 2026-12-28: the eleven Accepted decisions Wording and Behaviour cite are prepared for publication, with no status changed, and read by a second developer for any change of substance. ADR-A09, ADR-A10, ADR-A11, ADR-A106, ADR-A113 and ADR-A115 are ready for the maintainer to publish. ADR-A112, ADR-A120 and ADR-A-C2 each carry a Proposed addendum the maintainer decides first. ADR-A01 is held on ADR-A130 and ADR-A104 on ADR-A109, each a Proposed decision it cites, and ADR-A104 also carries two Proposed addenda and now states laws I1 to I18 from the text it adopted. `check:published-decisions` fails for the two layers until these are published.
