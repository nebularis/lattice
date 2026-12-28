<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Plan: Literate specifications, the repository catalogue, and published documentation

**Unit ID:** `improved-ontology-documentation` (slice prefixes `OD`, `RC` and `DOC`, questions `OD-Qn`)
**Prefix:** OD
**Status:** Planned, rewritten 2026-10-16 after the design discussion of 2026-10-15 and 2026-10-16. Not
started. Every design question is answered.
**Sketches:** [improved-ontology-documentation.md](../sketches/improved-ontology-documentation.md),
[repository-catalogue.md](../sketches/repository-catalogue.md), which this unit absorbs
**Status record:** [improved-ontology-documentation.md](../status/improved-ontology-documentation.md)
**ADRs to draft as Proposed (OD-0):** A121 *Repository catalogue*, A126 *Literate specification layout and
grammar* (with an addendum to ADR-A120), A127 *Published architecture decisions*. A121 is the number the
catalogue sketch reserved. Every number is re-checked against the
[catalogue](../../architecture/decisions/README.md) before filing. The last slice needs a further ADR that
supersedes part of ADR-A88.
**Constraints kept:** ADR-A86 and the versioning policy are unchanged (generated Turtle stays tracked and
versioned). Examples stay hand-written and committed first (ADR-A-C2).

## What we are building

1. **One layout for every module README**, whose normative sections are compiled to Turtle and SHACL from a
   markdown grammar, so a term's axioms are written once. `turtle-spec` blocks remain only for what the grammar
   cannot say.
2. **The repository catalogue**, with each module's entry in its own README (section 3) and one root file for
   the rest, read by one module that every tool uses.
3. **A sources discipline for user-facing documentation, and a site built from declared sections.**
   READMEs, generated Turtle and user guides never refer to working documents, and cite only published ADRs.

## Decisions

Decided by the maintainer on 2026-10-15 and 2026-10-16. The status record's log holds the history.

