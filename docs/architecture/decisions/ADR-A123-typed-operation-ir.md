---
published: true
---
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A123: A typed operation IR for the persistence compiler

**Status:** Published, 2026-10-20. Accepted 2026-10-10.
**Described in:** [Persistence](../../../ontology/persistence/README.md)
**Date:** 2026-10-10
**Supersedes:** parts of [ADR-A79](ADR-A79-persistence-compiler-toolchain.md), listed under Decision 10. ADR-A79 stays Accepted for the rest
**Related:** [ADR-A78](ADR-A78-persistence-profile-substrate-and-aggregate-boundaries.md),
[ADR-A122](ADR-A122-aggregate-ownership.md) (decision 6 assigns the payload check to this work),
[ADR-A-FM4](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A-FM4-persistence-formal-methods-home-and-scope.md)

## Context

`tools/persistence` turns a compiled profile into SPARQL by rendering 28 Mustache templates with
`chevron` (ADR-A79 decisions 1 and 3). Compile-time values reach a template only as encoded terms, so
configuration cannot inject SPARQL (decision 4). Three things are left outside that boundary.

- **The structure of the query is text.** The hazards of a guarded update (an unbound variable in an
  `INSERT` template, a blank node, a pattern in the default graph, a value comparison on a position that
  must compare terms, a property path in a template, `NOW()` in a guard) are found after the fact by the
  static checks S-3 and S-4 and by the witness harness. Nothing prevents them.
- **The payload is trusted text.** A caller fills `payloadTriples` with SPARQL text and computes
  `$requestDigest` separately from canonical N-Triples. Nothing checks that the two agree, that the text
  holds no blank node, that a literal cannot break out of the template, or that every subject belongs to the
  aggregate being written.
- **A missing request-time variable is silently unbound.** An update can then write part of a record.

A third problem is cost. The composite replace builds its payload once per stored triple of the aggregate,
which is quadratic in the aggregate's size. It is correct under every store's evaluation order for that
reason, so it is kept as it is for now.

## Decision

1. **Each operation is a typed value.** A frozen `Operation` in a new module `persistence.ir` is built by one
   builder per operation id, and one renderer produces its SPARQL. The renderer refuses what the types forbid.
   The type rules are in the table below.
2. **Type rules.** Each closes a hazard that is found after the fact today.

   | Part | Rule | Closes |
   |---|---|---|
   | parameters | `Param(name, kind, required)`, with kind one of `Iri`, `Long`, `String`, `LangString`, `Position`, `Digest`, `Payload`, `RegistryList` | a missing or misspelt parameter |
   | compile-time constants | the encoders of `terms.py`, unchanged | injection from configuration |
   | patterns | every triple pattern carries a graph role (data, meta, transaction, log bucket, event bucket, keys, registry). There is no default-graph constructor | S-1 |
   | terms | a variable, a parameter or a constant. No blank-node constructor exists | a retry that is not a no-op |
   | property paths | allowed only in a `WHERE` pattern | a path in a template |
   | variables in `DELETE` and `INSERT` | tagged `Bound` or `OptionalAllowed`. An untagged variable is refused | S-3 |
   | guards | `TermGuard` or `ValueGuard`. A position is declared term-invariant or value-compared, and the wrong guard is refused | term and value divergence |
   | clock | `Now()` appears only in a `BIND` for a receipt field or a bucket choice, never in a guard | `NOW()` in a guard |
   | required parameters | a guard generated from the parameter list (decision 5) | a missing request-time variable |

3. **Read and write sets are derived.** The renderer walks every pattern and yields the graphs and subjects an
   operation reads (its `WHERE`, with a composite closure read through its owned path) and writes (its `DELETE`
   and `INSERT`). They are not declared by hand.
4. **The compiled profile declares, and holds no SPARQL.** ADR-A79 decision 1 stands. `compile` emits, per
   operation, the parameter declarations, the derived read and write sets and the payload contract. They name
   **logical resources** (the aggregate with its members, its version row, the transaction claim, the receipt, a
   key claim, a log bucket), not SPARQL graph roles. The builders map each logical resource to a graph role.
   A relational realisation reads the same declarations and can be compared with this one operation by operation. The `OwnershipTree` stays in `persistence.boundary`, and the IR holds a reference to it.
5. **The required-parameter guard runs twice.** It is generated from the parameter list as `FILTER(BOUND($p))` in
   its own group at the top of `WHERE`, `{ FILTER(...) }`, with a `DATATYPE` test for `Long`, `Position` and `Digest`, so a missing parameter becomes
   no write for every caller. The Python caller also refuses a missing or mistyped parameter before sending and
   says why, since a guard that fails reads as a lost race. The guard needs its own group because a `FILTER`
   applies to the solutions of its whole group, after the group's patterns have matched. As a top-level `FILTER`, a
   missing `$root` would be bound from the data by a pattern such as `$root pat:seq $expectedSeq`, and the guard would
   pass for every aggregate (found in the FMH-2.1 review, 2026-10-10, before acceptance).
6. **The payload is typed, as ground triples bounded by the boundary shape (PL-B).** A `Payload` is a set of subject, predicate and object terms passed through the encoders. It renders as sorted canonical N-Triples, and the same lines feed `$requestDigest`. Every subject must be the root or be reached from the root within the payload by the owned edges of the boundary shape, in their declared direction. The slot in the rendered query is still written `{% raw %}{{{payloadTriples}}}{% endraw %}`, so an unrendered slot is a syntax error. Its declared type is `dal:GroundNTriples`. `logGraphs` becomes a `RegistryList` of encoded IRIs.
   - The store cannot check the payload, because a guard in an update's `WHERE` sees stored data and a property
     path cannot walk `VALUES` rows. The check runs in the caller. A caller using the Python package gets it
     inside `Payload`. A caller in another language runs a generated `payload-check` query over a local graph.
   - PL-B refuses no predicate the shape does not declare.
   - A named-graph family with payload operations and no `dal:boundaryShape` gets PL-A only. The compiler reports
     an informational diagnostic by default, and a warning when `compile` is run with a warning option. The
     diagnostic model gains an `INFO` severity. No `dal:` term is added for it.
7. **A composite replace keeps its current evaluation form for now.** The payload sits in the `INSERT` template,
   which is filled once per sweep solution. That is quadratic and correct on every store. Two linear
   forms exist, and each needs a store property: request atomicity (`atomicUpdateRequest`) for two operations in
   one request, and the specification's evaluation order (`snapshotUpdateSemantics`) for one operation with the
   payload in a `UNION` branch. Both fields join the capability record, three-valued, with
   a probe each. Choosing a form per store is a `compile` selection made once that record exists, and is not
   decided here.
8. **Mustache is retired.** The templates, `render.py` and the `chevron` dependency are removed in the last slice
   of H2. Until then each ported operation is checked against its template by an equivalence harness that
   compares normalised SPARQL algebra for exact equality, with the parameter guard removed from the value and
   checked on its own. A port changes nothing, and a change ports nothing.
9. **The audit surface changes.** A template was auditable by inspection as a text file. The builder plus a
   golden `.rq` file per operation, checked in and compared on every run, replace it. An adopter who rendered the
   templates with their own Mustache library runs `instantiate` once. Its `.rq` output is plain SPARQL.
