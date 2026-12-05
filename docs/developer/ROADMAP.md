<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# LATTICE roadmap

**As of** 2026-11-23. **Read from** `main` at `75a23ca9` and every branch on the remote with commits not yet on `main`. Sections 1, 7, 9 and 11 are generated at every refresh, and each hand-written section says when it was last refreshed.

**What this is.** One view across every epic, unit and branch: what is done, what is in flight, what waits on what, and what the maintainer is asked to do next. It summarises and links. It decides nothing. The status record of each unit stays its one authoritative live state (skill `lattice-lifecycle`). Where this roadmap and a status record disagree, the status record is right and this page is stale.

**How it was built.** From the status records and plans under `docs/developer/`, the ADR catalogue, the remote's branches and its release tags. A unit's state on an unmerged branch is reported with the branch named, since `main` does not have it yet.

## Contents

1. [The programme at a glance](#1-the-programme-at-a-glance)
2. [How the epics depend on one another](#2-how-the-epics-depend-on-one-another)
3. [The layers, now and proposed](#3-the-layers-now-and-proposed)
4. [Active epics](#4-active-epics)
5. [Smaller units](#5-smaller-units)
6. [The platform programme](#6-the-platform-programme)
7. [Branches](#7-branches)
8. [The critical path](#8-the-critical-path)
9. [Decisions waiting](#9-decisions-waiting)
10. [The maintainer's queue](#10-the-maintainers-queue)
11. [Completed units](#11-completed-units)
12. [Observations](#12-observations)

## 1. The programme at a glance

<!-- BEGIN GENERATED work-board-glance. Written by `mise run build:roadmap` from the status records on every branch. Edit a status record, never this region. -->

Built from the status records on 31 branches, the units' own state from this tree, the newest board day 2026-12-05.

| Unit | Kind | State | Next | Slices | Moved on |
|---|---|---|---|---|---|
| [applied-insurance-reference](plans/applied-insurance-reference.md) | epic | built 2026-11-02 | AIR-3.3 | 55 planned, 10 built, 5 merged |  |
| [applied-ontology-readiness](plans/applied-ontology-readiness.md) | unit | built 2026-11-02 | AOR-1 | 11 merged, 7 built | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [asset-class](plans/asset-class.md) | unit | built 2026-11-08 | ASC-1 | 3 built |  |
| [component-administration](plans/component-administration.md) | unit | planned | ADM-0 | 4 planned | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s2 |
| [computable-contract-substrate](plans/computable-contract-substrate.md) | multi-slice unit | merged 2026-11-02 | CCS-9b.3 | 21 merged, 14 planned, 7 blocked, 5 briefed, 4 tagged | docs/placement-vehicles-structure, realign/config-authoring-studio, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [documentation-link-repair](plans/documentation-link-repair.md) | unit | planned |  | no board |  |
| [dotnet-services](plans/dotnet-services.md) | multi-slice unit in phases | built 2026-12-04 | DN-0 | 33 planned, 2 built |  |
| [eligibility-compiler](plans/eligibility-compiler.md) | unit | built 2026-09-25 |  | no board |  |
| [ensemble](plans/ensemble.md) | unit | briefed | ES-0 | 8 planned, 2 briefed |  |
| [formal-methods-track-b](plans/formal-methods-track-b.md) | phase | building 2026-10-09 · built 2026-10-09 on realign/config-authoring-studio | FMB-1 | 5 built, 1 planned, 1 building |  |
| [formal-methods-track-c](plans/formal-methods-track-c.md) | phase | built 2026-10-27 | FMC-1 | 4 built, 3 planned |  |
| [formal-methods-track-e](plans/formal-methods-track-e.md) | phase | built 2026-11-09 | FME-1.0 | 5 planned, 3 built, 1 merged, 1 dropped |  |
| [formal-methods-track-h](plans/formal-methods-track-h.md) | phase | built 2026-11-02 | FMH-2.12 | 34 merged, 11 planned, 8 built, 1 briefed | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [formal-methods](plans/formal-methods.md) | epic | built 2026-11-02 | FM-D0 | 8 built, 1 merged, 1 planned | ccs-trunk, realign/config-authoring-studio |
| [git-hooks](plans/git-hooks.md) | unit | built 2026-11-18 | GH-0 | 7 built |  |
| [identity-minting](plans/identity-minting.md) | unit | built 2026-09-24 | IM-0 | 4 built, 1 planned |  |
| [improved-ontology-documentation](plans/improved-ontology-documentation.md) | unit | built 2026-11-02 · verified 2026-10-17 on realign/config-authoring-studio | OD-8 | 17 merged, 6 planned, 1 built | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [insurml-alignment](plans/insurml-alignment.md) | epic | planned | IMA-0.1 | 24 planned |  |
| knowledge-index | unit | building 2026-10-26 |  | no board |  |
| [lattice-tutorial](plans/lattice-tutorial.md) | multi-slice unit | building 2026-11-06 | TUT-1 | 5 built, 4 briefed, 1 merged, 1 building | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [ledger](plans/ledger.md) | unit | built 2026-11-23 · merged 2026-10-27 on fml/isabelle-layers, vyd-win, vyd-win2, vyvid-migration · merged 2026-11-18 on spi/worktree-s · verified 2026-11-16 on spi/sql-backend | LG-3 | 19 merged, 8 verified, 5 planned, 2 built, 1 briefed, 1 building, 1 blocked | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [mork-transforms](plans/mork-transforms.md) | multi-slice unit | built 2026-10-30 |  | no board |  |
| [multi-store-architecture](plans/multi-store-architecture.md) | unit | built 2026-12-05 | MSA-I2 | 16 verified, 10 planned, 9 built, 6 merged, 1 briefed | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [normative-rule-substrate](plans/normative-rule-substrate.md) | multi-slice unit | blocked | NRS-2 | 7 blocked, 4 planned, 2 dropped |  |
| [ontology-remediation](plans/ontology-remediation.md) | phase | built 2026-10-28 | OR-0 | 21 built |  |
| [ontology-semantic-versioning](plans/ontology-semantic-versioning.md) | unit | built 2026-11-03 |  | no board |  |
| [persistence-compiler-iri-sync](plans/persistence-compiler-iri-sync.md) | unit | built 2026-09-25 | PCI-1 | 6 built |  |
| [persistence-delta-replace](plans/persistence-delta-replace.md) | multi-slice unit | building 2026-11-01 | DR-1 | 3 built, 1 building |  |
| phase-0-status | unit | built 2026-10-10 | PLT-0.1.1 | 13 built, 3 planned |  |
| phase-1-status | unit | blocked 2026-09-22 |  | no board |  |
| phase-2-status | unit | planned |  | no board |  |
| phase-3-status | unit | planned |  | no board |  |
| phase-4-status | unit | planned |  | no board |  |
| [projection-maintenance](plans/projection-maintenance.md) | multi-slice unit | built 2026-11-02 | PM-0 | 6 built, 3 planned |  |
| [python-test-melting](plans/python-test-melting.md) | unit | built 2026-10-27 |  | no board |  |
| rdf-sparql-patterns-status | unit | built 2026-09-22 | RSP-1 | 2 built, 1 planned |  |
| [studio-publication](plans/studio-publication.md) | multi-slice unit in four phases | built 2026-10-31 | PB-1 | 17 built |  |
| [studio-quality](plans/studio-quality.md) | multi-slice unit | built 2026-10-31 | SQ-1 | 4 planned, 2 built |  |
| [studio-visual-authoring](plans/studio-visual-authoring.md) | multi-slice unit | built 2026-12-02 · built 2026-12-03 on docs/placement-vehicles-structure | SVA-R0 | 63 built | docs/placement-vehicles-structure |
| [studio-worker-liveness](plans/studio-worker-liveness.md) | multi-slice unit | built 2026-11-06 | WL-0 | 10 built |  |
| [temporal-binding-consumer-hardening](plans/temporal-binding-consumer-hardening.md) | unit | built 2026-09-25 |  | no board |  |
| [v-rig-studio](plans/v-rig-studio.md) | multi-slice unit | planned | VS-1 | 7 planned |  |
| [v-rig](plans/v-rig.md) | unit | merged 2026-11-08 | VR-8 | 7 merged, 3 planned, 1 built, 1 briefed | docs/placement-vehicles-structure |
| vocabulary-temporal-binding | unit | built 2026-09-25 | VTB-1 | 2 built, 2 verified |  |
| [vyvid-migration](plans/vyvid-migration.md) | multi-slice unit | built 2026-11-12 · verified 2026-11-06 on claude/adoring-torvalds-ce7ffe, vyd-win, vyd-win2 | VM-9 | 9 merged, 4 built | docs/placement-vehicles-structure, spi/multi-store-architecture, spi/worktree-s, spi/worktree-s2 |
| [windows-portability](plans/windows-portability.md) | unit | built 2026-11-07 | XP-0 | 8 built |  |
| [word-authoring-poc](plans/word-authoring-poc.md) | multi-slice unit | built 2026-10-10 | WA-0 | 13 built |  |
| [work-board](plans/work-board.md) | multi-slice unit | built 2026-11-04 | WB-0 | 11 built, 1 briefed |  |
| [xslt-sidecar](plans/xslt-sidecar.md) | multi-slice unit | planned |  | no board |  |

One chart per epic, or per unit outside an epic with five dated slices or more, from the first day it has to the newest, every dated slice in the state its board gives.

```mermaid
flowchart LR
    K1["building"]:::active --- K2["built or verified"]:::open --- K3["merged or tagged"]:::done --- K4["blocked"]:::crit
    classDef active fill:#4e9af1,stroke:#1f5fbf,color:#000
    classDef open fill:#f2c14e,stroke:#b8860b,color:#000
    classDef done fill:#8fcf8f,stroke:#2f7d32,color:#000
    classDef crit fill:#f28b82,stroke:#b23a30,color:#000
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title The applied-insurance-reference epic
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section applied-insurance-reference
    AIR-1.1 set by R. No version bumps :done, air11, 2026-11-02, 2026-11-03
    AIR-1.2 set by R. Tags :done, air12, 2026-11-02, 2026-11-03
    AIR-2.0 insurance common and :air20, 2026-11-02, 2026-11-03
    AIR-2.1 set by R three shape defects :done, air21, 2026-11-02, 2026-11-03
    AIR-2.2 peril spec 0.4.0 0.5.0 :air22, 2026-11-02, 2026-11-03
    AIR-2.3 peril-vocab cause-N :air23, 2026-11-02, 2026-11-03
    AIR-2.4 peril-vocab cause-H to :air24, 2026-11-02, 2026-11-03
    AIR-2.6 common-vocab 0.5.0 0.6.0 :air26, 2026-11-02, 2026-11-03
    AIR-3.1 :done, air31, 2026-10-14, 2026-10-15
    AIR-3.2 :done, air32, 2026-10-14, 2026-10-15
    AIR-4.1 new module :air41, 2026-11-02, 2026-11-03
    AIR-4.2 zones pool participation :air42, 2026-11-02, 2026-11-03
    AIR-4.2a TD-49 fixed :air42a, 2026-11-02, 2026-11-03
    AIR-4.3 dependencies peril metrics :air43, 2026-11-02, 2026-11-03
    AIR-4.4 insurance common 0.5.0 0.6.0 :air44, 2026-11-02, 2026-11-03
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title The formal-methods epic
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section formal-methods
    FM-0 track D the prover spike :fm0, 2026-10-06, 2026-10-07
    FM-4 :fm4, 2026-10-27, 2026-10-28
    FM-CG1 code generation from the layer :done, fmcg1, 2026-11-01, 2026-11-02
    FM-D0 environments :fmd0, 2026-10-06, 2026-10-07
    FM-D1 brief :fmd1, 2026-10-06, 2026-10-07
    FM-D2 Rocq track :fmd2, 2026-10-06, 2026-10-07
    FM-D3 Isabelle track :fmd3, 2026-10-06, 2026-10-07
    FM-D4 report :fmd4, 2026-10-10, 2026-10-11
    FM-PF1 fixes :fmpf1, 2026-10-07, 2026-10-08
    section formal-methods-track-b
    FMB-1 kernel and denotation :fmb1, 2026-10-09, 2026-10-10
    FMB-2 differential tests against the :fmb2, 2026-10-09, 2026-10-10
    FMB-2.1 harden the differential :fmb21, 2026-10-09, 2026-10-10
    FMB-2.2 verify fix the scheme-less :fmb22, 2026-10-09, 2026-10-10
    FMB-3 Surface regeneration :fmb3, 2026-10-09, 2026-10-10
    FMB-5 measured mutation score :active, fmb5, 2026-10-09, 2026-10-10
    section formal-methods-track-c
    FMC-1 Alloy skeleton :fmc1, 2026-10-08, 2026-10-09
    FMC-2 scheme composition :fmc2, 2026-10-07, 2026-10-08
    FMC-2.1 well-formedness facts re-run :fmc21, 2026-10-08, 2026-10-09
    FMC-2.2 model the composed scheme :fmc22, 2026-10-08, 2026-10-09
    FMC-2.3 model ADR-A116 own rule :fmc23, 2026-10-08, 2026-10-09
    FMC-4 a design model of ADR-A130 :fmc4, 2026-10-27, 2026-10-28
    section formal-methods-track-e
    FME-0 the prelude session :done, fme0, 2026-11-09, 2026-11-10
    FME-1.0 home generation tooling :fme10, 2026-10-09, 2026-10-10
    FME-1.1 the kernel for real :fme11, 2026-10-06, 2026-10-07
    FME-1.2 rounding and residual theorem :done, fme12, 2026-10-07, 2026-10-08
    FME-1.4 harden the gate and the kernel :fme14, 2026-10-09, 2026-10-10
    section formal-methods-track-h
    FMH-1.1 prefix antichain and overlap :done, fmh11, 2026-10-09, 2026-11-02
    FMH-1.2 :done, fmh12, 2026-10-09, 2026-11-02
    FMH-1.2a witness harness :done, fmh12a, 2026-10-09, 2026-11-02
    FMH-1.2b witnesses for the refusals and :done, fmh12b, 2026-10-09, 2026-11-02
    FMH-1.2c witnesses for the 13 remaining :done, fmh12c, 2026-10-09, 2026-11-02
    FMH-1.2d refuse a multi-valued :done, fmh12d, 2026-10-10, 2026-10-11
    FMH-1.3 static template checks S-3 and :done, fmh13, 2026-10-10, 2026-10-11
    FMH-1.4a refuse a composite boundary :done, fmh14a, 2026-10-10, 2026-10-11
    FMH-1.4b the declaration implementation :done, fmh14b, 2026-10-10, 2026-10-11
    FMH-1.4c a declaration the compiler :done, fmh14c, 2026-10-10, 2026-10-11
    FMH-1.5 stable labels :done, fmh15, 2026-10-10, 2026-10-11
    FMH-2 typed IR. Split into FMH-2.0 :fmh2, 2026-10-10, 2026-10-11
    FMH-2.0 ADR-A123. Validation :done, fmh20, 2026-10-10, 2026-11-02
    FMH-2.1 the typed IR and its renderer. :done, fmh21, 2026-10-10, 2026-11-02
    FMH-2.11a the Persistence README as a :fmh211a, 2026-10-21, 2026-10-22
    FMH-2.11b the narrative the pictures :fmh211b, 2026-10-21, 2026-10-22
    FMH-2.12 the rows replace :fmh212, 2026-11-01, 2026-11-02
    FMH-2.2 equivalence harness :done, fmh22, 2026-10-12, 2026-11-02
    FMH-2.3 named-graph row writers. One :done, fmh23, 2026-10-12, 2026-11-02
    FMH-2.4a the composite ports. :done, fmh24a, 2026-10-12, 2026-11-02
    FMH-2.4b Oxigraph probes :done, fmh24b, 2026-10-12, 2026-11-02
    FMH-2.5 key claims audits guard D :done, fmh25, 2026-10-13, 2026-11-02
    FMH-2.6 expected compiled profiles :done, fmh26, 2026-10-13, 2026-11-02
    FMH-2.6b event slots :done, fmh26b, 2026-10-14, 2026-11-02
    FMH-2.6c write disciplines :fmh26c, 2026-10-20, 2026-10-21
    FMH-2.6d patch log for in-place :fmh26d, 2026-10-20, 2026-10-21
    FMH-2.6e :done, fmh26e, 2026-10-23, 2026-11-02
    FMH-2.6f :done, fmh26f, 2026-10-23, 2026-11-02
    FMH-2.6g :fmh26g, 2026-10-23, 2026-10-24
    FMH-2.8a :fmh28a, 2026-10-23, 2026-10-24
    FMH-2.8b :fmh28b, 2026-10-23, 2026-10-24
    FMH-2.8c edges once faster members :done, fmh28c, 2026-10-20, 2026-11-02
    FMH-2.9 Mustache retired D-12 a :fmh29, 2026-10-21, 2026-10-22
    FMH-HO0 correct the ownership note and :done, fmhho0, 2026-10-10, 2026-10-11
    FMH-HO1 composite replace payload to :done, fmhho1, 2026-10-10, 2026-10-11
    FMH-HO2 ADR-A122 .. .. architecture :done, fmhho2, 2026-10-10, 2026-11-02
    FMH-HO3 dal vocabulary 0.3.0 :done, fmhho3, 2026-10-10, 2026-10-11
    FMH-HO4 ownership tree and path :done, fmhho4, 2026-10-10, 2026-10-11
    FMH-HO5 switch the compiler to the :done, fmhho5, 2026-10-10, 2026-10-11
    FMH-HO6 ownership refusals and the :done, fmhho6, 2026-10-10, 2026-10-11
    FMH-HO7 composite create and tombstone :done, fmhho7, 2026-10-10, 2026-10-11
    FMH-HO8 injective graph naming within :done, fmhho8, 2026-10-10, 2026-10-11
    FMH-HO9 ownership documentation and :done, fmhho9, 2026-10-10, 2026-10-11
    FMH-W65 :done, fmhw65, 2026-10-23, 2026-10-24
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title The insurml-alignment epic
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section insurml-alignment
    IMA-0.7 alignment edits :ima07, 2026-10-05, 2026-10-06
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Applied-ontology-readiness
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section applied-ontology-readiness
    AOR-1 :aor1, 2026-09-25, 2026-09-26
    AOR-10 AOR-11 :aor10, 2026-09-25, 2026-09-26
    AOR-11 AOR-11 :aor11, 2026-09-25, 2026-09-26
    AOR-12 :done, aor12, 2026-09-25, 2026-11-02
    AOR-13 :done, aor13, 2026-09-25, 2026-11-02
    AOR-14 to AOR-16 :aor14, 2026-09-25, 2026-09-26
    AOR-15 to AOR-16 :aor15, 2026-09-25, 2026-09-26
    AOR-16 to AOR-16 :aor16, 2026-09-25, 2026-09-26
    AOR-17 :aor17, 2026-09-25, 2026-09-26
    AOR-2 to AOR-4 :done, aor2, 2026-09-25, 2026-11-02
    AOR-3 to AOR-4 :done, aor3, 2026-09-25, 2026-11-02
    AOR-3b :done, aor3b, 2026-09-25, 2026-11-02
    AOR-4 to AOR-4 :done, aor4, 2026-09-25, 2026-11-02
    AOR-5 to AOR-9 :done, aor5, 2026-09-25, 2026-11-02
    AOR-6 to AOR-9 :done, aor6, 2026-09-25, 2026-11-02
    AOR-7 to AOR-9 :done, aor7, 2026-09-25, 2026-11-02
    AOR-8 to AOR-9 :done, aor8, 2026-09-25, 2026-11-02
    AOR-9 to AOR-9 :done, aor9, 2026-09-25, 2026-11-02
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Computable-contract-substrate
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section computable-contract-substrate
    CCS-0 A-112 A-113 :done, ccs0, 2026-10-29, 2026-11-02
    CCS-1 A-104 :done, ccs1, 2026-10-29, 2026-11-02
    CCS-10 Behaviour split and layer flip :done, ccs10, 2026-10-10, 2026-10-11
    CCS-10a import guard :done, ccs10a, 2026-10-29, 2026-10-30
    CCS-11 runtime records occasions :done, ccs11, 2026-10-10, 2026-10-11
    CCS-11a nested states history :done, ccs11a, 2026-10-10, 2026-10-11
    CCS-2 A-106 :done, ccs2, 2026-10-29, 2026-11-02
    CCS-3 Wording spec vocab and shapes :done, ccs3, 2026-10-10, 2026-10-11
    CCS-4 Wording tables assembly :done, ccs4, 2026-10-10, 2026-10-11
    CCS-5 Wording amendments :done, ccs5, 2026-10-10, 2026-10-11
    CCS-6 instrument terms :done, ccs6, 2026-10-10, 2026-10-11
    CCS-7a regimes and gating :done, ccs7a, 2026-10-05, 2026-10-06
    CCS-7b terms in time :done, ccs7b, 2026-10-06, 2026-10-07
    CCS-7c what terms are :done, ccs7c, 2026-10-27, 2026-10-28
    CCS-8 values in stated meaning :done, ccs8, 2026-10-10, 2026-10-11
    CCS-8a set comparisons :ccs8a, 2026-10-27, 2026-10-28
    CCS-8b values in stated meaning :done, ccs8b, 2026-10-10, 2026-10-11
    CCS-9a amendments :done, ccs9a, 2026-10-10, 2026-10-11
    CCS-9b.0 Eligibility sources :done, ccs9b0, 2026-10-10, 2026-10-11
    CCS-9b.1 Eligibility sources :done, ccs9b1, 2026-10-10, 2026-10-11
    CCS-9b.2 Eligibility sources :done, ccs9b2, 2026-10-10, 2026-10-11
    CCS-9b.3 set comparisons :ccs9b3, 2026-10-27, 2026-10-28
    CCS-9b.3a set comparisons :done, ccs9b3a, 2026-10-29, 2026-10-30
    CCS-9b.3c hierarchical match over a :done, ccs9b3c, 2026-10-29, 2026-10-30
    CCS-9b.4 set comparisons :ccs9b4, 2026-10-27, 2026-10-28
    CCS-9c set comparisons :ccs9c, 2026-10-27, 2026-10-28
    CCS-9d set comparisons :ccs9d, 2026-10-27, 2026-10-28
    CCS-F1 external and natural keys :done, ccsf1, 2026-10-10, 2026-10-11
    HQ-6a.1 untimed closures ADR-A105 :done, hq6a1, 2026-10-12, 2026-10-13
    HQ-6a.2 untimed closures ADR-A105 :done, hq6a2, 2026-10-16, 2026-10-17
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Git-hooks
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section git-hooks
    GH-0 :gh0, 2026-10-24, 2026-10-25
    GH-1 :gh1, 2026-10-24, 2026-10-25
    GH-2 :gh2, 2026-10-24, 2026-10-25
    GH-3 :gh3, 2026-10-24, 2026-10-25
    GH-4 :gh4, 2026-10-24, 2026-10-25
    GH-5 test suites leave the hooks :gh5, 2026-11-03, 2026-11-04
    GH-6 the knowledge index leaves the :gh6, 2026-11-18, 2026-11-19
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Improved-ontology-documentation
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section improved-ontology-documentation
    OD-0 ADRs the AGENTS.md rule :done, od0, 2026-10-17, 2026-11-02
    OD-1 scanner and markers :done, od1, 2026-10-17, 2026-11-02
    OD-2 sections 1 to 3 :done, od2, 2026-10-18, 2026-11-02
    OD-3 section 6 to OWL :done, od3, 2026-10-18, 2026-11-02
    OD-4 section 6 to SHACL :done, od4, 2026-10-18, 2026-11-02
    OD-5 generated regions :done, od5, 2026-10-18, 2026-11-02
    OD-6 Eligibility pilot :done, od6, 2026-10-20, 2026-11-02
    OD-7 Vocabulary :done, od7, 2026-10-20, 2026-11-02
    OD-DOC1 published decisions :done, oddoc1, 2026-10-19, 2026-11-02
    OD-DOC2 site sections :done, oddoc2, 2026-10-20, 2026-10-21
    OD-DOC2b working documents out of :oddoc2b, 2026-10-20, 2026-10-21
    OD-ELC1 composition operation :done, odelc1, 2026-10-19, 2026-11-02
    OD-MC1 migration check labels :done, odmc1, 2026-10-20, 2026-11-02
    OD-RC1 catalogue and reader :done, odrc1, 2026-10-17, 2026-11-02
    OD-RC2 consumers use the reader :done, odrc2, 2026-10-18, 2026-11-02
    OD-RC3 roots AGENTS.md table :done, odrc3, 2026-10-19, 2026-11-02
    OD-REL1 first release 0.18.0 :done, odrel1, 2026-10-20, 2026-11-02
    OD-VER1 one release for the substrate :done, odver1, 2026-10-20, 2026-10-21
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Lattice-tutorial
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section lattice-tutorial
    TUT-0 the page its layout :done, tut0, 2026-10-14, 2026-11-06
    TUT-1 chapters 0 to 3 :tut1, 2026-10-15, 2026-10-16
    TUT-10 the guide modules 12 :tut10, 2026-11-06, 2026-11-07
    TUT-2 chapters 4 to 6 :tut2, 2026-10-15, 2026-10-16
    TUT-3 chapters 7 to 9 :tut3, 2026-10-16, 2026-10-17
    TUT-4 chapters 10 to 13 :tut4, 2026-10-16, 2026-10-17
    TUT-5 the tutorial refreshed onto :tut5, 2026-11-05, 2026-11-06
    TUT-6 the Configuration Studio :active, tut6, 2026-11-06, 2026-11-07
    TUT-7 the guide modules 1 to 4 :tut7, 2026-11-06, 2026-11-07
    TUT-8 the guide modules 5 :tut8, 2026-11-06, 2026-11-07
    TUT-9 the guide modules 7 to 10 :tut9, 2026-11-06, 2026-11-07
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Ledger
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section ledger
    LG-0 examples :done, lg0, 2026-10-27, 2026-10-28
    LG-1 the configuration document :done, lg1, 2026-10-27, 2026-10-28
    LG-10 the residual rule published :done, lg10, 2026-11-09, 2026-11-16
    LG-11 conversion leaves the ledger :lg11, 2026-11-19, 2026-11-24
    LG-12 which draws an account :lg12, 2026-11-19, 2026-11-24
    LG-13 the insurance example cap :done, lg13, 2026-11-10, 2026-11-16
    LG-14 a benchmark of the credit :done, lg14, 2026-11-11, 2026-11-16
    LG-15 LG-14 gaps closed native :done, lg15, 2026-11-11, 2026-11-16
    LG-16 the cut the writer records :done, lg16, 2026-11-12, 2026-11-16
    LG-17 LG-16 gaps closed :done, lg17, 2026-11-12, 2026-11-16
    LG-18 LG-17 follow-ups measured :done, lg18, 2026-11-12, 2026-11-16
    LG-19 the benchmark corpora refuse :done, lg19, 2026-11-13, 2026-11-16
    LG-2 the runtime document :done, lg2, 2026-10-27, 2026-11-09
    LG-20 the laws the target kernel :done, lg20, 2026-11-16, 2026-11-19
    LG-21 the target kernel written :done, lg21, 2026-11-15, 2026-11-16
    LG-22 LG-19 follow-ups rows named :done, lg22, 2026-11-15, 2026-11-16
    LG-23 the rounding difference :done, lg23, 2026-11-17, 2026-11-19
    LG-24 the merge policy node :done, lg24, 2026-11-17, 2026-11-18
    LG-25 postings as decided :lg25, 2026-11-19, 2026-11-24
    LG-26 merges as decided :lg26, 2026-11-19, 2026-11-24
    LG-27 the ledger node :lg27, 2026-11-19, 2026-11-24
    LG-28 the account definition as a :lg28, 2026-11-19, 2026-11-24
    LG-29 the record and the key of an :lg29, 2026-11-23, 2026-11-24
    LG-30 the corrections the review of :lg30, 2026-11-23, 2026-11-24
    LG-32 a benchmark of a balance read :lg32, 2026-11-23, 2026-11-24
    LG-35 the kernel and its proofs for :active, lg35, 2026-11-25, 2026-11-26
    LG-36 the kernel code equations in :lg36, 2026-11-25, 2026-11-26
    LG-7 the ledger laws mechanised in :done, lg7, 2026-11-08, 2026-11-09
    LG-8 the proofs widened on :done, lg8, 2026-11-09, 2026-11-16
    LG-9 the target kernel in the :done, lg9, 2026-11-16, 2026-11-19
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Multi-store-architecture
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section multi-store-architecture
    MSA-F1 the studio stream writer :msaf1, 2026-11-18, 2026-11-20
    MSA-F10 the stream writer thread :msaf10, 2026-11-19, 2026-11-20
    MSA-F11 a deletion answered from its :msaf11, 2026-11-19, 2026-11-20
    MSA-F12 a reply built from an :msaf12, 2026-11-19, 2026-11-20
    MSA-F13 the Java topology refuses a :msaf13, 2026-11-19, 2026-11-20
    MSA-F14 a command digest separates :msaf14, 2026-11-19, 2026-11-20
    MSA-F15 a creation under a document id :msaf15, 2026-11-23, 2026-11-24
    MSA-F17 the studio writer attempts :msaf17, 2026-11-25, 2026-11-26
    MSA-F18 the generated updates use :msaf18, 2026-12-04, 2026-12-05
    MSA-F19 the persistence command :msaf19, 2026-12-04, 2026-12-05
    MSA-F2 a batch the store refuses for :msaf2, 2026-11-18, 2026-11-20
    MSA-F3 a command id resent with a :msaf3, 2026-11-18, 2026-11-20
    MSA-F4 the queue topology states each :msaf4, 2026-11-18, 2026-11-20
    MSA-F5 the event logical key names :msaf5, 2026-11-18, 2026-11-20
    MSA-F6 a test that a command writing :msaf6, 2026-11-18, 2026-11-20
    MSA-F7 a deletion whose tombstone :msaf7, 2026-11-18, 2026-11-20
    MSA-F8 a failure of the stream :msaf8, 2026-11-18, 2026-11-20
    MSA-F9 a new document save that :msaf9, 2026-11-18, 2026-11-20
    MSA-I1 spikes multi-store-shape-cens :done, msai1, 2026-11-17, 2026-11-18
    MSA-I10 two families in one mapping :msai10, 2026-11-24, 2026-11-25
    MSA-I11 the logical :done, msai11, 2026-11-17, 2026-11-18
    MSA-I12 spikes multi-store-emitted-to :done, msai12, 2026-11-17, 2026-11-18
    MSA-I13 a PostgreSQL test fixture :msai13, 2026-11-19, 2026-11-20
    MSA-I14 a design for the studio :msai14, 2026-11-23, 2026-11-25
    MSA-I2 the read-set :msai2, 2026-11-18, 2026-11-19
    MSA-I3 the :done, msai3, 2026-11-17, 2026-11-18
    MSA-I4 four operations :done, msai4, 2026-11-17, 2026-11-18
    MSA-I5 the prover spike. :msai5, 2026-11-23, 2026-11-24
    MSA-I5a the shared proof session :msai5a, 2026-11-19, 2026-11-20
    MSA-I6 tools models multi-store-prot :msai6, 2026-11-18, 2026-11-24
    MSA-I7 the ledger benchmark with a :msai7, 2026-11-23, 2026-11-24
    MSA-I9 spikes multi-store-stream-pro :done, msai9, 2026-11-17, 2026-11-18
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Ontology-remediation
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section ontology-remediation
    OR-0 :or0, 2026-10-28, 2026-10-29
    OR-1 :or1, 2026-10-28, 2026-10-29
    OR-10 :or10, 2026-10-28, 2026-10-29
    OR-11 :or11, 2026-10-28, 2026-10-29
    OR-12 :or12, 2026-10-28, 2026-10-29
    OR-13 :or13, 2026-10-28, 2026-10-29
    OR-14 OR-14 :or14, 2026-10-28, 2026-10-29
    OR-15 :or15, 2026-10-28, 2026-10-29
    OR-16 :or16, 2026-10-28, 2026-10-29
    OR-17 :or17, 2026-10-28, 2026-10-29
    OR-18 :or18, 2026-10-28, 2026-10-29
    OR-19 :or19, 2026-10-28, 2026-10-29
    OR-2 :or2, 2026-10-28, 2026-10-29
    OR-3 :or3, 2026-10-28, 2026-10-29
    OR-4 :or4, 2026-10-28, 2026-10-29
    OR-5 :or5, 2026-10-28, 2026-10-29
    OR-6 :or6, 2026-10-28, 2026-10-29
    OR-7 :or7, 2026-10-28, 2026-10-29
    OR-7b :or7b, 2026-10-28, 2026-10-29
    OR-8 OR-14 :or8, 2026-10-28, 2026-10-29
    OR-9 :or9, 2026-10-28, 2026-10-29
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Persistence-compiler-iri-sync
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section persistence-compiler-iri-sync
    PCI-1 Dataset-level epoch guard G1 :pci1, 2026-09-23, 2026-09-24
    PCI-2 Ordering receipt concurrency a :pci2, 2026-09-23, 2026-09-24
    PCI-3 Identity minting profile :pci3, 2026-09-23, 2026-09-24
    PCI-4 Privacy erasure profile :pci4, 2026-09-25, 2026-09-26
    PCI-5 Uniqueness onViolation :pci5, 2026-09-25, 2026-09-26
    PCI-6 Documentation close-out :pci6, 2026-09-25, 2026-09-26
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Phase-0-status
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section phase-0-status
    PLT-0.1.1 :plt011, 2026-09-23, 2026-09-24
    PLT-0.1.10 :plt0110, 2026-09-23, 2026-09-24
    PLT-0.1.11 :plt0111, 2026-09-23, 2026-09-24
    PLT-0.1.12 :plt0112, 2026-09-23, 2026-09-24
    PLT-0.1.13 :plt0113, 2026-09-23, 2026-09-24
    PLT-0.1.2 :plt012, 2026-09-23, 2026-09-24
    PLT-0.1.3 :plt013, 2026-10-10, 2026-10-11
    PLT-0.1.4 :plt014, 2026-09-23, 2026-09-24
    PLT-0.1.5 :plt015, 2026-09-23, 2026-09-24
    PLT-0.1.6 :plt016, 2026-09-23, 2026-09-24
    PLT-0.1.7 :plt017, 2026-09-23, 2026-09-24
    PLT-0.1.8 :plt018, 2026-09-23, 2026-09-24
    PLT-0.1.9 :plt019, 2026-09-23, 2026-09-24
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Projection-maintenance
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section projection-maintenance
    PM-0 the rename of PM-Q8 across the :pm0, 2026-11-01, 2026-11-02
    PM-1 the surface backend :pm1, 2026-11-01, 2026-11-02
    PM-2 the writer keeps each source :pm2, 2026-11-01, 2026-11-02
    PM-3 CloudEvents for the writers :pm3, 2026-11-01, 2026-11-02
    PM-3a the probes of the broker Web :pm3a, 2026-11-02, 2026-11-03
    PM-3b PM-Q20 d :pm3b, 2026-11-02, 2026-11-03
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Studio-publication
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section studio-publication
    PB-1 a job input and its findings :pb1, 2026-10-31, 2026-11-01
    PB-10 a brief :pb10, 2026-10-31, 2026-11-01
    PB-11 the Java caller library :pb11, 2026-10-31, 2026-11-01
    PB-12 the studio persistence :pb12, 2026-10-31, 2026-11-01
    PB-13 the operations layer :pb13, 2026-10-31, 2026-11-01
    PB-14 the writer workspace :pb14, 2026-10-31, 2026-11-01
    PB-15 the registry on PB-13 :pb15, 2026-10-31, 2026-11-01
    PB-16 the migration of a store :pb16, 2026-10-31, 2026-11-01
    PB-17 the projections of ADR-A149 :pb17, 2026-10-31, 2026-11-01
    PB-2 the Authenticator seam :pb2, 2026-10-31, 2026-11-01
    PB-3 a workspace owner and mode :pb3, 2026-10-31, 2026-11-01
    PB-4 the cst publication terms :pb4, 2026-10-31, 2026-11-01
    PB-5 the registry read API and :pb5, 2026-10-31, 2026-11-01
    PB-6 a workspace dependencies :pb6, 2026-10-31, 2026-11-01
    PB-7 fenced imports stored once by :pb7, 2026-10-31, 2026-11-01
    PB-8 artefacts naming their :pb8, 2026-10-31, 2026-11-01
    PB-9 vocabulary bindings that :pb9, 2026-10-31, 2026-11-01
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Studio-visual-authoring
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section studio-visual-authoring
    SVA-B1 catalog reading :svab1, 2026-11-12, 2026-11-13
    SVA-B2a several imports held by one :svab2a, 2026-11-12, 2026-11-13
    SVA-B2b LATTICE documents served by :svab2b, 2026-11-13, 2026-11-14
    SVA-B2c the browser live validation :svab2c, 2026-11-16, 2026-11-17
    SVA-B2d the writer reads an import :svab2d, 2026-11-16, 2026-11-17
    SVA-B3 the Baseline view imports :svab3, 2026-11-13, 2026-11-14
    SVA-B4 the import graph :svab4, 2026-11-13, 2026-11-14
    SVA-B5 a sample with imports and :svab5, 2026-11-16, 2026-11-17
    SVA-D1 sample documents for every :svad1, 2026-11-25, 2026-11-26
    SVA-H1 the stack secrets in one :svah1, 2026-11-15, 2026-11-16
    SVA-M1 the mapping schemes listed on :svam1, 2026-11-12, 2026-11-13
    SVA-M2a MORK template library :svam2a, 2026-12-01, 2026-12-02
    SVA-M2b template libraries in :svam2b, 2026-12-02, 2026-12-03
    SVA-M2c a library as a unit :svam2c, 2026-12-01, 2026-12-02
    SVA-M2d the Libraries section :svam2d, 2026-12-02, 2026-12-03
    SVA-M2e template cards for the :svam2e, 2026-12-02, 2026-12-03
    SVA-M3a a mapping queries over an :svam3a, 2026-11-20, 2026-11-21
    SVA-M3b the sample pane :svam3b, 2026-11-20, 2026-11-21
    SVA-M4 the output explorer :svam4, 2026-11-17, 2026-11-18
    SVA-O1 the canvas kit :svao1, 2026-11-12, 2026-11-13
    SVA-O2 the class and object property :svao2, 2026-11-12, 2026-11-13
    SVA-O2a edge labels placed apart :svao2a, 2026-11-13, 2026-11-14
    SVA-O3 the axiom reader and the :svao3, 2026-11-12, 2026-11-13
    SVA-O4 routing finished edges bent :svao4, 2026-11-15, 2026-11-16
    SVA-O5 the kit behaviour held in a :svao5, 2026-11-15, 2026-11-16
    SVA-O6 one reader of shapes for the :svao6, 2026-11-15, 2026-11-16
    SVA-O7 a new node clear of the :svao7, 2026-11-16, 2026-11-17
    SVA-P1 landing places in a compile :svap1, 2026-11-17, 2026-11-18
    SVA-P1a the compiled profile states :svap1a, 2026-11-18, 2026-11-19
    SVA-P1b the studio reads the compiled :svap1b, 2026-11-19, 2026-11-20
    SVA-P1c a general class of landing :svap1c, 2026-11-19, 2026-11-20
    SVA-P2 edits on the persistence :svap2, 2026-12-01, 2026-12-02
    SVA-P3 the persistence simulation :svap3, 2026-11-19, 2026-11-20
    SVA-P3a the caller libraries :svap3a, 2026-11-19, 2026-11-20
    SVA-P4 the persistence simulator pane :svap4, 2026-11-19, 2026-11-20
    SVA-P5 an object generated from the :svap5, 2026-11-19, 2026-11-20
    SVA-R0 probes of the broker for :svar0, 2026-11-12, 2026-11-13
    SVA-R1 the decision record :svar1, 2026-11-12, 2026-11-15
    SVA-R2 the service runs pending :svar2, 2026-11-16, 2026-11-17
    SVA-R3 the run worker :svar3, 2026-11-17, 2026-11-18
    SVA-R4 the browser run controller :svar4, 2026-11-16, 2026-11-17
    SVA-R4a the runs contract corrected :svar4a, 2026-11-16, 2026-11-17
    SVA-R5 the run protocol failure :svar5, 2026-11-17, 2026-11-18
    SVA-S1 the surface canvas :svas1, 2026-11-28, 2026-11-29
    SVA-S2 the surface simulation :svas2, 2026-11-23, 2026-11-24
    SVA-S2a a promotion kept by the :svas2a, 2026-11-23, 2026-11-24
    SVA-S2b the first instance of a class :svas2b, 2026-11-23, 2026-11-24
    SVA-S2c projections lowered and run in :svas2c, 2026-11-25, 2026-11-26
    SVA-S2d a sketch of a projection :svas2d, 2026-11-23, 2026-11-24
    SVA-S2e the projection expression :svas2e, 2026-11-23, 2026-11-24
    SVA-S2f mork rdf compiles a :svas2f, 2026-11-24, 2026-11-25
    SVA-S2g graph construction projections :svas2g, 2026-11-24, 2026-11-25
    SVA-S2h join projections :svas2h, 2026-11-24, 2026-11-25
    SVA-S2i expansion projections :svas2i, 2026-11-25, 2026-11-26
    SVA-S2j expansion combined with graph :svas2j, 2026-11-25, 2026-11-26
    SVA-S3 the surface simulator pane :svas3, 2026-11-28, 2026-11-29
    SVA-U1 columns the author collapses :svau1, 2026-11-16, 2026-11-17
    SVA-V1 the real-stack browser suite :svav1, 2026-12-02, 2026-12-03
    SVA-X1 register rows renumbered past :svax1, 2026-11-19, 2026-11-20
    SVA-X2 user-facing text under main :svax2, 2026-11-19, 2026-11-20
    SVA-X3 the run queues on the :svax3, 2026-12-03, 2026-12-04
    SVA-X4 this unit debt rows :svax4, 2026-11-23, 2026-11-24
    SVA-X5 the secret-read guard false :svax5, 2026-11-26, 2026-11-27
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Studio-worker-liveness
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section studio-worker-liveness
    WL-0 the plan this record :wl0, 2026-11-05, 2026-11-06
    WL-1 reproductions that fail today :wl1, 2026-11-05, 2026-11-06
    WL-2 the job on its own thread :wl2, 2026-11-05, 2026-11-06
    WL-3 the check on delivery :wl3, 2026-11-05, 2026-11-06
    WL-4 the held result :wl4, 2026-11-05, 2026-11-06
    WL-5 short jobs past long ones :wl5, 2026-11-05, 2026-11-06
    WL-6 a view that attaches to its :wl6, 2026-11-05, 2026-11-06
    WL-7 the status warning :wl7, 2026-11-05, 2026-11-06
    WL-8 a run that leaves no process :wl8, 2026-11-06, 2026-11-07
    WL-9 a late Failed never replaces :wl9, 2026-11-06, 2026-11-07
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title V-rig
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section v-rig
    VR-1 the module ontology v-rig :done, vr1, 2026-11-08, 2026-11-09
    VR-2 the synthetic mini-rig :done, vr2, 2026-11-08, 2026-11-09
    VR-3 the tracked mapping scheme and :done, vr3, 2026-11-08, 2026-11-09
    VR-4 P1 :done, vr4, 2026-11-08, 2026-11-09
    VR-5 P2 and P3 :done, vr5, 2026-11-08, 2026-11-09
    VR-6 P4 :done, vr6, 2026-11-08, 2026-11-09
    VR-7 the seam for a read case :done, vr7, 2026-11-08, 2026-11-09
    VR-8 competency questions on dates :vr8, 2026-11-16, 2026-11-25
    VR-9 projection P2 on the ledger :vr9, 2026-11-25, 2026-11-26
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Vyvid-migration
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section vyvid-migration
    VM-0 the sketch rewritten :done, vm0, 2026-11-05, 2026-11-06
    VM-1 the binding :done, vm1, 2026-11-05, 2026-11-06
    VM-10 the getting-started guide :vm10, 2026-11-09, 2026-11-10
    VM-11 the pin at v0.2.27 :vm11, 2026-11-09, 2026-11-10
    VM-12 bootstrap erlang :vm12, 2026-11-12, 2026-11-13
    VM-2 the index tasks and hooks over :done, vm2, 2026-11-05, 2026-11-06
    VM-3 the quanta and owners :done, vm3, 2026-11-05, 2026-11-06
    VM-4 the board tasks and the work :done, vm4, 2026-11-05, 2026-11-06
    VM-5 the fifteen composed skills :done, vm5, 2026-11-05, 2026-11-06
    VM-6 the moves :done, vm6, 2026-11-05, 2026-11-06
    VM-7 cloud sessions the pin at :done, vm7, 2026-11-06, 2026-11-07
    VM-8 cloud setup within its limit :done, vm8, 2026-11-06, 2026-11-07
    VM-9 the quanta by own :vm9, 2026-11-08, 2026-11-09
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Windows-portability
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section windows-portability
    XP-0 plan status record STD-322 :xp0, 2026-11-07, 2026-11-08
    XP-1 the mise skill split between :xp1, 2026-11-07, 2026-11-08
    XP-2 the small fixes a task :xp2, 2026-11-07, 2026-11-08
    XP-3 skips for a missing :xp3, 2026-11-07, 2026-11-08
    XP-4 check vyvid-binding under :xp4, 2026-11-07, 2026-11-08
    XP-5 the shell tasks as Python :xp5, 2026-11-07, 2026-11-08
    XP-6 the portability check :xp6, 2026-11-07, 2026-11-08
    XP-7 ratification :xp7, 2026-11-07, 2026-11-08
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Word-authoring-poc
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section word-authoring-poc
    WA-0 Preflight :wa0, 2026-10-02, 2026-10-03
    WA-1 Contracts :wa1, 2026-10-02, 2026-10-03
    WA-10 Compose stack :wa10, 2026-10-02, 2026-10-03
    WA-11 Documentation and close-out :wa11, 2026-10-10, 2026-10-11
    WA-2 Service model :wa2, 2026-10-02, 2026-10-03
    WA-3 Detection :wa3, 2026-10-02, 2026-10-03
    WA-4 API and HTTP adapter :wa4, 2026-10-02, 2026-10-03
    WA-5 Fuseki :wa5, 2026-10-02, 2026-10-03
    WA-6 Logical English reading :wa6, 2026-10-02, 2026-10-03
    WA-7 Worker runtime :wa7, 2026-10-02, 2026-10-03
    WA-8 Add-in domain :wa8, 2026-10-02, 2026-10-03
    WA-9 Add-in task pane and harness :wa9, 2026-10-02, 2026-10-03
    WA-9a Ribbon and right-click :wa9a, 2026-10-02, 2026-10-03
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Work-board
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section work-board
    WB-0 the sketch the plan :wb0, 2026-11-02, 2026-11-03
    WB-1 tools work board.py :wb1, 2026-11-02, 2026-11-03
    WB-10 a unit state joined across :wb10, 2026-11-02, 2026-11-03
    WB-11 a branch whose boards are not :wb11, 2026-11-04, 2026-11-05
    WB-2 the slice grammar :wb2, 2026-11-02, 2026-11-03
    WB-3 INDEX.md replaced :wb3, 2026-11-02, 2026-11-03
    WB-4 the work check and the :wb4, 2026-11-02, 2026-11-03
    WB-5 AGENTS.md the skills :wb5, 2026-11-02, 2026-11-03
    WB-6 work here :wb6, 2026-11-02, 2026-11-03
    WB-7 the branches marked or deleted :wb7, 2026-11-02, 2026-11-03
    WB-8 a register collision dated to :wb8, 2026-11-02, 2026-11-03
    WB-9 work rename keeps an :wb9, 2026-11-02, 2026-11-03
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title The smaller units
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section asset-class
    ASC-1 the literate grammar :asc1, 2026-11-08, 2026-11-09
    ASC-2 the module :asc2, 2026-11-08, 2026-11-09
    ASC-3 exposure adopts the edition :asc3, 2026-11-08, 2026-11-09
    section dotnet-services
    DN-0k a decision record Proposed :dn0k, 2026-12-04, 2026-12-05
    DN-0p the design-time compilers :dn0p, 2026-12-04, 2026-12-05
    section ensemble
    ES-0 examples first :es0, 2026-10-21, 2026-10-22
    ES-1 the layer its README :es1, 2026-10-21, 2026-10-22
    section identity-minting
    IM-0 ADR-A82 amendment ADR-A84 :im0, 2026-09-24, 2026-09-25
    IM-1 Vocabulary :im1, 2026-09-24, 2026-09-25
    IM-2 Pinned Unicode 16.0 tables :im2, 2026-09-24, 2026-09-25
    IM-3 Java library :im3, 2026-09-24, 2026-09-25
    section normative-rule-substrate
    NRS-4 Deontic extension of :done, nrs4, 2026-09-30, 2026-10-01
    NRS-5 Closure declarations A-105 :done, nrs5, 2026-10-10, 2026-10-11
    section persistence-delta-replace
    DR-1 the vocabulary :dr1, 2026-11-02, 2026-11-03
    DR-2 both caller libraries checks :dr2, 2026-11-02, 2026-11-03
    DR-3 the studio writer on the :active, dr3, 2026-11-01, 2026-11-02
    DR-4 replace-whole :dr4, 2026-11-02, 2026-11-03
    section rdf-sparql-patterns-status
    RSP-1 Core patterns :rsp1, 2026-09-22, 2026-09-23
    RSP-2 Substrate and compiler :rsp2, 2026-09-22, 2026-09-23
    section studio-quality
    SQ-1 the harness :sq1, 2026-10-31, 2026-11-01
    SQ-2 reports in git :sq2, 2026-10-31, 2026-11-01
    section vocabulary-temporal-binding
    VTB-1 ADR-A85 proposal :vtb1, 2026-09-25, 2026-09-26
    VTB-2 12 fixtures 11 :vtb2, 2026-09-25, 2026-09-26
    VTB-3 tools vocabulary resolver :vtb3, 2026-09-25, 2026-09-26
    VTB-4 Surface resolves scoped :vtb4, 2026-09-25, 2026-09-26
```

<!-- END GENERATED work-board-glance -->

## 2. How the epics depend on one another

Arrows point from the work that must come first. A dashed arrow is a dependency that is planned or not yet in force. Ledger's layer is on `main` and ADR-A131 is Accepted, so its dashed edges are the imports and slices still to come (LG-3, LG-4). Ensemble is still Proposed. The multi-store architecture epic was added on 2026-11-23. Three of its slices name the ledger's records, and one uses the proof gate.

```mermaid
flowchart LR
    FM["Formal methods"]
    CCS["Computable contract substrate"]
    AIR["Applied insurance reference"]
    NRS["Normative rule substrate"]
    IMA["InsurML alignment"]
    IOD["Ontology documentation"]
    ENS["Ensemble, proposed"]
    LDG["Ledger"]
    PLAT["Platform programme"]
    TUT["Tutorial"]
    CBAA["Open CBAA, downstream"]
    MSA["Multi-store architecture"]
    ADMN["Component administration"]

    FM -->|"Eligibility pass for CCS-9b.3"| CCS
    CCS -->|"HQ-6a closures for AIR-3.3"| AIR
    AIR -->|"AIR-3.3 gates CCS-13"| CCS
    CCS -->|"CCS-12 evaluator for FMB-4"| FM
    NRS -->|"NRS-1 for CCS-13 and CCS-13a"| CCS
    CCS -->|"Instrument tranche for IMA phase 3"| IMA
    AIR -->|"phases 1 to 4"| CBAA
    CBAA -.->|"integration gates AIR phase 5"| AIR
    CCS -.->|"hands over HQ-2, HQ-7, HQ-12"| ENS
    ENS -.->|"ES-4 and ES-5 for AIR-7.1"| AIR
    LDG -.->|"LG-3 gates AIR phase 5 and AIR-6.8"| AIR
    LDG -.->|"LG-3 gates CCS-12, PDD-07"| CCS
    ENS -.->|"ES-3 gates CCS-12"| CCS
    LDG -.->|"LG-4 allocation for AIR phase 7"| AIR
    IOD -->|"literate layout and one release"| CCS
    IOD -->|"literate layout and one release"| AIR
    IOD -->|"OD-DOC3 reviews it"| TUT
    LDG -.->|"LG-30 and LG-29 for MSA-I8"| MSA
    FM -->|"the proof gate for MSA-I5"| MSA
    ADMN -.->|"ADM-3 for where MSA-F17's settings live"| MSA
```

The arrow from NRS into CCS is NRS-1. CCS does its work (NQ-2, 2026-10-10) and its row stays on the NRS board, where its plan defines it. These arrows are the CCS plan's section 5, by the maintainer's decision of 2026-11-04: AIR-3.3 and NRS-1 gate CCS-13, NRS-1 gates CCS-13a, and CCS-12 waits on Ledger LG-3 and Ensemble ES-3.

## 3. The layers, now and proposed

The substrate's import order on `main` (ADR-A01 and its addenda, ADR-A106, ADR-A112). Ledger is on `main` with ADR-A131 Accepted, so it is drawn solid, and Ensemble is still proposed on `docs/placement-vehicles-structure` and drawn dashed. Where the new layers sit is taken from their plans (Ensemble imports Instrument and Behaviour's runtime, Ledger is imported by Behaviour's configuration once LG-3 migrates it, so that edge is dashed). ADR-A01's addenda of 2026-10-18 (Ensemble) and 2026-10-19 (Ledger) settle the order and both stay Proposed.

```mermaid
flowchart BT
    F["Foundation"] --> V["Vocabulary"]
    V --> Q["Quantification"]
    Q --> P["Party"]
    P --> E["Eligibility"]
    E --> W["Wording"]
    E --> BC["Behaviour configuration"]
    BC --> BR["Behaviour runtime"]
    W --> I["Instrument"]
    BC --> I
    LDG["Ledger"] -.-> BC
    I -.-> ENS["Ensemble, proposed"]
    BR -.-> ENS
    I --> APP["Applied modules"]
    ENS -.-> APP
```

Persistence, Surface and MORK sit beside the substrate. They are versioned on their own and consumed by the toolchains.

## 4. Active epics

### 4.1 Computable contract substrate (CCS)

**Documents.** [plan](plans/computable-contract-substrate.md), [status](status/computable-contract-substrate.md), [sketch](sketches/computable-contract-substrate.md). ADRs A-104, A-106, A-112 to A-115 and A-120 accepted, A-105 and A-145 published.

**Where it is.** The status record reads verified, in progress. Gate A passed on 2026-10-01 (CCS-0 to CCS-2). Tranche B (CCS-3 to CCS-5, Wording) and tranche C (CCS-10, CCS-10a, CCS-11, CCS-11a, the Behaviour split and nested states) are merged and tagged, and so is CCS-F1. In tranche D, CCS-6, CCS-7a to CCS-7c, CCS-8, CCS-8b, CCS-9a, CCS-9b.0 to CCS-9b.2, HQ-6a.1 and HQ-6a.2 (ADR-A105) are merged, and HQ-6a.2's `executable-v0.7.0` is tagged. CCS-9b.3a (set comparisons, ADR-A145) and CCS-9b.3c (the hierarchy relation) are merged and tagged in release 0.20.0 (2026-10-29), with the profile union fix and the multi-store conformance unit. CCS-9b.3 is blocked on CCS-9b.3b, aggregate bindings, which is next to brief. HQ-6b, closures over a period, follows before CCS-12.

```mermaid
flowchart LR
    subgraph A["Tranche A, decisions"]
        A1["CCS-0 to CCS-2"]
    end
    subgraph B["Tranche B, Wording"]
        B1["CCS-3 to CCS-5"]
    end
    subgraph C["Tranche C, Behaviour"]
        C1["CCS-10, CCS-10a, CCS-11, CCS-11a"]
    end
    subgraph D["Tranche D, Instrument"]
        D1["CCS-6 to CCS-8b"] --> D2["CCS-9a"] --> D3["CCS-9b.0 to CCS-9b.2"] --> D4["HQ-6a.1, HQ-6a.2"]
        D4 --> D5["CCS-9b.3a, CCS-9b.3c"] --> D5b["CCS-9b.3b"] --> D6["CCS-9b.4"]
        D6 --> D7["CCS-9d, CCS-9c, CCS-8a"]
    end
    subgraph E["Tranche E, evaluation"]
        E1["CCS-12, CCS-13"]
        E2["CCS-13a"]
    end
    subgraph F["Tranche F, close"]
        F1["CCS-16c"]
        F2["CCS-14 to CCS-17"]
    end
    A --> B --> C --> D
    D7 --> E1
    D6 --> F1
    E1 --> F2

    classDef done fill:#d8f0d8,stroke:#3a7d3a
    classDef next fill:#fff1c2,stroke:#a07800
    classDef wait fill:#eeeeee,stroke:#888888
    class A1,B1,C1,D1,D2,D3,D4 done
    class D5 next
    class D6,D7,E1,E2,F1,F2 wait
```

**What it waits on.** CCS-9b.4 waits on CCS-9b.3b, CCS-9d on CCS-9b.4, and CCS-9c on CCS-9d. CCS-12 is blocked on CCS-9c, Ledger LG-3 and Ensemble ES-3. CCS-13 is blocked on CCS-9c, AIR-3.3 and NRS-1. CCS-13a is blocked on NRS-1. CCS-14 is blocked on CCS-8a, CCS-9c and CCS-12, and CCS-15 to CCS-17 follow in turn. CCS-16c, removing Party's shares, is planned and must land before the epic closes. It follows CCS-9b.4.

**Held questions.** HQ-1 to HQ-12, in the plan, each a planned row on the board. Three are proposed for hand-over to the Ensemble unit (HQ-2's second case, HQ-7, HQ-12) once ADR-A130 is accepted. ADR-A130 is still Proposed.

### 4.2 Applied insurance reference (AIR)

**Documents.** [epic plan](plans/applied-insurance-reference.md), [status](status/applied-insurance-reference.md), [lanes](plans/applied-insurance-reference-lanes.md), [claims plan](plans/applied-insurance-reference-claims.md), [substrate plan](plans/applied-insurance-reference-substrate.md), [leftovers](plans/air-leftovers.md).

**How it runs.** Two machines (lanes §2 to §4). Machine R verifies and merges, and also builds CCS. Machine S builds the slices in one trip on one branch, which comes to R once the trip is done. S became unavailable on 2026-10-14 and R built AIR-4.2a to AIR-4.4. The epic is in round 3, the trip's commits up to AIR-4.4 are on `main`, and AIR-4.5 is next on the trip.

**Where it is.** The board rows are the state. AIR-1.1, AIR-1.2, AIR-2.1, AIR-3.1 and AIR-3.2 are merged. AIR-2.0, AIR-2.2, AIR-2.3, AIR-2.4, AIR-2.6, AIR-4.1, AIR-4.2, AIR-4.2a, AIR-4.3 and AIR-4.4 are built.

| Phase | Plan | State |
|---|---|---|
| 0 Decisions | [plan](plans/applied-insurance-reference-phase-0.md) | ✅ complete |
| 1 Module split | [plan](plans/applied-insurance-reference-phase-1.md) | ✅ AIR-1.1 and AIR-1.2 merged |
| 2 Peril vocabulary | [plan](plans/applied-insurance-reference-phase-2.md) | 🚧 AIR-2.1 merged. AIR-2.0, AIR-2.2 to AIR-2.4 and AIR-2.6 built, the cause scheme at 287 concepts in eight families. AIR-2.5 and AIR-2.7 planned, briefed |
| 3 Readings and crosswalks | [plan](plans/applied-insurance-reference-phase-3.md) | 🚧 AIR-3.1 and AIR-3.2 merged. AIR-3.3 planned, its brief blocked on AIR-3.3-Q1. AIR-3.4 and AIR-3.5 planned, briefed |
| 4 Exposure | [plan](plans/applied-insurance-reference-phase-4.md) | 🚧 AIR-4.1 to AIR-4.4 and AIR-4.2a built. AIR-4.5 and AIR-4.6 planned, briefed. AIR-4.2b planned, its change built on the Track H line and to bring across |
| 5 Contract module | [plan](plans/applied-insurance-reference-phase-5.md) | 🅿️ AIR-5.1 to AIR-5.9 planned, deferred until Open CBAA integrates phases 1 to 4 (decision D2) |
| 6 Submission, claims | [plan](plans/applied-insurance-reference-phase-6.md), [claims](plans/applied-insurance-reference-claims.md) | ⏳ AIR-6.1 planned, briefed. The claims slices AIR-6.2 to AIR-6.12 and AIR-6.W0 to AIR-6.W7 planned, none briefed |
| 7 Placement and capital | [plan](plans/applied-insurance-reference-phase-7.md) | 📝 proposed 2026-10-18. AIR-7.0 to AIR-7.10 planned, no slice briefed |

```mermaid
flowchart LR
    P0["0 Decisions"] --> P1["1 Module split"]
    P1 --> P2["2 Peril vocabulary"]
    P1 --> P4["4 Exposure"]
    P2 --> P3["3 Readings"]
    P4 --> P3
    P4 --> P6["6 Submission and claims"]
    P2 --> P5["5 Contract module"]
    P4 --> P5
    P5 -.-> P7["7 Placement and capital"]
    P6 --> P7

    classDef done fill:#d8f0d8,stroke:#3a7d3a
    classDef doing fill:#fff1c2,stroke:#a07800
    classDef parked fill:#e6e0f5,stroke:#6a55a0
    classDef todo fill:#eeeeee,stroke:#888888
    class P0,P1 done
    class P2,P3,P4 doing
    class P5 parked
    class P6,P7 todo
```

**Milestones** (epic plan §4). M1 (the reference cause scheme decides open-perils conditions) and M3 (exposure units derived on demand) are the nearest. M4 and M5 are deferred with Phase 5. M6 to M8 are the claims milestones, ending with a coverholder's bordereau lifted, reconciled and emitted again.

**Phase 7, proposed.** A programme data model (towers, layers, lines and their formation state), market responses from decline to binding quote, risk-capital vehicles, and the London market's MRC form as a specialisation. It rests on Ensemble (ADR-A130, Proposed) and Ledger (ADR-A131, Accepted). It records and evaluates programmes. It does not advise on them.

### 4.3 Formal methods (FM)

**Documents.** [epic plan](plans/formal-methods.md), [epic status](status/formal-methods.md), [lifecycle guide](formal-methods-lifecycle.md). ADR-A-FM1 to ADR-A-FM4 accepted. The prover is Isabelle/HOL, with Haskell and Scala as code-generation targets (FM-D1 and FM-D10, decided 2026-10-06).

| Track | Subject | State |
|---|---|---|
| D | prover spike | ✅ FM-D0 to FM-D4 and FM-PF1 built, two Gate D criteria open |
| A | ledger and harness | ⏳ not started, waits on Gate D and its ADR |
| B | reference semantics and oracle | 🚧 FMB-1 to FMB-3, FMB-2.1 and FMB-2.2 built. FMB-4 planned, waits on CCS-12. FMB-5 building, blocked on a package-mirror gap |
| C | design-time models | 🚧 FMC-1, FMC-2 and FMC-2.1 built. FMC-2.2, FMC-2.3 and FMC-3 planned, FMC-3 next. ADR-A116 Proposed. FMC-4, a design model of ADR-A130, is built and has its row here since 2026-11-04. |
| E | prover programme | 🚧 FME-1.0, FME-1.1 and FME-1.4 built. FME-1.2 dropped. FME-1.3 planned, waits on the overlap-rule ADR (ADR-A116). FME-2 to FME-5 planned |
| F | native tooling | ⏳ not started |
| G | instrument assurance | ⏳ waits on FMB-4 and FMC-3 |
| H | Persistence | 🚧 FMH-1.1 to FMH-1.5, FMH-HO0 to FMH-HO9 and FMH-2.0 to FMH-2.3 merged. FMH-2.4a to FMH-2.6g (except FMH-2.6d), FMH-2.8a to FMH-2.8c, FMH-2.9, FMH-2.11a, FMH-2.11b, FMH-2.12 and FMH-W65 built or verified. FMH-2.6d, FMH-2.7 and FMH-2.8 still read planned. FMH-3 to FMH-10 planned |

```mermaid
flowchart LR
    D["D prover spike"] --> A["A ledger and harness"]
    D --> E["E prover programme"]
    B["B reference semantics"] --> B4["FMB-4 evaluation context"]
    CCS12["CCS-12"] --> B4
    C["C design-time models"] --> C3["FMC-3 slot exclusivity"]
    B4 --> G["G instrument assurance"]
    C3 --> G
    F["F native tooling"]
    H["H Persistence"] --> H3["FMH-3 onward"]

    classDef done fill:#d8f0d8,stroke:#3a7d3a
    classDef doing fill:#fff1c2,stroke:#a07800
    classDef todo fill:#eeeeee,stroke:#888888
    class D done
    class B,C,E,H doing
    class A,B4,C3,G,F,H3,CCS12 todo
```

**Track H, the release.** Track H's Next action lists every planned FMH-2 slice built: FMH-2.6c to FMH-2.6g, FMH-2.7, FMH-2.8a to FMH-2.8c, FMH-2.9, FMH-2.11a and FMH-2.11b (the Persistence README in the literate layout), the test-suite work FMH-TS-1 and FMH-TS-2, a new `packages/persistence/python`, Oxigraph as the Persistence tests' default engine, and the release prepared as 0.19.0 with the applied modules re-pinned. The maintainer answered the review items Q1 to Q6 on 2026-10-21 and approved the second review's follow-ups on 2026-10-23, so nothing on the line awaits review. The tags `persistence-v0.19.0` and `ontologies-v0.19.0` exist, so the line is on `main`, although the record still lists the merge as the maintainer's and its board rows have not moved.

**Isabelle models.** `fml/isabelle-layers` carries Isabelle/HOL models of the layers' laws and a code-generation spike, with Haskell and Scala exports run and Eligibility's decision table executed. The spike is FM-CG1 on the epic's board, merged 2026-11-02, and FM-CG2, the generated Haskell as a differential oracle, is planned behind PDD-19. **A further code-generation pass on 2026-11-07** made Eligibility execute from the generated code, with ten results agreeing across Isabelle's `value`, a Haskell driver and a Scala driver. It found the generated code partial on HOL's cofinite set, where Scala warns six times and Haskell fails at run time without warning, which is TD-155 and a stated precondition the evaluator's interface owes at EV-0. **C4 gained three checks** on the same day, C4-A10 to C4-A12, isolating the premise C4-A2 rests on and showing that amount conservation does not detect an omitted step. **FM-D17 was widened on 2026-11-07** for the ledger unit's LG-7: the Python rendering of an `isabelle-spec` block is opt-in by a first-line directive, so a kernel block may hold any Isabelle definition, and the prover spike's duplicate gate was removed in favour of `tools/proofs/gate.py` (ADR-A-FM2's addendum).

### 4.4 Improved ontology documentation (IOD)

**Documents.** [plan](plans/improved-ontology-documentation.md), [status](status/improved-ontology-documentation.md). ADR-A121, ADR-A126 and ADR-A129 published, ADR-A127 accepted.

**Where it is.** The record reads verified, in progress. OD-0, OD-RC2, OD-RC3, OD-1, OD-7, OD-DOC1, OD-ELC1, OD-MC1, OD-VER1 and OD-REL1 are verified on its board, OD-RC1, OD-2 to OD-6 and OD-DOC2b are built, and OD-DOC2 is merged. `docs/literate-v2` was squash-merged into `main` on 2026-10-20 (`cf1b8eb`). That brought the repository catalogue and its reader (OD-RC1 to OD-RC3), the literate README layout and its compilers to OWL and SHACL (OD-1 to OD-5), the Eligibility and Vocabulary pilots (OD-6, OD-7), published decisions and the site sections (OD-DOC1, OD-DOC2, OD-DOC2b), and one release number for the substrate and standalone ontologies, 0.18.0 (OD-VER1, OD-REL1). `GOVERNANCE.md` and the validation and test plan were retired in the same change.

**Next.** The tag `ontologies-v0.18.0` is on the merge commit and the line has since reached `ontologies-v0.21.0`. The board's rows have since moved, and 17 read merged as of 2026-11-23. OD-8 onward is planned and migrates the remaining layers one at a time, after OD-7 and, for Foundation and Party, their part of TD-16. OD-RC4 to OD-RC6 are planned and extend the catalogue downstream, promote packages and fold in the XML catalogue (OD-RC6 needs a new ADR on ADR-A88). OD-DOC3 is planned and reviews the tutorial once it is merged.

### 4.5 Ensemble and Ledger, substrate layers

Ensemble is proposed on `docs/placement-vehicles-structure`, with its sketch and plan, for the maintainer's review. Its status record was created on 2026-11-04 with ES-0 and ES-1 briefed, their packs written, and ES-2 to ES-9 planned. Ledger's layer is on `main` with ADR-A131 Accepted. LG-0 (examples) and LG-1 (the configuration document) are built, verified and committed, LG-2 (the runtime document) is briefed and not started, and LG-3 to LG-5 are planned. LG-5, the benchmark, is part built ahead of LG-2.

**A design pass on 2026-11-07** briefed LG-4, ES-3 and ES-8 further and raised ES-Q10 and WPG-Q2, from an external Isabelle development of a reinsurance inurement waterfall read as background ([sketch](sketches/waterfall-proofs-and-the-generality-gap.md)). No slice changed state. LG-4 takes conservation with an explicit residual term, which settles the open half of TD-95 in an instance, the allocation axioms corrected from five to four with monotonicity dropped, the merge rule as declared data never a default, and attribution across parties as a second conservation law. ES-3 takes the separation of uniqueness from computability, the positional total order as the condition ADR-A130 decision 5's independence-of-order bullet rests on, a unit reading only its declared predecessors as load-bearing, and a conformance case for schedule completeness, since conservation cannot see a unit that never ran. ES-8 carries a withdrawal: that development bears nothing on decision 5's criterion for admitting a cyclic component, because its counterexample solves a cycle over determined values while decision 5's least fixpoint is over the information order. The ledger does not gate the ensemble as a unit, only LG-2 does, and the ensemble's own head gate is C4 (section 8). WPG-Q4 was answered the same day: an applied development's general core is rebuilt under `tools/proofs/<layer>/` and the development itself stays outside the repository, now ADR-A-FM2's addendum, with LG-7 the first slice under it.

**LG-7 was built on 2026-11-08**, on machine S. `tools/proofs/ledger/` proves sixteen ledger laws under the gate from definitions in section 10 of the ledger README, among them the four allocation axioms for the proportional and priority rules, conservation with a residual over the account tree, settlement at one position independent of the order of proposal, and exact rounding by giving the residual to the first keys in order. LG-2's laws as tests and LG-4's conservation shape can cite them. WPG-Q1 was answered the same day, (a) holds, so the uniqueness argument is general once the body is a parameter that reads only its declared predecessors.

**LG-2 was built on 2026-11-08**, on machine S, after LG-7. Ledger has a runtime document: named account instances, passes, postings at the drawn account only with an effective and a recorded position, balance records, merge records with their grants, and checkpoints. Sixteen SHACL-SPARQL shapes check recorded values against the laws LG-7 proved, among them the fold over a subtree, availability as the least balance along the path, the credit ceiling and a proportional merge's conservation, and a pass of 5,000 postings and 10,000 balance records validates in under a minute on rdflib. A periodic amount is one account per period (PDD-15). The `owl:rational` probe found no store compares the literal by value (TSD-70), so an exact share is two integers. Two questions are open for the maintainer, LG-Q9 on the running balance under post-once and LG-Q10 on a reinstatement under a capacity pool.

**FME-0 and LG-8 were built on 2026-11-09**, on machine S, on `fm/prelude-and-ledger-proofs`. Track E's prelude, `LatticeBase` in `tools/proofs/base/`, imports the nineteen `HOL-Library` theories the layers' proofs reach for, and every layer session parents on it. Its first build took a minute and a half, and a run that finds it current takes seconds. On it the ledger proofs widen: order independence over multisets, the availability bound at every step of an allocation, largest-remainder rounding exact and lawful over whole units, and a rounded allocation across accounts that takes from each exactly what the exact one takes. LM1 waits on LG-Q11. LG-8 raised one finding for the maintainer: `ldg:ToFirstInOrder` can give a residual unit to a key of weight zero, so it is lawful only on positive weights.

**Where the ledger is, 2026-11-20.** The target kernel is in the README and extracted (LG-9), its 51 laws are proved (LG-20), and the merge policy node (LG-24) and the rounding difference (LG-23) are declared, all on `main` in release 0.22.0 and verified. The rework of the vocabulary and the runtime records, LG-11, LG-25 to LG-28 and LG-12, is built on machine S, run again on macOS and reviewed on 2026-11-20. It is built as decided, and the maintainer answered its packs' questions that day, in the ledger's [status record](status/ledger.md). The review found that an account could never reach a later version of its definition. The maintainer decided that the same account folds against the version in force by position, briefed as LG-29 in a [sketch](sketches/ledger-definition-versions-in-force.md) with eleven worked histories. LG-Q51 is answered, the kernel gains an event, the record is named a supersession (LG-Q54), what versions may differ in is STD-338 (LG-Q50), and LG-Q48, LG-Q49 and LG-Q53 are answered. LG-Q52 and LG-Q55 are answered too, the first on the benchmark LG-32, and the whole rule is drafted as ADR-A131's addendum of 2026-11-23. The build is three slices, LG-35 for the kernel and its proofs, LG-29 for the record and the key, and LG-34 for the laws. It also found that no text says where a pass's position comes from, which is LG-Q47, answered on a [model](../../tools/models/ledger-pass-revision/README.md) and drafted as ADR-A131's addendum of 2026-11-20. LG-30 carries that and the review's corrections and LG-31 holds a credit to the rule a draw is held to. LG-3, Behaviour's migration, is briefed in a [sketch](sketches/behaviour-on-the-ledger.md) whose questions BHL-Q1 to BHL-Q7 are open. The paragraphs above are the record of how the layer was first built.

| | Ensemble | Ledger |
|---|---|---|
| Prefix and home | `ens:`, `ontology/ensemble/` | `ldg:`, `ontology/ledger/` |
| ADR | A-130, Proposed | A-131, Accepted |
| Holds | identities naming member instruments by role, reified relations between instruments (kinds K1 to K8), judgements across an ensemble, confidentiality between members, evaluation by composition | versioned account definitions and their tree, one ledger for each owner, passes, postings with their running balances, merge records with their requests, checkpoints, allocation with conservation, Behaviour's migration from allowances to accounts |
| Takes over | CCS HQ-2 (second case), HQ-7, HQ-12 | PDD-07 and the ledger part of PDD-08 |
| Serves | AIR Phase 7, AIR-6.8's cross-instrument reads | AIR Phase 7, Behaviour's threshold regimes |

### 4.6 InsurML alignment (IMA)

**Documents.** [epic plan](plans/insurml-alignment.md), [phase 0](plans/insurml-alignment-phase-0.md), [status](status/insurml-alignment.md), [vision](../architecture/insurml-alignment-vision.md).

Nothing is built, and every slice on the board is planned (IMA-0.1 to IMA-4.5). The record reads Proposed, awaiting the maintainer's review of the vision, the sketches and the plans. Nine phases are planned, from decisions (Phase 0) through the InsurML profile, lift and lower kits, Wording changes, an assembly interface, meaning over components, authoring and exchange, library ingestion, to continuous standards engagement. Phase 3 waits on Phase 2 and the Instrument tranche of CCS. One slice, IMA-3.3, moved into CCS as CCS-8b, which is merged. PDD-01 to PDD-03 hold its ownership and tooling questions.

### 4.7 Normative rule substrate (NRS)

**Documents.** [plan](plans/normative-rule-substrate.md), [status](status/normative-rule-substrate.md).

Nothing is built in this unit, and the record reads blocked. CCS took NRS-1, NRS-2, NRS-4, NRS-5 and the Behaviour part of NRS-8, and absorbed NRS-6 and NRS-8 into CCS-12 and CCS-13 (NQ-1 to NQ-4, 2026-10-10). The board still lists NRS-1 and NRS-2 here, as blocked. NRS keeps the rule-language integration work (LegalRuleML), with decisions D1, D4 and D5 open. ADR-A108 and ADR-A109 are drafted and Proposed, and A-107, A-110 and A-111 are reserved. NRS-9 changes Foundation and must wait for AIR Phase 2 to finish. The contract builder's ODRL import took NRS-12's import half on 2026-10-29 (ADR-A144, Proposed), and export, interchange and the conformance measurement stay here.

### 4.8 Multi-store architecture (MSA)

**Documents.** [sketch](sketches/multi-store-architecture.md), [plan](plans/multi-store-architecture.md), [status](status/multi-store-architecture.md). D1 to D8 decided on 2026-11-12. The maintainer confirmed the unit's name, MSA-I1's threshold, TLA+ for MSA-I6 and MSA-I4's three choices on 2026-11-17.

**Where it is.** Eight investigations are built and the six fixes to running code they found. MSA-I1 found no shape in the estate closed and bounded. MSA-I3 found a stable line between semantic and realisation selection once three dimensions split by value. MSA-I4 lowered four operations to a neutral IR and three dialects. MSA-I9 confirmed that a single active consumer is no fence. MSA-I11 wrote the logical port. MSA-I12 emitted the studio's topology from one declaration. On 2026-11-18, MSA-F1 to MSA-F6 fixed the studio writer's offset storing, its retry of a refused batch, a resent id with another body, the topology's dead-letter binding and the event's logical key, and tested ADR-A149 decision 13. On the maintainer's answers of the same day, MSA-F7 made a deletion win over a save that beats its tombstone, MSA-F8 answered a failure of the writer's own code with a 500, and MSA-F9 made a new document's save read its own row, which also stopped a save under a deleted id being answered 200 with nothing kept. MSA-I2, reworked on the owner's ledger as the ledger's unit, finds no firm guard that a read by revision does not cover, on three conditions no text states yet. MSA-I6 checked FMH-5's model A and four new TLA+ models with TLC, and five catalogue rows keep their guarantee with a stated requirement.

**What it waits on.** Refreshed 2026-11-23. Machine S's fixes MSA-F1 to MSA-F9, MSA-I2 and MSA-I6 in part are built. The fixes and the models are reviewed by reading and wait on the maintainer's verdict, and the review planned five more fixes, MSA-F10 to MSA-F14, and a unit for administering running components, [component-administration](plans/component-administration.md), which is planned and built later. On 2026-11-20 the maintainer asked for a design of the studio's writes that admits no inconsistent state, MSA-I14, urgent and ahead of MSA-I8, with MSA-F15 and TD-166 to TD-171 beside it. The ledger's branch is merged into `spi/multi-store-architecture`, and machine S works on `spi/worktree-s`, cut from that merge. MSA-I5a waits on nothing, since ADR-A-FM2's addendum is accepted, and MSA-I5 follows it in Isabelle. Its Rocq half is built off machine S on Rocq 9.3.0. A PostgreSQL test fixture comes first for the rest of MSA-I6, MSA-I7 and MSA-I8. MSA-I7, MSA-I8 and MSA-I10 name the ledger's records, so they wait on the ledger's rework, LG-25 to LG-28. On machine S since: the PostgreSQL fixture MSA-I13, the shared proof session MSA-I5a, the five fixes MSA-F10 to MSA-F14, and the ledger's rework, LG-11, LG-25 to LG-28 and LG-12, all sent in the first bundle of `spi/worktree-s` for review. The bundle was run again on macOS on 2026-11-20 and merged. The maintainer verified MSA-F1 to MSA-F14, MSA-I13 and MSA-I5a that day. The ledger's session reviewed the rework on 2026-11-20 and answered its questions with the maintainer by 2026-11-23. What MSA-I7, MSA-I8 and MSA-I10 name is not yet final, since LG-30 narrows three positions and renames a reason, and LG-29 moves an account's key to its definition's identity and adds the record of a later version, so those three slices wait on LG-30 and LG-29 as well. MSA-F16 is planned to bring a studio command's digest to RDFC-1.0, and PostgreSQL moves to 18 after machine S is decommissioned (TD-174). On 2026-11-23 machine S was given a new branch and two multi-store lanes for its last days, MSA-F15, the model for MSA-I14 and the rest of MSA-I6, and MSA-I5 with two Windows debts. The ledger's LG-30 and LG-29 landed the same day, so MSA-I7 and MSA-I10 are released, with the mapping of a supersession left until LG-Q58 is answered. MSA-I8 waits on MSA-I14. Refreshed 2026-11-24. On `spi/worktree-s2` machine S built MSA-F15, MSA-I5 with eleven laws proved and its interpreter exported to Scala, MSA-I6 whole with models B to D, Protocol A, a pass over two ledgers, a runner for every platform, the wide instances, trace validation against the Isabelle model and isolation probes on PostgreSQL and Fuseki, MSA-I7's PostgreSQL arm, MSA-I10's mapping, and the model for MSA-I14, whose note and decision are made off machine S. TD-154 is narrowed to two calls and TD-153 is measured, with no fix built. The second bundle carries all of it to macOS, where it is run again and merged into `spi/multi-store-architecture`. Done the same day. The bundle is merged and every check its handover names passes on macOS within that machine's memory, after one fix to the replay's export pattern, and `mise run bootstrap:tla-tools` installs the TLA+ tools on demand. MSA-F15, MSA-I5, MSA-I6, MSA-I7 and MSA-I10 are built and wait on the maintainer's verdict. MSA-I14's [note](notes/multi-store/MSA-I14-whole-commands.md) is written and not yet reviewed, and its decision waits on MSA-Q21 to MSA-Q23, with MSA-Q24 to MSA-Q28 from the bundle beside them. The relay's restart is checked at four receipts and at three streams with no position taken, and a base configuration checks that the full model implements that one. MSA-I8 follows the decision on MSA-I14. Later the same day MSA-I14's model was widened on macOS with X7 to X9, the base tier at 140 configurations. MSA-Q23 is answered (b), no command removes a receipt. MSA-Q22 has a third option, no token with the planning read taking the receipts. Held to R2 as MSA-Q29's option (a) restates it, two writers that start from any position need the token, so the answer is that read with the token. MSA-Q29 is raised, since a command its own check refused leaves no receipt and its resend can apply later. A unit's operations cannot share one `WHERE`, so the lowering is a receipt written first under a joint guard, which two store probes support on three engines, and the maintainer prefers the persistence compiler to emit it. MSA-Q21 is answered, the persistence compiler's unit. On 2026-11-25 MSA-Q22 was answered, the token with that read, and MSA-Q29, a refused command leaves nothing and only an answer of applied is final. Refreshed 2026-11-25. MSA-I14 is built and decided. The maintainer accepted three addenda that day: to ADR-A149, a command applies whole or not at all, to ADR-A123, the unit in the persistence compiler, and to ADR-A152, the triple-store page follows the domain's `main` branch. MSA-Q21 to MSA-Q24 and MSA-Q29 to MSA-Q31 are answered. The unit's build is planned as MSA-U1 to MSA-U8, from the IR's `Unit` to the studio's writer on units, the writer token, the patch log under the receipt, receipt retention, and a probe of the unit under two clients at once, which the writer's move waits on. Its lowering holds in memory on three engines (TSD-80), on Fuseki over TDB2 by HTTP and on Oxigraph on disk by one client. A succeeded job's rule is in its update's guard and tested with two writers, which pays TD-181. MSA-F17 is briefed, the writer's attempts, back-off and circuit breaker as a deployment's configuration, with MSA-Q32 to MSA-Q34 open and its settings in [component-administration](plans/component-administration.md), which gains a configuration side, ADM-3. What waits on the maintainer is a verdict on MSA-F15, MSA-I5, MSA-I6, MSA-I7, MSA-I10 and MSA-I14, MSA-Q25 to MSA-Q28, and MSA-Q32 to MSA-Q34. MSA-I8 follows those verdicts. On 2026-12-05 MSA-F18 and MSA-F19 are built on `spi/multi-store-architecture`. MSA-F18 changes four generated forms so that dotNetRDF reads them as rdflib, Oxigraph and Jena do, under the maintainer's answers to MSA-Q35 to MSA-Q40, and waits on the maintainer's gate and the addendum to ADR-A123 it proposes. MSA-Q41 is answered and form G built, so no form costs more on Oxigraph or Jena.

## 5. Smaller units

The units outside an epic are rows of section 1's generated table, with their state, next slice and the branches that move them, and their own charts there once they have five dated slices. Nothing is listed twice.

**More of the studio's browser journeys on the real stack, not yet a unit.** Added 2026-11-06. `mise run test:config-studio-browser` runs 23 journeys against the in-memory fake service and 3 against a real stack, so a fault in the service, the writer, the broker or the worker reaches only those 3. The first candidates are the journeys that wait on a job, among them what the `studio-worker-liveness` pack records as not driven by a browser, a view attaching to its running publication or mapping proposal, and the Build view's wait for a queued job.

## 6. The platform programme

**Documents.** [epic plan](plans/lattice-platform-agentic-development-v0.2.md), phase plans [0](plans/phase-0-plan.md) to [4](plans/phase-4-plan.md), status records [0](status/phase-0-status.md) to [4](status/phase-4-status.md), [continuation status](status/platform-continuation.md).

The first platform build (the earlier phases 0 to 6: Surface lifecycle and ledger, workers, release integration, OCI adapter, projection lowering, MORK review and governance queue) is merged and accepted, as the continuation status and the six phase handoffs record (2026-09-20), with the verification gaps each handoff lists. The new programme's phases are sequential, and none has started a code slice.

```mermaid
flowchart LR
    P0["Phase 0, decisions and foundations"] --> P1["Phase 1, graph-primary core"]
    P1 --> P2["Phase 2, ingestion and query"]
    P2 --> P3["Phase 3, operation plane"]
    P3 --> P4["Phase 4, maturity"]

    classDef doing fill:#fff1c2,stroke:#a07800
    classDef todo fill:#eeeeee,stroke:#888888
    class P0 doing
    class P1,P2,P3,P4 todo
```

**Phase 0** reads built (2026-09-23), with its decision pack drafted and pending ratification. PLT-0.1.1 to PLT-0.1.13 are built, PLT-0.1.3 on 2026-10-10 and the rest on 2026-09-23, and PLT-0.1.14 (threat model), PLT-0.1.15 (NFR catalogue) and PLT-0.2r (build skeleton) are planned. The pack drafted 17 ADRs on 2026-09-23 (A-48, A-50, A-51, A-54, A-57, A-59, A-62, A-63, A-65 to A-69, A-71, A-74, A-75, A-81). Sixteen are Proposed, and A-51 is superseded by A-82, also Proposed. A-76 (Maven or Gradle) is not drafted, the `graph-spi` and `semantic-dataset-spi` decision is open, and the A-44 and A-81 renumbering awaits the maintainer's confirmation. Milestones M0 and M1 are not demonstrated.

**Phases 1 to 4.** Phase 1 reads blocked (2026-09-22) on Phase 0's exit gate. Phases 2 and 3 are planned rolling-wave placeholders, expanded at P1.11.3 and P2.11.4 respectively. Phase 4 is planned and sized only after Phase 3's measurements.

## 7. Branches

<!-- BEGIN GENERATED work-board-branches. Written by `mise run build:roadmap` from the status records on every branch. Edit a status record, never this region. -->

Branches with a commit `main` lacks, from the same reading.

| Branch | Tip | Ahead of main | Upstream | Moves |
|---|---|---|---|---|
| `ccs-trunk` | 2026-11-04 | 54 | pushed | FM-4 |
| `claude/dotnet-services-plan` | 2026-12-02 | 218 | pushed | no mark |
| `claude/extractor-debt-and-upstream-backlog` | 2026-12-05 | 1 | pushed | no mark |
| `claude/modest-ramanujan-cgvs0p` | 2026-12-02 | 224 | pushed | no mark |
| `docs/placement-vehicles-structure` | 2026-12-03 | 155 | pushed | ADM-0, ADM-1, ADM-2, AOR-12, AOR-13, AOR-2, AOR-3, AOR-3b, AOR-4, AOR-5, AOR-6, AOR-7, AOR-8, AOR-9, CCS-0, CCS-1, CCS-2, FMH-1.1, FMH-1.2, FMH-1.2a, FMH-1.2b, FMH-1.2c, FMH-2, FMH-2.0, FMH-2.1, FMH-2.2, FMH-2.3, FMH-2.4a, FMH-2.4b, FMH-2.5, FMH-2.6, FMH-2.6b, FMH-2.6e, FMH-2.6f, FMH-2.8c, FMH-HO2, FMH-W65, LG-11, LG-12, LG-2, LG-20, LG-23, LG-24, LG-25, LG-26, LG-27, LG-28, LG-29, LG-30, LG-31, LG-32, LG-33, LG-34, LG-35, LG-36, LG-7, LG-9, MSA-F1, MSA-F10, MSA-F11, MSA-F12, MSA-F13, MSA-F14, MSA-F15, MSA-F16, MSA-F2, MSA-F3, MSA-F4, MSA-F5, MSA-F6, MSA-F7, MSA-F8, MSA-F9, MSA-I1, MSA-I11, MSA-I12, MSA-I13, MSA-I14, MSA-I2, MSA-I3, MSA-I4, MSA-I5a, MSA-I6, MSA-I9, OD-0, OD-1, OD-2, OD-3, OD-4, OD-5, OD-6, OD-7, OD-DOC1, OD-ELC1, OD-MC1, OD-RC1, OD-RC2, OD-RC3, OD-REL1, OD-VER1, SVA-X3, TUT-0, VM-0, VM-1, VM-2, VM-3, VM-4, VM-5, VM-6, VM-7, VM-8, VR-10, VR-11, VR-12, VR-8, VR-9 |
| `fm/ledger-proofs-on-the-target-kernel` | 2026-11-16 | 11 | pushed | no mark |
| `fml/isabelle-layers` | 2026-11-04 | 33 | pushed | no mark |
| `getting-started-vyd` | 2026-11-09 | 3 | pushed | no mark |
| `persistence-mbt` | 2026-09-23 | 1 | pushed | board not on the grammar, 26 rows. Run `mise run work:normalise -- --apply` and `mise run work:rename -- --apply` there |
| `realign/config-authoring-studio` | 2026-11-03 | 167 | pushed | CCS-8a, CCS-9b.3, CCS-9b.4, CCS-9c, CCS-9d, FM-4 |
| `spi/multi-store-architecture` | 2026-12-05 | 174 | pushed | ADM-0, ADM-1, ADM-2, ADM-3, AOR-12, AOR-13, AOR-2, AOR-3, AOR-3b, AOR-4, AOR-5, AOR-6, AOR-7, AOR-8, AOR-9, CCS-0, CCS-1, CCS-2, FMH-1.1, FMH-1.2, FMH-1.2a, FMH-1.2b, FMH-1.2c, FMH-2, FMH-2.0, FMH-2.1, FMH-2.2, FMH-2.3, FMH-2.4a, FMH-2.4b, FMH-2.5, FMH-2.6, FMH-2.6b, FMH-2.6e, FMH-2.6f, FMH-2.8c, FMH-HO2, FMH-W65, LG-11, LG-12, LG-2, LG-20, LG-23, LG-24, LG-25, LG-26, LG-27, LG-28, LG-29, LG-30, LG-31, LG-32, LG-33, LG-34, LG-35, LG-7, LG-9, MSA-F1, MSA-F10, MSA-F11, MSA-F12, MSA-F13, MSA-F14, MSA-F15, MSA-F16, MSA-F17, MSA-F18, MSA-F19, MSA-F2, MSA-F3, MSA-F4, MSA-F5, MSA-F6, MSA-F7, MSA-F8, MSA-F9, MSA-I1, MSA-I10, MSA-I11, MSA-I12, MSA-I13, MSA-I14, MSA-I2, MSA-I3, MSA-I4, MSA-I5, MSA-I5a, MSA-I6, MSA-I7, MSA-I9, MSA-U1, MSA-U2, MSA-U3, MSA-U4, MSA-U5, MSA-U6, MSA-U7, MSA-U8, OD-0, OD-1, OD-2, OD-3, OD-4, OD-5, OD-6, OD-7, OD-DOC1, OD-ELC1, OD-MC1, OD-RC1, OD-RC2, OD-RC3, OD-REL1, OD-VER1, TUT-0, VM-0, VM-1, VM-2, VM-3, VM-4, VM-5, VM-6, VM-7, VM-8 |
| `spi/sql-backend` | 2026-11-17 | 3 | pushed | no mark |
| `spi/worktree-s` | 2026-11-19 | 69 | pushed | AOR-12, AOR-13, AOR-2, AOR-3, AOR-3b, AOR-4, AOR-5, AOR-6, AOR-7, AOR-8, AOR-9, CCS-0, CCS-1, CCS-2, FMH-1.1, FMH-1.2, FMH-1.2a, FMH-1.2b, FMH-1.2c, FMH-2, FMH-2.0, FMH-2.1, FMH-2.2, FMH-2.3, FMH-2.4a, FMH-2.4b, FMH-2.5, FMH-2.6, FMH-2.6b, FMH-2.6e, FMH-2.6f, FMH-2.8c, FMH-HO2, FMH-W65, LG-11, LG-12, LG-2, LG-20, LG-23, LG-24, LG-25, LG-26, LG-27, LG-28, LG-7, LG-9, MSA-F1, MSA-F2, MSA-F3, MSA-F4, MSA-F5, MSA-F6, MSA-F7, MSA-F8, MSA-F9, MSA-I1, MSA-I11, MSA-I12, MSA-I13, MSA-I2, MSA-I3, MSA-I4, MSA-I5a, MSA-I6, MSA-I9, OD-0, OD-1, OD-2, OD-3, OD-4, OD-5, OD-6, OD-7, OD-DOC1, OD-ELC1, OD-MC1, OD-RC1, OD-RC2, OD-RC3, OD-REL1, OD-VER1, TUT-0, VM-0, VM-1, VM-2, VM-3, VM-4, VM-5, VM-6, VM-7, VM-8 |
| `spi/worktree-s2` | 2026-11-23 | 125 | pushed | ADM-0, ADM-1, ADM-2, AOR-12, AOR-13, AOR-2, AOR-3, AOR-3b, AOR-4, AOR-5, AOR-6, AOR-7, AOR-8, AOR-9, CCS-0, CCS-1, CCS-2, FMH-1.1, FMH-1.2, FMH-1.2a, FMH-1.2b, FMH-1.2c, FMH-2, FMH-2.0, FMH-2.1, FMH-2.2, FMH-2.3, FMH-2.4a, FMH-2.4b, FMH-2.5, FMH-2.6, FMH-2.6b, FMH-2.6e, FMH-2.6f, FMH-2.8c, FMH-HO2, FMH-W65, LG-11, LG-12, LG-2, LG-20, LG-23, LG-24, LG-25, LG-26, LG-27, LG-28, LG-29, LG-30, LG-31, LG-32, LG-33, LG-34, LG-35, LG-7, LG-9, MSA-F1, MSA-F10, MSA-F11, MSA-F12, MSA-F13, MSA-F14, MSA-F15, MSA-F16, MSA-F2, MSA-F3, MSA-F4, MSA-F5, MSA-F6, MSA-F7, MSA-F8, MSA-F9, MSA-I1, MSA-I11, MSA-I12, MSA-I13, MSA-I14, MSA-I2, MSA-I3, MSA-I4, MSA-I5a, MSA-I6, MSA-I9, OD-0, OD-1, OD-2, OD-3, OD-4, OD-5, OD-6, OD-7, OD-DOC1, OD-ELC1, OD-MC1, OD-RC1, OD-RC2, OD-RC3, OD-REL1, OD-VER1, TUT-0, VM-0, VM-1, VM-2, VM-3, VM-4, VM-5, VM-6, VM-7, VM-8 |
| `tutorial/studio-guide` | 2026-11-10 | 2 | pushed | no mark |
| `vyvid-migration` | 2026-11-05 | 34 | pushed | no mark |
| `vyvid-quanta-builtin` | 2026-11-08 | 3 | pushed | no mark |

<!-- END GENERATED work-board-branches -->

## 8. The critical path

The longest chain of dependencies now runs through CCS's tranche D, with Ledger LG-3 and Ensemble ES-3 beside it, into its evaluator, and from there into formal methods and AIR's later phases. AIR-3.3 and NRS-1 lead to CCS-13 and CCS-13a beside that chain.

```mermaid
flowchart LR
    Q1["AIR-3.3-Q1 decided"] --> AIR33["AIR-3.3 readings in SWRL and OWL"]
    AIR33 --> NRS1["NRS-1 condition composition acyclicity"]
    AIR33 --> CCS13["CCS-13 relation plans"]
    NRS1 --> CCS13
    NRS1 --> CCS13a["CCS-13a joint satisfiability"]
    K93["CCS-9b.3b aggregate bindings"] --> K94["CCS-9b.4 qualifying rules"]
    K94 --> REST["CCS-9d, CCS-9c"]
    REST --> CCS12["CCS-12 evaluator"]
    REST --> CCS13
    LG29C["Ledger LG-30 and LG-29"] --> LG3C["Ledger LG-3"]
    LG29C --> MSA78["MSA-I8, after the verdicts on MSA-I5 to MSA-I7, MSA-I10 and MSA-I14"]
    LG3C --> CCS12
    ES3C["Ensemble ES-3"] --> CCS12
    K8A["CCS-8a template library"] --> CLOSE
    K94 --> K16c["CCS-16c Party shares removed"]
    CCS12 --> FMB4["FMB-4 evaluation context"]
    FMB4 --> G["FM track G instrument assurance"]
    FMC3["FMC-3 slot exclusivity"] --> G
    CCS12 --> CLOSE["CCS-14 to CCS-17, epic close"]
    K16c --> CLOSE
    REST --> IMA3["IMA phase 3"]
    VR4["v-rig built 2026-11-08,<br/>a run on a rig and its triage"] --> C4A["FM C4 Alloy model of A130"]
    C4A --> A130["ADR-A130 accepted"]
    A130 --> ES012["Ensemble ES-0 to ES-2"]
    ES012 --> ES3C
    LG2C["Ledger LG-2"] --> ES3C
    ES3C --> ES45["Ensemble ES-4 and ES-5"]
    ES45 --> AIR71["AIR-7.1 programme module"]
    LG2C --> AIR71
    LG3C --> AIR71
    CBAA["Open CBAA integrates AIR 1 to 4"] --> AIR5["AIR phase 5"]
    LG3C --> AIR5
```

**Reading it.**

- **CCS-9b.3b and CCS-9b.4** gate the most work. CCS-9b.4, CCS-9d, CCS-9c and CCS-16c, the evaluator, the epic's close, FMB-4 and FM track G, and IMA Phase 3 sit downstream. CCS-13a does not, since it is blocked on NRS-1 only.
- **AIR-3.3** is ready once AIR-3.3-Q1 is answered, since HQ-6a.2 has merged. It gates CCS-13 on the CCS board and NRS-1 on the NRS board, so relation plans wait on it twice over, and the evaluator does not.
- **Ledger LG-3 and Ensemble ES-3** gate the evaluator, CCS-12, from outside CCS. LG-3 is planned, and the ensemble gained a status record on 2026-11-04 carrying all ten of its rows. Refreshed 2026-11-23. LG-3 now waits on LG-29 as well as on its own questions, since an effect names an account definition by its identity, which LG-29 makes the account's key. LG-30 and LG-29 also stand before MSA-I8, and MSA-I7 and MSA-I10 were built on them on 2026-11-24.
- **The ledger does not gate the ensemble as a unit. One slice does.** Refreshed 2026-11-07, and LG-2 has been merged since 2026-11-09, so the gate it was is passed. ES-3 waits on LG-2 alone, ES-4 on LG-2 with LG-Q3 and LG-Q4 answered, and LG-4 gates only ES-8, the last ensemble slice. LG-3, LG-5 and LG-6 have no ensemble dependency. Two slices move the substrate release and so cannot be concurrent, LG-2 and ES-1, which puts ES-1 behind LG-2's merge rather than behind its build.
- **C4 is the ensemble's head gate, not the ledger.** ES-0 is blocked on ADR-A130's acceptance, which the ensemble plan places after the C4 Alloy model, so ES-0 to ES-2 cannot start whatever the ledger does. C4 is briefed in the track C plan with twelve checks as of 2026-11-07. Since 2026-11-07 it waits on [v-rig](plans/v-rig.md), whose RDF projection of a verification rig's declared view is the requirements oracle for the ledger and ensemble drafts, so that ADR-A130's text settles before C4 models it rather than after. The unit was built on 2026-11-08, every slice with its Validation Pack, and on its own mini-rig the layers refuse the projection 142 times, mostly for identities and units the format does not state, and 14 of 28 competency questions have no answer, among them that no term links an instrument to the account of its limit. What stands between C4 and its start is a run on a rig and the triage of its findings into the ledger, ensemble and programme plans, which is the maintainer's.
- **ADR-A130** alone takes the three CCS held questions HQ-2 (second case), HQ-7 and HQ-12, and it is still Proposed. ADR-A131 is Accepted and Ledger's layer is on `main`, and Ledger takes PDD-07, not a CCS held question.
- **AIR-7.1** waits on Ensemble ES-4 and ES-5 and on Ledger LG-2 and LG-3, along with AIR-7.0, P7-Q5 and CCS's Instrument tranche. The ADRs are not the gate, the slices are.
- **AIR Phase 5** waits on Open CBAA's integration of phases 1 to 4 and on Ledger LG-3, which is planned. PDD-08, the evaluation context, is split and unowned per `status/ledger.md`, with its pieces going to a Quantification slice, LG-2 and PDD-13.

## 9. Decisions waiting

<!-- BEGIN GENERATED work-board-decisions. Written by `mise run build:roadmap` from the status records on every branch. Edit a status record, never this region. -->

Read from the registers in this tree: 35 Proposed decisions, 25 pending design decisions, 153 rows of [technical debt](technical-debt.md), and 40 slices named only in prose, listed by unit in the identifier exceptions baseline.

### 9.1 Proposed decisions

| Decision | Subject | Status |
|---|---|---|
| [A-48](../architecture/decisions/ADR-A48-transaction-boundary-catalogue.md) | Transaction boundary catalogue (replaces CAP framing) | Proposed |
| [A-50](../architecture/decisions/ADR-A50-role-profiled-deployment.md) | Role-profiled deployment | Proposed |
| [A-54](../architecture/decisions/ADR-A54-dataset-topology.md) | Dataset topology and named-graph layout | Proposed |
| [A-57](../architecture/decisions/ADR-A57-change-feed.md) | Change feed via write-side emission and reconciliation | Proposed |
| [A-59](../architecture/decisions/ADR-A59-partitioned-work-queue-abstraction.md) | `PartitionedWorkQueue` abstraction | Proposed |
| [A-62](../architecture/decisions/ADR-A62-spc-namespace-harmonisation.md) | SPC namespace harmonisation and integration deferral | Proposed |
| [A-63](../architecture/decisions/ADR-A63-project-vs-environment-scoping.md) | Project vs environment scoping | Proposed |
| [A-65](../architecture/decisions/ADR-A65-provenance-model.md) | Provenance model (named-graph-per-batch) | Proposed |
| [A-66](../architecture/decisions/ADR-A66-principal-model.md) | Principal model extension | Proposed |
| [A-67](../architecture/decisions/ADR-A67-bi-temporal-model.md) | Bi-temporal model | Proposed |
| [A-68](../architecture/decisions/ADR-A68-pii-and-erasure.md) | PII and erasure | Proposed |
| [A-69](../architecture/decisions/ADR-A69-pack-trust-and-safe-sparql-subset.md) | Pack trust model and safe SPARQL subset | Proposed |
| [A-71](../architecture/decisions/ADR-A71-platform-licence-and-spi-seam.md) | Platform licence (MPL-2.0) and SPI seam | Proposed |
| [A-74](../architecture/decisions/ADR-A74-graph-primary-realm-model.md) | One declared authority per kind of state | Proposed |
| [A-75](../architecture/decisions/ADR-A75-three-tier-store-spi.md) | Three-tier store SPI (Core/Extended/Native) | Proposed |
| [A-81](../architecture/decisions/ADR-A81-control-plane-http-runtime.md) | Control Plane HTTP runtime | Proposed |
| [A-82](../architecture/decisions/ADR-A82-framework-neutral-identity-pattern-selection.md) | Framework-neutral identity pattern selection | Proposed |
| [A-84](../architecture/decisions/ADR-A84-standalone-minting-libraries.md) | Standalone minting libraries | Proposed |
| [A-101](../architecture/decisions/ADR-A101-term-parameters.md) | Term parameters | Proposed |
| [A-108](../architecture/decisions/ADR-A108-multi-axis-temporal-scope.md) | Multi-axis temporal scope | Proposed |
| [A-109](../architecture/decisions/ADR-A109-importable-rule-body-fragment.md) | The importable rule-body fragment | Proposed |
| [A-116](../architecture/decisions/ADR-A116-vocabulary-scheme-composition.md) | Vocabulary scheme composition | Proposed |
| [A-118](../architecture/decisions/ADR-A118-word-authoring-proof-of-concept.md) | Word authoring proof of concept | Proposed |
| [A-119](../architecture/decisions/ADR-A119-xslt-transformation-sidecar.md) | Bidirectional XSLT transformation sidecar | Proposed |
| [A-128](../architecture/decisions/ADR-A128-efficient-queries-and-shapes.md) | Efficient queries and shapes | Proposed, 2026-10-17 |
| [A-130](../architecture/decisions/ADR-A130-ensemble-layer.md) | Ensemble, a substrate layer for relations between instruments | Proposed |
| [A-133](../architecture/decisions/ADR-A133-git-hooks.md) | Git hooks check what a change touches, never block a push, and gate the merge into `main` | Proposed, 2026-10-23 |
| [A-135](../architecture/decisions/ADR-A135-contract-first-wire-types.md) | Contract-first wire types | Proposed, 2026-10-26 |
| [A-144](../architecture/decisions/ADR-A144-odrl-import-through-mork.md) | The contract builder imports ODRL policies as proposals, through a MORK mapping | Proposed, 2026-10-29 |
| [A-147](../architecture/decisions/ADR-A147-skolem-rule-for-mapped-sources.md) | How a MORK run names a source's blank nodes: from the node that reaches each and its descr | Proposed, 2026-10-29 |
| [A-148](../architecture/decisions/ADR-A148-mork-transform-backends.md) | MORK mappings over XML and JSON compiled to an XSLT stylesheet writing N-Triples and a JOL | Proposed, 2026-10-30 |
| [A-151](../architecture/decisions/ADR-A151-the-work-board.md) | The work board: a slice's state written once on its home unit's board as a word and a day, | Proposed, 2026-11-02 |
| [A-150](../architecture/decisions/ADR-A150-performance-integration-and-load-testing.md) | Benchmark reports kept in git, components measured alone, topologies started isolated from | Proposed, 2026-10-31 |
| [A-153](../architecture/decisions/ADR-A153-verification-rig-module.md) | A standalone module for the verification rig's intermediate representation: located and di | Proposed, 2026-11-08 |
| [A-156](../architecture/decisions/ADR-A156-mork-template-libraries.md) | A template library in MORK: a class for a library of templates and a property by which a s | Proposed, 2026-12-01 |

### 9.2 Pending design decisions

Every row of [pending-design-decisions.md](pending-design-decisions.md), which loses a row when a sketch, a plan or a decision settles it.

| Decision | Question |
|---|---|
| PDD-01 | Ownership, versioning and verification of InsurML components are not settled. |
| PDD-02 | Where the vocabulary and definition layers, with their SHACL rules, belong is not decided. |
| PDD-03 | How InsurML maps to InsurLE, and which tool checks that wording and code agree, is not decided. |
| PDD-04 | How one limit qualifies several relations. |
| PDD-05 | How meaning stated across several clauses is owned. |
| PDD-06 | Whether the persistence compiler gains a second IR that models SPARQL's semantics, between the configuration IR and the text. |
| PDD-08 | The rest of the evaluation context has no plan. |
| PDD-09 | A negotiation over a placement has no model. |
| PDD-10 | How LATTICE supports more than one language. |
| PDD-11 | Entry into force per holder, and the life of an offer before agreement. |
| PDD-12 | What mints a partitioned graph's IRI, and how a reader still knows its graph role. |
| PDD-13 | Whether the evaluation context gains a Datalog backend. |
| PDD-14 | Where a posting effective inside a sealed period goes. |
| PDD-15 | Whether a periodic amount is one account that resets or one account per period. |
| PDD-16 | A breaking change's release note must cite its decision (ADR-A113), and a README may cite only Accepted decisions (ADR-A127), so a note written while the decisi |
| PDD-17 | How the persistence compiler's default graph naming should answer Oxigraph reading every graph for the named-graph sweep. |
| PDD-18 | How a proposing agent, and a mapping, reach reference data the applied layers hold as `skos:Concept`s, such as an activity, a peril or a line of business. |
| PDD-19 | Whether generated code from the proofs becomes the evaluator itself, on several platforms, which PRI-47 and ADR-A-FM3 refuse as they stand. |
| PDD-20 | Where the documentation site keeps images, such as the Configuration Studio guide's screenshots. |
| PDD-21 | Whether the Configuration Studio guide's worked sample, a loan feed in JSON and XML mapped into the lending baseline, joins the studio's samples. |
| PDD-22 | Where the rules of a pass that reads and writes a ledger are stated. |
| PDD-23 | Whether a read over a set of ledgers names the version of what chose the set. |
| PDD-24 | How a studio command's digest treats blank nodes. |
| PDD-25 | Whether the studio harness should leave Erlang's port mapper daemon, `epmd`, running after a suite. |
| PDD-26 | Whether an exact share kept as two integers serves payments. |

<!-- END GENERATED work-board-decisions -->

## 10. The maintainer's queue

In the order that unblocks the most work, proposed by the agent at each handoff and ordered by the maintainer. Rewritten 2026-11-06. **Checked 2026-11-23.** Item 1's branch, `fix/studio-worker-heartbeat`, is no longer on the remote, and the two worktrees of item 6 are gone, so both look done but for the ours-merge on `ccs-trunk`. Item 9's branch is still on the remote. Items 12 and 13 come first for the two machines' work, and within item 12 the order we propose is the verdicts on the six rows, then LG-30 and LG-29, then LG-35 and LG-34.

1. **Verify and merge `fix/studio-worker-heartbeat`**, which keeps the studio worker alive through a job of minutes, so validation no longer shows Validating without end and a compilation or a proposal finishes. Run `mise run check:config-studio`, `mise run studio:liveness` and `mise run test:config-studio-browser`, and note that the studio's stack now starts a second worker for the long queue.
2. **Finish `vyvid-migration` on `main`**, squash-merged 2026-11-06 (plan [vyvid-migration](plans/vyvid-migration.md)). In the main checkout run `vyd trust` and `mise run bootstrap`, and commit the regenerated regions. The addendum of 2026-11-06 on ADR-A152, accepted, has VM-1 reopened and verified for `bootstrap:vyvid` leaving an editable install alone. The index, the board and the skills are Вивід's, and the triple-store record lives in its domain at tag `v0.1.0`. Every other branch merges `main` in before any other work.
3. **Accept or reject ADR-A151**, and the Proposed decisions section 9 lists, oldest first. **ADR-A130 is not among the ones to take now**, noted 2026-11-07: the ensemble plan gates its acceptance on the C4 Alloy model, which checks the claims it gained over four days of change, and C4 is briefed and unstarted, placed after [v-rig](plans/v-rig.md) VR-1 to VR-4 on 2026-11-07 so the rig's findings reach the text first. Accepting it earlier unblocks the whole ensemble unit and the three CCS held questions, and spends the check that was the reason to wait. The decision on ES-Q10, whether decision 5 states the positional-total-order condition its independence-of-order bullet rests on, belongs in the same text C4 checks.
4. **Review the verification rig unit** ([plan](plans/v-rig.md), [status](status/v-rig.md)), built 2026-11-08 on `docs/placement-vehicles-structure` with one commit per slice. ADR-A153 was accepted on 2026-11-16 and the module's four tags exist. What is left is the review of VR-1 to VR-7, the answers to VS-Q1 and VS-Q2, a slice that points P2 at the kernel LG-9 moved, which is on `main`, an agent for VR-8 from [its brief](notes/rig-agent-brief-2026-11-16.md), and a first run on a rig, with `mise run v-rig -- --rig <rig> --extension <the rig's extension>`, whose report under `.local/v-rig/<rig digest>/` is what C4 waits for. TD-157 asks whether the deny-terms check should read every list it is given.
5. **Machine S's ledger proofs are closed.** LG-7, LG-8, LG-9 and LG-20 are on `main`, and the maintainer verified LG-9 and LG-20 on 2026-11-19. Machine S now works the multi-store architecture epic, item 13.
6. **Remove the worktrees the squash merges came from**, `ccs-board-corrections` and the rehearsal clone `hook-profile`, and run the ours-merge on `ccs-trunk` its agent proposed.
7. **Decide `persistence-mbt`**, its sections 5.5 and 5.6 against the conformance suite.
8. **Write the board rows** section 9 counts as slices named only in prose, listed by unit in the identifier exceptions baseline.
9. **Delete `config_studio_GD`** on the remote, which holds nothing `main` lacks.
10. **Accept the tutorial and bring it onto `main`.** Read it end to end (TUT4-05), merge `main` into `tutorial/guide`, and squash-merge it with the AI disclosure trailer. The Configuration Studio guide goes on in `tutorial/studio-guide` (plan `lattice-tutorial` §9).
11. **Start OD-DOC4, the layer interactions record**, once the ledger's design is settled (the scenarios note ruled through, LG-Q23 decided, as it was on 2026-11-13, machine S's brief written). One maintained architecture document on how the layers work together at design time and at runtime, with two events traced end to end, [briefed](plans/improved-ontology-documentation.md) with its inputs, and kept current by STD-326.
12. **The ledger, what waits on the maintainer**, refreshed 2026-11-20. The rework of the vocabulary is built and reviewed, and how each of its questions was settled is in the ledger's [status record](status/ledger.md). Eight things are left. Answer LG-Q58 of the [sketch on a later version of a definition](sketches/ledger-definition-versions-in-force.md), which definitions one supersession may name. LG-29 is built, and LG-Q57 is answered. ADR-A131's addenda of 2026-11-20 and 2026-11-23 were accepted on 2026-11-23. Give a verdict on LG-11, LG-25 to LG-28, LG-12, LG-30 and LG-32, each probed on 2026-11-23, with LG-30 built that day. LG-35, the kernel and its proofs, and LG-34 follow. Answer BHL-Q1 to BHL-Q7 of the [brief for LG-3](sketches/behaviour-on-the-ledger.md), which hold Behaviour's migration. Answer WPG-Q2, where the declared ceiling lives, in the [waterfall proofs sketch](sketches/waterfall-proofs-and-the-generality-gap.md). File the [drafted report](notes/upstream-sparql-engine-reports.md#oxigraph-on-disk-store-loses-concurrent-updates) on Oxigraph on disk, which loses guarded writes by a design choice of Oxigraph 0.5.0 (TSD-73, TD-162), and whose patch is built and tested on `v0.5.13` and on `main`. Read LG-22's figures, where a reading B that follows the account's policy (STD-336) is still owed in the benchmark. PDD-23, a read over a set of ledgers, waits in the [register](pending-design-decisions.md).
13. **The multi-store architecture epic**, refreshed 2026-11-23 ([status](status/multi-store-architecture.md)). `docs/placement-vehicles-structure` is merged into `spi/multi-store-architecture`, which is a merging point from here. Machine S's second bundle is there, with MSA-F1 to MSA-F9, MSA-I2 reworked on the owner's ledger, and MSA-I6 in part. The fixes and the models are reviewed by reading, which planned MSA-F10 to MSA-F14, and wait on the maintainer's verdict. MSA-I14, a design that admits no inconsistent state, is urgent and comes before MSA-I8. What is left of the epic is MSA-I5a, MSA-I5, the rest of MSA-I6, MSA-I7, MSA-I8 and MSA-I10, of which the last three wait on the ledger's rework. Machine S builds them and the rework on `spi/worktree-s`. Its bundles are imported there, that branch is merged into `spi/multi-store-architecture`, and the ledger's branch is merged in after it. What waits on the maintainer is a verdict on each fix, the addendum to ADR-A149's decision 13 that MSA-F7's Validation Pack drafts, and MSA-I2's candidate R6 (PDD-23). On 2026-11-23 the ledger's LG-30 and LG-29 landed, MSA-I7 and MSA-I10 were released, and machine S was handed a new branch for its last days. MSA-I8 waits on the maintainer's decision from MSA-I14. Refreshed 2026-11-24. Machine S's second bundle of `spi/worktree-s2` carries MSA-F15, MSA-I5, MSA-I6, MSA-I7, MSA-I10 and the model for MSA-I14, each with questions in its Validation Pack. It was run again on macOS and merged into `spi/multi-store-architecture` that day. The order we propose from here is MSA-Q21 to MSA-Q23, which decide MSA-I14 and release MSA-I8, then the verdicts on MSA-F15, MSA-I5, MSA-I6, MSA-I7 and MSA-I10, then MSA-Q24 to MSA-Q28. Later that day MSA-Q23 was answered (b) and MSA-Q29 raised, and on 2026-11-25 MSA-Q21, MSA-Q22 and MSA-Q29 were answered, so MSA-I14 is decided. The addendum to ADR-A149 that states it, a command applies whole or not at all, is accepted on 2026-11-25 with the addenda to ADR-A123 and ADR-A152. What we ask of the maintainer next, in order: verdicts on MSA-F15, MSA-I5, MSA-I6, MSA-I7, MSA-I10 and MSA-I14, which release MSA-I8, then MSA-Q32 to MSA-Q34, which release MSA-F17, then MSA-Q25 to MSA-Q28, then a branch for MSA-U1. Added 2026-12-04: slice MSA-F18 waits on MSA-Q35, MSA-Q36, MSA-Q37, MSA-Q39 and MSA-Q40, one for each generated form dotNetRDF reads differently, each with its probe and figures in the [sketch](sketches/multi-store-architecture.md) and the [Validation Pack](validation/MSA-F18.md). MSA-F19 is built. Refreshed 2026-12-05: the maintainer answered MSA-Q35 to MSA-Q40 and MSA-F18 is built, with forms A to D in the generator, form E left and no change for `ENCODE_FOR_URI`. It waits on the maintainer's gate, which holds the proposed addendum to ADR-A123, one changed expectation for dotNetRDF and form G, the version row's block and its tests in a group of their own, built by the answer to MSA-Q41 after repeated runs showed form A cost Oxigraph's rows replace 3 to 5 per cent (TSD-93). With it the rows replace is faster than before the slice on Oxigraph and Jena ([Validation Pack](validation/MSA-F18.md)).
14. **Read the `dotnet-services` proposal and answer DN-Q1 to DN-Q16**, added 2026-12-02 and revised the same day after a full read of the Java ([sketch](sketches/dotnet-services.md), [plan](plans/dotnet-services.md), [status](status/dotnet-services.md)). It proposes .NET versions of the studio's service, writer and caller libraries, held to a closed contract and one kit of cases, and its first slice spikes the .NET engines, SaxonCS-HE, a port of JOLT, and a simulation on Jena through a server against dotNetRDF's own engine. Nothing is built. Its first four phases change no .NET file and are worth having for the Java studio alone. The sketch's section 8 lists findings about the Java as it stands, a probable unread PATCH body among them. It is placed last, since it unblocks no work in flight.

## 11. Completed units

<!-- BEGIN GENERATED work-board-completed. Written by `mise run build:roadmap` from the status records on every branch. Edit a status record, never this region. -->

Every unit whose Status line reads merged, tagged or dropped and that no branch moves, with its slices, and a chart per group of their merged, tagged or dropped slices with a day, whatever its age.

| Unit | Kind | State | Slices | Last day |
|---|---|---|---|---|
| DESIGN_SKETCHES_INDEX | unit | dropped 2026-09-20 | 0 | 2026-09-20 |
| [config-studio](plans/config-studio.md) | unit | merged 2026-10-30 | 0 | 2026-10-30 |
| design-sketches-validation-summary | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| governance-surfaces | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| implementation-handover-historical | unit | dropped 2026-09-20 | 0 | 2026-09-20 |
| iri-patterns-post-3866b21-remediation | unit | merged 2026-09-23 | 0 | 2026-09-23 |
| llm-training-mtp | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| mork-package-split | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| mtp-execution | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| [multi-store-conformance](plans/multi-store-conformance.md) | unit | merged 2026-10-29 | 5 | 2026-10-29 |
| ontology-root-relocation | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| phase-0-1-handoff | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| phase-2-handoff | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| phase-3-handoff | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| phase-4-handoff | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| phase-5-handoff | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| phase-6-handoff | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| platform-continuation | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| [rdf-sparql-patterns-remediation](plans/rdf-sparql-patterns-remediation.md) | plan | merged 2026-09-25 | 0 | 2026-09-25 |
| repository-topology-a77 | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| spc-package-split | unit | merged 2026-09-20 | 0 | 2026-09-20 |
| surface-mork-unified-projection | unit | merged 2026-09-22 | 0 | 2026-09-22 |
| surface-outstanding-items | unit | merged 2026-09-22 | 0 | 2026-09-22 |
| [toolchain-jdk25-python314](plans/toolchain-jdk25-python314.md) | unit | merged 2026-09-23 | 0 | 2026-09-23 |
| validation-pause-handover | unit | dropped 2026-09-20 | 0 | 2026-09-20 |
| validation-status | unit | merged 2026-09-20 | 0 | 2026-09-20 |

```mermaid
flowchart LR
    K1["building"]:::active --- K2["built or verified"]:::open --- K3["merged or tagged"]:::done --- K4["blocked"]:::crit
    classDef active fill:#4e9af1,stroke:#1f5fbf,color:#000
    classDef open fill:#f2c14e,stroke:#b8860b,color:#000
    classDef done fill:#8fcf8f,stroke:#2f7d32,color:#000
    classDef crit fill:#f28b82,stroke:#b23a30,color:#000
```

```mermaid
%%{init: {"themeVariables": {"taskBkgColor": "#f2c14e", "taskBorderColor": "#b8860b", "taskTextColor": "#000000", "activeTaskBkgColor": "#4e9af1", "activeTaskBorderColor": "#1f5fbf", "activeTaskBorderColor": "#1f5fbf", "doneTaskBkgColor": "#8fcf8f", "doneTaskBorderColor": "#2f7d32", "critBkgColor": "#f28b82", "critBorderColor": "#b23a30", "taskTextDarkColor": "#000000", "taskTextLightColor": "#000000"}}}%%
gantt
    title Multi-store-conformance
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section multi-store-conformance
    MSC-1 platform sparql-testkit :done, msc1, 2026-10-27, 2026-10-29
    MSC-2 Jena in the persistence :done, msc2, 2026-10-27, 2026-10-29
    MSC-3 Jena in the compilers :done, msc3, 2026-10-27, 2026-10-29
    MSC-4 benchmark persistence-store-p :done, msc4, 2026-10-27, 2026-10-29
    MSC-5 TSD-42 and TSD-43 on Jena :done, msc5, 2026-10-27, 2026-10-29
```

<!-- END GENERATED work-board-completed -->

## 12. Observations

These are findings from building this roadmap, offered as hypotheses for the maintainer to check. Rewritten 2026-11-02, when sections 1, 7, 9 and 11 became generated. One added 2026-11-05.

- **A slice named only in prose is invisible to the board.** 40 remain as section 9 counts them on 2026-11-23, 34 after `work:adopt`, listed by unit in the identifier exceptions baseline, and the git log names none of them as built. The ensemble's ten gained a record on 2026-11-04 and are no longer among them.
- **A proof of a law for one domain's instance is not a proof of the law.** Added 2026-11-07. An external Isabelle development of the reinsurance inurement waterfall proves uniqueness over an acyclic dependency relation, and its argument uses only well-foundedness and the fact that a step reads its declared predecessors, so the general theorem looks to be a refactoring away. What it does not carry is Undetermined, which is the order ADR-A130 decision 5's least fixpoint is taken over, and reading one for the other had me report a decision unsound that is not. The gap worth naming is between the OWL encodings, the proofs and the runtime: a law can hold in all three and be a different law in each, and a code-generation spike found the generated code partial on a cofinite set that neither the encoding nor the proof restricts (TD-155).
- **Two sessions numbered the same finding in a domain.** Added 2026-11-25. A finding written here as TSD-76 met a TSD-76 another session had pushed to the triple-stores domain a day earlier, and was renumbered TSD-80 before its push, after a LATTICE commit message had already named it TSD-76. A domain's register has no check that sees another clone, so the hypothesis is that a session fetches a domain before numbering in it, as first in wins already asks of a branch.
- **Two branches numbered the same standards.** `docs/work-board` and `realign/config-authoring-studio` both took STD-300 upward on 2026-11-02, and both held a TD-137. `check:identifiers` dates a row by its day, so first in wins found a tie, and at the realign branch's merge of `main` the work board's rows kept their numbers and the realign rows became STD-308 to STD-316 and TD-139. A branch cannot know what another numbers until a fetch, and the board's `--fetch` is the moment to look.
- **The historic ids were the real cost.** Four of the five branch analyses asked for on 2026-11-02 were answered by content measurement in minutes, but the 34 track H ids took three passes to recognise as the packs' own spelling of boarded slices. A pack named by its slice closes that gap for new work.
- **H3.1 was not track H's H3.** The code-generation spike on `fml/isabelle-layers` was the formal-methods epic's FM-D10 decision at work, and the plan's H3 is the specification registry. It is homed as FM-CG1 and FM-CG2 on the formal-methods board since 2026-11-05. A slice that borrows a number from a plan it does not belong to is read as that plan's.
- **Most of the index tooling was never LATTICE's.** Of the 5,800 lines under `tools/knowledge/`, about 280 derive the architectural quanta, and the board's 2,400 are configuration under Вивід. The switch planned as `vyvid-migration` keeps LATTICE's rules where they are and moves the code that reads them.
- **The hand-written sections age with the epics.** Sections 2, 3, 4, 6 and 8 describe the epics' dependencies, layers, state and critical path as prose and diagrams, and each is refreshed at the events the lifecycle skill names, never by the tool. Where one disagrees with section 1, section 1 is right.
- **A durable queue outlives the names a release retires.** The studio's `lattice.studio.jobs` held messages of the kind `cst:Refresh` after a release renamed it, and the worker that met one ended and met it again at every start. The worker now rejects a job it cannot write and goes on, but a release that renames a kind, a queue or a routing key has no step that drains or migrates what a broker still holds, and `studio:up` does not say so.