| # | Decision |
|---|---|
| OD-D1 | Generated Turtle stays tracked in git. Untracking it is dropped |
| OD-D2 | Every module README takes the layout below. A normative section binds, and where it disagrees with a non-normative one, it wins. Overview and Detailed Design never introduce an axiom. A layer adds no top-level section of its own. Non-normative material goes into a subsection of Detailed Design or Open Issues |
| OD-D3 | Section 6 entries are the only source of a term's axioms. The Axiom Index and the Overview's class diagram are generated into the README and kept current by `--check` |
| OD-D4 | A restriction row states where it is asserted: OWL and SHACL (the default), OWL only, or SHACL only |
| OD-D5 | One name, `output-file`, in two forms: the `# @output-file` line of a fenced block (ADR-A120) and a JSON key in an HTML comment |
| OD-D6 | Examples stay hand-written files and never move into READMEs |
| OD-D7 | Dublin Core terms are declared locally as annotation properties with the `dct:` prefix, as MORK does, never imported. Section 1 becomes the ontology's `dct:description` |
| OD-D8 | Alignments hold normative axioms. They move into section 6 before the rest becomes Dependencies |
| OD-D9 | Each layer's first regeneration is one PATCH bump and release, checked by graph isomorphism against the current Turtle except for recorded reconciliations |
| OD-D10 | The 76 restrictions asserted in OWL with no shape today migrate as OWL only. No shape is added by migration |
| OD-D11 | HTML comment markers do four things: exclude text, hide a fenced block, set `output-file` for a region, and mark a region the extractor generates |
| OD-D12 | An extra annotation is a further labelled paragraph, for example `**Scope note.**` for `skos:scopeNote` |
| OD-D13 | Creators and contributors are identified by IRI, an ORCID iD where the person has one, their GitHub profile otherwise. No legal name appears in the repository or a generated artefact without that person's express permission. The table sits in section 2 |
| OD-D14 | Section 3 carries the module's catalogue entry (RC-Q1 option C). Modules that are not literate get one too, and should become literate in the mid to long term |
| OD-D15 | Every class expression is OWL Manchester syntax with CURIEs. SHACL is generated only for a restriction row's flat forms. A nested expression must be marked OWL only |
| OD-D16 | Literals use Turtle's forms. `rdfs:label` comes only from a `**Label.**` line |
| OD-D17 | Extracted markdown becomes plain text. Links become their text and an absolute URL at the release tag derived from the section 2 version |
| OD-D18 | Generated Turtle is sorted by subject, then by a fixed predicate order |
| OD-D19 | Sections are found by title. A numeral that differs from the layout is a warning, printed in yellow. An empty subsection keeps its heading and says "None." |
| OD-D20 | The shared conventions live in `docs/architecture/literate-specifications.md`, which every README's section 3 and the tool documents link to |
| OD-D21 | User-facing documents (READMEs, generated Turtle, user guides) never refer to developer documents (sketches, plans, status records, review requests, Validation Packs) and cite only published ADRs. An agent rule in AGENTS.md and ADR-A127 state it |
| OD-D22 | Narrative sections draw on published ADRs, the architecture documents and the layers' own docs. Content moves, and the old place keeps a link |
| OD-D23 | Migration order: Eligibility (the pilot), Vocabulary (with its TD-16 reconciliation), Quantification, Surface, Behaviour, Wording, then Foundation and Party after their part of TD-16. TD-20 runs when convenient, since a migrated README states each term once |
| RC-Q1, Q2 | Option C, TOML read with `tomllib` |
| RC-Q3 | Option C: locations, structural facts (extraction contracts, versioned roles) and the layer import order, flexible enough for any mix of imports in an applied ontology |
| RC-Q4 | Option A: roles and directories, with named extras |
| RC-Q5 | Option C: a module in `tools/` now, promoted to a package later. It works inside each worktree's own `.venv`, and the promoted package can be pinned to different versions on different branches of a downstream project |
| RC-Q6 | AGENTS.md's "Where things are" table is generated from the root file |
| RC-Q7 | Downstream projects can extend the catalogue |
| RC-Q8 | `repository-catalogue.md` at the root, fence tag `` ```toml repository-catalogue ``, package `lattice-repo-catalogue` (module `lattice_repo_catalogue`). The documentation keeps it distinct from ADR-A88's XML catalogue, which a last slice may fold into it |
| OD-D24 | Two ADRs for layout and catalogue (A126, A121), and a third for published decisions (A127) |
| OD-D25 | A published ADR keeps its developer references only in a closing "Provenance" section, which the sources check ignores. Every other published artefact carries none (OD-Q14) |
| OD-D26 | Release Notes are checked, not extracted. Every version named in section 2, and every released version, has an entry. Notes say what changed and cite only published ADRs, never a slice. Existing notes are rewritten as each layer migrates (OD-Q16) |
| OD-D27 | Section numbers are fixed. An absent optional section keeps its heading and says "Not applicable.", as an empty subsection says "None." (OD-Q16) |
| OD-D28 | Durable developer guidance (for example `getting-started.md`, `formal-methods-lifecycle.md`) may be linked from user-facing documents. It stays under `docs/developer/`, where a reader of the repository looks for it. The sources rule of OD-D21 forbids working documents only. Its check reads every line of a user-facing document, HTML comments and hidden blocks included, since a reader of the file on GitHub sees them and a hidden block's Turtle reaches a generated file |
| OD-D29 | The root catalogue declares the site's sections, each with a title, a page, a layout, an order and its sources. A `mise` task copies sources from outside `docs/` into `docs/_includes/<section>/`, tracked and checked (OD-Q15a option A). Moving to a Pages workflow later is TD-50 |
| OD-D30 | The site publishes declared sections only. Working documents are excluded in `_config.yml`, Proposed ADRs carry `published: false` until A127 publishes them, and durable developer guidance forms a Contributing section (OD-Q15b option c) |
| OD-D31 | Sections: Home, Tutorial, Field Guide, Theory, Layer specifications, Architecture, Decisions, Operations, Glossary, Contributing. Every page in a section takes its layout through Jekyll `defaults`. Once the tutorial merges, it is reviewed against the Field Guide, which may become an operations guide (setting up services and databases, using the design-time and runtime tools) while the tutorial explains what everything is (OD-DOC3) |
| OD-D32 | This branch is merged into `main` before the pilot, and work continues on it once it sits on `main`'s commit (B-Q1) |
| OD-D33 | A reusable task proves a migration leaves each generated file the same graph as at a git ref (OD6-Q1) |
| OD-D34 | Enumeration, Manchester's `{ a, b }`, joins the grammar. In OWL it is an enumerated class (`[ a owl:Class ; owl:oneOf ( a b ) ]`, for example in `**Equivalent to.**`) or, for literals, an enumerated data range. In SHACL, `only { a, b }` maps to `sh:in`. Eligibility's two `sh:in` shapes migrate as rows checked in SHACL only, so no OWL axiom is added (OD6-Q2) |
| OD-D35 | An individual needing more than the 6.4 table's columns is written whole in a section 6.6 `turtle-vocab` block (OD6-Q3) |
| OD-D36 | Eligibility's creators and contributors table names the maintainer's GitHub profile, `https://github.com/hyperthunk`, with the display name "T. R. Watson", given with the maintainer's express permission on 2026-10-18. The display name stays in the README and is never written to a generated file (OD6-Q4) |
| OD-D37 | Unpublished ADRs are hidden from the site by a Jekyll `defaults` entry setting `published: false` for the decisions directory, and each published ADR says `published: true`. Most directories of `docs/` should be unpublished unless the site uses them, recorded as technical debt for a website sketch (DOC1-Q1) |
| OD-D38 | OD-DOC1 prepares and publishes only the ADRs the migrated Eligibility README cites. The rest are published as each layer migrates (DOC1-Q2) |
| OD-D39 | A published ADR names the architecture documents that describe it in a `**Described in:**` header field. Moving ADR metadata from header fields to a table is technical debt (DOC1-Q3) |
| OD-D40 | AGENTS.md's "Where things are" table keeps its columns, Root and Owns, and is generated from the root file (RC3-Q1) |
| OD-D41 | The bypass scan's known exceptions are a text file beside the reader, `tools/lattice_repo_catalogue_exceptions.txt`, each with a reason, in a list that may only shrink. One technical debt row names the file and gives its count, which the scan checks (RC3-Q2, option b) |
| OD-D42 | A migrated layer's terms each have a definition. Where a term has none today, we draft it from what the README already says, the maintainer reviews it, and the migration check lists the new `rdfs:comment` as an approved reconciliation (OD6-Q5, option a) |
| OD-D43 | Versions are not bumped or re-pinned per migration. On this branch, migrated layers' documents change without new version IRIs and their importers stay pinned to the old ones, so the branch's versions are knowingly inconsistent. Before the merge into `main`, one release slice bumps every changed document once, re-pins every importer once, and adds the release rows and notes (OD6-Q6, option b) |
| OD-D44 | `elg:CompatibilityOperation` becomes `elg:CompositionOperation`, and `elg:compatibilityOperation` becomes `elg:compositionOperation`. It is declared on admission profiles only, where it says how a profile combines its conditions' outcomes, and no longer on every condition, where it had no effect. L2 and `elg:ConditionShape` change to match (OD6-Q7a, option c, and OD6-Q7b) |
| OD-D45 | `elg:DimensionConsistent` is retired, with the operational profile `elg:E6` that tested it. It was meant to check that conditions on different dimensions are compatible before they are combined, which is a precondition, not a way of composing outcomes. It has no evaluable definition and every compiler refuses it. A downstream ontology that needs such a check adds its own operation, as ADR-A05 allows (OD6-Q7c) |
| OD-D46 | A shape refuses a composition operation on a condition that is not an `elg:AdmissionProfile`, and a match strategy or wildcard policy on a profile. L1 and L3 apply to conditions that are not profiles, L2 to profiles. No new class names a condition that is not a profile (ELC-Q1, ELC-Q2) |
| OD-D47 | A published ADR may cite an Accepted one. Its link then points at the ADR on GitHub at the release tag, since the site hides unpublished ADRs. READMEs and site pages still cite only published ADRs. ADR-A127 decision 4 is amended (DOC1-Q4, option a) |
| OD-D48 | A layer README counts as an architecture document in a published ADR's Described in field (DOC1-Q5) |
| OD-D49 | A published ADR's status line reads `**Status:** Published, YYYY-MM-DD. Accepted YYYY-MM-DD.`, and an ADR written with a Status section moves to the header form when published (DOC1-Q6) |
| OD-D50 | We prepare the ADRs to publish, and the maintainer approves the list. For OD-DOC1 the maintainer approved in advance on 2026-10-19, subject to review before the branch is pushed (DOC1-Q7, option a) |
| OD-D51 | The bypass scan covers tools under `tools/` and not their tests until after RC4. ADR-A121 decision 5 is clarified to say so (RC3-Q3, option c) |
| OD-D52 | Each `roots` and `docs` entry in the root file carries its row's text for AGENTS.md and an optional group. The table is generated between region markers in AGENTS.md, and `build:agent-guidance` then writes Copilot's file as before (RC3-Q4) |
| OD-D53 | The `generated` block lists paths a check may find missing, for example `.build/`, `docs/_site/` and the reasoner jar. Files a README generates stay under `extract` (RC3-Q5) |
| OD-D54 | The branch is cut after OD-MC1, OD-7, VER1, OD-DOC2 and OD-REL1, and merged into `main`. The other layers migrate on later branches (NX-Q1, option a) |
| OD-D55 | One release for the substrate's ontologies: every versioned document and every shape and projection directory of the substrate carries the release's number, and a change anywhere is a new release of all of them. Each release note classes every change by its effect on a graph valid under the previous release (no effect, may invalidate, changes meaning). A "changes meaning" change ships a migration once an adopter holds production data. Supersedes ADR-A86's per-document versions, by a new ADR (REL-Q1, option C with D's classification, REL-Q6) |
| OD-D56 | The applied ontologies are not in the substrate's release and pin a substrate release (REL-Q2, option b). Whether the standalone modules join it is REL-Q2a, open, since MORK, Surface and Persistence import or use substrate terms today |
| OD-D57 | Imports name the same release's version IRIs, rewritten by the release task, so a document says what it was released with and the import guard keeps working (REL-Q3) |
| OD-D58 | The first release is 0.18.0, past every document's own version (REL-Q4) |
| OD-D59 | The `.version` files of shape and projection directories go, and the release number is read from one place, the repository catalogue's conventions (REL-Q5) |
| OD-D60 | Vocabulary's README takes its spec file's graph where the two disagree: the ontology header, `rdf:Property a owl:Class`, the order of one disjointness list and the direction of one `disjointWith` (NX-Q3) |
| OD-D61 | Later migrations, on later branches, take the order Foundation, Party (closing TD-16), Quantification, Wording, Behaviour, then Instrument in two slices, one per spec document. Each includes the publication pass for the ADRs its README cites. Surface and the other literate standalone modules follow. Amends OD-D23's order (NX-Q4) |
| OD-D62 | OD-MC1, OD-7, VER1, OD-DOC2 and OD-REL1 are built autonomously with local commits, using Sonnet sub-agents where a slice is mechanical or separate (NX-Q5) |
| OD-D63 | MORK, SPC, Surface and Persistence join the substrate's release, since they are tested at the same commit. MORK's `Executable.ttl` imports Eligibility explicitly, rather than using its terms undeclared (REL-Q2a, option a) |

## The README layout

| § | Section | Required | Extracted to |
|---|---|---|---|
| 1 | Purpose and Scope | yes | the ontology's `dct:description` |
| 2 | Namespace and Prefixes | yes | prefixes, the ontology header (IRI, version, imports) from a table, `dct:creator` and `dct:contributor` from the contributors table, the Dublin Core declarations |
| 3 | Extraction Contract | yes | the module's catalogue entry (a TOML block). Prose says only what is specific to the module and links to the conventions document |
| 4 | Overview | yes | nothing. Holds the generated class diagram |
| 5 | Detailed Design | yes | nothing |
| 6 | Description Logic Encoding | yes | spec and vocab documents. 6.1 Classes, 6.2 Object Properties, 6.3 Datatype Properties, 6.4 Individuals, 6.5 Disjointness and Keys, 6.6 Other Axioms, 6.7 Axiom Index (generated) |
| 7 | Shapes | yes | shape files. The structural file is generated from section 6, the others come from blocks here |
| 8 | Examples | yes | nothing. Narrative and links to the example files |
| 9 | Canonicalisation | optional | nothing. Normative prose |
| 10 | Formalisation | optional | `isabelle-spec` blocks to `tools/proofs/<layer>/Kernel.thy`, and their `fun` clauses to `_kernel_defs.py` |
| 11 | Dependencies | yes | nothing |
| 12 | Release Notes | yes | nothing. Checked against section 2 and the release register (OD-D26) |
| 13 | Open Issues | yes | nothing |