10. **What this supersedes in ADR-A79.**
    - decision 3's Mustache layer. Compile-time and request-time substitution stay apart, now as the constants
      and parameters of one typed value
    - decision 4's renderer clause. The encoders stay and the renderer refuses by type, over IR values instead
      of a Mustache context. The payload enters the injection boundary, which ADR-A79 left outside it
    - the consequence that templates stay auditable by inspection (decision 9 above)
    - `dal:templatePath` in decision 1's compiled profile. `dal:templateId` and `dal:templateVersion` stay as
      the identity of a builder

    Decisions 1 (otherwise), 2, 5 and 6 of ADR-A79 stand. The injection corpus of decision 5 runs over the
    builders.

## Consequences

- The hazards of decision 2's table become refusals by type, and S-3 and S-4 pass by construction over the
  renderer's output. S-3 then reads the parameter declarations instead of the `$name` convention.
- `compile` gains declarations and a payload contract, so the persistence vocabulary and its shapes change
  (planned as 0.4.0 in slice FMH-2.7, with release tags owed).
- A caller in another language has two payload duties, PL-A by following the contract and PL-B by running the
  generated check. Nothing forces the second. A published client SDK that performs both is not planned.
- The logical resources are designed with one realisation in hand. Their fit with `lattice-sql.md` §9 is a
  paper check in slice H2.6. Two realisations generated from one contract share any misreading of it, so the
  models of H5 remain the independent oracle.
- Nothing outside `tools/persistence` and its tests calls `instantiate` or fills the slots, so no
  compatibility is owed.
- Sharding, infrastructure graph names, PL-C (SHACL conformance of the payload), the
  staged in-store payload check and the specification registry (H3) are not decided here.

## The ADR-A79 addendum

Applied to [ADR-A79](ADR-A79-persistence-compiler-toolchain.md) on 2026-10-10, when this ADR was accepted.

## Addendum, 2026-10-12: parameter guards are optional, and are type tests

**Narrows decisions 5 and 8.** Decided by the maintainer after the review of slice H2.1.
It amends decisions 5 and 8.

1. **Guards are on by default and can be turned off.** Input checking normally belongs in the access layer, not the
   store. The compiler writes the guard by default, which shows what a correctly checked query has to do. A `compile`
   flag, `--no-parameter-guards`, leaves them out for a caller whose own code checks every parameter: LATTICE's own
   caller library, or the deployment's application code. The compiled profile records the choice, so a caller can
   tell whose job the checks are, and `compile` reports guards that are off as an `INFO` diagnostic naming that
   obligation. With guards off, a request that leaves out `$root` can write every aggregate whose version row
   matches, and preventing it is the caller's job.
2. **A guard is a type test per parameter, not `BOUND`.** `isIRI($p)` for `Iri`, `DATATYPE($p) = xsd:long` for `Long`
   and `Position`, `DATATYPE($p) = xsd:string` for `Digest` and `String`, `LANG($p) != ""` for `LangString`. An
   unbound parameter makes its test an error, which fails the filter, so the test also catches a missing parameter.
   Unlike `BOUND`, it still parses when a caller substitutes the parameter's text, which a caller with no
   initial-binding API must do. It also catches a parameter of the wrong type, such as an IRI bound to a literal.
3. **The guard stays in its own group at the top of `WHERE`**, as decision 5 says. It runs once per request, so it
   costs about nothing, where a top-level `FILTER` ran once per solution (measured on rdflib).
4. **An operation carries the derived guard or an explicit "guards off" value**, never none. `check` refuses an
   operation without one, so a builder cannot drop it by accident. The equivalence harness of decision 8 renders with
   guards off, not with the guard removed from the value.

Where each part lands: the builders take the flag from FMH-2.2, the `dal:` term that records it comes with the FMH-2.7
vocabulary, and the `INFO` diagnostic, its witness and the Python caller's own check come with H2.8.

## Addendum, 2026-10-12: who names a named graph

Decided by the maintainer while planning slice H2.3.

1. **By default the query names the graph.** A named-graph operation computes `?g` from `$root` by the rule of
   [ADR-A122](ADR-A122-aggregate-ownership.md) decision 8, and a pattern `GRAPH ?g` inside an inner group, such as the
   replace's `OPTIONAL` sweep, is accepted when an earlier or enclosing group binds `?g` in every solution. SPARQL joins
   the inner group's solutions on `?g`, so the result holds only that graph's triples. A store that evaluates the inner
   group literally, before the join, reads every graph to get there. That cost is a store property, measured in H2.4.
2. **A caller may choose to name it.** An override, `caller`, declares `$g` of kind `Iri` and writes `GRAPH $g`, so a
   caller that substitutes text gives the store a constant graph. With guards on, the guard group checks `$g` against
   decision 8's rule, so the injectivity of graph names still holds in the query. With guards off as well, the caller
   alone must name the graph correctly. The choice is recorded in the compiled profile with the guards term (FMH-2.7).

This leaves ADR-A122 decision 8's rule unchanged and moves its enforcement to the caller only when the caller turns off
both the query's naming and its guards.

## Addendum, 2026-10-12: the path is the IR's reference to the tree, and the IR is not stored yet

**Narrows decision 4.** Decided by the maintainer while planning slice H2.4.

1. **Decision 4's "the IR holds a reference to it" is corrected.** The IR is built by the builders inside `instantiate`,
   which reads only the compiled profile (ADR-A79 decision 1), and the profile holds the owned path,
   not the tree. So the compiled path is the IR's reference to the `OwnershipTree`. A composite operation reads it
   with `Bindings.path`, and its read set marks the sweep a closure read with the path's text. The tree stays in
   `persistence.boundary`, where `compile`, H4's language check (C10) and H5's models use it. The sentence was written without checking where the IR is built.
2. **The profile holds no tree, and a stored IR is decided with the ADR on a semantic SPARQL IR.** The IR published, if any, is
   that semantic SPARQL IR, so that one contract is published once. Until then six rules on the IR, recorded with its design (see Provenance), keep a clean stored IR possible.
   One rule does not hold today: a `Path` holds the path's rendered text, not its structure.

## Addendum, 2026-10-13: the datatype test calibrates itself to the store

Decided by the maintainer after slice H2.4b. It amends the first addendum's point 2.

