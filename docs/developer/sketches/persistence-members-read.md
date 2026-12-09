<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# A members read that stays within a checkpoint's stretch (sketch)

**Unit type:** a brief for a slice, FMH-2.13 of [formal-methods-track-h](../plans/formal-methods-track-h.md), then a decision
**Status:** raised 2026-12-08 by TD-277, from the eligibility-conformance unit's slice ECC-1l. Briefed 2026-12-09, with the facts read from source and the forms measured on Oxigraph and rdflib. FMH-Q1 to FMH-Q8 are open, and no production code changes before they are answered
**Touches:** `tools/persistence` (the builders `_members` and `_append_version`), `benchmark/persistence-membership`, the Persistence README §5.6.11, ADR-A123's addendum on membership encoding, MEC-66, CAP-55, TD-277, TD-280
**Measured by:** [`spikes/audit-derived-structures`](../../../spikes/audit-derived-structures/README.md), `member_read.py` (ECC-1l) and `append_forms.py` (this brief)

## 1. The problem

A family under `dal:DeltaMembership` stores a version's members as changes, and the generated `members` read resolves them back to the nearest checkpoint, at most `dal:checkpointEvery` versions (README §5.6.11). The read's text reaches further than that. It finds the checkpoint and the chain with `pat:previousVersion*` from the version, a closure that reaches the first version of the history. [ECC-1l](../validation/ECC-1l.md) measured it. On Oxigraph one read of 500 members took 0.0085 s at 111 versions and 6.8 s at 3,199, though no read uses more than 16 versions. On rdflib it took 43 s at 799 and cannot be evaluated past about 990 versions, since rdflib walks `p*` with one Python call a step (TSD-149).

So a family kept under delta membership reads more slowly with every version it appends, and its tests cannot run a long history on rdflib. ECC-1l tried two forms over triples derived beside each version and left three things open, which this brief closes: a history with a fork, the derived triples written by the append's own update, and whether a form exists that is right at a fork with no closure.

## 2. Where it sits

```mermaid
flowchart LR
  C["compile, dal:checkpointEvery resolved"] --> B["builders.py"]
  B --> AV["_append_version, append-version-delta"]
  B --> MR["_members, the members read"]
  AV -- "version, revision link, previousVersion, adds, drops" --> D[("data graph")]
  AV -- "seq, head, currentVersion" --> M[("meta graph, the version row")]
  AV -- "receipt with seq" --> L[("log graph of the month")]
  CL["caller, is_checkpoint and the payload"] --> AV
  D --> MR
  MR -- "?member" --> R["caller, materialise and validate"]
```

- **The read.** `_members` in `tools/persistence/src/persistence/builders.py` is kind `MembersRead`, at builder version 2. It takes `$version` and `$membershipProperty`, reads the data graph only and returns `?member` (ADR-A123, the addendum on membership encoding, decision 2). Its text holds seven closures of `pat:previousVersion*`.
- **The write.** `_append_version` guards the version row at `$expectedSeq`, inserts the version's triples, links it to the version the row names as current, and moves the row, in one update. The caller decides which version is a checkpoint and fills the payload accordingly (`persistence.members.is_checkpoint`).
- **Who uses it.** In this repository only the persistence example `write-discipline-delta-membership.ttl`, the fixtures under `ontology/persistence/test/membership/`, the tests and `benchmark/persistence-membership` declare `dal:DeltaMembership`. No applied module, service or studio profile does. It is a published feature of the Persistence module, so an adopter's stored history is possible and unknown to us.

## 3. Facts, checked against the source

### 3.1 Whether a history can fork

**With a store that keeps its compare-and-set, a root's versions are one chain.** `append-version` is the only operation that writes `pat:previousVersion` or `pat:currentVersion`. It links the new version to the row's current version and moves the row in the same update, guarded on `$root pat:seq $expectedSeq`. Two appends that expect the same seq cannot both apply. The history sketch chose this for that reason, "a fork cannot leave two currents" ([VH-Q4](persistence-history-and-versioning.md)).

**A fork is what broken isolation leaves, and the append does nothing special there.** Where a store lets two writers both pass the guard, each links its version to the same prior version, the row keeps the second writer's, and the first writer's version stays in the data graph with its receipt and no successor. Persistence treats that as a fault to detect. Every target gets `fork-detection-audit` (README §5.8), and the restore runbook has the fork audits run before a dataset is declared healthy. No register entry says what a read owes at a fork, which is FMH-Q1.