Normative sections are 1, 2, 3, 6, 7, 9, 10 and 12. An absent optional section keeps its number (OD-D27).

## The section 6 grammar

Everything is line-based so the extractor stays standard-library only. An entry is a `####` heading holding
one CURIE, followed by labelled paragraphs and tables. An unknown label is an error.

| Label | Applies to | Produces |
|---|---|---|
| `**Definition.**` | every term, required | `rdfs:comment` |
| `**Utility.**` | every term | `fnd:utility` |
| `**Label.**` | every term | `rdfs:label` |
| `**Subclass of.**` | class | `rdfs:subClassOf`, one per comma-separated Manchester expression |
| `**Equivalent to.**` | class | `owl:equivalentClass`, one Manchester expression |
| `**Key.**` | class | `owl:hasKey` |
| `**Restrictions.**` | class | the restriction table below |
| `**Domain.**`, `**Range.**` | property | `rdfs:domain`, `rdfs:range`, Manchester expressions (`A or B` gives a union) |
| `**Characteristics.**` | property | functional, inverse functional, transitive, symmetric |
| `**Inverse of.**`, `**Subproperty of.**` | property | `owl:inverseOf`, `rdfs:subPropertyOf` |
| `**Scope note.**` and further labels | any term | the matching annotation property (OD-D12) |

The restriction table has the columns Property, Values, Asserted in and Message. Values is the body of a
Manchester restriction:

| Values | OWL | SHACL, when asserted there |
|---|---|---|
| `exactly n`, `min n`, `max n` | `owl:cardinality`, `minCardinality`, `maxCardinality` | `sh:minCount`, `sh:maxCount` |
| `exactly n C`, `min n C`, `max n C` | the qualified forms with `owl:onClass` | `sh:qualifiedValueShape [ sh:class C ]` with the qualified counts |
| `only C` | `owl:allValuesFrom` | `sh:class` or `sh:datatype` |
| `some C` | `owl:someValuesFrom` | a qualified minimum of 1 |
| `value v` | `owl:hasValue` | `sh:hasValue` |
| anything nested | the expression | refused unless the row says OWL only |

A blank Asserted in cell means OWL and SHACL. Generated SHACL goes into one `<Class>Shape` per class in the
module's structural shapes file. Section 6.4 lists individuals in a table per class (Individual, Type, Label,
Definition). Section 6.6 holds `turtle-spec` blocks, hidden or not, for what the grammar does not carry. Today that
is four property chains and four `owl:AllDifferent` axioms.

### Markers

Regions open with `<!-- start: {...} -->` and close with `<!-- end -->`, which closes the innermost open
region. A hidden block is one comment wrapped around a fence, `<!-- hidden` or `<!-- hidden: {...}`, closed
by `-->`. Keys are `exclude` (boolean), `output-file` (a path in the module) and `generated` (the name of a
generated region). Unknown keys are errors. A marker inside any fenced block is text. The extractor refuses a
hidden block with both `output-file` forms, a hidden block containing `-->`, and a hidden mermaid block.

## Constraints found in the review

- **TD-16.** Foundation, Vocabulary and Party are not the source of their documents today. Vocabulary's
  `spec/vocabulary.ttl` is in Protégé's layout and differs by 8 and 13 triples.
- **The scanner is not fence-aware.** `parse_blocks` knows only its own fence tags, and
  `check_formal_freshness.py` imports `parse_blocks` and `plan`.
- **Definitions are written twice today and have drifted**, for example `fnd:Versioned`'s Utility paragraph and
  its `fnd:utility` string.
- **Practice differs by layer.** Instrument checks 91 counts in SHACL with no OWL restriction, and
  Quantification asserts 50 in OWL with no shape.
- **CCS C6 has already merged** (2026-10-04, Instrument 0.9.0) without markers. Its plan's note that markers
  wait for this plan is now moot. The Instrument README (6,322 lines) migrates in this unit. CCS slices still
  planned that touch migrated READMEs (CCS-9b.3 and CCS-9b.4 on Eligibility, C8a, C9c and C9d on Instrument, C16c on
  Party) are coordinated in the status record. Whichever lands second adopts the other's format.
- **Release notes** exist in six layers. Party, SPC, Vocabulary and Surface have none. Existing notes cite
  developer slices (for example "CCS-9b.2"), which OD-D21 forbids.

## Slices

Each slice delivers a Validation Pack and its documentation change. Levels follow the lifecycle skill.
Estimates are in tokens.