1. **The test for `Long` and `Position` is `DATATYPE($p) = DATATYPE("0"^^xsd:long)`**, not `DATATYPE($p) = xsd:long`. It compares
   the parameter's datatype with what the store makes of an `xsd:long` constant. Oxigraph 0.5.11 stores every integer-derived literal as
   `xsd:integer`, in expressions as in data, so the first addendum's test could never pass there and every guarded write was refused
   ([TSD-07](../triple-store-discovery.md#tsd-07-numeric-datatypes-are-not-kept-by-oxigraph)).
2. **On a store that keeps datatypes it is the same test as before.** On rdflib only an `xsd:long` passes, so an `xsd:integer` epoch,
   which a bootstrap or create would store and no later guarded replace would match, is still refused. On a store that turns every
   integer into `xsd:integer`, any integer passes, and the mismatch cannot arise. A missing or non-numeric parameter is refused on both.
3. **No option and no capability field.** The test adapts by evaluating in the store. It rests on the store treating a constant, a
   parameter and a stored value alike, which probe P5 asserts per store. A store that fails P5 needs a decision of its own.
4. The tests for `Iri`, `Digest`, `String`, `LangString` and `IriOrLiteral` are unchanged. `Digest` and `String` keep
   `DATATYPE($p) = xsd:string`, since no probed store turns a simple literal into another datatype, and P5 asserts it per store.
5. **The Python caller's own check is strict and store-independent** (decided 2026-10-13): a `Long` or `Position` parameter must be exactly `xsd:long` on any store.
   The SPARQL guard is the store-calibrated backstop, whose acceptance set differs by store, which H5's capability record carries as
   whether a store normalises numeric datatypes. Built with the caller check in H2.8.

## Addendum, 2026-10-13: queries, sub-selects and two parameter kinds

Decided by the maintainer on the design review of slices FMH-2.5 and H2.6. It extends decision 2.

1. **One `Select` value serves a query operation and a sub-select**, as a `SubSelect` pattern element. The fragment is closed: projection
   of variables and aggregates, `GROUP BY` over variables, and `HAVING`.
2. **Four further type rules**, each refused with a named rule because the form is illegal SPARQL or fails silently: an aggregate outside a
   projection or `HAVING`, a projected variable neither grouped nor aggregated, a `HAVING` term neither a group key nor an aggregate, and an
   inner variable used outside a sub-select without being projected.
3. **A projected item is bound in every solution only as follows.** `COUNT` always is. `MIN`, `MAX`, `SAMPLE`,
   `SUM`, `AVG` and `GROUP_CONCAT` are only with an explicit `GROUP BY` and a bound argument that cannot raise a type error. No aggregate
   but `COUNT` is, without a `GROUP BY`.
4. **`ORDER BY`, `LIMIT`, `OFFSET`, `DISTINCT` inside a sub-select, and nested sub-selects are outside the fragment** for now. They are
   limits, not type rules, each lifted with an engine test when a template needs it.
5. **Two parameter kinds join decision 2's list**: `IriOrLiteral`, guarded by `isIRI($p) || isLiteral($p)`, and
   `Literal`, guarded by `isLiteral($p) && LANG($p) = ""`, which accepts any timestamp datatype and refuses an IRI or a missing value.


## Addendum, 2026-10-14: the event slots and the digest parts (accepted 2026-10-20)

Drafted in slice FMH-2.6b for the maintainer to accept. It extends decision 2 and the FMH-2.4a addendum on
request-time slots.

1. **Two request-time slots join `payloadTriples` and `logGraphs`.** `{% raw %}{{{eventRows}}}{% endraw %}` holds the rows of `VALUES (?event ?eventType ?opSeq ?occurredAt)` and `{% raw %}{{{eventTriples}}}{% endraw %}` holds the data written beside each event. The IR has a `Rows` slot kind and a `RowValues` element, which binds its variables. The checker does not restrict where it is placed. Like every slot, neither is parameter-guarded.
2. **An append takes its events from the rows.** One request still steps the seq once and writes one receipt and one claim. Each event's
   `pat:revision` is that receipt, so its position is (epoch, seq, `opSeq`). Every solution writes the same version row, claim and receipt,
   which makes the batch independent of the order in which a store applies solutions (TSD-01). `append-event` is builder version 2.
3. **The digest of an append has an event part.** One part per slot, in a fixed order. The event part has two sources, the rows slot and the
   triples slot, and covers each row's type, `pat:opSeq` and `pat:occurredAt` triples with the event triples. It leaves out `pat:revision`,
   which the store mints. This slice declares the part in the contract. FMH-2.8 computes it.
4. **`compile` warns `ReceiptModelNotHonoured`** for a target whose receipt model is `dal:PatchLog` or `dal:SnapshotPerRevision`, as it warns
   for `ShardingNotHonoured`.


## Addendum, 2026-10-20: the write disciplines and `append-version` (accepted 2026-10-20)

Drafted in slice FMH-2.6c for the maintainer to accept or change. It is decided at our leanings and extends the builders of decision 1.

1. **`dal:writeDiscipline` selects the write of a family.** `dal:InPlace` (absent means this) keeps every operation as it was.
   `dal:AppendVersions` selects `bootstrap-version-row` and `append-version`. `dal:AppendRecords` selects the append form of H2.6b. The
   discipline is a resolved dimension like any other, so every compiled profile now carries it.
2. **`append-version` is a builder with a dataset-guard variant,** kind `AppendVersion`, version 1. One update guards the identity's version
   row at the expected seq and the transaction claim, inserts the new version's own triples from the payload slot, links
   it to the version the row names as current with `pat:previousVersion`, never `fnd:supersededBy`, which the domain asserts under its
   own rule (amended 2026-10-20, the code follows), moves the row's seq, head and current version
   (`pat:currentVersion`), writes the receipt, and links the version to its receipt with `pat:revision`. It reads and writes the data graph
   but never deletes from it, so it has no sweep. Its parameters are those of the compare-and-set and `$newVersion`. It imports nothing
   from Foundation (ADR-A78).
3. **Which families.** A composite family, and a family with no boundary that declares a `dal:dataGraph`, under `dal:Optimistic`. Any other
   is refused with `AppendVersionsUnsupported`. A named-graph family, which would append one graph per version named from the version, is
   not built. A family that appends versions has no create, replace or tombstone.
4. **`compile` warns `VersionedClassWrittenInPlace`** when a target class is a subclass of `fnd:Versioned` in the loaded graphs and its
   discipline is `dal:InPlace`.
5. **`CompositeBoundaryReceiptConflict` does not apply to a family that appends versions or records,** where the history is in the data. It still refuses `dal:InPlace` with `dal:ReceiptOnly`.
6. **The contract gains one operation kind,** `AppendVersion`. Its resources are the version row, the version (the aggregate resource, in
   the data graph), the receipt and the claim. Its digest parts are the usual four, with the payload as the content part.


## Addendum, 2026-10-20: the subjects of an event append (accepted 2026-10-20)

This addendum extends this ADR's addendum of 2026-10-14 on the event slots. It adds a rule for what an append of events may write, using the
[IRI and identity patterns](../iri-identity-patterns.md) and the rule that blank nodes are skolemised under their parent, whose event IRI is the parent of an event's parts. It changes no IRI grammar.

### Context

An append of events carries rows of `(event, type, opSeq, occurredAt)` and an `eventTriples` slot of further triples written beside them. The
slot is free text to the store. Nothing stops its triples from having an existing aggregate as their subject, so an append, whose only
protection is the transaction claim, could write into an aggregate's data without that aggregate's version guard. An event is an immutable
occurrence ([iri-identity-patterns](../iri-identity-patterns.md) §5.10). It records what happened, and it does not change the thing it concerns.

### Decision

1. **Every subject of the event triples is an event of the batch, or a node minted under one event's IRI.** Such a node uses the
   parent-relative key `{eventIri}/part/{encodedImmutableKey}` or the parent-local ordinal `{eventIri}/part/{ordinal}` of
   [iri-identity-patterns](../iri-identity-patterns.md) §5.4. The parent is always the event, and the key or ordinal is immutable within it.
2. **An event may name any other resource as an object.** For example it names the aggregate it concerns. It never names one as a subject.
   An event therefore cannot describe an aggregate, and the event slot cannot write into an aggregate's data.
3. **The caller library checks the rule before sending.** The payload check tests each subject of the event triples against the batch's event
   IRIs and the prefix `{eventIri}/part/`. A deployment may tighten the rule with SHACL shapes per event type, for example to fix which parts an
   event type may have. The store is not involved.
4. **Blank nodes in event triples are skolemised under the event IRI,** as that rule already requires, with the parent-local ordinal where no key
   exists. An existing event whose parts are blank nodes is skolemised the same way before it is accepted.

### Options considered

| Option | Verdict |
|---|---|
| (a) Any node reachable from an event may be a subject | Rejected. An event could reach an existing aggregate and describe it, which writes into the aggregate outside its guard. |
| (b) A shape per event type that lists the allowed subjects | Kept as the optional tightening of point 3. It cannot be the base rule, because a deployment would have to write a shape before an append is safe. |
| (c) Subjects are the batch's events and nodes minted under them | Chosen. It needs no shape and no store change. |

### Consequences

- Adopters mint event parts under the event. Moving a part to another event gives a new IRI, as for any parent-relative part
  (§5.4). Events are immutable, so this does not arise in practice.
- The check is a string prefix test plus a subject test. It needs no store change and no query.
- An event cannot be corrected by an append that describes it from outside. A correction is a new event that names the first as an object.
- Existing events with blank-node parts are skolemised under the event IRI, which that rule already requires.
- A reader may rely on the rule. Every triple of an event graph is about an event or a part of one.


## Addendum, 2026-10-20: the patch log, no receipt and the link between versions (accepted with the slice's plan)

Built in slice H2.6d. It extends the builders of decision 1 and the addenda of 2026-10-14 and 2026-10-20 (the write
disciplines).

1. **`dal:PatchLog` selects patch-log variants** of create, replace and tombstone, for a `dal:NamedGraphBoundary` and a `dal:CompositePropertyBoundary` family under `dal:InPlace` and `dal:Optimistic`, each with its dataset-guard variant. The update writes two delta graphs, named from the receipt by `IRI(CONCAT(STR($newRev), "/add"))` and `"/del"`, so no parameter names one. The receipt names a graph with `pat:asserts` or `pat:retracts` where the write puts content in it. A create's add graph holds its payload, which the payload slot fills twice. A replace's add and del graphs hold the caller's delta in two new request-time slots, `{% raw %}{{{assertTriples}}}{% endraw %}` and `{% raw %}{{{retractTriples}}}{% endraw %}`. A tombstone's del graph is copied from its own sweep and has no slot. `$assertGraph` and `$retractGraph` are removed, so `cas-replace-named-graph` is at builder version 2.
2. **The contract names the patch content.** A `PatchContent` resource, keyed by (target, epoch, seq, direction), is realised by the delta
   graphs, and the IR has a graph role `patch` for the two graph variables. A replace under a patch log has a digest of the operation kind,
   the target, the expected seq, the payload, the asserted triples and the retracted triples, in that order. A create and a
   tombstone have no part of their own for what they assert or retract. The IR no longer limits an operation to one payload slot.
3. **`dal:NoReceipt` selects variants that write no receipt,** no log bucket and no head, and keep the transaction claim, which a retry needs.
   The audits that read receipts are not generated for such a family. It is refused with an append discipline, an append-only concurrency
   or a stream (`NoReceiptWithAppendDiscipline`), whose versions and records take their position and transaction time from the receipt.
4. **`append-version` links versions with `pat:previousVersion`,** from the new version to the one the row names as current, and never writes
   `fnd:supersededBy`, which the domain asserts under its own rule (R2). Builder version 2. This is the code of the amendment to the addendum
   of 2026-10-20, point 2.
5. **`ReceiptModelNotHonoured` warns for `dal:SnapshotPerRevision` alone.** It amends point 4 of the addendum of 2026-10-14.


## Addendum, 2026-10-20: reference modes in the contract (accepted with the slice's plan)

Built in slice H2.6e. It extends the contract of decisions 4 and 6.

1. **The payload contract carries the edges of the family's boundary shape,** as `EdgeContract` values: the source shape, the step, its
   ownership, the target class and the reference mode (`dal:ByIdentity` or `dal:Pinned`), for every edge that leads to a node. An operation
   cannot know them, so `contract_of` takes them as a second argument, the family's `edge_contracts`, and the compiler's profile records the
   same edges. The mode changes no builder and no rendered query.
2. **The caller check of FMH-2.8 reads them.** A payload whose object on a pinned edge is not a version, or on an identity edge is a version of
   a versioned class, is refused there. Persistence refuses `dal:Pinned` on an edge whose target class is not versioned, and warns
   `EvidenceEdgeByIdentity`, at compile time.


## Addendum, 2026-10-20: membership encoding, the delta write and the members read (accepted with the slice's plan)

Built in slice H2.6f. It extends the operation kinds of decision 4 and the slots of decision 6.

1. **`append-version-delta` and its dataset-guard variant** are the `dal:DeltaMembership` form of `append-version`, with the kind
   `AppendVersion`. They take two more request-time payload slots, `addedMembers` and `droppedMembers`, written into the data graph beside the
   payload. The digest contract names them as its add and del parts, in that order after the payload. The write never writes the domain's
   membership property. The caller fills the payload with the full list and `pat:checkpoint true` on a checkpoint version.
2. **`members` is a read operation of a new kind, `MembersRead`,** generated once per `dal:DeltaMembership` family. It takes `$version` and
   `$membershipProperty`, reads the data graph only, writes nothing and returns one column, `?member`. The IR gains no construct, since the
   chain is a property path in a `WHERE` pattern and the drops are a `NOT EXISTS`. The query is in the IR's fragment, with one
   path-valued sub-pattern per direction, and runs on rdflib and Oxigraph.
3. **The request-time slots `addedMembers` and `droppedMembers` join `REQUEST_TIME_SLOTS`,** and the static checks fill them with stand-ins.
   `append-version-delta` and `members` are at builder version 1.

## Addendum, 2026-10-20: the vocabulary, the contract in the profile and the run choices (accepted with the slice's plan)

Built in slice H2.7. It carries out decisions 4, 6 and 10, and amends the addenda of 2026-10-12 on
the run choices.

1. **The vocabulary is published.** Every class and property the contract uses, and the enumerations the expected profiles had declared in a
   test file (operation kinds, resource kinds, access modes, parameter kinds, column kinds, guard status, graph naming, declaration source,
   digest part roles, rules, sources, payload encodings), are in the persistence specification as classes and individuals, each documented, beside
   what the disciplines and reference modes added. `dal:templatePath` is gone, as decision 10 said. `dal:templateId` is the builder's identity, the
   operation id with no `.mustache` suffix, and `instantiate` finds the builder by it. `dal:templateVersion` is declared on the generated operation,
   where the profile writes it. The `pat:` terms of the append-version operations are in the pattern vocabulary of the patterns guide.
2. **`compile` writes the contract of every operation,** from its builder, with a minted IRI for every declaration node (the target, the
   deployment where there is one, the operation and the part), so a profile has no blank node in a declaration and no SPARQL text in a value. The
   compiled profile and the reviewed expected profiles are compared by graph isomorphism, so an editor may lay a file out as it likes. A test of
   byte equality would tie the files to one serialiser.
3. **The run choices are in the profile.** `compile --no-parameter-guards` and `compile --caller-graph-names` record `dal:guardStatus` and
   `dal:graphNaming` on each operation, and `instantiate` renders what the profile says. Its own flags and the `guards` and `graph_names`
   arguments of its functions are removed, since no compatibility is owed. This amends the addenda of 2026-10-12, whose flags were on
   `instantiate`, and a rendering can no longer disagree with its profile.
4. **`PayloadCheck` is an operation kind.** FMH-2.7 adds the kind to the vocabulary, and FMH-2.8 emits one operation of it for each family that
   has a payload, so a caller in another language gets the query from `instantiate` (decision 6).
5. **A family with no boundary keeps its values in a data graph.** `dal:dataGraph` is mandatory for a `dal:NoBoundary` family that
   guards a value, refused without one as `MissingDataGraph`, as for a composite family. The value-based compare-and-set is the builder
   `cas-replace-value-guard`, with every pattern in that graph, so no operation reads or writes the default graph, and no operation is declared
   by hand. It is a change and not a port: the query now names the graph, its builder version is 2, and its template changed with it, so the
   equivalence harness still holds the two together until the templates go.
6. **Shapes check a compiled profile.** The structure of each declaration, every enumeration closed with `sh:in`, no blank node in a declaration, no
   SPARQL text in a value (a declaration holds the properties of its class, and a name is a word), and a required parameter guarded unless
   `dal:guardStatus` says otherwise. The expected profiles are the positive fixtures, and each rule has a negative witness. A test holds each
   `sh:in` list to the individuals of the specification.

No version IRI moves on this branch.

## Addendum, 2026-10-20: a NOT EXISTS inside a GRAPH block names its graph (accepted with the slice's plan)

Built in slice H2.6g. It adds one rule to the checker of decision 3.

1. **`NotExistsWithoutGraph`.** A `NotExists` inside a `GraphBlock` is refused unless its body holds a `GraphBlock`. rdflib 7.6.0 can evaluate a body with
   no `GRAPH` of its own against the default graph once the enclosing block has yielded a solution, depending on the hash seed (TSD-34). A body that names
   its graph does not depend on the enclosing context, on any store. The body is checked outside the enclosing block, so a `GRAPH` in it is not the
   `NestedGraph` of a block in a block, and a triple beside it is still a `DefaultGraphPattern`. A `NotExists` outside a `GraphBlock` is unchanged.
2. **Fifteen builders change,** with their dataset-guard variants: the version appends, the in-place replaces and the tombstones (each with its
   no-receipt and patch-log variants), and `members`. Each states its graph in the body of the deleted-row guard, or of the two `members` tests, and its
   template says the same. The builder versions move up by one and the expected profiles carry the new `dal:templateVersion`. No contract, parameter,
   access set or result changes.
3. **The write guards could not have been wrong.** Their body depends on `$root` only, so every solution of the block passes or every one fails. The change
   is made for the rule to have no exception and for `members`, whose bodies depend on solution variables. The evidence is in TSD-34.

## Addendum, 2026-10-20: the payload check, the caller check, the audit outcome and the diagnostics (accepted with the slice's plan)

Built in slice H2.8b. It carries out decisions 5 and 6 and the addenda of 2026-10-12 and 2026-10-14, and the addendum on the subjects of an event append.

1. **`payload-check` is an operation of kind `PayloadCheck`.** A family with a payload operation and a `dal:boundaryShape` gets it. It selects the subjects of a payload
   graph, `urn:g:payload`, that `$root` does not reach by the owned path, or that are not `$root` where the shape owns nothing. A caller loads its payload into a local store, binds `$root` and runs it. It
   is a builder with no template. The payload contract of an append of versions is rooted at the new version, whose own triples the payload holds.
2. **The contract carries what a walk needs.** Each edge names the shape it leads to (`dal:edgeTargetShape`), and the payload contract names the boundary shape. A caller walks the owned edges
   from the root without an engine, and the library does. Tests hold its result equal to the query's on rdflib and Oxigraph.
3. **The caller check is in the library.** It refuses before sending, with every reason named: a missing, unknown or mistyped parameter, an `xsd:long` that is not exactly one, a caller-named graph
   that is not the naming rule's, an empty or non-IRI `logGraphs`, a payload or an event triple outside its bound, an object of the wrong kind on a pinned or an identity edge where the caller says what a version is, and a
   checkpoint that does not list every member.
4. **An audit has three outcomes.** The contract declares `dal:Clean`, `dal:Failed` and `dal:NothingExamined` on every audit, and `dal:examinedParameter` where it reads the graphs a caller lists. A query returns the
   violations only, so the caller derives the outcome from the rows and from a count of the receipts in the listed graphs.
5. **The diagnostic model gains `INFO`.** `UnboundedPayload` is information for a named-graph family with payload operations and no boundary shape, and a warning under `compile --warn-unbounded-payload`.
   `ParameterGuardsOff` is information for a run with the guards off and names the caller's obligation. Two compile checks join them. `PatchLogNotWritten` warns when a family declares
   `dal:PatchLog` and no operation writes one, and `NoReceiptSharesMetaShard` refuses a `dal:NoReceipt` family that shares a meta graph with a family whose gap scan reads receipts.

## Addendum, 2026-10-21: the templates are retired (accepted with the slice's plan)

Built in slice H2.9. It carries out decision 8, and its clause "until then" is spent.

1. **Every generated operation is rendered from its builder.** The Mustache templates, `persistence.render` and the `chevron` dependency are removed, and with them
   the equivalence harness, the template checks and the `instantiate` option that read a template library. `dal:templateId` is the identity of the builder,
   with no suffix, in the compiled profile and in memory. `instantiate` refuses an operation that names a builder that does not exist.
2. **The request-time slot marker is a plain-text convention.** A slot stays the marker `{% raw %}{{{name}}}{% endraw %}` in the rendered text. A caller fills it by substitution, in one pass, so a value that holds another slot's marker is not filled again, and a marker with no value stays and makes the request a syntax error. The `REQUEST_TIME_SLOTS` list that the renderer kept is gone, and the static checks keep a stand-in for each slot name. A set of triples cannot be a SPARQL variable, so a SPARQL-native form could not replace it. The caller library fills `logGraphs` this way, and `persistence.ir_render.fill_slots` does it for tests and checks.
3. **What holds the builders in place of the harness.** The recorded builder outputs are keyed by the operation and rendered from one canonical context, so adding or
   changing a fixture moves no builder's record. The expected compiled profiles, the behaviour tests on both engines, and the static checks S-3 and S-4 run over the
   builders' output. S-3 reads the parameters an operation declares, where it read the `$name` convention in the text.
4. **The injection corpus runs over the builders and the slot filling.** Every adversarial value is put into every binding of every builder, and into the values the
   caller library places in a slot. A value the encoders refuse is a pass. A value they accept must leave the text as the same operations, or not parse.
5. **The receipt-only writes of a composite family are deleted.** They were reached only through `dal:SnapshotPerRevision`, which no generated operation honours.
   That model is now refused for a composite family written in place (`CompositeBoundarySnapshotNotBuilt`) until snapshots are built. A named-graph family keeps its
   receipt-only writes, and keeps the `ReceiptModelNotHonoured` warning for the snapshot.

## Provenance

**Unit:** [`formal-methods-track-h`](../../developer/plans/formal-methods-track-h.md) (plan)

The decision was taken on 2026-10-10 from the typed IR design brief ([formal-methods-track-h-typed-ir](../../developer/sketches/formal-methods-track-h-typed-ir.md), normative detail, options and consequences) and the hazard table of the specification sketch ([formal-methods-track-h-specification, section 3](../../developer/sketches/formal-methods-track-h-specification.md#3-the-typed-intermediate-representation)). The plan is [Track H plan section 4](../../developer/plans/formal-methods-track-h.md#4-h2-h3-the-typed-ir-and-the-specification-registry). The hazard rows cite H-D11 and H-D12, the questions H2-Q1 to H2-Q6 are answered in decisions 4 to 6, and H-D14 is the no-compatibility decision. The debt rows addressed are TD-34 (the unbound request variable), TD-40 (default-graph patterns), TD-42 (the quadratic composite replace), TD-43 and TD-64 (below), and the sharding and graph-name rows TD-05, TD-06 and TD-41, which are left open. The client SDK is sketched in [persistence-client-sdk](../../developer/sketches/persistence-client-sdk.md) and is not planned. The guard that needs its own group was found in the review of slice FMH-2.1 on 2026-10-10.

The addendum of 2026-10-12 on parameter guards followed the FMH-2.1 review ([FMH-2.1](../../developer/validation/FMH-2.1.md#review-2026-10-10)), which also measured the guard cost on rdflib. The addendum on who names a named graph was decided while planning slice FMH-2.3 (plan section 4.1, question H2.3-Q2). The addendum on the path as the IR's reference to the tree was decided while planning slice H2.4 (plan section 4.2, question H2.4-Q1, and the status record's H2-Q7). It rests on FMH-2.2 decision 2 and on H2-Q5, and defers the stored IR to the ADR proposed by PDD-06, with the rules SI-1 to SI-6 in [typed IR sketch section 9.4](../../developer/sketches/formal-methods-track-h-typed-ir.md#94-rules-that-keep-a-clean-stored-ir-possible) and the open points in section 9.5.

The addendum of 2026-10-13 on the datatype test was decided after slice FMH-2.4b (FMH-2.4b, decision 1, option D). Its point 5, the strict Python caller check, was question NQ6 of the [design review](../../developer/notes/track-h-feedback.md). The addendum on queries, sub-selects and two parameter kinds was decided on the same design review of slices FMH-2.5 and FMH-2.6 (plan section 4.3, questions H2.5-Q1 and Q2) and takes the `IriOrLiteral` kind from FMH-2.2 decision 1. The boundness rules in its point 3 are the plan's boundness table.

The addendum of 2026-10-14 on event slots was drafted in slice FMH-2.6b (plan section 4.6, decisions H-D30 and H-D32) and accepted on 2026-10-20. The placement of the rows slot follows the review note of 2026-10-14, and TD-46 is the sharding warning. The addendum on write disciplines was drafted in slice FMH-2.6c (plan section 4.9) with the history and versioning sketch's questions VH-Q1 to VH-Q6, and VH-Q5 is the receipt conflict rule. The addendum on the subjects of an event append applies the rule of ADR-A51 (superseded by a proposed ADR), whose Rule 8 skolemises blank nodes under their parent and whose event IRI is the parent of an event's parts. Its text is not repeated here because that ADR is not published.

The addenda built in slices FMH-2.6d (plan section 4.10, question H2.6b-Q2, and Q5 (a) of FMH-2.6b for the digest), H2.6e (section 4.11), H2.6f (section 4.12), H2.6g (section 4.17), FMH-2.7 (section 4.7, questions H2.7-Q1 to Q4) and H2.8b (section 4.8) were accepted with their slice plans. The decisions taken alone in each are listed in the Validation Packs [FMH-2.6d](../../developer/validation/FMH-2.6d.md), [FMH-2.6e](../../developer/validation/FMH-2.6e.md), [FMH-2.6f](../../developer/validation/FMH-2.6f.md), [FMH-2.6g](../../developer/validation/FMH-2.6g.md), [FMH-2.7](../../developer/validation/FMH-2.7.md) and [FMH-2.8b](../../developer/validation/FMH-2.8b.md). TD-43 is the data graph for a family with no boundary (FMH-2.7), TD-64 the version IRIs that did not move, and FMH-2.6g holds the evidence for the `NotExistsWithoutGraph` rule beside TSD-34.

The addendum of 2026-10-21 on the retired templates was built in slice FMH-2.9 (plan section 4.15, questions H2.9-Q1 to Q3, and the maintainer's decision D-12 (a)), whose decisions taken alone are listed in [FMH-2.9](../../developer/validation/FMH-2.9.md).

## Addendum, 2026-11-01: the rows replace, selected by capability (proposed with slice H2.12)

**Narrows decision 7.** The composite replace, and the named-graph replace, which has the same form, no longer keep the template form on every store. The [linear replace sketch](../../developer/sketches/persistence-linear-named-graph-replace.md) measured the forms on six engines ([TSD-65](../triple-store-discovery.md#tsd-65-a-deleteinsert-fills-every-template-quad-once-per-solution-on-every-engine-measured-whether-or-not-the-quad-is-then-skipped-and-only-jena-applies-a-quad-with-no-variable-once-per-operation)), and the maintainer answered its questions on 2026-11-01.

1. **The one-operation linear form carries the payload as rows, not in a template.** Decision 7 described it as "the payload in a `UNION` branch". A payload kept in a template under a branch-bound graph variable is still filled once per sweep solution, since the specification's definition is that each template is filled per solution before a quad with an unbound term is skipped, so that form is quadratic on every engine (TSD-65, R2′). The linear form puts the payload, and under a patch log the delta, in `VALUES` rows of `UNION` branches beside the sweep, with an empty branch last, and its template holds one triple of row variables per block. The IR carries it as `PayloadRows`, and the contract records the slot encoding as `dal:TripleRows`. The parameters, the parts of the digest and the accesses are the template form's, so the two forms differ to a caller in the encoding alone.
2. **The selection is made now, by one field, ahead of H5's record.** `dal:providesSnapshotUpdateSemantics` on `dal:CapabilitySpec` declares that the store applies every deletion before any insertion, probed by P1. `compile` selects the rows form where it is true, and the template form where it is false, absent or there is no spec. H5's record extension subsumes the field. `atomicUpdateRequest` and the two-operation form R1′ stay with H5, for a store that applies each solution in turn but makes a request one transaction (the sketch's LR-Q5).
3. **An operator may override the selection on the profile.** `dal:replaceForm` on `dal:ConcurrencyProfile`, `dal:RowsReplace` or `dal:TemplateReplace`, the resolved dimension recording whose choice it was. The opt-in is for a store that declares nothing, which gets the template form on a best-efforts basis, and an operator who knows the store takes responsibility for the rows form by naming it.
4. **An opt-in to the rows form against a declared false is refused.** A capability spec that declares `dal:providesSnapshotUpdateSemantics` false states a fact about the store, and the rows form is wrong on such a store, so `compile` refuses `dal:RowsReplace` on a family whose deployment declares it false (`ReplaceFormContradictsCapability`), and the operator cannot override a declared fact. A form declared on a family that has no sweeping replace is a warning (`ReplaceFormNotApplicable`), since nothing is selected by it.
5. **A write that changes nothing is still a revision.** Either form moves the row and writes a receipt whenever its guard holds, and the operation cannot tell an identical payload from a changed one without the sweep the rows form removes. The caller withholds a write whose delta is empty (STD-309).

Built in slice H2.12, [FMH-2.12](../../developer/validation/FMH-2.12.md).

## Addendum, 2026-11-02: the delta replace (proposed with slice DR-1 of `persistence-delta-replace`)

The maintainer decided on 2026-10-31 that a write writes only what changed unless the profile chose a whole replace, and answered the [sketch's](../../developer/sketches/persistence-delta-replace.md) questions DR-Q1 to DR-Q8 on 2026-11-01 and 2026-11-02.

1. **A replace carries the changed triples by default.** `dal:replaceEncoding` on `dal:WriteDisciplineProfile` picks `dal:ChangedTriples` or `dal:WholeState`. Absent, an optimistic family writes the changed triples and any other family the whole state, which is the unconditional write. A declared `dal:ChangedTriples` on a family that is not `dal:Optimistic` is refused (`ChangedTriplesNeedsOptimistic`), since only the version-row guard proves a delta is applied to the state it was computed from, and a delta without one merges triple by triple, a model of concurrency with no name here.
2. **The delta replace is an operation kind of its own, `dal:DeltaReplace`.** Its request carries the change and not the state, so a caller, a relational realisation and a model must not take it for a replace. Its builders are `cas-replace-named-graph-delta` and `cas-replace-composite-property-delta`, with the receipt variants their families have and a dataset-guard variant each. Their `WHERE` is the guard alone, one solution, and their `DELETE` removes the retracted triples through a payload slot, which decision 3's checker allowed in an `INSERT` template only until now, since no operation deleted a caller's triples. A slot in a `DELETE` is recorded as a delete access of the aggregate.
3. **The payload contract of a delta replace names `assertTriples`** as its parameter, with the root and the boundary shape, so that the shape over payload contracts holds and the family keeps its `payload-check`. The caller runs the bound and shape checks over the next state it holds, which the kind tells it to do (DR-Q7), and never over a slot alone.
4. **The digest of a delta replace is over the change alone,** the add part then the del part, with no payload part (DR-Q3). It identifies the change, and the receipt's previous sequence pins it to a state. No other operation has add or del parts without a payload or an event, so no other digest changes.
5. **The form of the addendum of 2026-11-01 applies to a whole-state family alone.** A delta replace fills each template once whatever the store's update order, so `dal:providesSnapshotUpdateSemantics` and `dal:replaceForm` are not consulted for it, and a form declared on a delta family is warned (`ReplaceFormNotApplicable`, DR-Q6). The delta slots keep `dal:GroundNTriples` (DR-Q5).

Built in slice DR-1, [persistence-delta-replace](../../developer/validation/persistence-delta-replace.md).

## Addendum, 2026-11-02: the whole replace beside a delta, and the state digest (proposed with slice DR-4 of `persistence-delta-replace`)

The maintainer answered DR-Q1 on 2026-10-31 with an operation for imports and bulk loads beside the delta replace, and DR-Q3 with (c) as a family's opt-in, and confirmed both on 2026-11-02.

1. **A family under `dal:ChangedTriples` also has `replace-whole`,** the whole-state replace its family would have under `dal:WholeState`, rows or template form as the addendum of 2026-11-01 selects, under an operation id of its own and of kind `dal:Replace`. A caller that holds a state it did not compute from the stored one sends it, and a bulk load composes, for each aggregate, its create and its `replace-whole` under one transaction id (DR-Q10).
2. **`dal:recordsStateDigest` adds two operation kinds,** `dal:StateDigestRecord`, a write guarded on the row being at the write's sequence and on the transaction's claim, which records `pat:stateDigest` on the version row, and `dal:StateDigestRead`, a query of the recorded digest and the aggregate's triples. Neither carries a payload or a request digest.
3. **One request from several operations has one prologue.** The libraries' `compose` hoists each operation's `PREFIX` and `BASE` lines to the head and refuses two bindings of one prefix, since Oxigraph refuses a prologue after `;` ([TSD-68](../triple-store-discovery.md#tsd-68-oxigraph-refuses-a-prologue-after-the--of-an-update-request)).

Built on the studio's branch as its slice DR-2 ([DR-2](../../developer/validation/DR-2.md)) and carried over onto the addendum above as DR-4.

## Addendum, 2026-11-25: the unit, several operations that apply whole or not at all (accepted 2026-11-25)

A caller that changes several aggregates for one command composes their operations into one request today, and each operation is guarded apart, so one can apply without the others. [ADR-A149](ADR-A149-publication-from-the-studio.md)'s addendum of 2026-11-25 decides that such a command applies whole or not at all, and that what makes it so is generated. This addendum gives the IR the construct.

1. **A `Unit` is a typed value.** It holds an id, the operations it composes, in order, and its receipt operation. It is built by one function from operations the builders already give, and nothing in it is written as SPARQL by hand.
2. **The unit's receipt is its first operation, and is generated.** A builder, `unit-receipt`, gives one operation that inserts the unit's receipt. Its `WHERE` is the joint guard, that every listed row is at its listed revision, that every row listed as absent has no version row, and that the unit has no receipt. The rows arrive in two request-time slots, `unitRows` and `unitAbsent`, as `VALUES` rows inside `FILTER NOT EXISTS`, so the guard is one pattern however many rows a unit has and gives one solution or none.
3. **A member is a family's operation with one more pattern.** `in_unit` takes an `Operation` and returns it with a `GraphBlock` at the head of its `WHERE` that requires the unit's receipt, and one more parameter, `$unit`. The member keeps its own `WHERE`, its row guard included, so two members that each sweep a graph never meet in one pattern. No builder is written twice, and a new builder gets its member form with no further work.
4. **The receipt's guard may carry a writer's token.** `unit-receipt` takes an optional `$writerToken` and `$partition`, and where they are bound its guard also requires that the partition's token row holds that number. A caller with no partition leaves them out.
5. **Three type rules,** each refused with a named rule. `UnitWithoutMembers`, a unit of no operation. `UnitMemberWithoutReceipt`, a member whose `WHERE` does not open with the unit's receipt pattern, which only a value built around `in_unit` can be. `UnitWritesRowTwice`, two members that write one root, whose row guards could not both hold.
6. **Read and write sets are the union of the members' and the receipt's,** by decision 3's walk. A unit's write set is what a caller, a relational realisation or a model takes as one atomic step.
7. **The contract gains two operation kinds,** `dal:UnitReceipt` and `dal:UnitMember`. `compile` writes the contract of `unit-receipt` once for a profile, and of each member form beside the operation it is made from, under that operation's id with the suffix `-in-unit`. A profile still holds no SPARQL (decision 4).
8. **The libraries compose a unit.** `unit(id, operations, rows, absent)` in each caller library fills the two slots, binds `$unit` in every member, and gives one request through `compose`, the receipt first. It refuses a list of rows that does not name every root the members write. A caller sends that request and reads the unit's receipt to learn the outcome, one read whatever the unit holds.
9. **This does not wait for a semantic SPARQL IR.** A unit is a value over the IR as it stands. Where a later IR represents an update request, a unit becomes one of its forms.

**What it costs.** One more generated operation for a profile, and one member form for each write operation, so the recorded builder outputs grow by about the number of write builders. A unit's request has one more operation than its members, and each member one more pattern, a lookup of one triple. On rdflib the receipt's guard scans the store for the row predicate once for each listed row ([TSD-75](../triple-store-discovery.md)), which took 31.5 s for thirty rows among 5,000 in one observation, against 0.01 s on Oxigraph and 0.11 s on Jena.

**What it rests on.** A request applied as one transaction, each operation seeing what the one before it wrote. Three engines in memory do so for this form ([TSD-80](../triple-store-discovery.md)). It is not probed over HTTP, on Fuseki over TDB2 or on Oxigraph on disk, and a store that lets two concurrent updates both commit is not covered by it.

**Two choices made with it.** A member still writes its own receipt and transaction claim, as its operation does outside a unit. No builder changes, a read by transaction id still works, and a patch-log family's receipt keeps the head of its log. It costs about ten triples and a claim for each member, and two records of one outcome, which agree by construction and which retention removes together. And every write operation gets a member form, with no opt-in on the profile.

Nothing here is built.

**Probed 2026-11-25, after acceptance.** The form also holds on Fuseki over TDB2 by HTTP at Jena 5.1.0 and 6.2.0, and on Oxigraph on disk by one client. Two clients at once are still not probed.

## Addendum, 2026-12-05: guard forms every conformance engine reads alike (proposed with slice MSA-F18)

**Narrows decision 5.** dotNetRDF in memory is a conformance engine (ADR-A157), and it lets a write through two forms of guard that rdflib, Oxigraph and Jena refuse (TSD-81). The maintainer answered questions MSA-Q35 and MSA-Q36 of the [multi-store sketch](../../developer/sketches/multi-store-architecture.md) on 2026-12-05. A guard that passes when it should fail is a fault of correctness, so the forms change, and they change together, since either alone still fails open on that engine (probe MSC5-25).

1. **The parameter guard's group binds one variable.** It renders as `{ BIND("1"^^xsd:integer AS ?guardAnchor) FILTER(...) }`, where decision 5 states `{ FILTER(...) }`. dotNetRDF joins a group that holds a filter alone as if the filter had passed. The name `guardAnchor` is reserved, and the checker refuses an operation that declares a variable of that name (`NameCollision`).
2. **The tombstone test of a version-row guard stands after the block that holds the row,** and no longer inside it. Its body still names the meta graph (the addendum of 2026-10-20 on `NotExistsWithoutGraph`). Three builders hold the test, the replace and tombstone guard, the version append and the state digest record.
3. **The forms mean the same under the SPARQL algebra.** For point 1, the old group evaluates to the one empty solution where the filter holds and to none where it fails. The new group evaluates to the one solution that binds `?guardAnchor` where the filter holds and to none where it fails, since the filter names parameters alone and never the variable. No other pattern, template or projection names the variable, so it is compatible with every solution of the rest of the `WHERE`, and the join gives the same solutions with one more binding that nothing reads. For point 2, a `FILTER` applies to the solutions of its whole group wherever it is written in it, so the change is from a filter over the block's solutions to a filter over the solutions of the block joined with the patterns beside it. The test's body names the root and the meta graph alone, and the block binds or fixes both in every solution, so the test has one value for every solution that extends a given solution of the block, and filtering before or after the join keeps the same solutions.
4. **Every builder's version moves up by one,** since every operation with guards on changes its text. The expected profiles carry the new `dal:templateVersion`. No contract, parameter, access set or result changes.
5. **The last branch of the rows replace binds one variable.** It renders as `{ BIND(1 AS ?rowsAnchor) }`, where point 1 of the addendum of 2026-11-01 states "an empty branch last", which this point narrows. The maintainer answered question MSA-Q37 on 2026-12-05. dotNetRDF gives an empty group in a `UNION` no solution (TSD-91), so a replace of an empty aggregate by an empty payload did not move the row there, and the other conformance engines read both forms alike (probe MSC5-27). The branch still contributes the one solution that binds no row variable, and nothing reads `?rowsAnchor`, so the template fills as before. The five rows builders move up by one more version.
6. **What the forms cost.** Each adds one constant binding to an operation and no pattern over the store, and the parameter guard's group costs nothing measurable on Oxigraph 0.5.13 or Jena 5.1.0 (TSD-92). The tombstone test at the top of the `WHERE` is paid once for each solution of the group, so the rows replace, whose union carries the payload there, was 3 to 5 per cent slower on Oxigraph at 100 to 10,000 triples (TSD-93), and point 7 removes that. The template and delta replaces and every replace on Jena took the same time before and after points 1 to 5 within the spread between runs. With point 7 the rows replace is 7 to 9 per cent faster on Jena than before this addendum, and on Oxigraph 2 to 3 per cent faster in nine cells of ten and no slower at 10,000 triples of the named-graph family, where the interval of the difference reaches zero. The Validation Pack holds the figures.
7. **A replace and a tombstone hold the version row's block and its two tests in a group of their own.** The block, the tombstone test and the claim test render as `{ GRAPH meta { ... } FILTER NOT EXISTS { ... } FILTER NOT EXISTS { ... } }`, after the binds and the dataset guard and before the claim's binds and the sweep. The maintainer answered question MSA-Q41 on 2026-12-05. At the top of the `WHERE` Oxigraph pays for each test once for each solution of the sweep or of the rows beside it (TSD-93). The forms mean the same. Both tests name parameters and one variable of their own, never a variable of the `WHERE`, so each has one value for every solution, and a filter of that kind over a join is the join with the filter applied to one operand. The group has one solution or none, and what it binds, `?prevRev` and under the dataset guard `?rowEpoch`, is joined to what follows as before. The group needs no `BIND` of its own, since it holds a pattern, and on dotNetRDF it is read as the others read it only where the parameter guard's group binds (point 1), which probe MSC5-30 shows over 432 cells an engine. The version append and the state digest record keep the tests at the top of the `WHERE`, where they have one solution. The builders of the replaces and the tombstones move up by one again.
8. **`GroundTestInsideBlock`.** A `NotExists` inside a `GraphBlock`, at any depth, is refused where it names no variable that the elements beside it name. The maintainer asked for the rule on 2026-12-05. Point 2 was kept by how each builder was written and by no check, and dotNetRDF lets a write through the refused form (TSD-81, probe MSC5-25). A test that shares a variable with the block is allowed, which the members read and the payload check each hold. The rule is the renderer's, a rule of the SPARQL text and of one conformance engine's reading of it, and it forbids a form that is legal SPARQL. Its error therefore says that the form is legal, names dotNetRDF and TSD-81 as what it protects against, and says where the test goes, so an author on another engine sees why and not an arbitrary refusal, and a test holds the message to that. It costs no builder anything, since the form after the block means the same and costs no more on Oxigraph or Jena (TSD-93). Where the compiler gains an IR above the SPARQL text (PDD-06), a guard there is a named test over the version row with no place in a pattern, and this rule stays with the lowering to SPARQL. `test_ir.py` holds its refusal case, and `test_msa_f18_no_builder_places_a_test_that_names_no_variable_of_a_block_inside_it` walks every builder for the same form without the renderer.

Built in slice MSA-F18, [MSA-F18](../../developer/validation/MSA-F18.md), which holds the rows the forms free on dotNetRDF and the times on Oxigraph and Jena before and after.