**Nothing checks that `$newVersion` is new.** The rendered guard holds only `ISIRI($newVersion)`, and the `WHERE` has no pattern on it. A caller that reuses a version's IRI gives that version a second `pat:previousVersion`, which joins two points of one chain and is a caller error, not a fork. Not probed further.

### 3.2 Whether the revision's `pat:seq` can serve as a position

**The number can, the triple cannot.** The append writes `pat:seq $nextSeq` in two places, on the version row in the meta graph, where the next append replaces it, and on the receipt in the log graph. The version reaches its receipt by `pat:revision` in the data graph. The log graph is named from the month of the write (`_log_binds`) and is "pruned only from the oldest end" (the README's table of graph kinds), so a read that took a version's position from its receipt would read a graph the `members` read does not read today, name it by a variable, and lose the position of every version whose month was pruned.

**So a position, if a form needs one, is written on the version in the data graph, from `$nextSeq`, which the append already takes.** No new parameter is needed. Whether the triple reuses `pat:seq` is a modelling question (FMH-Q7). The term has no domain, and its comment says "Exactly one value per version row", which a value on each version would stretch.

### 3.3 What nothing enforces today

**No check holds a caller's choice of checkpoint to the interval.** The docstring of `members.py` and the README's §5.6.11 say the caller library's check verifies the choice against `dal:checkpointEvery`. `check.py` takes `Membership.checkpoint` from the caller and checks only that a checkpoint lists every member and that any other version lists none (`_membership`). No caller library or contract file names the interval. A caller that skips a checkpoint writes a stretch longer than the interval, and today's read still reads it, since its closure has no bound. Recorded as TD-280, and it matters to every form below that trusts the interval (FMH-Q4).

### 3.4 What the append would have to add

Measured with the generated `append-version-delta` and text added to its `INSERT` and `WHERE`, as a builder would add it (`append_forms.py`).

- **A test for a checkpoint.** The payload's `pat:checkpoint true` is in the `INSERT` template, where the `WHERE` cannot see it. The spike computes it, `BIND(($nextSeq = 1 || FLOOR($nextSeq / 16) * 16 = $nextSeq) AS ?isCp)`, with the interval a constant of the compiled text. Both engines evaluate it as `is_checkpoint` does. `members.py` says the write does not decide this "since SPARQL has no remainder". It has `FLOOR`, and the alternatives are in FMH-Q6.
- **A read of the prior version's derived triples,** nested in the row's own `OPTIONAL`, `OPTIONAL { $root pat:currentVersion ?priorVersion OPTIONAL { GRAPH <data> { ?priorVersion <derived> ?x } } }`. This is the one placement of three that stays flat on both engines (§4.3). It puts a `GRAPH` block inside the meta graph's block, which the IR's checker has not been asked to admit. Not checked.
- **The triples.** For `position`, the nearest checkpoint, copied from the prior version or the version itself on a checkpoint, and `$nextSeq`. For `ancestors`, one triple to the version itself and one to each version the prior version names, none on a checkpoint.
- **A first append stays safe.** With no current version the inner `OPTIONAL` is never evaluated, so an unbound `?priorVersion` never matches every version in the data graph.

### 3.5 Histories already stored

**A form that reads derived triples reads nothing for a version that has none.** Every version appended before the change lacks them, so its read would return no member, silently, until a backfill writes them or the read falls back (FMH-Q8). **A form that derives nothing needs no migration,** since it reads only what `append-version-delta` has always written.

**A backfill cannot be the generated read run once a version.** That costs the sum of today's reads, minutes on Oxigraph at 3,199 versions and impossible on rdflib past 990. It would be a walk along the chain from each checkpoint, in housekeeping. Not built and not measured.

## 4. What was measured

Run 2026-12-09 on pyoxigraph 0.5.13 and rdflib 7.6.0, Python 3.14.7, macOS arm64, parameters as initial bindings on rdflib and substituted as text on Oxigraph. A set of 500 members, one replaced a version, a checkpoint every 16 unless stated. Every figure is from one run, read in full. Jena and dotNetRDF were not run.

```bash
mise exec -- python spikes/audit-derived-structures/append_forms.py 3199 oxigraph
mise exec -- python spikes/audit-derived-structures/append_forms.py 399 rdflib
CHECKPOINT_EVERY=32 mise exec -- python spikes/audit-derived-structures/append_forms.py 3199 oxigraph
CHECKPOINT_EVERY=64 mise exec -- python spikes/audit-derived-structures/append_forms.py 3199 oxigraph
```

The first takes 22 s, the second about two minutes, and each exited 0.

### 4.1 The forms

| Form | Stored beside a version | The read |
|---|---|---|
| `generated` | nothing | today's, seven closures of `pat:previousVersion*` |
| `nearest` | the nearest checkpoint | ECC-1l's, the checkpoint from the triple and one closure kept to tell the chain from a fork |
| `ordinal` | the nearest checkpoint and a position | ECC-1l's, positions compared, no path |
| `ancestors` | a triple to itself and to each version back to its checkpoint | the copied triples, no path |
| `bounded` | nothing | a `UNION` of fixed-length paths, 0 to 15 steps back, each branch reading its version's events, then each member's nearest event decides, by `GROUP BY` and `MIN` |

```mermaid
flowchart RL
  v20["v20, delta"] -- previousVersion --> v19["v19"]
  v19 -- "..." --> v17["v17"]
  v17 -- previousVersion --> v16["v16, checkpoint, 500 members"]
  v16 -- previousVersion --> v15["v15 ... v1, never needed"]
  v20 -. "nearest, 1 triple" .-> v16
  v20 -. "position 20, 1 triple" .-> v20
  v20 -. "ancestors, 5 triples" .-> v16
  v20 -. "ancestors" .-> v17
  v20 -. "ancestors" .-> v19
```

### 4.2 One read of the newest version, seconds

Each read is 15 versions after a checkpoint, the longest a read can be.

| Engine | Versions | `generated` | `nearest` | `ordinal` | `ancestors` | `bounded` |
|---|---|---|---|---|---|---|
| Oxigraph | 111 | 0.0037 | 0.0029 | 0.0019 | 0.0033 | 0.0143 |
| Oxigraph | 399 | 0.0288 | 0.0066 | 0.0020 | 0.0038 | 0.0122 |
| Oxigraph | 799 | 0.1524 | 0.0120 | 0.0020 | 0.0034 | 0.0122 |
| Oxigraph | 1,599 | 0.9626 | 0.0265 | 0.0023 | 0.0035 | 0.0122 |
| Oxigraph | 3,199 | 6.9759 | 0.0608 | 0.0024 | 0.0039 | 0.0122 |
| rdflib | 111 | 0.82 | 0.59 | 0.050 | 0.084 | 0.21 |
| rdflib | 207 | 2.04 | 1.36 | 0.051 | 0.084 | 0.19 |
| rdflib | 399 | not run, 6.73 in ECC-1l | not run, 3.14 in ECC-1l | 0.051 | 0.091 | 0.19 |

`ordinal`, `ancestors` and `bounded` do not move with the history on either engine. `nearest` grows on both, since it keeps a closure, and fails on rdflib where `generated` does. It is dominated by the others and is not an option below.

**The interval moves `bounded` steeply and the others hardly.** Oxigraph, 3,199 versions, one read.

| A checkpoint every | `generated` | `ordinal` | `ancestors` | `bounded` | `ancestors` triples a version |
|---|---|---|---|---|---|
| 16 | 6.98 | 0.0024 | 0.0039 | 0.0122 | 8.50 |
| 32 | 1.92 | 0.0025 | 0.0048 | 0.130 | 16.50 |
| 64 | 0.65 | 0.0033 | 0.0078 | 1.91 | 32.49 |

`bounded` costs about eleven to fifteen times as much for each doubling of the interval, where its text holds four times the path steps. It is already three times `ancestors` at 16, and it passes `generated` on a history of 3,199 versions between 32 and 64. Two forms meant to be linear in the interval were tried and not kept: branches written as plain triple patterns cost what the paths cost, and a chain of nested `OPTIONAL`s turned into rows grew with the history. `bounded` was not run on rdflib at 32 or 64.

### 4.3 The append

Seconds for one stretch, 16 appends of which one is a checkpoint of 500 members, at the longest history run.

| Engine | Append | One stretch | Its checkpoint | Derived triples a version |
|---|---|---|---|---|
| Oxigraph, 3,199 | generated | 0.0051 | 0.0015 | 0 |
| Oxigraph, 3,199 | `position` | 0.0055 | 0.0014 | 2.00 |
| Oxigraph, 3,199 | `ancestors` | 0.0096 | 0.0039 | 8.50 |
| rdflib, 399 | generated | 0.591 | 0.390 | 0 |
| rdflib, 399 | `position` | 0.725 | 0.399 | 2.00 |
| rdflib, 399 | `ancestors` | 0.766 | 0.427 | 8.48 |

`position` adds 8 per cent to a stretch on Oxigraph and 23 per cent on rdflib. `ancestors` adds 88 and 30 per cent. Its checkpoint costs 2.6 times the generated one on Oxigraph, because the update has one solution for each of the prior version's 16 triples and fills the 500-member payload for each (TSD-65), before the triple it would copy is left unbound. At an interval of 64 the `ancestors` stretch is 0.047 s against 0.018 s.

**Where the prior version's triples are read decides whether the append grows with the history.** One delta append of the `ancestors` form, seconds.

| Placement of the copy | Oxigraph, after 104 | Oxigraph, after 3,208 | rdflib, after 104 | rdflib, after 408 |
|---|---|---|---|---|
| nested in the row's `OPTIONAL` | 0.0002 | 0.0004 | 0.0195 | 0.0191 |
| the row read again, in a `UNION` branch | 0.0002 | 0.0004 | 0.118 | 1.25 |
| an `OPTIONAL` after the row's block | 0.0004 | 0.0052 | 0.0198 | 0.0198 |

rdflib evaluates the second with the data graph's pattern unbound, since a join that holds a join is not lazy (RDF-2, `rdflib/plugins/sparql/algebra.py`, `analyse`). Oxigraph evaluates the third without the outer binding (TSD-Q22, TSD-Q24). Only the first is flat on both.

### 4.4 A history with a fork

Two writers append at seq 21 onto version 20, the row restored between them as a store with broken isolation would leave it. The second writer's version stays current, and the history runs on to version 40, past the checkpoint at 32. One member dropped before the fork is added again after it, and one version adds and drops the same member. The lost version and versions 17 to 40 are read by every form, on both engines, with the derived triples written by the update.

```mermaid
sequenceDiagram
  participant A as writer A
  participant B as writer B
  participant R as version row
  participant D as data graph
  A->>R: guard seq 20, current v20
  B->>R: guard seq 20, current v20
  A->>D: v21-lost, previousVersion v20
  A->>R: seq 21, current v21-lost
  B->>D: v21, previousVersion v20
  B->>R: seq 21, current v21
  Note over D: v20 has two successors, v21-lost has none
  B->>D: v22 ... v31, each after the last
  Note over D: v32 is a checkpoint and lists every member again
```

| Form | Wrong at | On both engines |
|---|---|---|
| `generated`, `nearest`, `ancestors`, `bounded` | none | yes |
| `ordinal` | the lost version and versions 21 to 31, right again from the checkpoint at 32 | yes |

`ordinal` reads the lost writer's add and drop into every version from the fork to the next checkpoint, since they share a checkpoint and a position says nothing of which chain a version is on. The appends wrote each version's derived triples correctly at the fork, the lost version's too, so the error is the read's.

## 5. The options

```mermaid
flowchart TB
  subgraph today["generated, today"]
    T1["0 triples a version"] --> T2["6.98 s at 3,199, grows, fails on rdflib past 990"]
  end
  subgraph bounded["bounded read"]
    B1["0 triples, append unchanged"] --> B2["0.012 s flat, 0.13 s at interval 32, 1.9 s at 64"]
  end
  subgraph ancestors["ancestors written by the append"]
    A1["8.5 triples a version at 16"] --> A2["0.004 s flat, append stretch plus 88 per cent"]
  end
  subgraph ordinal["nearest and position written by the append"]
    O1["2 triples a version"] --> O2["0.002 s flat, wrong from a fork to the next checkpoint"]
  end
  style today fill:none,stroke:#8a8a8a
  style bounded fill:none,stroke:#8a8a8a
  style ancestors fill:none,stroke:#8a8a8a
  style ordinal fill:none,stroke:#8a8a8a
```

### 5.1 Each option and what follows

| | (a) `bounded` read | (b) `ancestors` | (c) `ordinal` | (d) leave it |
|---|---|---|---|---|
| changes | the `members` builder only, which takes the interval | `append-version-delta`, `members`, one new store term, the IR's nesting of a graph block | `append-version-delta`, `members`, one or two new store terms, the same nesting | TD-277 stays, with the limit stated in the README |
| reasoning about it | the read's reach is the interval, so it trusts what nothing checks today (§3.3). Its text is long, 16 branches twice | a derived fact that must equal the chain, kept right by one writer, the append. A version's triples are never rewritten | the same, and a position that is only meaningful on one chain | none new |
| right at a fork | yes | yes | no, silently, for up to one interval | yes |
| a longer interval | the read costs steeply more, 0.13 s at 32 and 1.9 s at 64 on Oxigraph | storage and the append grow with it, the read hardly | nothing grows | the read gets faster, 0.65 s at 64 |
| an interval that was changed on a stored family | a lowered interval leaves older, longer stretches out of reach, and they read as no members (FMH-Q5) | no effect | no effect | no effect |
| a stretch longer than the interval, TD-280 | reads as no members, reasoned from the query and not run | right | right | right |
| stored histories | no migration | a backfill or a fallback (FMH-Q8) | the same | none |
| defensible history | nothing new is stored, so nothing new can disagree | the copied triples are evidence only of the chain, and an erasure or a pruning of a version must take them too | the same | as today |
| contention | none added | none added, the append already serialises on the row | the same | none |

### 5.2 Space and time

The order of each cost, with n the versions of the history, k the interval, m the members and c the changes a version.

| | (a) `bounded` | (b) `ancestors` | (c) `ordinal` | (d) `generated` |
|---|---|---|---|---|
| triples stored a version | 0 | (k + 1) / 2 | 2 | 0 |
| solutions of a delta append | 1 | up to k | 1 | 1 |
| template fills of a checkpoint append | m | k × m | m | m |
| path steps in the read's text | k squared | 0 | 0 | 7 closures over n |
| rows the read groups or filters | m + c × k | m + c × k | m + c × k | m + c × k, after closures over n |
| grows with n | no | no | no | yes, between the square and the cube on Oxigraph |

A worked example, the benchmark's set, m = 500, c = 1 replaced, k = 16, n = 3,199. The data graph holds 115,794 triples today (200 checkpoints of 504 less one, and 2,999 deltas of 5).

| | (a) `bounded` | (b) `ancestors` | (c) `ordinal` | (d) `generated` |
|---|---|---|---|---|
| triples added | 0 | 27,184, 23.5 per cent | 6,398, 5.5 per cent | 0 |
| one read, Oxigraph | 0.012 s | 0.004 s | 0.002 s | 6.98 s |
| one read, rdflib, at 399 | 0.19 s | 0.09 s | 0.05 s | 6.73 s, and none past 990 |
| one stretch of appends, Oxigraph | 0.0051 s | 0.0096 s | 0.0055 s | 0.0051 s |
| the same at k = 64 | read 1.91 s | read 0.008 s, 32.5 triples a version, stretch 0.047 s against 0.018 s | read 0.003 s | read 0.65 s |

In the terms of the query rules, the `bounded` read runs once a read, over k branches whose paths each start from the bound `$version` (RDF-8), with no closure (TSD-149), no `NOT EXISTS` (TSD-150 does not arise) and no group of more than two operands that depend on one another (RDF-2). Its speed claims are for Oxigraph 0.5.13 and rdflib 7.6.0 only. The same read with its drops in a `NOT EXISTS` grows with the history on Oxigraph, 0.085 s at 111 versions and 2.03 s at 3,199, which is why the events are grouped.

### 5.3 KISS

TD-277 is two defects, a read that grows with the history and a read rdflib cannot evaluate. (a) removes both at the default interval with one builder changed and nothing stored. (b) removes both at any interval and stores a derived structure to do it. Nothing in the repository declares an interval above 16 today, so (b)'s reach is not needed now, and it can be added later without undoing (a), since the two differ only in what `members` reads.

## 6. Questions for the maintainer

**FMH-Q1. Must a read of members be right at a fork?** (a) Yes. A read that mixes a lost writer's changes into the current chain returns a set no writer wrote, with no sign, until the fork audit runs. (b) No. A fork is a fault the audit reports, and a read between the fault and its repair is undefined. (b) admits `ordinal`, the cheapest read. Leaning (a), since the three other forms are right there at a cost already measured, and a wrong member set is the kind of result a regulator would ask us to explain.

**FMH-Q2. Which form the read takes.** (a) `bounded`. (b) `ancestors`. (c) `ordinal`, only if FMH-Q1 is (b). (d) leave the read and state its limit. The costs are §5. Leaning (a), because it changes one builder, stores nothing, needs no migration and no new term, and is right at a fork. Its weakness is the interval, which FMH-Q3 takes up.

**FMH-Q3. What a family with an interval above 16 gets, if FMH-Q2 is (a).** (a) Today's read, kept as a second form and selected in `compile` by the interval, with TD-277 narrowed to those families. (b) `compile` warns that the read of such a family costs steeply more, and generates `bounded` anyway. (c) `ancestors` is built in the same slice and selected above 16. Leaning (a), since no family here declares a longer interval, today's read gets faster as the interval grows (0.65 s at 64 and 3,199 versions), and (c) can replace it when an adopter needs it. The threshold itself, 16 or 32, wants a run on Jena and dotNetRDF first.

**FMH-Q4. What holds a stretch to the interval.** Today nothing does (TD-280). (a) The caller libraries' check compares `Membership.checkpoint` with `is_checkpoint(nextSeq, interval)`, the interval carried in the contract. (b) The update refuses a write whose seq and marker disagree, which needs a request-time boolean, since the `WHERE` cannot see the payload. (c) Nothing more, and the `bounded` read returns no member for a version with no checkpoint in reach. Leaning (a), and (c) as what the read does when (a) is bypassed, since a component validates what it receives (PRI-75) and the read cannot validate the writes.

**FMH-Q5. What a lowered interval does to versions already stored, if FMH-Q2 is (a).** The read's reach is the compiled interval, so a family lowered from 16 to 8 reads its older stretches as empty. (a) A caller obligation in the README, that an interval is raised freely and never lowered on a stored family. (b) A declared reach beside the interval, a new `dal:` term that keeps the older value. (c) `compile` cannot see the store, so nothing. Leaning (a) now and (b) when an adopter needs to lower one.

The next three are asked only if FMH-Q2 is (b) or (c).

**FMH-Q6. How the append knows the version is a checkpoint.** (a) It computes it from `$nextSeq` and the compiled interval, as the spike does. (b) A request-time boolean the caller sends and the caller check verifies. (c) Two operations, the caller choosing by `is_checkpoint`. Leaning (a), no new parameter, and it makes the update the one place the interval is applied, at the cost of reversing the sentence in `members.py` that the write does not decide it.

**FMH-Q7. What the derived triples are called, and whether a position reuses `pat:seq`.** (a) New store terms, for example `pat:withinStretchOf` for `ancestors`, or `pat:nearestCheckpoint` and `pat:position` for `ordinal`. (b) `pat:seq` on the version for the position, widening its comment. Leaning (a), since a row's seq is replaced on every write and a version's never is, which are two meanings.

**FMH-Q8. What happens to histories already stored.** (a) A backfill in housekeeping, a walk along each chain from its checkpoints, run before the new read is deployed. (b) The read falls back to today's form for a version with no derived triple, which keeps the closure in the text and so keeps rdflib's limit for old versions. (c) Neither, stated as a breaking change in the release note, on the ground that no stored history is known. Leaning (a), with the dataset's epoch bump as the point it runs at. None of the three was measured.

## 7. What the slice would do, on the leanings

1. `_members` at builder version 3 generates the `bounded` form from the family's interval, which `compile` passes to it. The parameters, the column and the kind do not change, so neither caller library does.
2. Check that the IR admits the form: a fixed-length sequence in `Path`, a `BIND` of a constant in a `UNION` branch, a variable predicate under a `FILTER ... IN`, and `MIN` under `HAVING`. `Select` has aggregates, `GROUP BY` and `HAVING` (`ir.py`, `Select`). The rest was not checked, and a variable predicate may need writing as three patterns.
3. Tests on every engine: the fork of §4.4, a member added again, a version that adds and drops one member, a version with no checkpoint in reach, and a history of more than 990 versions on rdflib.
4. `benchmark/persistence-membership` gains a long history, which is a change to its checked behaviour and so belongs to the slice.
5. The caller check of FMH-Q4, which closes TD-280.
6. The Persistence README §5.6.11, the compiler README, an addendum to ADR-A123 drafted as Proposed, MEC-66's boundary, TD-277 closed or narrowed by FMH-Q3.

`mise run check:persistence`, then `mise run check:persistence-conformance` on every engine. About 250k tokens on the leanings, and about 600k if FMH-Q2 is (b), which adds the append, the vocabulary, the backfill and both caller libraries' vectors.

## 8. What was not covered

- Jena and dotNetRDF, for every form.
- `bounded` on rdflib at an interval above 16.
- A version with no checkpoint in reach, and a reused `$newVersion`, both reasoned and not run.
- The parameter guards and the dataset-guard variant of the append, which the spike renders without.
- A backfill, and a fallback read.
- Why Oxigraph's cost of the `bounded` text climbs as it does with the interval. A hypothesis is the planning of long paths, since the cost does not move with the data.