| Slice | Scope | Modules | Levels | Estimate |
|---|---|---|---|---|
| OD-0 | Draft A121, A126 and A127 as Proposed. The AGENTS.md rule of OD-D21, regenerated with `build:agent-guidance`. `literate-specifications.md` started | `docs/`, AGENTS.md | L0 | 60k |
| OD-RC1 | Root `repository-catalogue.md` (conventions, modules, import order), the reader `tools/lattice_repo_catalogue.py`, a section 3 entry for every module, literate or not, and the check that entries match the tree | `tools/`, module READMEs (section 3 only) | L1, L3 | 80k |
| OD-RC2 | Consumers move to the reader: `literate_extract.py` reads its contract from section 3 (no `--shapes`), the per-layer tests, `import_guard.py`, `ontology_version_check.py`, `check_formal_freshness.py` | `tools/` | L1, L4 | 70k |
| OD-RC3 | Roots, tool packages, docs and generated outputs in the root file, AGENTS.md's table generated from it, and the bypass scan, report-only. Brief below Built 2026-10-19, [Validation Pack](../validation/OD-RC3.md) | `tools/`, AGENTS.md | L1, L3 | 60k |
| OD-1 | A fence-aware scanner, sections by title with the numeral warning, markers and hidden blocks, both `output-file` forms. Every current README extracts byte for byte as before | `tools/` | L1, L3 | 60k |
| OD-2 | Section 1 and 2: the header and prefix tables, the contributors table, the Dublin Core declarations, `dct:description` rendered as plain text with tag links, and the layout check's rule that a migrated README's catalogue entry sits in section 3 (RC1-C5) | `tools/` | L1, L2 | 50k |
| OD-3 | Section 6 to OWL: entries, labels, a Manchester parser for the subset in use, sorted output | `tools/` | L1, L2, L3 | 90k |
| OD-4 | Section 6 to SHACL: restriction rows into the structural shapes file, OWL only and SHACL only | `tools/` | L1, L3 | 50k |
| OD-5 | Generated regions: the Axiom Index and the Overview's class diagram (ORM verbalisation, no composition arrows), written in place and checked | `tools/` | L1, L4 | 50k |
| OD-6 | Pilot: Eligibility migrated to the layout and grammar, with the migration check and the grammar's enumeration. Brief below | `ontology/eligibility`, `tools/` | L3, L4, L5 | 110k |
| OD-7 | Vocabulary migrated, with its TD-16 reconciliation listed and approved, and release notes rebuilt from git history, plans and status records Built 2026-10-19, [Validation Pack](../validation/OD-7.md) | `ontology/vocabulary` | L4, L5 | 80k |
| OD-8 to OD-15 | One slice per layer in the order of OD-D61, OD-8 Foundation, OD-9 Party, OD-10 Quantification, OD-11 Wording, OD-12 Behaviour, OD-13a and OD-13b Instrument, OD-14 Surface, OD-15 SPC. Brief below. A layer with no release notes gets them rebuilt from history in its slice (Party, SPC, Surface). Instrument is split into two or three slices | one module each | L4, L5 | 50k to 150k each |
| OD-DOC1 | Published decisions (A127): the Published status, the generated list, the sources check, unpublished ADRs hidden from the site, and the ADRs Eligibility cites published. Brief below Built 2026-10-19, [Validation Pack](../validation/OD-DOC1.md) | `docs/`, `tools/` | L1, L3 | 80k |
| OD-DOC2 | Site sections (OD-D29 to OD-D31): the `site` block in the root catalogue, the copy task and its check, `_config.yml` exclusions and `defaults`, `published: false` on Proposed ADRs, the tutorial spine's authoring note repointed from its plan to the conventions document, and the stray working notes in `docs/` moved or retired with the maintainer's say on each | `docs/`, `tools/` | L1, L3 | 70k |
| OD-DOC3 | Tutorial and Field Guide review, after `lattice-tutorial` merges: overlap mapped chapter by chapter, and options put to the maintainer, including the Field Guide as an operations guide | `docs/` | L0 | 40k |
| OD-DOC4 | The layer interactions record: one maintained architecture document on how the layers work together at design time and at runtime, with register entries that point into it and a standard that keeps it current (STD-326). Brief below. Planned 2026-11-12 | `docs/architecture/`, `docs/developer/` registers | L0, L1 | 150k |
| OD-RC4 | Downstream extension (RC-Q7): qualified names and an `extends` chain, tried against Open CBAA's layout. Then the extractor reads the catalogue for every extraction and fails when the files a README generates differ from its entry (RC2-C2 option b, deferred to here) Built 2026-12-06, [Validation Pack](../validation/OD-RC4.md) | `tools/`, `packages/` | L1, L4 | 60k |
| OD-RC4a | The sketch of the literate and versioning tools in a project that is not LATTICE, its answers and these briefs | `docs/developer/` | L0 | 40k |
| OD-RC4b | A fixture project and a test that runs the tools over it from an exported tree, and a byte check of LATTICE's own extraction | `test/` | L1, L4 | 60k |
| OD-RC4c | Authoring errors as messages with the README's line (TD-277) | `tools/` | L1 | 30k |
| OD-RC4d | The licences and the link template from the catalogue, with an addendum to ADR-A121 (TD-275) | `tools/`, `repository-catalogue.md` | L1, L4 | 80k |
| OD-RC4e | The root passed through to the catalog and the release register, and no list of LATTICE's own defects (TD-276) | `tools/` | L1, L4 | 50k |
| OD-RC4f | The debt rows closed, the guides, and an index entry | `docs/developer/` | L0 | 20k |
| OD-RC4g | The version check reads the catalogue of the root it checks | `tools/ontology_version_check.py` | L1 | 15k |
| OD-RC5 | Promotion to the `lattice-repo-catalogue` package, installable into each worktree's `.venv` and pinnable by version per branch downstream | `packages/`, `tools/` | L0, L4 | 50k |
| OD-RC6 | The XML catalogue (ADR-A88) folded into the repository catalogue, under a new ADR, with release and version management read from the same place Built 2026-12-06 as RC6-Q1 to RC6-Q3 were answered, [Validation Pack](../validation/OD-RC6.md) | `tools/`, `ontology/` | L3, L4 | 80k |
| ELC | The composition operation (OD-D44, OD-D45). Built 2026-10-19, [Validation Pack](../validation/OD-ELC1.md). Brief below | `ontology/eligibility`, `ontology/instrument`, other modules' examples, `tools/mork_compilers`, `test/` | L3, L4 | 70k |
| OD-MC1 | The migration check labels each blank node by its own subtree (TD-55), so a reconciliation lists only what changed. Brief below Built 2026-10-19, [Validation Pack](../validation/OD-MC1.md) | `tools/` | L1 | 20k |
| VER1 | One release for the substrate (OD-D55 to OD-D59): the ADR, the release number in the catalogue, the versioning check and the release register by release, the release task that rewrites the number, the `.version` files removed, and release notes with each change's data class. Brief below Built 2026-10-19, [Validation Pack](../validation/VER1.md) | `tools/`, `docs/architecture/`, `repository-catalogue.md` | L1, L3 | 90k |
| OD-REL1 | The first release, 0.18.0, made with VER1's task (OD-D43, OD-D55). Every substrate document takes 0.18.0, the applied modules re-pin to it, release notes per layer with each change's data class, Eligibility's laws L1 to L8 gain `elg:lawRegister elg:StaticConstraint`, and every check passes again. The maintainer creates the tag. Brief below. Built 2026-10-20, [Validation Pack](../validation/OD-REL1.md) | every substrate module, the applied modules | L3, L4 | 60k |
| OD-DOC2b | TD-60's cleaning, before the merge: the 12 architecture documents the site publishes and the developer and formal methods lifecycle guides lose their references to working documents (31 today), moved to a Provenance note or dropped, so the sources check reports none, and the two guides join the Contributing section. TD-60 closes Built 2026-10-20, [Validation Pack](../validation/OD-DOC2b.md) | `docs/` | L1 | 30k |

```mermaid
flowchart TB
    OD-0["OD-0 ADRs and rule"] --> OD-RC1["OD-RC1 catalogue and reader"]
    OD-0 --> OD-1["OD-1 scanner and markers"]
    OD-RC1 --> OD-RC2["OD-RC2 consumers"]
    OD-RC2 --> OD-RC3["OD-RC3 roots and AGENTS.md"]
    OD-1 --> OD-2["OD-2 sections 1 and 2"]
    OD-1 --> OD-3["OD-3 section 6 to OWL"]
    OD-3 --> OD-4["OD-4 section 6 to SHACL"]
    OD-3 --> OD-5["OD-5 generated regions"]
    OD-RC2 --> OD-6
    OD-2 --> OD-6["OD-6 Eligibility pilot"]
    OD-4 --> OD-6
    OD-5 --> OD-6
    OD-6 --> OD-7["OD-7 Vocabulary"]
    OD-6 --> ELC["ELC composition operation"]
    ELC --> OD-MC1["OD-MC1 migration check labels"]
    OD-MC1 --> OD-7
    OD-7 --> VER1["VER1 one release"]
    VER1 --> REL["OD-REL1 release 0.18.0"]
    OD-DOC1 --> OD-DOC2
    OD-DOC2 --> REL
    OD-7 --> MIG["OD-8 to OD-15, per layer"]
    OD-0 --> OD-DOC1["OD-DOC1 published decisions"]
    OD-DOC1 --> OD-DOC2["OD-DOC2 site sections"]
    OD-DOC2 --> OD-DOC3["OD-DOC3 tutorial and Field Guide review"]
    OD-RC3 --> OD-RC4["OD-RC4 downstream extension"]
    OD-RC4 --> OD-RC5["OD-RC5 package"]
    OD-RC5 --> OD-RC6["OD-RC6 XML catalogue folded in"]
```

OD-DOC1 runs before the migrations reach their narrative sections, since OD-D21 and OD-D22 decide what those
sections may cite. Slice sizing follows the lifecycle rule. A slice that grows past about 15 tests or two
modules splits.

## Briefs for OD-MC1, OD-7, VER1, OD-DOC2 and OD-REL1 (2026-10-19)

The order is OD-MC1, OD-7, VER1 and OD-REL1, with OD-DOC2 alongside in its own worktree. The branch is then merged into
`main` (OD-D54). The [release model sketch](../sketches/ontology-release-model.md) and the
[release bundles sketch](../sketches/release-bundles.md) explain VER1 and what follows it.

### OD-MC1, blank nodes labelled by their subtree

**Scope.** `tools/literate_migration_check.py` labels each blank node by a digest of its own subtree, the triples
reachable from it, rather than by `to_isomorphic`'s whole-graph labels. A change to one shape then leaves every
other blank node's label alone (TD-55, closed). ELC's reconciliation file is regenerated and shrinks to what
ELC changed.
**Validation.** A test adding one shape to a file of several shows only that shape's triples. OD6-T6 and OD6-T7
still pass. A blank node shared by two subjects keeps one label.

### OD-7, Vocabulary

**Scope.** Vocabulary's README in the layout, as Eligibility's (OD-6). Its graph is the spec file's (OD-D60).
Its three shape files come from the README: structural shapes from the §6 tables where they fit, and the rest,
with `rules.ttl`'s comment-only body, as hidden §7 blocks naming their files. The catalogue entry gains the
shapes. Its 11 terms all have definitions. It cites one ADR, ADR-A121, which is published. Release notes are
rebuilt from git history, plans and status records, without slice references.
**Validation.** The migration check against the commit before OD-7, with the reconciliations listed, Vocabulary's
tests and examples, the sources check failing on nothing, and `--check` for the layer added to the per-layer
extraction test.

### VER1, one release for the substrate

**Scope.**

