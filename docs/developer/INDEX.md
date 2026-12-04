<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# LATTICE Developer Coordination Index

**Purpose:** the register of every unit of work and every slice, for agents and for the knowledge index. The two tables below are written by `mise run build:work` from the status records in the working tree, each slice's row from the slice board of its home unit's status record, which is the one place a slice's state is written (plan [work-board](plans/work-board.md)). Edit a status record, run `mise run build:work`, and commit both, since the `work` check refuses a commit whose records and region disagree.

**Across branches:** this file holds the state of the tree it was built from. `mise run work:board` reads every local and remote branch and says where each unit and slice is, which branch moves it, and which branch marks nothing. [ROADMAP.md](ROADMAP.md) carries the maintainer's summary, regenerated on `main` after a merge.

**Reading a row:** a state opens with a word of the ladder `planned`, `briefed`, `building`, `built`, `verified`, `merged`, `tagged`, or `blocked` or `dropped` aside, and the day it was reached from `building` on. `graph:ask -- read <slice id>` prints a slice's row and its record. A slice's id follows `PREFIX-segment(.segment)*`, the prefix declared on its plan, and the historic ids are in [the crosswalk](notes/slice-crosswalk-2026-11.md).

The registers hold entries that are not units of work. [Pending design decisions](pending-design-decisions.md), [technical debt](technical-debt.md) and the [backlog](backlog.md) are removable, each row leaving when a document takes it on. [Capabilities](capabilities.md), [mechanisms](mechanisms.md), [patterns](patterns.md), [principles](principles.md) and [standards](standards.md) are kept. All are read by the knowledge index.

The hand-written index that stood here until 2026-11-02 is archived as [coordination-index-2026-10.md](notes/coordination-index-2026-10.md).

<!-- BEGIN GENERATED work-board. Written by `mise run build:work` from the status records. Edit a status record, never this region. -->

## Units

Every unit with a status record, its state from the record's Status line, and its documents where they exist.

| ID | Kind | Prefix | State | Next | Documents |
|---|---|---|---|---|---|
| DESIGN_SKETCHES_INDEX | unit |  | dropped 2026-09-20 |  | [status](status/DESIGN_SKETCHES_INDEX.md) |
| applied-insurance-reference | epic | AIR | built 2026-11-02 | AIR-3.3 | [plan](plans/applied-insurance-reference.md), [status](status/applied-insurance-reference.md), [review](review/applied-insurance-reference-review.md), 24 Validation Packs |
| applied-ontology-readiness | unit | AOR | built 2026-11-02 | AOR-1 | [plan](plans/applied-ontology-readiness.md), [status](status/applied-ontology-readiness.md), [review](review/applied-ontology-readiness-review.md), 12 Validation Packs |
| asset-class | unit | ASC | built 2026-11-08 | ASC-1 | [plan](plans/asset-class.md), [status](status/asset-class.md), 3 Validation Packs |
| component-administration | unit | ADM | planned | ADM-0 | [plan](plans/component-administration.md), [status](status/component-administration.md) |
| computable-contract-substrate | multi-slice unit | CCS, HQ | merged 2026-11-02 | CCS-9b.3 | [plan](plans/computable-contract-substrate.md), [status](status/computable-contract-substrate.md), 22 Validation Packs |
| config-studio | unit |  | merged 2026-10-30 |  | [plan](plans/config-studio.md), [status](status/config-studio.md) |
| design-sketches-validation-summary | unit |  | merged 2026-09-20 |  | [status](status/design-sketches-validation-summary.md) |
| documentation-link-repair | unit |  | planned |  | [plan](plans/documentation-link-repair.md), [status](status/documentation-link-repair.md) |
| dotnet-services | multi-slice unit in phases | DN | built 2026-12-04 | DN-0 | [plan](plans/dotnet-services.md), [status](status/dotnet-services.md), 1 Validation Packs |
| eligibility-compiler | unit |  | built 2026-09-25 |  | [plan](plans/eligibility-compiler.md), [status](status/eligibility-compiler.md) |
| ensemble | unit | ES | briefed | ES-0 | [plan](plans/ensemble.md), [status](status/ensemble.md), 2 Validation Packs |
| formal-methods-track-b | phase | FMB | building 2026-10-09 | FMB-1 | [plan](plans/formal-methods-track-b.md), [status](status/formal-methods-track-b.md) |
| formal-methods-track-c | phase | FMC | built 2026-10-27 | FMC-1 | [plan](plans/formal-methods-track-c.md), [status](status/formal-methods-track-c.md), 1 Validation Packs |
| formal-methods-track-e | phase | FME | built 2026-11-09 | FME-1.0 | [plan](plans/formal-methods-track-e.md), [status](status/formal-methods-track-e.md), 1 Validation Packs |
| formal-methods-track-h | phase | FMH | built 2026-11-02 | FMH-2.12 | [plan](plans/formal-methods-track-h.md), [status](status/formal-methods-track-h.md), 45 Validation Packs |
| formal-methods | epic | FM | built 2026-11-02 | FM-D0 | [plan](plans/formal-methods.md), [status](status/formal-methods.md), 1 Validation Packs |
| git-hooks | unit | GH | built 2026-11-18 | GH-0 | [plan](plans/git-hooks.md), [status](status/git-hooks.md) |
| governance-surfaces | unit |  | merged 2026-09-20 |  | [status](status/governance-surfaces.md) |
| identity-minting | unit | IM | built 2026-09-24 | IM-0 | [plan](plans/identity-minting.md), [status](status/identity-minting.md), 4 Validation Packs |
| implementation-handover-historical | unit |  | dropped 2026-09-20 |  | [status](status/implementation-handover-historical.md) |
| improved-ontology-documentation | unit | OD | built 2026-11-02 | OD-8 | [plan](plans/improved-ontology-documentation.md), [status](status/improved-ontology-documentation.md), 17 Validation Packs |
| insurml-alignment | epic | IMA | planned | IMA-0.1 | [plan](plans/insurml-alignment.md), [status](status/insurml-alignment.md) |
| iri-patterns-post-3866b21-remediation | unit |  | merged 2026-09-23 |  | [status](status/iri-patterns-post-3866b21-remediation.md) |
| knowledge-index | unit |  | building 2026-10-26 |  | [status](status/knowledge-index.md) |
| lattice-tutorial | multi-slice unit |  | building 2026-11-06 | TUT-1 | [plan](plans/lattice-tutorial.md), [status](status/lattice-tutorial.md) |
| ledger | unit | LG | built 2026-11-23 | LG-3 | [plan](plans/ledger.md), [status](status/ledger.md), 27 Validation Packs |
| llm-training-mtp | unit |  | merged 2026-09-20 |  | [status](status/llm-training-mtp.md) |
| mork-package-split | unit |  | merged 2026-09-20 |  | [status](status/mork-package-split.md) |
| mork-transforms | multi-slice unit |  | built 2026-10-30 |  | [plan](plans/mork-transforms.md), [status](status/mork-transforms.md) |
| mtp-execution | unit |  | merged 2026-09-20 |  | [status](status/mtp-execution.md) |
| multi-store-architecture | unit | MSA | building 2026-12-04 | MSA-I2 | [plan](plans/multi-store-architecture.md), [status](status/multi-store-architecture.md), 31 Validation Packs |
| multi-store-conformance | unit | MSC | merged 2026-10-29 |  | [plan](plans/multi-store-conformance.md), [status](status/multi-store-conformance.md), 5 Validation Packs |
| normative-rule-substrate | multi-slice unit | NRS | blocked | NRS-2 | [plan](plans/normative-rule-substrate.md), [status](status/normative-rule-substrate.md) |
| ontology-remediation | phase | OR | built 2026-10-28 | OR-0 | [plan](plans/ontology-remediation.md), [status](status/ontology-remediation.md) |
| ontology-root-relocation | unit |  | merged 2026-09-20 |  | [status](status/ontology-root-relocation.md), [review](review/ontology-root-relocation-review.md) |
| ontology-semantic-versioning | unit |  | built 2026-11-03 |  | [plan](plans/ontology-semantic-versioning.md), [status](status/ontology-semantic-versioning.md) |
| persistence-compiler-iri-sync | unit | PCI | built 2026-09-25 | PCI-1 | [plan](plans/persistence-compiler-iri-sync.md), [status](status/persistence-compiler-iri-sync.md), 5 Validation Packs |
| persistence-delta-replace | multi-slice unit | DR | building 2026-11-01 | DR-1 | [plan](plans/persistence-delta-replace.md), [status](status/persistence-delta-replace.md), 4 Validation Packs |
| phase-0-1-handoff | unit |  | merged 2026-09-20 |  | [status](status/phase-0-1-handoff.md) |
| phase-0-status | unit |  | built 2026-10-10 | PLT-0.1.1 | [status](status/phase-0-status.md) |
| phase-1-status | unit |  | blocked 2026-09-22 |  | [status](status/phase-1-status.md) |
| phase-2-handoff | unit |  | merged 2026-09-20 |  | [status](status/phase-2-handoff.md) |
| phase-2-status | unit |  | planned |  | [status](status/phase-2-status.md) |
| phase-3-handoff | unit |  | merged 2026-09-20 |  | [status](status/phase-3-handoff.md) |
| phase-3-status | unit |  | planned |  | [status](status/phase-3-status.md) |
| phase-4-handoff | unit |  | merged 2026-09-20 |  | [status](status/phase-4-handoff.md) |
| phase-4-status | unit |  | planned |  | [status](status/phase-4-status.md) |
| phase-5-handoff | unit |  | merged 2026-09-20 |  | [status](status/phase-5-handoff.md) |
| phase-6-handoff | unit |  | merged 2026-09-20 |  | [status](status/phase-6-handoff.md) |
| platform-continuation | unit |  | merged 2026-09-20 |  | [status](status/platform-continuation.md), [review](review/platform-continuation-review.md) |
| projection-maintenance | multi-slice unit | PM | built 2026-11-02 | PM-0 | [plan](plans/projection-maintenance.md), [status](status/projection-maintenance.md), 4 Validation Packs |
| python-test-melting | unit |  | built 2026-10-27 |  | [plan](plans/python-test-melting.md), [status](status/python-test-melting.md) |
| rdf-sparql-patterns-remediation | plan |  | merged 2026-09-25 |  | [plan](plans/rdf-sparql-patterns-remediation.md), [status](status/rdf-sparql-patterns-remediation.md) |
| rdf-sparql-patterns-status | unit |  | built 2026-09-22 | RSP-1 | [status](status/rdf-sparql-patterns-status.md) |
| repository-topology-a77 | unit |  | merged 2026-09-20 |  | [status](status/repository-topology-a77.md), [review](review/repository-topology-a77-review.md) |
| spc-package-split | unit |  | merged 2026-09-20 |  | [status](status/spc-package-split.md) |
| studio-publication | multi-slice unit in four phases | PB | built 2026-10-31 | PB-1 | [plan](plans/studio-publication.md), [status](status/studio-publication.md) |
| studio-quality | multi-slice unit | SQ | built 2026-10-31 | SQ-1 | [plan](plans/studio-quality.md), [status](status/studio-quality.md) |
| studio-visual-authoring | multi-slice unit | SVA | built 2026-12-02 | SVA-R0 | [plan](plans/studio-visual-authoring.md), [status](status/studio-visual-authoring.md), 58 Validation Packs |
| studio-worker-liveness | multi-slice unit | WL | built 2026-11-06 | WL-0 | [plan](plans/studio-worker-liveness.md), [status](status/studio-worker-liveness.md) |
| surface-mork-unified-projection | unit |  | merged 2026-09-22 |  | [status](status/surface-mork-unified-projection.md) |
| surface-outstanding-items | unit |  | merged 2026-09-22 |  | [status](status/surface-outstanding-items.md) |
| temporal-binding-consumer-hardening | unit |  | built 2026-09-25 |  | [plan](plans/temporal-binding-consumer-hardening.md), [status](status/temporal-binding-consumer-hardening.md) |
| toolchain-jdk25-python314 | unit |  | merged 2026-09-23 |  | [plan](plans/toolchain-jdk25-python314.md), [status](status/toolchain-jdk25-python314.md) |
| v-rig-studio | multi-slice unit | VS | planned | VS-1 | [plan](plans/v-rig-studio.md), [status](status/v-rig-studio.md) |
| v-rig | unit | VR | merged 2026-11-08 | VR-8 | [plan](plans/v-rig.md), [status](status/v-rig.md), 7 Validation Packs |
| validation-pause-handover | unit |  | dropped 2026-09-20 |  | [status](status/validation-pause-handover.md) |
| validation-status | unit |  | merged 2026-09-20 |  | [status](status/validation-status.md) |
| vocabulary-temporal-binding | unit |  | built 2026-09-25 | VTB-1 | [status](status/vocabulary-temporal-binding.md) |
| vyvid-migration | multi-slice unit | VM | built 2026-11-12 | VM-9 | [plan](plans/vyvid-migration.md), [status](status/vyvid-migration.md), [review](review/vyvid-migration-review.md), 9 Validation Packs |
| windows-portability | unit | XP | built 2026-11-07 | XP-0 | [plan](plans/windows-portability.md), [status](status/windows-portability.md) |
| word-authoring-poc | multi-slice unit | WA | built 2026-10-10 | WA-0 | [plan](plans/word-authoring-poc.md), [status](status/word-authoring-poc.md), 12 Validation Packs |
| work-board | multi-slice unit | WB | built 2026-11-04 | WB-0 | [plan](plans/work-board.md), [status](status/work-board.md) |
| xslt-sidecar | multi-slice unit |  | planned |  | [plan](plans/xslt-sidecar.md), [status](status/xslt-sidecar.md) |