1. **An ADR**, Proposed, superseding ADR-A86's per-document versioning and amending ADR-A113 to apply to the set
   (OD-D55 to OD-D59). The maintainer accepts it.
2. **The release number** in the catalogue's conventions, read through the reader. The substrate's modules are
   the release's members. The standalone modules MORK, SPC, Surface and Persistence are members too (OD-D63), and `Executable.ttl` gains its import of Eligibility.
3. **`tools/ontology_version_check.py`** fails when any member's content changed and the release number did not,
   and when a member's version IRI or import names another number.
4. **`tools/ontology_releases.py`** writes one register row per release with its documents. The existing rows
   stay as history.
5. **A release task**, `mise run release:prepare -- <version>`, rewrites every member's version IRIs and imports,
   the READMEs' section 2 tables, and the applied modules' imports of the substrate, in one substitution, then
   regenerates the catalogs. It prints the tag for the maintainer to create.
6. **The `.version` files** of the substrate's shape and projection directories are removed, and the checks read
   the release number instead.
7. **Release notes** gain the data class column (no effect, may invalidate, changes meaning), and the conventions
   document says so.

**Validation.** A rehearsal on a copy of the tree: the release task at 0.18.0, then every check passing. Tests
for the versioning check (a changed member without a new number fails, a stray number fails) and for the task.

### OD-DOC2, site sections

As its row says (OD-D29 to OD-D31), plus the decisions index page linking only published ADRs. It touches
`docs/`, the root catalogue's site block and a copy task, and runs in a Sonnet sub-agent's worktree cut from
this branch.

### OD-REL1, the first release

**Scope.** VER1's task at 0.18.0 over the substrate. Eligibility's L1 to L8 gain their register. Each layer's
release notes gain an entry for 0.18.0 with every change since its last release and each change's data class.
ELC's rename is a "changes meaning" change, whose migration is the rewrite script ELC used, kept with the
release. The applied modules re-pin to 0.18.0. The versioning, catalogue and published decisions checks pass,
and the full sweep with them.
**Not covered.** Bundles, until the release bundles sketch is answered. The tag, which is the maintainer's.

## Briefs for OD-6, OD-DOC1 and OD-RC3 (2026-10-18)

The order is OD-6, then OD-DOC1 and OD-RC3 in either order. This branch is merged into `main` first (OD-D32).

### OD-6, the Eligibility pilot

**Scope.**

1. **The migration check (OD-D33).** `tools/literate_migration_check.py` and `mise run check:literate-migration
   -- <module> <git ref>`. For every file the module's catalogue entry says its README generates, it parses the
   file in the working tree and at the ref and compares them with `rdflib.compare.isomorphic`, reporting each
   difference as triples only in one or the other. A listed reconciliation, a file of expected differences
   beside the module's Validation Pack, turns a difference into a pass. It is reused by every later migration.
2. **Enumeration in the grammar (OD-D34).** Manchester's `{ a, b }` in the parser:
   - individuals give `[ a owl:Class ; owl:oneOf ( a b ) ]`, so `**Equivalent to.** { ex:One, ex:Two }` states
     an enumerated class
   - literals give `[ a rdfs:Datatype ; owl:oneOf ( ... ) ]`
   - `only { a, b }` maps to `sh:in ( a b )` in SHACL
   - the Axiom Index writes it back as `{ a, b }`, and the diagram as "one of a, b"
   - comma splitting in labels respects braces as it respects parentheses

   This removes `oneOf` from the unplanned backlog.
3. **The migration of `ontology/eligibility/README.md`** into the 13 sections:
   - **§2 and §3:** the header, prefix and contributors tables (OD-D36), and the catalogue entry in §3.
   - **Overview:** today's Core Model introduction, with the generated class diagram replacing the hand-drawn
     one.
   - **Detailed Design:** today's Strategy Algebra, the parts of the Core Model and the closures as
     subsections.
   - **§6:** every class and property as an entry, the restriction tables (the two `sh:in` rows checked in
     SHACL only), and L1 to L8 in a 6.4 table. L9 onwards, and anything else the grammar cannot state, go in
     6.6 blocks (OD-D35).
   - **Shapes:** constraints and rules as hidden blocks that name their files, and structural generated.
   - **Canonicalisation, Formalisation (its `isabelle-spec` block), Dependencies, Release Notes and Open
     Issues** follow.
   - **Release notes** are rewritten to say what changed and cite ADRs, with no slice references.
4. **Versions (OD-D43).** No bump on this branch. Eligibility's documents change without new version IRIs, and
   `check:ontology-versioning` reports them until the release slice OD-REL. The 32 terms with no definition gain
   one each (OD-D42), drafted from the README and reviewed by the maintainer.

**Validation.**

- **The migration check:** `check:literate-migration -- eligibility <the merge commit>` passes, with any
  reconciliation listed and approved.
- **Existing tests:** Eligibility's README test, the freshness check (its Kernel), the reference semantics and
  the example tests pass unchanged.
- **New tests:** grammar tests for enumeration (OWL classes and data ranges, SHACL `sh:in`, the views, the
  refusals), and tests of the migration check (an identical graph passes, a changed triple fails naming it, a
  listed reconciliation passes).
- **Probe:** change one restriction row in the migrated README and show the migration check fail.

**Not covered.** Vocabulary's migration (OD-7), and TD-20's rename.

### ELC, the composition operation (2026-10-19)

**Scope.**

1. **Eligibility's README.** `elg:CompositionOperation` and `elg:compositionOperation` replace the old names,
   with definitions saying how an admission profile combines its conditions' outcomes. The restriction
   `compositionOperation exactly 1` moves from `elg:Condition` to `elg:AdmissionProfile`. L2 is restated for
   profiles. `elg:DimensionConsistent` and `elg:E6` are removed, and §5's prose and diagrams follow. ADR-A05 is
   amended, and ADR-A03 gains an addendum for L2.
2. **Every graph that names the old terms.** Examples and tests in Eligibility, Instrument, the applied
   modules, Surface, Wording, MORK and `test/`: profiles rename the property, and leaf conditions drop it.
3. **The compilers.** `tools/mork_compilers` reads `elg:compositionOperation` from a profile, writes
   `exe:usesCompositionOperation`, and loses the `DimensionConsistent` refusal and its test. The reference
   semantics follows.
4. **Docs.** The glossary and the remaining architecture mentions.

**Versions.** None on this branch (OD-D43). The change is breaking, and OD-REL1 releases it with the migration.

**Validation.** The migration check against OD-6's commit, with the renamed and removed triples as reconciliations,
every Eligibility, Instrument and compiler suite, and `check:full-sweep` with only OD-D43's unbumped files
failing.

ELC-Q1 and ELC-Q2 are answered as OD-D46, so a profile also stops declaring a match strategy and a wildcard
policy, and L1 and L3 are restated for conditions that are not profiles.

### OD-DOC1, published decisions

**Scope.**

1. **The Published status (ADR-A127 decision 1).** The catalogue's convention paragraph already lists it.
   A published ADR's Status line reads `Published, YYYY-MM-DD`, and its header gains `**Described in:**` (OD-D39).
2. **The generated list.** `tools/published_decisions.py` writes `docs/architecture/published-architecture-
   decisions.md` from the Status and Described in lines, with a `--check` mode in `mise run check`.
3. **Hiding unpublished ADRs (OD-D37).** A `defaults` entry in `docs/_config.yml` sets `published: false` for
   `architecture/decisions/`, and each published ADR carries `published: true` front matter.
4. **The sources check (ADR-A127 decision 4).** `tools/sources_check.py` reads every line of every user-facing
   document (layer READMEs, generated ontology documents, published ADRs outside their Provenance section). It
   fails on a reference to a working document, and on a citation of an unpublished ADR in a migrated README.
   It reports, without failing, a citation of an Accepted ADR in an unmigrated README, which is the transition.
5. **The first publication pass (OD-D38).** The ADRs the migrated Eligibility README cites are prepared: their
   references to working documents move into Provenance, and their Described in is filled. The maintainer
   publishes each one.

**Validation.**

- **The list generator:** writes the list, then finds no drift.
- **The sources check:** a working-document link in a README fails, the same link in a published ADR's
  Provenance passes, an unpublished citation in a migrated README fails, and the same in an unmigrated one is
  reported.
- **The site:** a local `serve:jekyll` build hides an unpublished ADR and shows a published one.

**Not covered.** Site sections and the wider exclusion of working documents (OD-DOC2, and the website sketch of
TD-53). Publishing ADRs no migrated README cites.

### OD-RC3, the rest of the catalogue

**Scope.**

1. **The root file's other blocks.**
   - `roots`: each root, what it owns and its ADRs
   - `tools`: each tool package's path, import name and the paths it reaches outside its own tree
   - `docs`: the documentation areas
   - `generated`: generated outputs marked so no check depends on them

   The reader and its schema take them.
2. **AGENTS.md's table (OD-D40).** "Where things are" is generated from `roots` by `build:agent-guidance`, with
   its columns unchanged, and `check:agent-guidance` fails when it is stale.
3. **The bypass scan, report-only.** It flags Python under `tools/` that builds a path to a catalogued root
   itself. Known exceptions are listed with a reason each, in a list that may only shrink. The list is a text
   file beside the reader, with one technical debt row giving its count, which the scan checks (OD-D41).

**Validation.**

- **The schema:** refusals for the new blocks.
- **The generated table:** equal to today's table, and failing when stale.
- **The scan:** a planted bypass found, an exception listed, a fixed exception failing until removed from the
  list, and a technical debt row whose count is wrong failing.

**Not covered.** The scan failing rather than reporting, which comes once tools have moved. Downstream
extension (OD-RC4).

## Brief for OD-DOC4, the layer interactions record (2026-11-12)

**When.** As soon as the ledger unit's design is settled, which its plan's effects table marks. **Why.** The consolidated architecture overview was retired on 2026-10-28 as a one-time synthesis, and what replaced it, the repository catalogue, each layer's README, the release register and the decisions, says what each layer is and what it imports. Nothing maintained says how the layers work together: which layer's documents are written at design time and which at runtime, what is authored and what is derived, by which mechanism one stratum becomes the next, and who reads whose records when an event is evaluated. That narrative lives in decisions, sketches and conversation, and a design discussion of 2026-11-12 had to rebuild it from eleven documents. One sentence it needed, that a dynamic amount is created from an instrument's static limit by a projection through Surface, had been lost when Ledger replaced the capacity profile.

**What it is.** One document, `docs/architecture/layer-interactions.md`, in the Architecture section of the site, so it cites only published or Accepted decisions and never a working document (ADR-A127). It describes what is decided and, where a decided interaction is not yet built, says so in a table of its own, so that the narrative is never mistaken for the state of the code. It restates no layer's terms. Each section links the README or decision that defines what it names.

**Sections.**

1. **The strata.** Wording, stated meaning, bound meaning, configuration that is derived from meaning, runtime records, and realisations, with what is authored and what is derived at each.
2. **Two documents a layer.** The configuration and runtime documents of Behaviour and Ledger, what a design-time check reads, and where a setting that tunes cost and changes no meaning belongs.
3. **Imports against use.** The dependency order beside who acts on whom at runtime: Instrument specialises Behaviour by subclass, Behaviour acts on Ledger and reads its balances, Ledger imports neither, and Ensemble orders instruments.
4. **How one stratum becomes the next.** Instantiation from stated to bound meaning, derivation by a Surface projection that lowers into MORK, mapping of an outside source by MORK, and a realisation populated by projection, with what each may and may not originate and how each stays current when its source changes.
5. **Where a value may come from.** A contract's clauses, a document it refers to, a rule a deployment imposes, a layer's documented default, and precedence between them.
6. **What a deployment chooses.** Profiles and deployment-wide rules, and what a framework leaves open (PRI-01).
7. **Two events, end to end, from two domains.** One from insurance, a loss paid against a sublimit under a reinstatable aggregate, and one from another domain, a drawing and repayment under a revolving facility or a seat taken from a licence pool. Each follows a positioned stimulus through Behaviour's pass, a lifted effect, a posting, a balance read and a threshold regime's transition, naming each record written and each one read, so a reader sees what is the mechanism and what is the domain.
8. **Decided and not yet built.** A table, each row a decided interaction, the slice that builds it and its state on the board.

**Inputs so far**, for the slice to read and to add to until it is built (STD-326): ADR-A01 and its addenda, ADR-A104, ADR-A106, ADR-A130, ADR-A131, ADR-A16 to ADR-A18, ADR-A92, ADR-A142, the evaluation context sketch, the sketch on accounts from instruments and its section 9, the balances sketch sections 4.5 to 4.8, the capacity module's README on static and dynamic amounts, and the Instrument README's paragraph on threshold regimes, which still says the measured value is held by a capacity model and is corrected with LG-3.

**The index.** Each of sections 1 to 7 gets a register entry of the kind that fits it, a mechanism or a pattern, whose pointer is that section, so `graph:ask -- find` answers a question about how two layers interact with the section and never with a retired overview. The entries carry the `cross-layer-design` activity. The register rows added on 2026-11-12 for the rules that discussion settled, PRI-83 to PRI-86, MEC-104 to MEC-106 and STD-327, point at sketches until then, and move their pointers to the document's sections. The architecture skill's layer section points at the document through the project's additions. `mise run build:knowledge` reads every pointer, and `mise run graph:ask -- find` for three questions the discussion of 2026-11-12 asked, why Ledger does not import Behaviour, who derives an account definition, and where a runtime dial belongs, each returns a section of the document among its first five.

**Keeping it current.** STD-326, in the register from today, holds a change that alters how two layers work together to update the record in the same change. The slice adds what a check can hold: that every interaction row in section 8 names a slice the board knows, and that the document's dependency table agrees with the repository catalogue. Moving the import guard's source from the retired overview to the catalogue pays TD-114 and lets the overview be deleted, and is in scope only if it stays small.

**Not covered.** A rewrite of any layer's README. The stale paragraph in Instrument's README. A description of the platform's services, which the solution design specification holds.

**Checks.** `mise run check:published-decisions`, the site sections check and the links check for the document, `mise run build:knowledge` read in full for a note on any new entry, and the three `find` questions above. A Validation Pack in the lifecycle skill's form.

## Briefs for OD-RC4a to OD-RC4f (2026-12-05)

The literate and versioning tools, run from a fetched LATTICE release over a project that is not LATTICE, closing TD-275, TD-276 and TD-277. The [sketch](../sketches/literate-tools-in-other-projects.md) holds the need, the survey and the answers to RC4-Q1 to RC4-Q6. These slices leave OD-RC4's qualified names and `extends` chain alone.

**Constraints for every slice.** LATTICE's own output does not change by a byte, shown by a check and not by inspection. The tools gain no third-party package. The fixture is invented and domain-neutral, with `example.org` IRIs. Each slice is marked on the unit's board before its first edit.

### OD-RC4a, the sketch and this plan

The sketch, the answers to RC4-Q1 to RC4-Q6, and these briefs. Done when the maintainer has read them.

### OD-RC4b, a fixture project and a test outside a checkout

A small invented project under `test/literate-outside-checkout/`, beside `test/compilers-outside-checkout/` and built the same way. It holds a `repository-catalogue.md` of its own with one module in ADR-A126's layout, under its own licences and link template, written as RC4-Q1 to RC4-Q3 decided. The test exports this checkout's tree with `git archive` into a temporary directory, copies the fixture into another, and runs from the export the extractor, `version:bump`'s tools and `ontology_catalog.py check` over the fixture's root. It asserts the licence headers, the published links, that the catalog and the release register are written inside the fixture's root and nowhere else, and that each authoring error in a set of broken READMEs exits non-zero with a message naming its line and no traceback. A second test runs the extractor with `--check` over every literate module in LATTICE's catalogue, so a later slice that changes a byte of LATTICE's output fails it. The task `check:literate-outside-checkout`, marked as DN-0p's is.

The assertions that later slices turn green are `xfail`, each naming its debt row. **Validation.** `mise run check:literate-outside-checkout` passes, with the LATTICE test passing and every fixture assertion an expected failure.

### OD-RC4c, authoring errors as messages (TD-277)

`main()` in `tools/literate_extract.py` catches what `scan()` and `plan()` raise for an author's mistake, prints it as it prints a grammar error, with the README's path and line, and exits 1. An error whose message carries no line, the two of `plan()`, gains one, the line of the block or the section 2 row that caused it. A fault in the tool still raises. **Validation.** `mise run check:literate-outside-checkout`, whose error assertions now pass, and `mise run check:ontology-catalog`, which runs the extractor's own tests.