## Work

Every slice on a board, keyed by its id, with the record and section it was read from.

| ID | Claim | Unit | State | Blocked on | Pointer |
|---|---|---|---|---|---|
| AIR-3.1 | AIR-3.1 | applied-insurance-reference | merged 2026-10-14 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-3.2 | AIR-3.2 | applied-insurance-reference | merged 2026-10-14 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-3.3 | AIR-3.3 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-S1 | substrate ADRs, S1 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-S2 | substrate ADRs, S2 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-S4 | substrate ADRs, S4 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-S5 | substrate ADRs, S5 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-S7 | substrate ADRs, S7 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-0.1 | AIR-0.1 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-1.1 | set by R. No version bumps, no tags | applied-insurance-reference | merged 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-1.2 | set by R. Tags `applied-classification-v0.1.0`, `applied-classification-vocab-v0.1.0`, `insurance-common-v0.1.0`, `insurance-common-vocab-v0.1.0` | applied-insurance-reference | merged 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.0 | `insurance/common` and `insurance/peril` converted to literate READMEs, the extractor extended (nested `--layer` paths, `@output-file` on `turtle-vocab`), `prl:DocumentationShape` added (sha | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.1 | set by R: three shape defects fixed at verification. Tags `applied-insurance-peril-shapes-v0.1.0`, `insurance-peril-v0.1.0`, `insurance-peril-vocab-v0.1.0` | applied-insurance-reference | merged 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.2 | peril spec `0.4.0`→`0.5.0` (common import, four sub-property axioms), peril-vocab `0.4.0`→`0.5.0` (70 characteristic/companion concepts, four `voc:boundScheme` bindings). Lists amended beyon | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.3 | peril-vocab's `cause-N`, `cause-T` and `cause-E` regions filled: 90 N concepts, 71 T, 15 E, 176 in total, each with its characteristics, mechanisms, in-family cross-links and, for 16 concept | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.4 | peril-vocab's `cause-H` to `cause-L` regions and `cross-group-links` filled: 37 H concepts, 36 P, 17 C, 10 F, 11 L, bringing the cause scheme to 287 concepts in eight families. Eleven cross- | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.5 | brief written 2026-10-13 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.6 | `common-vocab` `0.5.0`→`0.6.0` (QUDT-aligned units across nine families, four exact conversions, ISO 4217 currencies on `icm-voc:Money`). New document `vocab/peril-intensity.ttl` (own ontolo | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-2.7 | brief written 2026-10-13 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-3.4 | brief written 2026-10-13, AIR-3.4-Q1 and Q2 decided 2026-10-14 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-3.5 | moved from R on 2026-10-13 (lanes §2). Brief written the same day | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.1 | new module `ontology/applied/insurance/exposure/` (`aeo:`), literate from the start: exposure set, location, legal entity, control, asset, interest, valuation, seven scheme contracts, nine p | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.2 | zones, pool participation, assessments and attribute values: six zone contracts, designation source/assessment kind/profile family contracts and schemes, value forms and spaces, and an attri | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.2a | TD-49 fixed, scope widened by the maintainer to every inverse-functional property of the module: eight properties made plain, `aeo:MembershipShape` withdrawn, `examples/versions.ttl` added.  | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.2b | **built on the formal-methods Track H branch `claude/nice-bohr-pmj43u` as AIR-66 (TD-66), to bring across** (see "Handover from formal-methods Track H" below): an exposure version is never e | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.3 | dependencies, peril metrics, metric comparisons and exposure units in the exposure module: spec, six schemes and contracts, two contracts with no reference scheme, four value spaces, nine sh | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.4 | `insurance/common` 0.5.0→0.6.0 (loss event, class of business, GLIDE key scheme) with importers re-pinned, and the exposure module's losses, cause chains with effective and defaulted charact | applied-insurance-reference | built 2026-11-02 |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.5 | brief written 2026-10-13 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-4.6 | brief written 2026-10-13 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.1 | `ctr:TermParameter ⊑ ins:Qualifier`, parameter kind scheme with governed admission (an unadmitted kind is carried but not evaluated) | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.2 | limit, retention, defence cost, claims basis, waiting, indemnity and extended reporting parameters | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.3 | aggregate, occurrence grouping, reinstatement, trigger, collateral, pool share, premium and declaration parameters | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.4 | term relations and bundle shapes per term function | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.5 | party role parameters and direction derivation over roles and the exposure relationship graph, with the D&O example | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.6 | defect catalogue as shapes | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.7 | route R2: compile one check family into Capacity runtime forms, parity suite against R1, no write-back | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.8 | insurance renderings of the policy scenarios of the CCS sketch §10 (the PKG rows: S10 to S14, S18 to S26, S28, S29, S33, S34, S37, S42 and the shared rows), as examples with expected decisio | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-5.9 | the LMA WIM profile in `applied/insurance/wording/` (CCS decision CC-D3): the four levels as element types, their containment rules as shapes, the LMA typing schemes and `applicableTo`. Open | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.1 | brief written 2026-10-13, AIR-6.1-Q1 decided 2026-10-14 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.10 | AIR-6.10 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.11 | AIR-6.11 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.12 | AIR-6.12 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.2 | AIR-6.2 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.3 | AIR-6.3 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.4 | AIR-6.4 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.5 | AIR-6.5 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.6 | AIR-6.6 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.7 | AIR-6.7 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.8 | AIR-6.8 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.9 | AIR-6.9 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W0 | AIR-6.W0 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W1 | the CRS v5.2 claims bordereau: representation scheme with field codes confirmed against Lloyd's user guide, mapping graph, spreadsheet-to-CSV conversion, source graph, golden fixtures we aut | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W2 | reconciliation rules as data: identity by keys, movements from snapshots with the inconsistency check (G1), statuses as the sender's assertions (G4), code lifting (G5), image differences (G2 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W3 | the bordereau's egress kit on the sidecar, on record time, with its lowering report and per-recipient minimisation. Milestone M8 | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W4 | ACORD `ClaimsNotificationAddRq` ingress and its response message, kept where WF-Q5 decides | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W5 | ISO 20022 `pain.001` egress from payment movements, `pain.002` and `camt.054` ingress as facts on movements | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W6 | HL7 FHIR `Claim` ingress and `ClaimResponse` egress for health claims | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-6.W7 | the S.19.01 xBRL-XML instance as a sidecar kit over AIR-6.11's cells | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.0 | examples first: one programme (a primary and two excess layers, one excess on two lines, a follow-form and a drop-down) placed on MRC-style contracts, with the layers as sections of one MRC, | applied-insurance-reference | planned | P7-Q1 to P7-Q3 answered | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.1 | the programme module, `ontology/applied/insurance/programme/`: programme, tower, layer, the instruments on a layer, lines with written and signed shares and a role, each line's formation sta | applied-insurance-reference | planned | AIR-7.0, P7-Q5, Ensemble ES-4 and ES-5, Ledger LG-2 and LG-Q3, CCS C9 | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.10 | interim cover and policy intake: the concepts "interim cover" (altLabels "binder"@en-US, "policy binder"@en-US) and "binding authority" (altLabel "binder"@en-GB), each with a scope note nami | applied-insurance-reference | planned | AIR-7.1, Ensemble ES-9, CCS C16b | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.2 | market responses: the four kinds, commitment, precision and completeness, a response provisionally placed on a layer, the lifecycle as regimes, and a worked view of a programme's placed capa | applied-insurance-reference | planned | AIR-7.1, CCS HQ-1 decided, SPC for the choreography | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.3 | substrate: conditions over observed values (vehicles sketch §4.1, RV-1) | applied-insurance-reference | planned | AIR-7.0, an ADR | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.4 | substrate: allocation with conservation (vehicles sketch §4.2, RV-2), built as Ledger slice LG-4 | applied-insurance-reference | planned | AIR-7.0, Ledger LG-2 and LG-Q3 | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.5 | the vehicle module (RV-3), a vehicle as an ensemble | applied-insurance-reference | planned | AIR-7.3, Ledger LG-4, Ensemble ES-6 | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.6 | vehicles evaluated end to end (RV-4) | applied-insurance-reference | planned | AIR-7.5, CCS C12 | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.7 | Capacity's future (P7-Q4), if the answer changes the module | applied-insurance-reference | planned | P7-Q4 | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.8 | optional: a synthetic data generator for MORK whose ground truth targets the public applied modules (exposure, peril, programme) | applied-insurance-reference | planned | AIR-7.1 | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-7.9 | the MRC module, `ontology/applied/insurance/mrc/` (P7-Q6): the unique market reference, the MRC's sections (risk details, information, security details with each insurer's or panel's own pag | applied-insurance-reference | planned | AIR-7.1, Ensemble ES-5 and ES-7 (which follows ES-6), P7-Q6 | docs/developer/status/applied-insurance-reference.md#machine-r |
| AIR-DT1 | the tests for slices built while testing is deferred, from AIR-4.2a. Test plans collected in the Phase 4 plan | applied-insurance-reference | planned |  | docs/developer/status/applied-insurance-reference.md#machine-r |
| AOR-1 | AOR-1 | applied-ontology-readiness | built 2026-09-25 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-2 | to AOR-4 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-3 | to AOR-4 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-4 | to AOR-4 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-5 | to AOR-9 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-6 | to AOR-9 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-7 | to AOR-9 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-8 | to AOR-9 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-9 | to AOR-9 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-3b | AOR-3b | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-12 | AOR-12 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-13 | AOR-13 | applied-ontology-readiness | merged 2026-11-02 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-10 | AOR-11 | applied-ontology-readiness | built 2026-09-25 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-11 | AOR-11 | applied-ontology-readiness | built 2026-09-25 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-14 | to AOR-16 | applied-ontology-readiness | built 2026-09-25 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-15 | to AOR-16 | applied-ontology-readiness | built 2026-09-25 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-16 | to AOR-16 | applied-ontology-readiness | built 2026-09-25 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| AOR-17 | AOR-17 | applied-ontology-readiness | built 2026-09-25 |  | docs/developer/status/applied-ontology-readiness.md#slices |
| ASC-1 | the literate grammar's property columns in individuals tables, the conventions document and their tests | asset-class | built 2026-11-08 |  | docs/developer/status/asset-class.md#board |
| ASC-2 | the module `applied/asset-class/`, its README, spec, vocab, shapes, examples, tests and catalogue entries | asset-class | built 2026-11-08 |  | docs/developer/status/asset-class.md#board |
| ASC-3 | exposure adopts the edition, its examples and the asset shape's mobility rules | asset-class | built 2026-11-08 |  | docs/developer/status/asset-class.md#board |
| ADM-0 | a sketch that answers ADM-Q1 to ADM-Q3 with their options and what each costs | component-administration | planned |  | docs/developer/status/component-administration.md#position |
| ADM-1 | the studio writer's health read: group membership, partitions held, offset last stored for each, thread alive | component-administration | planned | ADM-0, MSA-F10 | docs/developer/status/component-administration.md#position |
| ADM-2 | a broker reconciled with the topology contract, listing what it would remove before removing it | component-administration | planned | ADM-0 | docs/developer/status/component-administration.md#position |
| ADM-3 | a sketch of component configuration, how a setting reaches a running component by a file, a deployment's own tool, or a studio module with a sidecar and a control plane (ADM-Q4), with MSA-F1 | component-administration | planned | ADM-0 | docs/developer/status/component-administration.md#position |
| CCS-0 | A-112, A-113, A-01 and ADR-A-C2 addenda | computable-contract-substrate | merged 2026-11-02 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-1 | A-104 | computable-contract-substrate | merged 2026-11-02 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-2 | A-106 | computable-contract-substrate | merged 2026-11-02 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-3 | Wording spec, vocab and shapes | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-4 | Wording tables, assembly, variable values | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-5 | Wording amendments, law shapes, how-to | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-10 | Behaviour split and layer flip | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-10a | import guard | computable-contract-substrate | merged 2026-10-29 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-11 | runtime records, occasions, initial states | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-11a | nested states, history, concurrent regimes | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-F1 | external and natural keys (ADR-A114) | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-6 | instrument, terms, the five relations, parties, content | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-7b | terms in time | computable-contract-substrate | merged 2026-10-06 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-7c | what terms are, and who they bind (split from CCS-7b) | computable-contract-substrate | merged 2026-10-27 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-8 | values in stated meaning, Wording references by identity | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-8b | values in stated meaning, Wording references by identity | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9a | amendments, assents and taking effect | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.0 | Eligibility sources, legal acts, additivity | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.1 | Eligibility sources, legal acts, additivity | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.2 | Eligibility sources, legal acts, additivity | computable-contract-substrate | merged 2026-10-10 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-6a.1 | untimed closures (ADR-A105): the model and reference semantics | computable-contract-substrate | tagged 2026-10-12 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-6a.2 | untimed closures (ADR-A105): the compilers (`executable-v0.7.0`) | computable-contract-substrate | tagged 2026-10-16 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.3 | set comparisons, aggregate bindings, the two kinds of deferral, hierarchical match over a named relation, as CCS-9b.3a, CCS-9b.3b and CCS-9b.3c | computable-contract-substrate | blocked | CCS-9b.3b | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.3a | set comparisons, law L18 (ADR-A145) | computable-contract-substrate | tagged 2026-10-29 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.3b | aggregate bindings, with `qnt:Count` for existence and quorums by number | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.3c | hierarchical match over a named relation, no applicable binding Undetermined | computable-contract-substrate | tagged 2026-10-29 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9b.4 | qualifying rules | computable-contract-substrate | planned | CCS-9b.3b | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9d | materiality | computable-contract-substrate | planned | CCS-9b.4 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-9c | incorporation | computable-contract-substrate | planned | CCS-9d | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-8a | template library | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-16c | remove Party's shares | computable-contract-substrate | planned | CCS-9b.4 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-7a | regimes and gating, split from C7 | computable-contract-substrate | merged 2026-10-05 |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-12 | runtime evaluator | computable-contract-substrate | blocked | CCS-9c, LG-3, ES-3 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-13 | relation plans | computable-contract-substrate | blocked | CCS-9c, AIR-3.3, NRS-1 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-13a | design-time joint satisfiability: slot conditions by reasoner, the task NRS N3 reuses (deferred from CCS-5) | computable-contract-substrate | blocked | NRS-1 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-14 | neutral examples E1 to E4 | computable-contract-substrate | blocked | CCS-8a, CCS-9c, CCS-12 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-15 | neutral examples E5 to E8, and the scenario coverage test | computable-contract-substrate | blocked | CCS-14 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-16 | how-to guides and architecture documents | computable-contract-substrate | blocked | CCS-15 | docs/developer/status/computable-contract-substrate.md#slice-board |
| CCS-17 | handoff: insurance renderings and Open CBAA migration notes | computable-contract-substrate | blocked | CCS-16 | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-1 | HQ-1 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-10 | HQ-10 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-11 | HQ-11 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-12 | HQ-12 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-2 | HQ-2 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-3 | HQ-3 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-4 | HQ-4 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-5 | HQ-5 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-6 | HQ-6 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-7 | HQ-7 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-8 | HQ-8 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| HQ-9 | HQ-9 | computable-contract-substrate | planned |  | docs/developer/status/computable-contract-substrate.md#slice-board |
| DN-0 | probes of each .NET equivalent, and the engine spike: SaxonCS-HE, Jolt.Net, and a simulation on Jena through a server against dotNetRDF in memory | dotnet-services | planned | DN-Q1 | docs/developer/status/dotnet-services.md#slices |
| DN-0k | a decision record, Proposed, and then dotNetRDF in memory as a fourth engine of the conformance runs and of the benchmarks that take an engine list, behind a test-only kit | dotnet-services | built 2026-12-04 |  | docs/developer/status/dotnet-services.md#slices |
| DN-0p | the design-time compilers installed from the tree at a tag and run over a configuration that is not LATTICE's | dotnet-services | planned |  | docs/developer/status/dotnet-services.md#slices |
| DN-1 | a decision record on layout, toolchain, the level of all, parity and the reference, with analyzers as checks and an empty solution that builds | dotnet-services | planned | DN-0 | docs/developer/status/dotnet-services.md#slices |
| DN-2a | the write wire as files: a schema for commands and replies, the limits, rules and name schemes as tables | dotnet-services | planned | `studio-visual-authoring` merged | docs/developer/status/dotnet-services.md#slices |
| DN-2b | the HTTP wire as files: an OpenAPI document, the kind and target tables, the MCP catalogue, a table of refusals | dotnet-services | planned | DN-2a | docs/developer/status/dotnet-services.md#slices |
| DN-2c | stated forms for a skolem name, a timestamp, each number's datatype and the three string orders | dotnet-services | planned | DN-Q3, DN-Q12 | docs/developer/status/dotnet-services.md#slices |
| DN-3a | the harness names an implementation for each component, and the test profile | dotnet-services | planned | DN-Q14 | docs/developer/status/dotnet-services.md#slices |
| DN-3b | vectors for what the caller libraries' vectors do not reach, moved under `contracts/` | dotnet-services | planned |  | docs/developer/status/dotnet-services.md#slices |
| DN-3c | write cases at the writer's seam | dotnet-services | planned | DN-2a, DN-3a | docs/developer/status/dotnet-services.md#slices |
| DN-3d | HTTP cases, the 55 plain ones and the 130 that need the profile | dotnet-services | planned | DN-2b, DN-3a | docs/developer/status/dotnet-services.md#slices |
| DN-3e | run cases, a message in and frames out | dotnet-services | planned | DN-3a, DN-Q15 | docs/developer/status/dotnet-services.md#slices |
| DN-3f | the parity manifest, the pair rule and `check:parity` | dotnet-services | planned | DN-Q10 | docs/developer/status/dotnet-services.md#slices |
| DN-4a | constants and tables generated for Java, Python and C# | dotnet-services | planned | DN-2a, DN-2b, MSA-I12's emitter | docs/developer/status/dotnet-services.md#slices |
| DN-4b | the frame type and validator, the command codec and the settings generated | dotnet-services | planned | DN-4a, ADR-A135 accepted | docs/developer/status/dotnet-services.md#slices |
| DN-5a | `Writer`'s handlers as functions of a state and a command, in Java | dotnet-services | planned | DN-3c | docs/developer/status/dotnet-services.md#slices |
| DN-5b | the run registry as a named state machine, in Java | dotnet-services | planned | DN-3e | docs/developer/status/dotnet-services.md#slices |
| DN-6 | the minting library for .NET | dotnet-services | planned | DN-1, DN-3b, DN-Q13 | docs/developer/status/dotnet-services.md#slices |
| DN-7 | the persistence caller library for .NET | dotnet-services | planned | DN-1, DN-3b, DN-Q16 | docs/developer/status/dotnet-services.md#slices |
| DN-8a | the core's store, model, commands, codec and binder in .NET | dotnet-services | planned | DN-7, DN-4b | docs/developer/status/dotnet-services.md#slices |
| DN-8b | `Writer` in .NET | dotnet-services | planned | DN-8a, DN-5a | docs/developer/status/dotnet-services.md#slices |
| DN-8c | the writer process, milestone M1 | dotnet-services | planned | DN-8b, DN-3a, DN-2c | docs/developer/status/dotnet-services.md#slices |
| DN-9a | the HTTP adapter, static files, the authenticators and the broker's authorisation backend | dotnet-services | planned | DN-8a, DN-3d | docs/developer/status/dotnet-services.md#slices |
| DN-9b | the API's routes | dotnet-services | planned | DN-9a | docs/developer/status/dotnet-services.md#slices |
| DN-9c | the MCP endpoint | dotnet-services | planned | DN-9b | docs/developer/status/dotnet-services.md#slices |
| DN-9d | the job bus, the notifier, the run registry and the relay | dotnet-services | planned | DN-9b, DN-5b, DN-3e | docs/developer/status/dotnet-services.md#slices |
| DN-9e | documents: validation, report and conversion, milestone M2 | dotnet-services | planned | DN-9b, DN-Q5 | docs/developer/status/dotnet-services.md#slices |
| DN-10a | `mork-transforms` in .NET on the engines DN-Q5 chooses | dotnet-services | planned | DN-1, DN-Q5 | docs/developer/status/dotnet-services.md#slices |
| DN-10b | the run worker's shell and kernel in .NET | dotnet-services | planned | DN-10a, DN-8a, DN-3e | docs/developer/status/dotnet-services.md#slices |
| DN-10c | the simulator steps on the engine DN-Q4 chooses, milestone M3 | dotnet-services | planned | DN-10b, DN-7, DN-Q4 | docs/developer/status/dotnet-services.md#slices |
| DN-11 | a model of the write protocol that generates cases | dotnet-services | planned | DN-3c | docs/developer/status/dotnet-services.md#slices |
| DN-12 | a model of the run protocol that generates cases | dotnet-services | planned | DN-5b, DN-11 | docs/developer/status/dotnet-services.md#slices |
| DN-13 | an assessment of a generated kernel, the caller libraries first, for the evaluator plan | dotnet-services | planned | EV-2 or EV-3 | docs/developer/status/dotnet-services.md#slices |
| DN-14 | Compose images, `studio:up`, the guides and the release note for the .NET components | dotnet-services | planned | DN-10c | docs/developer/status/dotnet-services.md#slices |
| DN-15 | a platform library nothing runs today, ported when something first runs it | dotnet-services | planned | a first user | docs/developer/status/dotnet-services.md#slices |
| ES-0 | examples first, as data the model must accept or refuse | ensemble | briefed 2026-10-21 | ADR-A130 accepted | docs/developer/status/ensemble.md#board |
| ES-1 | the layer, its README, ens:Ensemble, ens:Relation and endpoints | ensemble | briefed 2026-10-21 | ES-0 | docs/developer/status/ensemble.md#board |
| ES-2 | the Instrument hook, a measured value or evidence as a recorded fact | ensemble | planned | ES-1 | docs/developer/status/ensemble.md#board |
| ES-3 | K2 and K3, dependency and priority, evaluation units below the instrument | ensemble | planned | ES-2, Ledger LG-2 | docs/developer/status/ensemble.md#board |
| ES-4 | K6, shared resources, the derivation from the terms that draw on an account | ensemble | planned | ES-3, Ledger LG-2, LG-Q3, LG-Q4 | docs/developer/status/ensemble.md#board |
| ES-5 | K4, portions and shares | ensemble | planned | ES-3, LG-Q6 | docs/developer/status/ensemble.md#board |
| ES-6 | K5 and the ensemble's life, formation, membership by rule | ensemble | planned | ES-3, ES-Q5 | docs/developer/status/ensemble.md#board |
| ES-7 | K8, representation, authorities one per subject | ensemble | planned | ES-6, CCS C9's consent rules (HQ-5), the terms digest (evaluator plan EV-9) | docs/developer/status/ensemble.md#board |
| ES-8 | K7, contribution, by addendum to ADR-A130 | ensemble | planned | ES-4, Ledger LG-4 | docs/developer/status/ensemble.md#board |
| ES-9 | comparison between instruments, where one replaces or completes another | ensemble | planned | ES-2, CCS C16b | docs/developer/status/ensemble.md#board |
| FMB-1 | kernel and denotation | formal-methods-track-b | built 2026-10-09 |  | docs/developer/status/formal-methods-track-b.md#slices |
| FMB-2 | differential tests against the compilers | formal-methods-track-b | built 2026-10-09 |  | docs/developer/status/formal-methods-track-b.md#slices |
| FMB-2.1 | harden the differential harness, seed a compiler-side fault | formal-methods-track-b | built 2026-10-09 |  | docs/developer/status/formal-methods-track-b.md#slices |
| FMB-2.2 | verify/fix the scheme-less hierarchical-match branch | formal-methods-track-b | built 2026-10-09 |  | docs/developer/status/formal-methods-track-b.md#slices |
| FMB-3 | Surface's regeneration property test, MORK and MCN deferred | formal-methods-track-b | built 2026-10-09 |  | docs/developer/status/formal-methods-track-b.md#slices |
| FMB-4 | evaluation context, CCS C12's conformance kit | formal-methods-track-b | planned | CCS's C12, not yet briefable | docs/developer/status/formal-methods-track-b.md#slices |
| FMB-5 | measured mutation score | formal-methods-track-b | building 2026-10-09 | the mirror gap, or a hand-seeded fallback | docs/developer/status/formal-methods-track-b.md#slices |
| FMC-1 | Alloy skeleton | formal-methods-track-c | built 2026-10-08 |  | docs/developer/status/formal-methods-track-c.md#slices |
| FMC-2 | scheme composition | formal-methods-track-c | built 2026-10-07 | nothing — the overlap-rule *decision* is the maintainer's, not a blocker on this slice's own completion | docs/developer/status/formal-methods-track-c.md#slices |
| FMC-2.1 | well-formedness facts, re-run | formal-methods-track-c | built 2026-10-08 |  | docs/developer/status/formal-methods-track-c.md#slices |
| FMC-2.2 | model the composed scheme, decision-level check | formal-methods-track-c | planned 2026-10-08 |  | docs/developer/status/formal-methods-track-c.md#slices |
| FMC-2.3 | model `ADR-A116`'s own rule against HQ-4/IMA-D4a | formal-methods-track-c | planned 2026-10-08 |  | docs/developer/status/formal-methods-track-c.md#slices |
| FMC-3 | slot exclusivity, SMT | formal-methods-track-c | planned | FMC-2 (done) | docs/developer/status/formal-methods-track-c.md#slices |
| FMC-4 | a design model of ADR-A130, the Ensemble, in Alloy | formal-methods-track-c | built 2026-10-27 |  | docs/developer/status/formal-methods-track-c.md#slices |
| FME-0 | the prelude session `tools/proofs/base/`, `LatticeBase` over the HOL-Library theories every layer's proofs reach for, every layer session parenting on it | formal-methods-track-e | merged 2026-11-09 |  | docs/developer/status/formal-methods-track-e.md#slices |
| FME-1.0 | home, generation tooling | formal-methods-track-e | built 2026-10-09 |  | docs/developer/status/formal-methods-track-e.md#slices |
| FME-1.1 | the kernel, for real | formal-methods-track-e | built 2026-10-06 |  | docs/developer/status/formal-methods-track-e.md#slices |
| FME-1.2 | rounding and residual theorem | formal-methods-track-e | dropped 2026-10-07 | track B's B4, which waits on CCS's C12 | docs/developer/status/formal-methods-track-e.md#slices |
| FME-1.3 | binding resolution | formal-methods-track-e | planned | track C's C2 is **done**, but the overlap-rule decision it surfaced, and the Vocabulary ADR IMA-D4a names, are not yet made/drafted (track C's own status) | docs/developer/status/formal-methods-track-e.md#slices |
| FME-1.4 | harden the gate and the kernel theory | formal-methods-track-e | built 2026-10-09 |  | docs/developer/status/formal-methods-track-e.md#slices |
| FME-2 | to FME-5 | formal-methods-track-e | planned | E1 | docs/developer/status/formal-methods-track-e.md#slices |
| FME-3 | to FME-5 | formal-methods-track-e | planned | E1 | docs/developer/status/formal-methods-track-e.md#slices |
| FME-4 | to FME-5 | formal-methods-track-e | planned | E1 | docs/developer/status/formal-methods-track-e.md#slices |
| FME-5 | to FME-5 | formal-methods-track-e | planned | E1 | docs/developer/status/formal-methods-track-e.md#slices |
| FMH-2.12 | the rows replace, selected by capability, LR-Q1 to LR-Q4. Awaiting the maintainer's review. Validation Pack, plan §4.20 | formal-methods-track-h | built 2026-11-01 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.1 | prefix antichain and overlap check. Validation Pack | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.2a | witness harness, audit witnesses, measured gap list. Validation Pack | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.2b | witnesses for the refusals and warnings. Validation Pack | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.2c | witnesses for the 13 remaining shapes. Validation Pack | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.2d | refuse a multi-valued single-valued property, TD-25. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.3 | static template checks S-3 and S-4. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.4a | refuse a composite boundary with several node properties, H-D4. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.4b | the declaration/implementation gap report. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.4c | a declaration the compiler cannot honour is a warning or a refusal. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.5 | stable labels. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO0 | correct the ownership note and its spike. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO1 | composite replace: payload to the default graph, linear sweep, TD-39, TD-36. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO2 | ADR-A122, drafted as Proposed and since accepted | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO3 | `dal:` vocabulary 0.3.0: `dal:ownership`, reference data. Validation Pack. Release tags created on `main` | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO4 | ownership tree and path compiler, added beside the old walk. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO5 | switch the compiler to the tree, TD-03, TD-35, TD-37, TD-40. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO6 | ownership refusals and the roots-only warning. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO7 | composite create and tombstone delete, TD-04. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO8 | injective graph naming within and across families, TD-38. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-HO9 | ownership documentation and close-out. Validation Pack | formal-methods-track-h | merged 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.0 | ADR-A123. Validation Pack. A123 accepted, ADR-A79 addendum applied | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.1 | the typed IR and its renderer. Five defects fixed. Validation Pack. Its four decisions confirmed. Its suite ran at `1875 passed, 1 xfailed` (2026-10-12) | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.2 | equivalence harness, `bootstrap-version-row` and `append-event` ported. Two review findings fixed. Validation Pack. TD-34 closed for these operations | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2 | typed IR. Split into FMH-2.0 to FMH-2.9 (typed IR sketch §7) | formal-methods-track-h | briefed 2026-10-10 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.3 | named-graph row writers. One review fix. Validation Pack. Plan §4.1. Countersignature items signed 2026-10-12. TD-34 closed for its operations | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.4a | the composite ports. Validation Pack. Plan §4.2 | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.4b | Oxigraph, probes, benchmark. Validation Pack. Decision 1 decided (option D, built in FMH-2.5), and the corrected P1 test countersigned | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.5 | key claims, audits, guard D, the `SELECT` fragment. Autonomously, in six gates. Validation Pack. Plan §4.3. TD-34 closed. every decision taken | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.6 | expected compiled profiles, paper check. Validation Pack. Plan §4.4. Five of eight review questions answered (H-D24 to H-D28), three open (write-up). `mise run build:persistence-expected-pro | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.6b | event slots, patch-log half held, H-D33. The event half, approved by the maintainer and complete. The patch-log half is held. Six expected profiles re-approved, `test_ho6_t14` countersigned. | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.6c | write disciplines. Awaiting the maintainer's review. Validation Pack, plan §4.9. `check:persistence` 2869 passed, 1 xfailed. `check:persistence-oxigraph` 225 passed | formal-methods-track-h | built 2026-10-20 | the review tranche below | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.6d | patch log for in-place families. Planned 2026-10-20, plan §4.10 | formal-methods-track-h | planned | FMH-2.6c's review | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.8c | edges once, faster `members`, record classes, member parts. Decisions, expected profiles and changed tests approved. Validation Pack, plan §4.18. TD-68 closed, TD-67 narrowed | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.9 | Mustache retired, D-12 (a), goldens keyed by operation. Awaiting the maintainer's review. Validation Pack, plan §4.15. No expected profile changed. D-42 to D-49 for ratification | formal-methods-track-h | built 2026-10-21 | the review | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.11a | the Persistence README as a literate specification, graph for graph. Awaiting the maintainer's review. Validation Pack, plan §4.19. 137 reconciled differences, `check:persistence` 4258 passe | formal-methods-track-h | built 2026-10-21 | the review | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.11b | the narrative, the pictures, the gotchas. Awaiting the maintainer's review. Validation Pack, plan §4.19. No graph changed, 49 diagrams render in two themes. D-65 and D-66 for ratification | formal-methods-track-h | built 2026-10-21 | the review, and D-59's split | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.7 | vocabulary and emission. Planned 2026-10-14, plan §4.7 | formal-methods-track-h | planned | H2.7-Q1 to Q4, and FMH-2.6b's merge | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.8 | typed payload, caller checks. Planned 2026-10-14, plan §4.8 | formal-methods-track-h | planned | H2.8-Q1 to Q3, and FMH-2.7's merge | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-3 | specification registry. Outlined in the plan | formal-methods-track-h | planned | FMH-2 preferred first (smaller, more self-contained), not a hard blocker | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-4 | exhaustive cross-axis validation, BDD/SMT. Outline only | formal-methods-track-h | planned | FMH-3 | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-5 | capability-record extension, TLA+/Quint toolchain spike, protocol models A-D. Outline only | formal-methods-track-h | planned | FMH-2 (read/write sets from the IR). ADR-A-FM4 is accepted | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-6 | Isabelle theories: Resolution, Positions, Encoding, Outcomes. Outline only | formal-methods-track-h | planned | H1, FMH-5 for `Outcomes.thy` | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-7 | protocol models E-J. Outline only | formal-methods-track-h | planned | FMH-5, FMH-6 | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-8 | protocol models K-N, grounding. Outline only | formal-methods-track-h | planned | FMH-7 | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-9 | detection-coverage closure, generated audits. Outline only | formal-methods-track-h | planned | FMH-3, FMH-4 | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-10 | runtime monitors. Outline only | formal-methods-track-h | planned | FMH-9 | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-1.2 | FMH-1.2 | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.6e | FMH-2.6e | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.6f | FMH-2.6f | formal-methods-track-h | merged 2026-11-02 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.6g | FMH-2.6g | formal-methods-track-h | built 2026-10-23 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.8a | FMH-2.8a | formal-methods-track-h | built 2026-10-23 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-2.8b | FMH-2.8b | formal-methods-track-h | built 2026-10-23 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FMH-W65 | FMH-W65 | formal-methods-track-h | merged 2026-10-23 |  | docs/developer/status/formal-methods-track-h.md#slices |
| FM-D0 | environments | formal-methods | built 2026-10-06 |  | docs/developer/status/formal-methods.md#track-d |
| FM-D1 | brief | formal-methods | built 2026-10-06 |  | docs/developer/status/formal-methods.md#track-d |
| FM-D2 | Rocq track | formal-methods | built 2026-10-06 |  | docs/developer/status/formal-methods.md#track-d |
| FM-D3 | Isabelle track | formal-methods | built 2026-10-06 |  | docs/developer/status/formal-methods.md#track-d |
| FM-D4 | report | formal-methods | built 2026-10-10 |  | docs/developer/status/formal-methods.md#track-d |
| FM-PF1 | fixes | formal-methods | built 2026-10-07 |  | docs/developer/status/formal-methods.md#track-d |
| FM-0 | track D, the prover spike, the pack that covers FM-D0 to FM-D4 | formal-methods | built 2026-10-06 |  | docs/developer/status/formal-methods.md#track-d |
| FM-CG1 | code generation from the layer models, `spikes/isabelle-layers`: thirteen proved layer theories, two code-generation theories, Haskell, SML and Scala exports, Eligibility's decision table ex | formal-methods | merged 2026-11-02 |  | docs/developer/status/formal-methods.md#track-d |
| FM-CG2 | the generated Haskell as a differential oracle beside the Python reference, under the four conditions the spike's README states | formal-methods | planned | PDD-19 | docs/developer/status/formal-methods.md#track-d |
| GH-0 | GH-0 | git-hooks | built 2026-10-24 |  | docs/developer/status/git-hooks.md#position |
| GH-1 | GH-1 | git-hooks | built 2026-10-24 |  | docs/developer/status/git-hooks.md#position |
| GH-2 | GH-2 | git-hooks | built 2026-10-24 |  | docs/developer/status/git-hooks.md#position |
| GH-3 | GH-3 | git-hooks | built 2026-10-24 |  | docs/developer/status/git-hooks.md#position |
| GH-4 | GH-4 | git-hooks | built 2026-10-24 |  | docs/developer/status/git-hooks.md#position |
| GH-5 | test suites leave the hooks: the studio's browser gate runs by convention before a merge, and a hook runs quick static checks only | git-hooks | built 2026-11-03 |  | docs/developer/status/git-hooks.md#position |
| GH-6 | the knowledge index leaves the post-merge hook: the index rebuilds itself when next asked, and the hook regenerates the work board's regions only | git-hooks | built 2026-11-18 |  | docs/developer/status/git-hooks.md#position |
| IM-0 | ADR-A82 amendment, ADR-A84, licence tracking, contracts and schemas, anchor vectors, specification skeleton | identity-minting | built 2026-09-24 |  | docs/developer/status/identity-minting.md#is-this-unit-complete |
| IM-1 | Vocabulary, compiler recipe emission, `dal:claimsConstraint` checks, `export-recipes` | identity-minting | built 2026-09-24 |  | docs/developer/status/identity-minting.md#is-this-unit-complete |
| IM-2 | Pinned Unicode 16.0 tables, Python library, vector generation | identity-minting | built 2026-09-24 |  | docs/developer/status/identity-minting.md#is-this-unit-complete |
| IM-3 | Java library, vector coverage of every recipe feature | identity-minting | built 2026-09-24 |  | docs/developer/status/identity-minting.md#is-this-unit-complete |
| IM-4 | Specification completion, READMEs, human walk-through | identity-minting | planned |  | docs/developer/status/identity-minting.md#is-this-unit-complete |
| OD-0 | ADRs, the AGENTS.md rule, the conventions document | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-RC1 | catalogue and reader | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-RC2 | consumers use the reader | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-RC3 | roots, AGENTS.md table, bypass scan | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-1 | scanner and markers | improved-ontology-documentation | merged 2026-11-02 | the maintainer's merge | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-2 | sections 1 to 3 | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-3 | section 6 to OWL | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-4 | section 6 to SHACL | improved-ontology-documentation | merged 2026-11-02 | the maintainer's review of six decisions taken alone | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-5 | generated regions | improved-ontology-documentation | merged 2026-11-02 | the maintainer's review of six decisions taken alone | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-6 | Eligibility pilot | improved-ontology-documentation | merged 2026-11-02 | the maintainer's review of seven decisions, 32 definitions and two changed tests | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-7 | Vocabulary | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-8 | onward, one per layer | improved-ontology-documentation | planned | OD-7, and for Foundation and Party their part of TD-16 | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-DOC1 | published decisions | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-DOC2 | site sections | improved-ontology-documentation | merged 2026-10-20 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-DOC3 | tutorial and Field Guide review | improved-ontology-documentation | planned | OD-DOC2, `lattice-tutorial` merged | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-DOC4 | the layer interactions record, with its register entries and STD-326 | improved-ontology-documentation | planned |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-RC4 | downstream extension | improved-ontology-documentation | planned | OD-RC3 | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-RC5 | package promotion | improved-ontology-documentation | planned | OD-RC4 | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-RC6 | XML catalogue folded in | improved-ontology-documentation | planned | OD-RC5, a new ADR on ADR-A88 | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-ELC1 | composition operation | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-MC1 | migration check labels | improved-ontology-documentation | merged 2026-11-02 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-VER1 | one release for the substrate | improved-ontology-documentation | merged 2026-10-20 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-DOC2b | working documents out of published pages | improved-ontology-documentation | built 2026-10-20 |  | docs/developer/status/improved-ontology-documentation.md#slices |
| OD-REL1 | first release, 0.18.0 | improved-ontology-documentation | merged 2026-11-02 | the tags, on `main` after the merge | docs/developer/status/improved-ontology-documentation.md#slices |
| IMA-0.1 | engagement brief | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-0.2 | licence and publication record | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-0.3 | ADR, profile | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-0.4 | ADR, bridge tooling and kits | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-0.5 | ADR, transclusion | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-0.6 | ADR, inline parts | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-0.8 | ADR, assembly interface | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-0.7 | alignment edits | insurml-alignment | planned 2026-10-05 |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-1.1 | module skeleton, element type scheme, scheme binding in an insurance binding scope, key schemes for identifiers and LWR codes | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-1.2 | containment shapes generated from InsurML's rules held as data, builder properties | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-1.3 | alignment document, the collision table as fixtures, clean-room component library | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-2.1 | lift kit: XSLT 3.0 normalisation, emission, minted IRIs, identities and keys, provenance | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-2.2 | lower kit: component files, manifests, derived variables for richer conditions | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-2.3 | fidelity table as tests, golden round trips, the MORK record of the structure mapping | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-3.1 | transclusion, law W8, W3 and W5 read through transclusions | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-3.2 | inline parts, W2's fourth form | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-3.3 | references to a persistent identity with display text: **moved to CCS C8b** (2026-10-06), since CCS C8's stated meaning names variables by identity and the text should too. This epic's lift  | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-4.1 | assembly models, the record's new terms (`wrd:assembledUnder`, resolution and numbering records), diagnostics for each stage, laws WA-1 to WA-7 | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-4.1a | assembler interface and the baseline adapter: Eligibility-decided inclusion with three values and declared treatments, alternatives, transclusions, resolution records | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-4.1b | InsurML assembly model in the profile, and the InsurML adapter over the lifted graph | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-4.2 | parity suite: baseline against InsurML adapter, and InsurML adapter against InsurML's processor, over every fixture configuration | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-4.3 | renderer and numbering, with the rule chosen for Q32 | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-4.4 | verification passes: references in every configuration, dependency acyclicity. Alternatives for every condition kind join when CCS C13a lands | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| IMA-4.5 | optimisation passes: question plans, dead components, specialisation | insurml-alignment | planned |  | docs/developer/status/insurml-alignment.md#phase-0 |
| TUT-0 | the page, its layout, the home page links and `check:tutorial-snippets` | lattice-tutorial | merged 2026-11-06 |  | docs/developer/status/lattice-tutorial.md#position |
| TUT-1 | chapters 0 to 3 | lattice-tutorial | built 2026-10-15 |  | docs/developer/status/lattice-tutorial.md#position |
| TUT-2 | chapters 4 to 6 | lattice-tutorial | built 2026-10-15 |  | docs/developer/status/lattice-tutorial.md#position |
| TUT-3 | chapters 7 to 9 | lattice-tutorial | built 2026-10-16 |  | docs/developer/status/lattice-tutorial.md#position |
| TUT-4 | chapters 10 to 13 | lattice-tutorial | built 2026-10-16 | the maintainer's end-to-end reading (TUT4-05) | docs/developer/status/lattice-tutorial.md#position |
| TUT-5 | the tutorial refreshed onto `main`: excerpts, the site's rules, Ledger in chapter 10. Validation Pack | lattice-tutorial | built 2026-11-05 |  | docs/developer/status/lattice-tutorial.md#position |
| TUT-6 | the Configuration Studio guide's groundwork: the studio run, the routes in and out tested, the page, layout and site section, the worked sample and its test, the screenshot task (plan §9) | lattice-tutorial | building 2026-11-06 |  | docs/developer/status/lattice-tutorial.md#position |
| TUT-7 | the guide's modules 1 to 4 | lattice-tutorial | briefed 2026-11-06 | TUT-6 | docs/developer/status/lattice-tutorial.md#position |
| TUT-8 | the guide's modules 5, 6 and 11 | lattice-tutorial | briefed 2026-11-06 | TUT-6 | docs/developer/status/lattice-tutorial.md#position |
| TUT-9 | the guide's modules 7 to 10 | lattice-tutorial | briefed 2026-11-06 | TUT-6 | docs/developer/status/lattice-tutorial.md#position |
| TUT-10 | the guide's modules 12, 13 and the quick reference | lattice-tutorial | briefed 2026-11-06 | TUT-6 | docs/developer/status/lattice-tutorial.md#position |
| LG-0 | examples, as data the model must accept or refuse, from licensing, lending and grants | ledger | merged 2026-10-27 |  | docs/developer/status/ledger.md#board |
| LG-1 | the configuration document, the README in ADR-A126's layout with account definitions, the tree, owner kinds and the merge rule scheme | ledger | merged 2026-10-27 |  | docs/developer/status/ledger.md#board |
| LG-2 | the runtime document, postings, balance records, their keys and PROV, the two phases at one position | ledger | merged 2026-11-09 |  | docs/developer/status/ledger.md#board |
| LG-3 | Behaviour's migration, the import, effects onto accounts, threshold regimes over a balance | ledger | planned | LG-2, LG-29 | docs/developer/status/ledger.md#board |
| LG-4 | allocation with conservation, one amount split into postings by a merge rule, the conservation law as a shape | ledger | planned | LG-3 | docs/developer/status/ledger.md#board |
| LG-5 | a benchmark, a generated corpus of account trees and draws at the performance section's volumes, part built ahead of LG-4 | ledger | blocked | LG-4 | docs/developer/status/ledger.md#board |
| LG-6 | the fold investigation of the ledger-folds-and-stores sketch, probes P1 to P6, arms A, B, B0 and C, sharing LG-5's corpus | ledger | planned | LG-5 | docs/developer/status/ledger.md#board |
| LG-7 | the ledger laws mechanised in `tools/proofs/ledger/`, ahead of LG-2 | ledger | merged 2026-11-09 |  | docs/developer/status/ledger.md#board |
| LG-8 | the proofs widened on HOL-Library, LO1 over multisets, LR3 to LR5, LC3 for every step, LM1 | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-9 | the target kernel in the README and the 19 claims proved again on it, restated 2026-11-15 in place of the second widening | ledger | merged 2026-11-18 |  | docs/developer/status/ledger.md#board |
| LG-10 | the residual rule's published definition corrected, one unit at a time to the first proposals in order | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-11 | conversion leaves the ledger, the conversion terms removed. Validation Pack | ledger | built 2026-11-19 |  | docs/developer/status/ledger.md#board |
| LG-12 | which draws an account accepts, a shape for compatibility and representability. Validation Pack | ledger | built 2026-11-19 | LG-11 | docs/developer/status/ledger.md#board |
| LG-13 | the insurance example's cap named for what it is, annual-cap | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-14 | a benchmark of the credit kinds' read cost on every backend | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-15 | LG-14's gaps closed: native Jena on TDB2, checkpoints, the drawn account's clamp, the loop timed apart, the shortcut | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-16 | the cut the writer records, measured in the credit kinds benchmark: credits at two levels of a path, and an ancestor read as a sum less its cuts | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-17 | LG-16's gaps closed: like-for-like read forms, a cut that copies its position, a ceiling above a stated amount, the sketch's tree in an engine, the cost of writing, concurrent writers on Oxi | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-18 | LG-17's follow-ups measured: one writer per ledger against guarded writers, with balances kept by the writer and with batched commits, and the readings of a balance by effective day as known | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-19 | the benchmark's corpora refuse a debit beyond availability, and LG-14 to LG-18 are run again on them | ledger | merged 2026-11-16 | LG-18 | docs/developer/status/ledger.md#board |
| LG-20 | the laws the target kernel gains, in seven groups by definition, restated 2026-11-15 in place of the third widening | ledger | merged 2026-11-18 |  | docs/developer/status/ledger.md#board |
| LG-21 | the target kernel written first, each changed definition once in its decided form, tried on generated cases and reviewed, before any further proof | ledger | merged 2026-11-16 |  | docs/developer/status/ledger.md#board |
| LG-22 | LG-19's follow-ups: rows named by the share they hold, request lists that continue the preload's stream, a refused request measured, two probes for the unexplained results, and current figur | ledger | merged 2026-11-16 | LG-19 | docs/developer/status/ledger.md#board |
| LG-23 | the rounding difference declared, its mapping to the kernel stated once, each way of giving and taking a unit proved to settle to the nearest, and cases that hold it | ledger | merged 2026-11-18 |  | docs/developer/status/ledger.md#board |
| LG-24 | the merge policy node, what an account declares for a merge moved to a policy the account definition refers to | ledger | merged 2026-11-18 |  | docs/developer/status/ledger.md#board |
| LG-25 | postings as decided, with the credit kind, the amount offered, the cut and the running balance, and the balance record removed. Validation Pack | ledger | built 2026-11-19 | LG-11 | docs/developer/status/ledger.md#board |
| LG-26 | merges as decided, with the request, the residual and its account, the seven reasons and the rule for requests of no use in part. Validation Pack | ledger | built 2026-11-19 | LG-25 | docs/developer/status/ledger.md#board |
| LG-27 | the ledger node, its profile and revision, the checkpoint's two totals, and a pass named from its ledger and its evaluation. Validation Pack | ledger | built 2026-11-19 | LG-25 | docs/developer/status/ledger.md#board |
| LG-28 | the account definition as a versioned thing, with the scheme edition it pins. Validation Pack | ledger | built 2026-11-19 | LG-26, LG-27 | docs/developer/status/ledger.md#board |
| LG-29 | the record and the key of an account under a later version of its definition. Sketch, Validation Pack | ledger | built 2026-11-23 | LG-28 | docs/developer/status/ledger.md#board |
| LG-30 | the corrections the review of 2026-11-20 found and the maintainer accepted, and the tests the probes of 2026-11-23 found missing. Validation Pack | ledger | built 2026-11-23 | LG-28 | docs/developer/status/ledger.md#board |
| LG-31 | a credit held to the rule a draw is held to | ledger | planned | LG-12 | docs/developer/status/ledger.md#board |
| LG-32 | a benchmark of a balance read under each way of writing a supersession, for LG-Q52. Validation Pack | ledger | built 2026-11-23 |  | docs/developer/status/ledger.md#board |
| LG-33 | the form of a query for absence, a probe and a finding for TD-178, taken at the end of the unit | ledger | planned |  | docs/developer/status/ledger.md#board |
| LG-34 | the laws and the examples of an account under a later version | ledger | briefed | LG-29, LG-35 | docs/developer/status/ledger.md#board |
| LG-35 | the kernel and its proofs for a supersession | ledger | briefed | LG-28 | docs/developer/status/ledger.md#board |
| MSA-I1 | `spikes/multi-store-shape-census`. 505 node shapes, none closed and bounded, so 0% of sample subjects against the proposed 80%. 134 fail only on closure and reach 43.4% of subjects. Validati | multi-store-architecture | merged 2026-11-18 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I2 | the read-set census, reworked on the owner's ledger. The falsifier does not fire: the ledger's reads across accounts are inside one ledger, and the one firm read from outside, a guard on a b | multi-store-architecture | built 2026-11-18 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I3 | the classification. 27 of 30 dimensions stable as they stand, 3 split by value, and resolution's reasoning filter makes semantic selection read a capability. Validation Pack | multi-store-architecture | merged 2026-11-18 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I4 | four operations lowered. No construct belongs to one dialect, every resource has a relational counterpart, three implicit choices and the event's logical key found. Validation Pack | multi-store-architecture | merged 2026-11-18 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I5a | the shared proof session, `tools/proofs/shared/`, with a position and an amount defined once. `LatticeShared`, ten claims gated, and the ledger's `Agreement.amounts_agree` fails the build wh | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I5 | the prover spike. `spikes/multi-store-model/`, a session on `LatticeShared` with the neutral IR of guarded commands, its `exec`, and eleven laws proved and gated. The interpreter exported to | multi-store-architecture | built 2026-11-23 | MSA-I5a | docs/developer/status/multi-store-architecture.md#position |
| MSA-I6 | `tools/models/multi-store-protocols`. TLA+ models A to D, X1 to X6, Protocol A and the receipts and whole-command models, 88 base and 28 wide configurations in a manifest, run on every platf | multi-store-architecture | built 2026-11-24 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I7 | the ledger benchmark with a PostgreSQL arm. `benchmark/ledger-supersession-read` holds the per-version and per-pass forms in a relational layout of its own on the fixture's server, each read | multi-store-architecture | built 2026-11-23 | the ledger's LG-2 | docs/developer/status/multi-store-architecture.md#position |
| MSA-I8 | one ledger family in PostgreSQL behind the port | multi-store-architecture | planned | MSA-I5, MSA-I6, MSA-I7, MSA-I10, MSA-I14 | docs/developer/status/multi-store-architecture.md#position |
| MSA-I9 | `spikes/multi-store-stream-probes`. A single active consumer is no fence (a cut consumer applied 6 writes after takeover), no deduplication without named producers, and the client's `storeOf | multi-store-architecture | merged 2026-11-18 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I10 | two families in one mapping vocabulary. The mapping, `spikes/multi-store-mapping/`: R2RML and 20 terms of the spike's own hold the ledger's records but the supersession, in nine tables keyed | multi-store-architecture | built 2026-11-24 | MSA-I1, the ledger's LG-2 | docs/developer/status/multi-store-architecture.md#position |
| MSA-I11 | the logical port. Every generated studio write moves onto it as a unit, and the port needs five things the guide's lacks. Jobs and same-request promotion maintenance remain outside it. Valid | multi-store-architecture | merged 2026-11-18 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I12 | `spikes/multi-store-emitted-topology`. One declaration emits both JSON copies byte for byte and states a binding the copies disagree on. Quanta differ from compose's. Validation Pack | multi-store-architecture | merged 2026-11-18 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I13 | a PostgreSQL test fixture, `tools/testing/postgres/`, that runs on Windows, macOS and a cloud session. The server is the `postgresql-binaries` wheel at 16.15, installed through the mirror wi | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F1 | the studio's stream writer stores only offsets it has applied, by stream and offset through the environment, so a stop skips no confirmed write (MSAI9-06). P3a rerun through the writer's cod | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F2 | a batch the store refuses for a reason that a retry cannot change is answered and the stream goes on, and only a store that cannot be reached is retried (MSAI11-05). A refused batch is tried | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F3 | a command id resent with a different body is refused, its digest compared with the one its claim holds (MSAI11-02). The receipt holds the command's own digest, `cst:requestDigest`, since an  | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F4 | the queue topology states each queue's dead-letter binding once, and the Python worker and the Java service declare the same broker objects from it (MSAI12-01). Each queue has `bindsTo` and  | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F5 | the event's logical key names one event, not one append, in the persistence contract (MSAI4-04). The key is `stream, seq, event` in the contract and the persistence spec. Validation Pack | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F6 | a test that a command writing several aggregates, whose later guard fails, leaves nothing a reader acts on and is completed by a resend (MSAI11-01). Six commands tested: nothing a reader act | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F7 | a deletion whose tombstone loses a race to a save of the same part or document still removes it, the tombstone planned again at the revision the save left (MSAF6-01). The receipt follows the | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F8 | a failure of the stream writer's own code is answered as the writer's fault, a 500, and the service answers it 500 (MSA-F2). Still not retried, and a request the store refused keeps its 400. | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F9 | a new document's save that loses the description's guard is answered as a change to send again, read from the document's own row, not as a deleted id (MSAF6-02). Its test found that a save u | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F10 | the stream writer's thread survives a reply or an offset that cannot be sent or stored, and a writer that cannot go on leaves its group, so no partition is held by a member that applies noth | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F11 | a deletion answered from its receipt still removes a row its tombstone lost, so a batch that fails after its update commits is completed by its retry (MSAF7-01) A resend answered from its re | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F12 | a reply built from an exception carries a fixed message, and the exception's text goes to the log with the command's id (MSAF8-01) A refused write and the writer's own failure are answered w | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F13 | the Java topology refuses a queue whose `bindsTo` names no declared exchange, as the Python worker does `Topology` refuses a queue whose `bindsTo` or `deadLettersTo` names an exchange it doe | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F14 | a command's digest separates two bodies that differ in how their blank nodes connect (TD-165). Built only where a studio command's body can hold a blank node `Codec.digest` labels each blank | multi-store-architecture | verified 2026-11-20 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F15 | a creation under a document id that has a version row, live or tombstoned, is refused, and a deletion delivered twice after a lost tombstone is tested (TD-168, TD-171, ADR-A149's addendum, p | multi-store-architecture | built 2026-11-23 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-I14 | a design for the studio's writes that admits no inconsistent state, as options for the maintainer (TD-166, TD-167, TD-169, TD-170, TD-172). Urgent, ahead of every slice that builds a write p | multi-store-architecture | built 2026-11-25 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-F16 | a studio command's digest is the SHA-256 of its body's RDFC-1.0 canonical N-Quads, as ADR-A143 rules, with the work of canonicalising a body bounded and a conformance vector published (PDD-2 | multi-store-architecture | planned | the maintainer's yes to PDD-24 (a) | docs/developer/status/multi-store-architecture.md#position |
| MSA-F17 | the studio writer's attempts, waits and circuit breaking are a deployment's configuration, with a back-off and a breaker, neither of which exists today (ADR-A149's addendum of 2026-11-25, po | multi-store-architecture | briefed 2026-11-25 | MSA-Q32 to MSA-Q34. Decided 2026-11-25: while the breaker is open the writer takes no command off the stream, so the stream keeps each command and its order, nothing is written, and a sender waiting on a reply is answered 503 with a `Retry-After`. A resend carries the same command id, so it is answered from the receipt where the first sending applied after all. Its settings belong to the component-administration unit, ADM-3, at the maintainer's word of the same day | docs/developer/status/multi-store-architecture.md#position |
| MSA-F18 | the generated updates use forms that every conformance engine reads alike, for the five causes of dotNetRDF's persistence failures that have such a form, each shown on four engines and measu | multi-store-architecture | building 2026-12-04 | the maintainer's answers to MSA-Q35, MSA-Q36, MSA-Q37, MSA-Q39 and MSA-Q40, since each of the five forms is stated in a record | docs/developer/status/multi-store-architecture.md#position |
| MSA-F19 | the `persistence` command starts with its declared dependencies. The witness module is imported only when the `witness` subcommand runs, and `persistence witness` is an internal check that r | multi-store-architecture | built 2026-12-04 |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-U1 | the `Unit` value, `in_unit` and the three type rules in `persistence.ir`, with the read and write sets of a unit | multi-store-architecture | planned |  | docs/developer/status/multi-store-architecture.md#position |
| MSA-U2 | the `unit-receipt` builder with its two request-time slots and its optional writer token, the member form of every write operation, their contract kinds and the recorded outputs | multi-store-architecture | planned | MSA-U1 | docs/developer/status/multi-store-architecture.md#position |
| MSA-U3 | `unit(...)` in the Python and Java caller libraries, composing one request with the receipt first and refusing a list of rows that misses a root the members write | multi-store-architecture | planned | MSA-U2 | docs/developer/status/multi-store-architecture.md#position |
| MSA-U4 | the studio's writer sends units. `finish`, `retiredBy`, the resend path of a deletion and MSA-F15's exception go, the receipt is no longer built by hand, and a test enumerates each command's | multi-store-architecture | planned | MSA-U3, MSA-U8 | docs/developer/status/multi-store-architecture.md#position |
| MSA-U5 | the writer token and the planning read. One row for each partition, raised when a writer starts, required by every unit's guard, and read with the batch's receipts (MEC-114) | multi-store-architecture | planned | MSA-U4 | docs/developer/status/multi-store-architecture.md#position |
| MSA-U6 | the patch log's drops become operations of the unit that require its receipt, which pays TD-180 | multi-store-architecture | planned | MSA-U4 | docs/developer/status/multi-store-architecture.md#position |
| MSA-U7 | receipt retention, by age, once no resend can arrive. `housekeep` where the port exists, a job until then | multi-store-architecture | planned | MSA-U4 | docs/developer/status/multi-store-architecture.md#position |
| MSA-U8 | the unit probed under two clients at once, which no probe covers yet. Two writers send units over the same rows, on Fuseki over TDB2 by HTTP and Jena in process at 5.1.0 and 6.2.0, and on Ox | multi-store-architecture | planned |  | docs/developer/status/multi-store-architecture.md#position |
| MSC-1 | `platform/sparql-testkit`, `tools/testing/jena`, `tools/testing/sparql_probes` with the aggregate matrix executed on Jena (352 cells as recorded), `check:conformance`, CAP-91 to CAP-94, an A | multi-store-conformance | merged 2026-10-29 |  | docs/developer/status/multi-store-conformance.md#position |
| MSC-2 | Jena in the persistence engines, `check:persistence-conformance` on rdflib, Oxigraph and Jena (4727 passed), nine Jena failures triaged into TSD-50 to TSD-53 with expectations per engine, on | multi-store-conformance | merged 2026-10-29 |  | docs/developer/status/multi-store-conformance.md#position |
| MSC-3 | Jena in the compilers' engines, conformance per engine for the compilers and Eligibility's reference tests, all passing on Jena first time. TSD-60, TSD-61 (rdflib departures), TD-105 (the pr | multi-store-conformance | merged 2026-10-29 |  | docs/developer/status/multi-store-conformance.md#position |
| MSC-4 | `benchmark/persistence-store-probes`, P3 out of `check:persistence`, TSD-42 rerun with rdflib, STD-290, CAP-97. Jena's column added in MSC-5 | multi-store-conformance | merged 2026-10-29 |  | docs/developer/status/multi-store-conformance.md#position |
| MSC-5 | TSD-42 and TSD-43 on Jena, TSD-Q12, Q18, Q19 narrowed to Fuseki, Q21's `MAX` left to the specification's authors, TSD-54 to TSD-57, `sparql-constraint-query-cost` runs Jena, thirteen upstrea | multi-store-conformance | merged 2026-10-29 |  | docs/developer/status/multi-store-conformance.md#position |
| NRS-2 | Declare the importable rule-body fragment (A-109), revised for stratified state reads (ADR-A104 decision 15) | normative-rule-substrate | blocked | D1, NQ-2 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-4 | Deontic extension of Instrument (A-104, R1) | normative-rule-substrate | dropped 2026-09-30 | CCS C1, C6 to C9 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-1 | Condition composition acyclicity (R4). CCS-13 and CCS-13a wait on it, and CCS does the work (NQ-2) | normative-rule-substrate | blocked | AIR-3.3 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-6 | Scheduled triggers as positioned stimuli (R3), built with CCS C12 | normative-rule-substrate | blocked | CCS C12, NQ-3 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-3 | Self-contradiction design-time check | normative-rule-substrate | blocked | CCS C13a, NQ-2 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-5 | Closure declarations (A-105, R2) | normative-rule-substrate | dropped 2026-10-10 | CCS HQ-6a before CCS-9b.3, HQ-6b before C12 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-7 | Measure the OASIS conformance corpus | normative-rule-substrate | blocked | CCS C9, NRS-1 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-8 | Breach-chain checks (Behaviour records and evaluator moved to CCS C11, C12) | normative-rule-substrate | blocked | CCS HQ-6b, C12, C13, NQ-3 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-9 | Multi-axis temporal scope (A-108) | normative-rule-substrate | blocked | **D4, Phase 2 complete** | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-10 | Norm priority and defeasibility (A-107) | normative-rule-substrate | planned | D5 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-11 | Controlled-English rendering (R5) | normative-rule-substrate | planned | ingestion vision Phase 2 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-12 | LegalRuleML and ODRL interchange (A-111) | normative-rule-substrate | planned | a trigger from the plan's §2 | docs/developer/status/normative-rule-substrate.md#slice-board |
| NRS-13 | US Code §504 acceptance milestone | normative-rule-substrate | planned | all of the above | docs/developer/status/normative-rule-substrate.md#slice-board |
| OR-0 | OR-0 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-1 | OR-1 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-2 | OR-2 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-4 | OR-4 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-3 | OR-3 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-5 | OR-5 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-7 | OR-7 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-6 | OR-6 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-8 | OR-14 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-14 | OR-14 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-9 | OR-9 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-12 | OR-12 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-18 | OR-18 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-7b | OR-7b | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-10 | OR-10 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-11 | OR-11 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-13 | OR-13 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-15 | OR-15 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-16 | OR-16 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-17 | OR-17 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| OR-19 | OR-19 | ontology-remediation | built 2026-10-28 |  | docs/developer/status/ontology-remediation.md#position |
| PCI-1 | Dataset-level epoch guard (G1 — correctness) | persistence-compiler-iri-sync | built 2026-09-23 |  | docs/developer/status/persistence-compiler-iri-sync.md#slice-status |
| PCI-2 | Ordering/receipt/concurrency/aggregate-boundary extension properties + meta-topology sharding (G5, G6) | persistence-compiler-iri-sync | built 2026-09-23 |  | docs/developer/status/persistence-compiler-iri-sync.md#slice-status |
| PCI-3 | Identity minting profile resolution (G2) | persistence-compiler-iri-sync | built 2026-09-23 |  | docs/developer/status/persistence-compiler-iri-sync.md#slice-status |
| PCI-4 | Privacy/erasure profile + cross-profile compatibility (G3 partial, G4) | persistence-compiler-iri-sync | built 2026-09-25 |  | docs/developer/status/persistence-compiler-iri-sync.md#slice-status |
| PCI-5 | Uniqueness `onViolation` reconciler operations, `mergeRelation`, `ClaimScheme` `dal:Dual` rotation, registry-token digest relaxation (G7) | persistence-compiler-iri-sync | built 2026-09-25 |  | docs/developer/status/persistence-compiler-iri-sync.md#slice-status |
| PCI-6 | Documentation close-out | persistence-compiler-iri-sync | built 2026-09-25 |  | docs/developer/status/persistence-compiler-iri-sync.md#slice-status |
| DR-1 | the vocabulary, the delta builders, the kind and the selection | persistence-delta-replace | built 2026-11-02 | the review | docs/developer/status/persistence-delta-replace.md#slices |
| DR-2 | both caller libraries' checks and vectors, the caller obligations as standards | persistence-delta-replace | built 2026-11-02 | the review | docs/developer/status/persistence-delta-replace.md#slices |
| DR-3 | the studio's writer on the generated delta replace | persistence-delta-replace | building 2026-11-01 |  | docs/developer/status/persistence-delta-replace.md#slices |
| DR-4 | `replace-whole`, `load-whole` and the state digest, carried over from the studio line | persistence-delta-replace | built 2026-11-02 | the review | docs/developer/status/persistence-delta-replace.md#slices |
| PLT-0.1.1 | PLT-0.1.1 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.2 | PLT-0.1.2 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.3 | PLT-0.1.3 | phase-0-status | built 2026-10-10 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.4 | PLT-0.1.4 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.5 | PLT-0.1.5 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.6 | PLT-0.1.6 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.7 | PLT-0.1.7 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.8 | PLT-0.1.8 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.9 | PLT-0.1.9 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.10 | PLT-0.1.10 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.11 | PLT-0.1.11 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.12 | PLT-0.1.12 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.13 | PLT-0.1.13 | phase-0-status | built 2026-09-23 |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.14 | PLT-0.1.14 | phase-0-status | planned |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.1.15 | PLT-0.1.15 | phase-0-status | planned |  | docs/developer/status/phase-0-status.md#slice-status |
| PLT-0.2r | PLT-0.2r | phase-0-status | planned |  | docs/developer/status/phase-0-status.md#slice-status |
| PM-0 | the rename of PM-Q8 across the studio | projection-maintenance | built 2026-11-01 |  | docs/developer/status/projection-maintenance.md#slices |
| PM-1 | the surface backend, a clear and a fill for each promotion | projection-maintenance | built 2026-11-01 |  | docs/developer/status/projection-maintenance.md#slices |
| PM-2 | the writer keeps each source's promotions in its own request | projection-maintenance | built 2026-11-01 |  | docs/developer/status/projection-maintenance.md#slices |
| PM-3 | CloudEvents for the writers' and workers' job updates | projection-maintenance | built 2026-11-01 |  | docs/developer/status/projection-maintenance.md#slices |
| PM-3a | the probes of the broker's Web MQTT and HTTP auth backend | projection-maintenance | built 2026-11-02 |  | docs/developer/status/projection-maintenance.md#slices |
| PM-3b | PM-Q20 (d), the broker's checks of identity and the relay | projection-maintenance | built 2026-11-02 | the review | docs/developer/status/projection-maintenance.md#slices |
| PM-3c | the proxy run of PM-Q22 in the browser gate | projection-maintenance | planned | PM-Q22 | docs/developer/status/projection-maintenance.md#slices |
| PM-4 | the tier 2 maintainer | projection-maintenance | planned | PM-Q13 to PM-Q17 | docs/developer/status/projection-maintenance.md#slices |
| PM-5 | the tier 2 maintainer keeps a promotion's dependents across aggregates | projection-maintenance | planned | PM-4 | docs/developer/status/projection-maintenance.md#slices |
| RSP-1 | Core patterns | rdf-sparql-patterns-status | built 2026-09-22 |  | docs/developer/status/rdf-sparql-patterns-status.md#slice-status |
| RSP-2 | Substrate and compiler | rdf-sparql-patterns-status | built 2026-09-22 |  | docs/developer/status/rdf-sparql-patterns-status.md#slice-status |
| RSP-3 | Housekeeping first cut | rdf-sparql-patterns-status | planned |  | docs/developer/status/rdf-sparql-patterns-status.md#slice-status |
| PB-1 | a job's input and its findings | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-2 | the `Authenticator` seam, `local` and `oidc` | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-3 | a workspace's owner and mode | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-4 | the `cst:` publication terms and the `publish` job | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-5 | the registry's read API and browser | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-6 | a workspace's dependencies, followed or pinned | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-7 | fenced imports stored once by digest | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-8 | artefacts naming their sources, the bundle export | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-9 | vocabulary bindings that select a published edition | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-10 | a brief, the working store as persistence profiles | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-11 | the Java caller library | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-12 | the studio's persistence profile | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-13 | the operations layer, `StudioOperations` | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-14 | the writer's workspace commands on PB-13 | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-15 | the registry on PB-13 | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-16 | the migration of a store written before phase D | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| PB-17 | the projections of ADR-A149 decision 14 | studio-publication | built 2026-10-31 |  | docs/developer/status/studio-publication.md#slices |
| SQ-1 | the harness, a topology from a declared configuration | studio-quality | built 2026-10-31 |  | docs/developer/status/studio-quality.md#slices |
| SQ-2 | reports in git, the compare task, the `studio-api` scenario | studio-quality | built 2026-10-31 |  | docs/developer/status/studio-quality.md#slices |
| SQ-3 | component benchmarks | studio-quality | planned |  | docs/developer/status/studio-quality.md#slices |
| SQ-4 | the model and the Hypothesis state machine | studio-quality | planned |  | docs/developer/status/studio-quality.md#slices |
| SQ-5 | a Jepsen test against the Compose topology | studio-quality | planned |  | docs/developer/status/studio-quality.md#slices |
| SQ-6 | Locust load runs with reports | studio-quality | planned |  | docs/developer/status/studio-quality.md#slices |
| SVA-R0 | probes of the broker for content frames | studio-visual-authoring | built 2026-11-13 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-R1 | the decision record, the contract's Runs section, the topology and the fake service's runs | studio-visual-authoring | built 2026-11-15 | SVA-R0 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-R2 | the service's runs: pending entries, the relay's run sink, the waiting sink, the limits | studio-visual-authoring | built 2026-11-16 | SVA-R1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-R3 | the run worker, from the transforms worker | studio-visual-authoring | built 2026-11-17 | SVA-R1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-R4 | the browser's run controller and the dock's run pane | studio-visual-authoring | built 2026-11-16 | SVA-R1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-R4a | the runs contract corrected from what its first client found, and the client brought into line | studio-visual-authoring | built 2026-11-16 | SVA-R4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-U1 | columns the author collapses and resizes, kept in the browser | studio-visual-authoring | built 2026-11-16 | SVA-R4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-R5 | the run protocol's failure cases on the real stack | studio-visual-authoring | built 2026-11-17 | SVA-R2, SVA-R3, SVA-R4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B1 | catalog reading, ontology headers, the import closure and its plan | studio-visual-authoring | built 2026-11-12 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B2a | several imports held by one write, each with its ontology and version IRI | studio-visual-authoring | built 2026-11-12 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B2b | LATTICE's documents served by IRI, and the missing import warning | studio-visual-authoring | built 2026-11-13 | SVA-B2a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B2c | the browser's live validation takes the baseline | studio-visual-authoring | built 2026-11-16 | SVA-B2b | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B2d | the writer reads an import's content from its fence job, and the jobless fence command goes | studio-visual-authoring | built 2026-11-16 | SVA-B2a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B3 | the Baseline view's imports list, import dialog and missing report | studio-visual-authoring | built 2026-11-13 | SVA-B1, SVA-B2a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B4 | the import graph | studio-visual-authoring | built 2026-11-13 | SVA-B3, SVA-O1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-B5 | a sample with imports and schemes, the dialog's drop area, and dependencies kept apart in the state | studio-visual-authoring | built 2026-11-16 | SVA-B4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O1 | the canvas kit, with our own layered layout behind one function | studio-visual-authoring | built 2026-11-12 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O2 | the class and object property view and the class hierarchy, with the shapes toggle | studio-visual-authoring | built 2026-11-13 | SVA-O1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O2a | edge labels placed apart, and edges against the layout's direction attached by the sides that face | studio-visual-authoring | built 2026-11-13 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O3 | the axiom reader and the element forms | studio-visual-authoring | built 2026-11-12 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O4 | routing finished: edges bent around nodes, attachments spread, drawings fitted, unlinked nodes placed beside | studio-visual-authoring | built 2026-11-15 | SVA-O2a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O5 | the kit's behaviour held in a browser, and the mapping canvas on the kit's routing | studio-visual-authoring | built 2026-11-15 | SVA-O4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O6 | one reader of shapes for the forms and the drawing | studio-visual-authoring | built 2026-11-15 | SVA-O2 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-O7 | a new node clear of the others, and a label beside an edge shorter than it | studio-visual-authoring | built 2026-11-16 | SVA-O5 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P1 | landing places in a compile job, and the exploded view, read-only | studio-visual-authoring | built 2026-11-17 | SVA-O1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P1a | the compiled profile states where a target's data lands | studio-visual-authoring | built 2026-11-19 | SVA-P1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P1b | the studio reads the compiled profile for where data lands | studio-visual-authoring | built 2026-11-19 | SVA-P1a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P2 | edits on the persistence canvas | studio-visual-authoring | built 2026-12-01 | SVA-P1 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P3 | the persistence simulation executor | studio-visual-authoring | built 2026-11-19 | SVA-R3 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P3a | the caller libraries' confirmation read | studio-visual-authoring | built 2026-11-19 | SVA-P3 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P1c | a general class of landing place | studio-visual-authoring | built 2026-11-19 | SVA-P1a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P4 | the persistence simulator pane | studio-visual-authoring | built 2026-11-19 | SVA-R4, SVA-P1, SVA-P3a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-P5 | an object generated from the boundary shape | studio-visual-authoring | built 2026-11-19 | SVA-P4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S1 | the surface canvas | studio-visual-authoring | built 2026-11-28 | SVA-O2 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2 | the surface simulation executor | studio-visual-authoring | built 2026-11-23 | SVA-P3 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2a | a promotion kept by the compiler's rule across graphs and subclasses | studio-visual-authoring | built 2026-11-23 | SVA-S2 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2b | the first instance of a class names its contracts | studio-visual-authoring | built 2026-11-23 | SVA-S2 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2d | a sketch of a projection backend | studio-visual-authoring | built 2026-11-23 | SVA-S2 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2e | the projection expression vocabulary and the lowering of a derivation | studio-visual-authoring | built 2026-11-24 | SVA-S2d | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2f | `mork_rdf` compiles a derivation | studio-visual-authoring | built 2026-11-24 | SVA-S2e | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2g | graph construction projections | studio-visual-authoring | built 2026-11-24 | SVA-S2f | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2h | join projections | studio-visual-authoring | built 2026-11-24 | SVA-S2f | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2i | expansion projections | studio-visual-authoring | built 2026-11-25 | SVA-S2f | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2j | expansion combined with graph construction | studio-visual-authoring | built 2026-11-25 | SVA-S2i | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S2c | projections lowered and run in a surface step | studio-visual-authoring | built 2026-11-25 | SVA-S2g, SVA-S2h, SVA-S2i, SVA-S2j | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-S3 | the surface simulator pane | studio-visual-authoring | built 2026-11-28 | SVA-S1, SVA-S2, SVA-P4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M1 | the mapping schemes listed on the left | studio-visual-authoring | built 2026-11-12 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M2a | MORK's template library, with `mork_rdf` | studio-visual-authoring | built 2026-12-01 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M2b | template libraries in `mork2rml`, `mork_transforms` and MCN | studio-visual-authoring | built 2026-12-02 | SVA-M2a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M2c | a library as a unit, and a compile that reads libraries | studio-visual-authoring | built 2026-12-01 | SVA-M2a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M2d | the Libraries section | studio-visual-authoring | built 2026-12-02 | SVA-M1, SVA-M2c | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M2e | template cards for the proposer and the MCP server | studio-visual-authoring | built 2026-12-02 | SVA-M2b, SVA-M2c | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M3a | a mapping's queries over an RDF sample, as a run | studio-visual-authoring | built 2026-11-20 | SVA-P3 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M3b | the sample pane | studio-visual-authoring | built 2026-11-20 | SVA-R4, SVA-M3a | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-M4 | the output explorer | studio-visual-authoring | built 2026-11-17 | SVA-O1, SVA-R4 | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-H1 | the stack's secrets in one guarded folder, settings printed redacted, and a guard on reading them | studio-visual-authoring | built 2026-11-15 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-X1 | register rows renumbered past the other branches | studio-visual-authoring | built 2026-11-19 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-X2 | user-facing text under main's standard on naming decisions | studio-visual-authoring | built 2026-11-19 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-X3 | the run queues on the contract-driven topology | studio-visual-authoring | planned | MSA-F4 on `main` | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-X4 | this unit's debt rows renumbered past the other branches | studio-visual-authoring | built 2026-11-23 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-X5 | the secret-read guard's false refusals and its failure when it cannot run | studio-visual-authoring | built 2026-11-26 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-D1 | sample documents for every capability, and the examples README | studio-visual-authoring | built 2026-11-25 |  | docs/developer/status/studio-visual-authoring.md#slices |
| SVA-V1 | the real-stack browser suite, the liveness suite and `mise run check` on the branch | studio-visual-authoring | built 2026-12-02 |  | docs/developer/status/studio-visual-authoring.md#slices |
| WL-0 | the plan, this record, the board | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-1 | reproductions that fail today, the view's fate on remount, a worker's idle memory | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-2 | the job on its own thread, the publisher and acknowledgement across threads | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-3 | the check on delivery, a job that cannot run marked `Failed`, each job logged | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-4 | the held result, reconnecting with a backoff | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-5 | short jobs past long ones | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-6 | a view that attaches to its running job, no stacked validations | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-7 | the status warning, `studio:status`, the operations guide, the ADR addendum | studio-worker-liveness | built 2026-11-05 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-8 | a run that leaves no process behind when its test process is killed | studio-worker-liveness | built 2026-11-06 |  | docs/developer/status/studio-worker-liveness.md#position |
| WL-9 | a late `Failed` never replaces a `Succeeded` | studio-worker-liveness | built 2026-11-06 |  | docs/developer/status/studio-worker-liveness.md#position |
| VS-1 | the `rig-run` job kind, the worker's rig registry and the job's artefacts | v-rig-studio | planned | VS-Q1, VS-Q2 | docs/developer/status/v-rig-studio.md#board |
| VS-2 | the Rigs and Run views | v-rig-studio | planned | VS-1 | docs/developer/status/v-rig-studio.md#board |
| VS-3 | the Diff view | v-rig-studio | planned | VS-2 | docs/developer/status/v-rig-studio.md#board |
| VS-4 | the Case and Readings views | v-rig-studio | planned | VS-2, VS-Q5 | docs/developer/status/v-rig-studio.md#board |
| VS-5 | the Read cases view | v-rig-studio | planned | VS-2 | docs/developer/status/v-rig-studio.md#board |
| VS-6 | the Rulings part and view | v-rig-studio | planned | VS-2, VS-Q4 | docs/developer/status/v-rig-studio.md#board |
| VS-7 | the Projection and Theory views and the local text route | v-rig-studio | planned | VS-2, VS-Q3, VS-Q6 | docs/developer/status/v-rig-studio.md#board |
| VR-1 | the module `ontology/v-rig/`, its vocabulary, shapes, Proposed ADR and catalogue entry | v-rig | merged 2026-11-08 |  | docs/developer/status/v-rig.md#board |
| VR-2 | the synthetic mini-rig, then the lifter with the declared and blind views | v-rig | merged 2026-11-08 |  | docs/developer/status/v-rig.md#board |
| VR-3 | the tracked mapping scheme and the extension seam | v-rig | merged 2026-11-08 |  | docs/developer/status/v-rig.md#board |
| VR-4 | P1, the layer graph against shapes, reasoner and competency queries | v-rig | merged 2026-11-08 |  | docs/developer/status/v-rig.md#board |
| VR-5 | P2 and P3, the generated theory and the test vectors | v-rig | merged 2026-11-08 |  | docs/developer/status/v-rig.md#board |
| VR-6 | P4, findings as RDF with stable ids and the report rendered from them | v-rig | merged 2026-11-08 |  | docs/developer/status/v-rig.md#board |
| VR-7 | the seam for a read case | v-rig | merged 2026-11-08 |  | docs/developer/status/v-rig.md#board |
| VR-8 | competency questions on dates, periods and reporting and on the ledger's decided design, asked of the mini-rig | v-rig | briefed 2026-11-16 |  | docs/developer/status/v-rig.md#board |
| VTB-1 | ADR-A85 proposal, architecture mirror, fixture/test/traceability skeleton | vocabulary-temporal-binding | built 2026-09-25 |  | docs/developer/status/vocabulary-temporal-binding.md#planned-slices |
| VTB-2 | 12 fixtures (11 positive/negative + 1 consumer), `structural.ttl`, `constraints.ttl` | vocabulary-temporal-binding | verified 2026-09-25 |  | docs/developer/status/vocabulary-temporal-binding.md#planned-slices |
| VTB-3 | `tools/vocabulary` resolver + determinism/precedence/conflict tests | vocabulary-temporal-binding | verified 2026-09-25 |  | docs/developer/status/vocabulary-temporal-binding.md#planned-slices |
| VTB-4 | Surface resolves scoped bindings via `vocabulary.resolve` (`tools/surface/src/surface/compile.py`), Eligibility's `HierarchyWellFoundednessShape` checks every scheme a contract could resolve | vocabulary-temporal-binding | built 2026-09-25 |  | docs/developer/status/vocabulary-temporal-binding.md#planned-slices |
| VM-0 | the sketch rewritten, the plan, this record, the INDEX.md region | vyvid-migration | merged 2026-11-06 |  | docs/developer/status/vyvid-migration.md#position |
| VM-1 | the binding, `bootstrap:vyvid`, the comparison | vyvid-migration | merged 2026-11-06 |  | docs/developer/status/vyvid-migration.md#position |
| VM-2 | the index tasks and hooks over `vyd`, AGENTS.md's index section, the addenda | vyvid-migration | merged 2026-11-06 |  | docs/developer/status/vyvid-migration.md#position |
| VM-3 | the quanta and owners extractor, the tests against Вивід, the deletions | vyvid-migration | merged 2026-11-05 |  | docs/developer/status/vyvid-migration.md#position |
| VM-4 | the board tasks and the `work` check over `vyd`, the old tools removed | vyvid-migration | merged 2026-11-05 |  | docs/developer/status/vyvid-migration.md#position |
| VM-5 | the fifteen composed skills, the coverage proven, the citations and pointers | vyvid-migration | merged 2026-11-05 |  | docs/developer/status/vyvid-migration.md#position |
| VM-6 | the moves, the page at the old path, TD-2 cleared | vyvid-migration | merged 2026-11-05 |  | docs/developer/status/vyvid-migration.md#position |
| VM-7 | cloud sessions: the pin at `v0.2.14`, the setup script and its pasted lines, the hook | vyvid-migration | merged 2026-11-06 |  | docs/developer/status/vyvid-migration.md#position |
| VM-8 | cloud setup within its limit: the index first, the rest if time allows, a hook finishes what was skipped | vyvid-migration | merged 2026-11-06 |  | docs/developer/status/vyvid-migration.md#position |
| VM-9 | the quanta by Вивід's own kind, the pin at v0.2.23 | vyvid-migration | built 2026-11-08 |  | docs/developer/status/vyvid-migration.md#position |
| VM-10 | the getting-started guide names the local setup of Вивід | vyvid-migration | built 2026-11-09 |  | docs/developer/status/vyvid-migration.md#position |
| VM-11 | the pin at v0.2.27, and the documents follow it | vyvid-migration | built 2026-11-09 |  | docs/developer/status/vyvid-migration.md#position |
| VM-12 | `bootstrap:erlang`, for the studio's stack in a cloud session | vyvid-migration | built 2026-11-12 |  | docs/developer/status/vyvid-migration.md#position |
| XP-0 | plan, status record, STD-322, STD-323, TD-153 | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| XP-1 | the `mise` skill split between the domain and LATTICE | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| XP-2 | the small fixes: a task dependency, line endings, junctions, the hook's interpreter | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| XP-3 | skips for a missing capability, and `LATTICE_REQUIRE_ALL` | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| XP-4 | `check:vyvid-binding` under Git Bash | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| XP-5 | the shell tasks as Python scripts | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| XP-6 | the portability check | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| XP-7 | ratification, `skills:link` by junction or copy, the directory links page | windows-portability | built 2026-11-07 |  | docs/developer/status/windows-portability.md#position |
| WA-0 | Preflight | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-1 | Contracts, templates and samples | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-2 | Service model, mapping and shapes | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-3 | Detection, templates and conformance | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-4 | API and HTTP adapter | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-5 | Fuseki, RabbitMQ and the runnable service | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-6 | Logical English reading | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-7 | Worker runtime | word-authoring-poc | built 2026-10-02 |  | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-8 | Add-in domain | word-authoring-poc | built 2026-10-02 | WA-1 | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-9 | Add-in task pane and harness | word-authoring-poc | built 2026-10-02 | WA-8 | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-9a | Ribbon and right-click commands | word-authoring-poc | built 2026-10-02 | WA-9, WA-D13 | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-10 | Compose stack | word-authoring-poc | built 2026-10-02 | WA-5, WA-7, WA-9a | docs/developer/status/word-authoring-poc.md#slice-board |
| WA-11 | Documentation and close-out | word-authoring-poc | built 2026-10-10 | WA-10 | docs/developer/status/word-authoring-poc.md#slice-board |
| WB-0 | the sketch, the plan, this record, the INDEX.md entry | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-1 | `tools/work_board.py`, `work:board`, `build:work` | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-2 | the slice grammar, `work:rename`, `work:normalise`, the sweep, the `slice` family | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-3 | INDEX.md replaced, ROADMAP.md's generated regions, `build:roadmap` | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-4 | the `work` check and the post-merge regeneration | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-5 | AGENTS.md, the skills, the standards, the ADR | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-6 | `work:here` | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-7 | the branches marked or deleted | work-board | briefed 2026-11-02 | the merge of this branch into `main` | docs/developer/status/work-board.md#position |
| WB-8 | a register collision dated to the second, and the check naming the row that keeps the number | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-9 | `work:rename` keeps an exception whose old spelling is still mentioned | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-10 | a unit's state joined across branches, rolled up from its board, and the Status word held to the roll-up | work-board | built 2026-11-02 |  | docs/developer/status/work-board.md#position |
| WB-11 | a branch whose boards are not on the grammar is read as such, never as moving every old id | work-board | built 2026-11-04 |  | docs/developer/status/work-board.md#position |

<!-- END GENERATED work-board -->