### OD-RC4d, the licence and the link template from the catalogue (TD-275)

An addendum to ADR-A121, Proposed, adding `[conventions.licences]`, one identifier for extracted and generated data and one for generated documents (RC4-Q2), and `[conventions.links]`, a `blob` template with `{tag}` and `{path}` and the `tag-prefixes` (RC4-Q3). The catalogue reader parses and checks them at load. LATTICE's catalogue states today's values. `literate_extract.py`, `literate_grammar.py`, `ontology_catalog.py` and `ontology_releases.py` read them in place of their constants, and the tag rule is written once. A relative link with no template is refused with its line. TD-275 is narrowed to say `ontology/` stays a convention (RC4-Q4). **Validation.** `mise run check:literate-outside-checkout`, whose licence and link assertions now pass and whose LATTICE test still passes, `mise run check:catalogue`, and `mise run check:ontology-catalog`.

### OD-RC4e, the root passed through (TD-276)

`extract_bumped.py` passes the root it found to `ontology_catalog.py write` and `ontology_releases.py write`, and passes `--proofs-root` and `--reference-root` only where the root's catalogue names those directories. Both tools take their default root from the catalogue reader and never from `__file__`. The release register's path and address come from the root's catalogue. The two MORK example files that import `Mork#` are fixed and `KNOWN_DEFECTS` is deleted, where the fix needs no MORK release, otherwise the list moves to a file of the root being checked (RC4-Q5). **Validation.** `mise run check:literate-outside-checkout`, whose root assertions now pass, `mise run check:ontology-catalog`, and `mise run check:ontology-versioning -- --base-ref main`, which names nothing.

### OD-RC4f, the records

TD-275, TD-276 and TD-277 closed with the slice that closed each. The developer guide and the getting-started guide say how a project that is not LATTICE states its licences and link template and runs the tools from a release. A capability or standard entry, so the index answers "how does another project use the literate extractor", and the sketch's answers promoted with `now <ID>`. **Validation.** `mise run check:knowledge`, `mise run check:identifiers`, and `mise run check:catalogue`.

A release that holds OD-RC4b, OD-RC4c and OD-RC4e is enough for a project to start, since it can choose LATTICE's licences and write no relative link until OD-RC4d is in.

### OD-RC5, what the bypass scan adds to the package (2026-12-06)

Three files on the bypass scan's list are installed packages that cannot import a script under `tools/`, so each repeats the reader's walk to the root and writes its harness's path under `platform/` in code (TD-54). They are `tools/testing/jena`, `tools/testing/dotnetrdf` and `tools/mork_transforms`. With the reader promoted to the `lattice-repo-catalogue` package, each depends on it, asks it for the root, and leaves the list. Three questions are the maintainer's, to settle before the slice is built.

- **How a package asks for its harness.** Importing the reader does not clear the scan while the path under `platform/` is still written in code. The options are a lookup of the root by name with the rest of the path kept in the package, which the scan would have to allow, or a catalogue entry for each harness.
- **What the tools under `tools/` import.** They import the reader as a sibling script today. Either every importer moves to the package in one change, or a thin module stays in `tools/` for a time.
- **Order.** Nothing in OD-RC4d to OD-RC4f needs the package, so OD-RC5 stays after them.

**Done** adds that the three packages are off the list and TD-54's count falls by three.

**Built 2026-12-06.** The three questions were answered alone in autonomous mode and wait for the maintainer's review in the [Validation Pack](../validation/OD-RC5.md): a root asked for by name, a thin module kept under `tools/`, and OD-RC5 before OD-RC4.

### OD-RC6, three questions before it is built (2026-12-06)

OD-RC6 has one row and no brief, and it needs a decision that supersedes parts of ADR-A88, so it was not built in the autonomous run of 2026-12-06 until the maintainer answered its three questions.

**RC6-Q1. What does folding the XML catalog into the repository catalogue mean?** (a) The XML catalog stays a generated file, and its generator takes every input from the repository catalogue: the modules and their roles in place of a walk of `ontology/`, the outside ontologies and their locations from a table in place of a constant in the tool, and the ontologies of an extended catalogue (RC6-Q2). Versions stay in the documents' headers. One tool changes, LATTICE's XML catalog stays the same to the byte, and a project that extends LATTICE no longer writes a generator of its own. (b) The repository catalogue states each document's IRI and version, and the XML catalog, the release register and the version check are generated from it, with the documents' headers checked against it. One place holds every version, at the cost of moving the source of a version out of the document that declares it, new keys in all 22 module entries, and `version:bump` rewriting READMEs. (c) Nothing is folded in, ADR-A88 stands, and the constant of outside ontologies becomes a debt row. **Answered 2026-12-06, (a).**

**RC6-Q2. Where does a project's XML catalog send an ontology of a catalogue it extends?** (a) To the file in the extended tree, by the path under `[catalogue.extends]`. It works offline and fails where the tree is absent, and a committed catalog holds a path that is true of one machine where the tree is a link. (b) To the file's address at its release tag, from the extended project's release register and its `[conventions.register]` template. The committed catalog is the same on every machine and needs no tree, and an editor needs the network. (c) A `nextCatalog` entry to the extended tree's own XML catalog, as ADR-A88 decision 4 describes. It is the smallest file and needs the tree. **Answered 2026-12-06, (b), with (c) where a project asks for it.**

**RC6-Q3. Is the cascade across projects in this slice?** When an extended catalogue moves to a new release, a project's pins of its version IRIs move too. (a) OD-RC6 stops at resolution, and the cascade is a later slice. (b) OD-RC6 also gives `version:bump` a step that lists and moves a project's pins of an extended catalogue. `tools/bump_version.py` and `tools/ontology_release.py` each still name LATTICE's release register and its tag in code, which either answer takes on. **Answered 2026-12-06, (a), with those two paths fixed in OD-RC6.**

## Brief for OD-8 to OD-15, the remaining migrations (2026-12-06)

**What a migration is.** A layer's README is rewritten into the 13-section layout of ADR-A126, so that section 6 states each term once in the grammar and every generated file comes from it. Eligibility (OD-6) and Vocabulary (OD-7) are the worked examples, and Ledger, MORK, Persistence, the verification rig and Asset class were written in the layout from the start. Read OD-6's and OD-7's Validation Packs and Vocabulary's README before the first edit.

**The layers, measured 2026-12-06 on this branch.** Every one extracts today with `--check`, in the conventions from before ADR-A126.

| Slice | Layer | README lines | `turtle-spec` blocks | Files generated today | Decisions cited that are not published |
|---|---|---|---|---|---|
| OD-8 | Foundation | 1030 | 27 | 3 of its 4 | ADR-A12, ADR-A86, ADR-A92, ADR-A113, and ADR-A51, which is superseded |
| OD-9 | Party | 410 | 16 | 1 of its 3 | none |
| OD-10 | Quantification | 2326 | 28 | 3 | ADR-A92 to ADR-A95, ADR-A115 |
| OD-11 | Wording | 1680 | 15 | 4 | ADR-A-C2, ADR-A104, ADR-A112, ADR-A113, ADR-A115 |
| OD-12 | Behaviour | 1568 | 9 | 4 | ADR-A01, ADR-A09 to ADR-A11, ADR-A104, ADR-A106, ADR-A113, ADR-A115, ADR-A120 |
| OD-13a, OD-13b | Instrument, one slice per spec document | 5529 | 21 | 6 | twelve, of which ADR-A82 is Proposed and ADR-A07 and ADR-A51 are superseded |
| OD-14 | Surface | 3161 | 26 | 4 | ADR-A17 to ADR-A19, ADR-A41 |
| OD-15 | SPC | 1412 | 16 | 1 | ADR-A62, which is Proposed |

The order is OD-D61's. The three applied insurance modules are TD-145 and are not in this brief.

**Scope of each slice.**

1. **The README in the layout.** Sections 1 to 13 by title, the header, prefix and contributor tables in section 2, the extraction contract and the catalogue entry in section 3, each class and property as a section 6 entry with its definition and utility, and the Axiom Index and class diagram as generated regions. Every piece of the README's prose is kept, moved to the section that owns it.
2. **Every file from the README.** Structural shapes come from the section 6 tables where they fit. What does not fit, a constraint shape, a rule or a projection, is a hidden block in section 7 that names its file. The catalogue entry's `extract` lists every file, which the extractor now holds the README to (OD-RC4).
3. **The graphs unchanged.** `mise run check:literate-migration -- <module> <the commit before the slice>` passes, with each accepted difference listed in a reconciliations file beside the Validation Pack. A file the README did not generate before is compared the same way, so it joins the README with its graph as it is.
4. **Definitions.** A term with no definition gets one written, and the Validation Pack lists each definition written or changed for the maintainer's reading, as OD-6 listed 32.
5. **Decisions cited.** A migrated README may cite only a published decision, in its Design decisions section or a release note (ADR-A127, STD-337). Each cited decision that is Accepted takes the publication pass of OD-DOC1 in the slice. A citation in running text or a shape comment becomes the constraint it stands for, which also takes that layer's share of TD-163.
6. **Release notes** kept as they are, and rebuilt from git history where a layer has none in the policy's form.
7. **The records.** The layer's part of TD-16 closed where it has one, `--check` for the layer in the per-layer extraction test, the site's layer page, and the Validation Pack with one command.

**Not in a slice.** A change to what a layer means. Where the README and a file disagree, the slice lists the difference and stops for the maintainer, as OD-D60 settled Vocabulary's. TD-20 and TD-76 are taken only where the migration rewrites the sentence anyway.

**What blocks.** OD-13a needs ADR-A82 accepted or its citation removed, and OD-15 the same for ADR-A62, since the published-decisions merge gate refuses a Proposed decision cited by a migrated README (PDD-16). Nothing blocks OD-8 to OD-12 once the questions below are answered.

**Estimate.** 60k for Party, 110k each for Foundation and Wording, 130k each for Quantification, Behaviour and SPC, 150k for Surface and 250k for Instrument's two slices, about 1,100k in all. OD-6 took 110k for a README of 1,900 lines with the tools still changing.

### Questions for the maintainer

**MIG-Q1. Does each migration move the release number?** A migration changes no class or property, but OD-7 changed its document's `dct:description` and `dct:creator`, and a regenerated file is a changed file to the versioning check. (a) Each layer's branch merges with a patch release of the substrate. Every merge is small to review, and each of six merges cascades to every importing module, the vocabulary documents, the catalogs and the test pins. (b) The substrate's layers migrate on one branch, a slice a layer, and merge once with one patch release. One cascade, and one long-lived branch that every ontology change on `main` conflicts with. (c) Two branches, Foundation with Party and then the other four, with a patch release each. Leaning (c), since Foundation and Party close TD-16 and are small, and the cascade runs twice.

**MIG-Q2. Where a README and its file disagree, which is right?** Party's vocabulary and projection files and Foundation's structural shapes have no source in their READMEs today, and TD-16 recorded Party's spec file as edited beside its README. (a) The file, as OD-D60 decided for Vocabulary. No consumer sees a change, and a statement the README made and the file never held is dropped, listed for reading. (b) Each difference is put to the maintainer before the slice goes on. Nothing is dropped unseen, and a slice waits on an answer. Leaning (a) with the list in the Validation Pack, and (b) only for a difference that changes what a term means.

**MIG-Q3. What happens to a citation of a superseded decision?** Foundation cites ADR-A51 and ADR-A86, and Instrument ADR-A07 and ADR-A51. (a) The citation moves to the decision that superseded it, where that decision is published or takes the pass. (b) The superseded decision is published too, marked superseded, and stays cited in the release note that named it. Leaning (a) in the Design decisions section and (b) only where a release note of a past release names it, since a release note is a record of its time.

**MIG-Q4. Are the migrations built autonomously?** OD-D62 answered yes for OD-7 and its neighbours, with local commits and the choices listed for review. (a) The same for OD-8 onward, stopping for MIG-Q2's (b) cases. (b) Default mode, each slice handed off before it is run. Leaning (a).

### Answers, 2026-12-07

**MIG-Q1, (b).** The migrations run on one branch, a slice a layer, and merge once with one patch release of the substrate. Changes to `main` pause from the first migration's mark until that merge, so the branch meets no conflict from `main`.

**MIG-Q2, the more mature of the two wins.** Where a README and its file disagree on a statement, the side whose statement changed more recently is right, by commit time across branches and by commit order within one. A slice reads the two histories for each difference and lists the winner in its Validation Pack. Where both changed in one commit, the slice stops for the maintainer.

**MIG-Q2's precondition.** Before the first migration, every active branch is read for changes under `ontology/` that `main` does not hold, and the migrations wait where a layer in scope has one, until it is merged into `main` or into the migrations' branch. Read on 2026-12-07 by content, one unmerged unit changes layers in scope, the eligibility conformance work, in Foundation (74 lines in the README, the spec and the vocabulary), Quantification (89 lines in four files) and Surface (129 lines in five files). No branch holds an unmerged change to Party, Wording, Behaviour, Instrument or SPC. Unmerged changes to Ledger, Persistence, MORK, Vocabulary, Eligibility and the applied modules are outside these slices and inside the pause.

**MIG-Q3, as leaned.** In a Design decisions section a citation of a superseded decision moves to the decision that superseded it. A superseded decision is published, marked superseded, only where the release note of a past release names it.

**MIG-Q4, (a), 2026-12-28.** The migrations are built autonomously, the main session coordinating, with one developer on each layer for the rewrite and a second reading its choices before the handoff.

**The order, 2026-12-28.** Party, Wording and Behaviour go first and at the same time, since no branch holds an unmerged change to them and a migrated layer does not need the layers it imports migrated, as Eligibility and Vocabulary showed. Foundation, Quantification and Surface follow once the eligibility conformance changes are with them. This amends OD-D61's order.

**One release, 2026-12-28.** The eligibility conformance terms and the migrations move the release number once, since nothing outside this repository reads a version yet. The release is then no longer a patch.

**The publication pass is taken once.** Wording and Behaviour cite three decisions in common, so the pass over every decision the three layers cite is one step after their rewrites, never part of a layer's own.

**What the answers leave open.** One branch cannot merge while OD-13a and OD-15 wait on ADR-A82 and ADR-A62, so either both are settled before the branch starts or those two slices leave it.

## Validation

- **No migration changes meaning.** Each migrated layer's generated graph is isomorphic to its current one
  (`rdflib.compare`), except for listed reconciliations the maintainer approves.
- **No output change before migration.** OD-1 to OD-5 leave every current README's extraction byte for byte
  unchanged.
- **Determinism.** Extraction is idempotent, and the output does not depend on the order of entries in a
  README.
- **Negative cases first.** Each slice's tests include refusals: an unknown label or key, an unterminated
  region, a nested expression asserted in SHACL, a hidden block holding `-->`, a contract that disagrees with
  the tree, a citation of an unpublished ADR or a developer document.
- **Non-weakening.** The per-layer `--check` tests are kept until OD-RC2 replaces their arguments, and then
  test the same property.
- **Commands.** Every command runs through mise, for example
  `mise exec -- python -m pytest tools/test_literate_extract.py`. Each Validation Pack gives its one command
  and what a pass looks like.

## Open questions

None. Every question was answered by 2026-10-16.

## Unplanned backlog

Work this unit found and does not plan. Each is a small addition when a layer needs it, and until then a
layer can state it in a `turtle-spec` block in section 6.6.

| Item | From | Note |
|---|---|---|
| A union of datatypes in a property's range | OD-3, decision 10 | today it would be written as a class union. Needs `rdfs:Datatype` with `owl:unionOf` |
| The property characteristics asymmetric, reflexive and irreflexive | OD-3, decision 10 | no layer uses them |

## Deliberate non-coverage

- Untracking generated Turtle (OD-D1).
- Converting diagrams to Turtle. A Turtle-to-mermaid generator beyond OD-5's class diagram would need its own
  sketch.
- Making Persistence, MORK, the applied modules and Governance literate. They get catalogue entries only.
- Closing TD-16 and TD-20, beyond Vocabulary's reconciliation in OD7.

## Token estimate

About 1.8M tokens across the unit: about 570k for OD-0 to OD-5 and OD-RC1 to OD-RC3, about 170k for the two
pilots, about 700k for the remaining migrations, and about 370k for OD-DOC1 to OD-DOC3 and OD-RC4 to RC6.
