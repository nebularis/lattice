<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Sketch: multi-store architecture, a store-neutral IR and the store port

**Unit:** `multi-store-architecture`, proposed as an epic. The name and the question prefix MSA are provisional until the maintainer confirms them (MSA-Q14)
**Status:** draft, 2026-11-12, for the maintainer's review. §3 records what the maintainer decided on that day. Every position in §4 is a leaning, ratified by the maintainer as their own leaning on 2026-11-12, and none is a decision. The sketch's job is to try to disprove each one and to name the work that would settle it. Revised the same day after the maintainer's review of the placement and of the oracle, which changed §4.2, §4.3, §4.5 and §4.6 and added §4.14 and §4.15
**Order of concern:** correctness, then performance, then ease of use. Impact on the existing code is weighed last, since the change is known to be large
**Reads on:** [multi-store-runtime.md](multi-store-runtime.md), [ledger-folds-and-stores.md](ledger-folds-and-stores.md), [sparql-ir.md](sparql-ir.md), [formal-methods-track-h-protocols.md](formal-methods-track-h-protocols.md), [projections-maintained-in-the-write.md](projections-maintained-in-the-write.md), [persistence-client-sdk.md](persistence-client-sdk.md), the notes [lattice-sql.md](../notes/rdf-engine/lattice-sql.md), [sql-feedback.md](../notes/rdf-engine/sql-feedback.md), [lpg-backend-options.md](../notes/lpg-backend-options.md), [distirbuted-queries.md](../notes/rdf-engine/distirbuted-queries.md), [compiled-persistence-profiles.md](../notes/rdf-engine/compiled-persistence-profiles.md), [persistence-fml.md](../notes/rdf-engine/persistence-fml.md) and [workload-modelling.md](../notes/rdf-engine/workload-modelling.md), and [ADR-A48](../../architecture/decisions/ADR-A48-transaction-boundary-catalogue.md), [ADR-A74](../../architecture/decisions/ADR-A74-graph-primary-realm-model.md), [ADR-A75](../../architecture/decisions/ADR-A75-three-tier-store-spi.md), [ADR-A123](../../architecture/decisions/ADR-A123-typed-operation-ir.md), [ADR-A16](../../architecture/decisions/ADR-A16-surface-projection-mechanism.md) and the patterns guide, Chapter 25
**Placement:** open. Platform, tooling and substrate configuration, nothing domain-specific

## 1. Premise

A deployment is made of units that are released apart, and each unit holds the store it uses. One family of data may stay in an RDF store while another, linked to it, is held in a relational store or a property graph. For example, a loan agreement and its wording stay in RDF, and the facility's account and its state machine are held in PostgreSQL. LATTICE has to say, as configuration, where each family lives, what crosses between them and with what guarantee, and it has to generate what each store runs.

The RDF realisation stays the default. The ledger continues to be built on RDF, and a relational realisation of it is an option a deployment may choose. So nothing in this sketch may weaken the RDF path, and the RDF realisation is the first thing every other realisation is compared with.

## 2. The scene

Each fact was checked against the source on 2026-11-12.

| Fact | Source |
|---|---|
| A generated operation is a typed value in a SPARQL-shaped IR, and its contract over logical resources is derived from that value by walking its patterns and mapping each graph role to a resource | `tools/persistence/src/persistence/contract.py`, `contract_of` and `resource_of` |
| An operation is selected by a builder id that carries its logical kind together with variants only SPARQL has, such as `-rows`, `-patch-log` and `-dataset-guard` | `operations.py`, `select_operations` |
| The capability record has six fields. The patterns guide's record has about twenty-five, and neither describes a transport | `capability.py`, guide §25.2 |
| The store port has one read method, `ScopedDataset.read(GraphReference)`. `platform/graph-spi` does not exist. The studio's writer runs the generated operations through Jena directly | `platform/semantic-dataset-spi`, `platform/config-studio-core` |
| The studio serialises every write of a workspace through one partition of a RabbitMQ super stream, applied by a single active consumer in batches of one request | `StreamWriter.java`, `Topology.java` |
| The studio's broker topology is written by hand three times | `contracts/config-studio/amqp-topology.json`, `Topology.java`, `workers/src/lattice_workers/config-studio-topology.json` |
| The outbox has an in-memory implementation only | `platform/platform-outbox` |
| The JDBC ledgers and the workers' PostgreSQL stores are authored and referenced by nothing that runs | `platform/surface-workflow`, `platform/release-integration`, `workers/sql` |
| The protocol models of Track H, FMH-5 onward, are planned in outline and none is built | [formal-methods-track-h status](../status/formal-methods-track-h.md) |
| The ledger's aggregate read is flat at 0.34 to 0.54 ms over a hundredfold history on Oxigraph with period graphs, and the shape holds on Jena TDB2 | [multi-store-runtime.md](multi-store-runtime.md) §1, CAP-84, CAP-85 |
| A capped restoration and an allocation by seniority are linear folds in SQL and quadratic self-joins in SPARQL 1.1 | [ledger-folds-and-stores.md](ledger-folds-and-stores.md) §5 |

```mermaid
flowchart LR
    CFG["dal configuration and shapes"] --> RES["resolve and validate"]
    RES --> SEL["select builders by id"]
    SEL --> IR["SPARQL IR, one Operation per builder"]
    IR --> TXT["SPARQL text"]
    IR --> CON["contract over logical resources, derived"]
    CON --> PRF["compiled profile"]
    TXT --> W["studio writer, through Jena"]
    W --> FUS[("Fuseki TDB2")]
```

The picture shows the fault this sketch starts from. The logical contract is an output of the SPARQL realisation, so a second realisation has nothing to be lowered from.

## 3. Decided on 2026-11-12

These are the maintainer's decisions. The texts they change are listed in §8 and are amended with the plan, never by this sketch.

| # | Decision | Changes |
|---|---|---|
| D1 | The compiler emits declarations that a provisioner applies, and applies nothing itself | restates MS-Q5 of the multi-store runtime sketch, whose option (b) was refused on 2026-10-27 |
| D2 | A derived tier may live in a store other than the RDF store | reverses PM-Q5 of the projection maintenance sketch |
| D3 | The store port's Core tier is restated as a logical port, with SPARQL 1.1 and the Graph Store Protocol as one realisation of it | ADR-A75, PRI-51, LPG-Q4 |
| D4 | No consensus protocol is designed or built. §4.13 records what would reopen it | none |
| D5 | The epic adopts FMH-5 of Track H, the capability record extension, the toolchain spike and protocol models A to D | Track H plan §5, ADR-A-FM4 decision 1 |
| D6 | ADR-A48's catalogue is kept and extended, never replaced by a CAP dial | ADR-A48 |
| D7 | The model's proofs are built with no abandonment condition, and their cost is examined afterwards | §4.6, MSA-I5 |
| D8 | The exported interpreter stays plain and is used as generated, and the two Isabelle developments share one prelude | §4.14, §4.15 |

## 4. The leanings, each with the case against it

The target in one picture, then each leaning in turn. Each subsection states the leaning, argues against it, and names what would settle it. The investigations are defined once, in §6.

```mermaid
flowchart TB
    CFG["dal configuration, shapes, placement, crossings, mapping"] --> RES["resolve and validate"]
    RES --> SEM["semantic selection"]
    SEM --> NIR["neutral IR, guarded commands over logical resources"]
    THY["state model and exec, defined and proved in Isabelle"] --> NIR
    NIR --> PRF["compiled profile, the published contract"]
    THY --> REF["exported interpreter, the oracle and the in-memory realisation"]
    NIR --> MOD["protocol models"]
    NIR --> LS["lower to SPARQL"]
    NIR --> LQ["lower to SQL"]
    NIR --> LG["lower to GQL"]
    LS --> OS["SPARQL text"]
    LQ --> OQ["DDL and statements"]
    LG --> OG["GQL statements"]
    CFG --> EM["emit declarations"]
    EM --> TOP["broker topology, outbox, deployment descriptor"]
```

### 4.1 An aggregate never spans stores

**Leaning.** An aggregate is the unit of placement. Every interaction between stores is between aggregates, and each such crossing is declared.

**Why it is plausible.** ADR-A13's addendum makes the partitioned unit an aggregate root so that whole-graph replace keeps its meaning. ADR-A122 gives a class one owner. A ledger account is an aggregate of its own, owned by a persistent identity (ADR-A131 decision 5), and Behaviour's state belongs to the persistent identity (ADR-A106 decision 5).

**The case against.**

- **A reference across stores cannot be enforced.** An account in SQL names an identity in RDF. Nothing stops the identity being tombstoned or erased while the account stands. Erasure of a subject then has to reach both stores, which is a saga with a reaper and never one delete.
- **Colocation becomes the easy answer to every hard crossing.** Two aggregates in one store can share a transaction, so each crossing that proves awkward is an argument to move the other family too. The design can drift until runtime state is all in SQL and RDF holds configuration only. That may be a sound deployment. It should be chosen and never arrived at by accident.
- **Derived records read across aggregates.** An occasion's state is derived from records (law B1 of ADR-A106) and records its read set. Where those records sit in two stores the derivation is a cross-store read, and its read set names resources in both.

**What would disprove it.** A correctness-path operation in the existing examples that needs one atomic change to two families which a deployment would reasonably place apart, with no declared crossing that preserves its law. MSA-I2 looks for one.

### 4.2 The catalogue, extended to six rows and declared per crossing

**Leaning.** Each crossing names one mechanism and the least guarantee it accepts. The compiler checks the declaration against the capability record of each store and of the transport.

| Mechanism | Guarantee claimed | Under a partition between the units |
|---|---|---|
| single-store transaction | atomic, isolated to the store's level | unaffected |
| outbox | the change and its message commit together, applied at least once downstream | the writer continues, the consumer lags |
| named saga | each step durable, with a compensation, a detector and a reaper | continues, intermediate states visible |
| one serialised writer per key | every write of a key applied in one order, each at most once in effect | that key's writes stall, other keys continue |
| read as of a stated position, gated on the source's watermark | the evidence is exactly what the source held at that position | the evaluation waits for the watermark |
| read of the best known, with the read set and its positions recorded | the decision is defensible as of what was read, and an audit finds a read that was superseded before the commit | the evaluation continues |

The last two rows are the choice between consistency and availability, made for each read of evidence. They rest on what the model already has. Time is an input (PRI-56), a guard receives its decision time as a stimulus (ADR-A67), and evidence such as a role occupancy is a temporally scoped version (ADR-A106 decision 7). A read of a pinned version is the first of the two with nothing to wait for, since a version cannot change.

**The case against.**

- **The serialised writer row was overstated when first proposed.** One writer applying to two stores gives order and idempotence. It gives no atomic visibility. A crash between the two applies leaves the first store ahead, and a reader of both sees a torn state until the replay. The row is therefore ordered and eventually applied, and a read that must be correct either reads one store or waits on a watermark, as PM-Q6 has a reader do.

```mermaid
sequenceDiagram
    participant W as writer for key K
    participant A as store A
    participant B as store B
    participant R as reader of A and B
    W->>A: apply command 7, guarded
    A-->>W: applied
    Note over W: crash before store B
    R->>A: read K, sees 7
    R->>B: read K, sees 6
    Note over R: torn state, visible until replay
    W->>A: replay 7, answered from its receipt
    W->>B: apply 7
```

- **A single active consumer is a liveness device and never a safety one.** During a broker partition two members may both believe they hold a partition for a time. Safety has to come from the guard in each store, the version row or a fencing token (`pat:fence`), which is what the studio relies on today. A store with no such guard cannot take this row.
- **Guarantees are properties of an operation and pairs do not compose.** ADR-A48 catalogues operations, each touching named stores. A declaration per pair of families says nothing about an operation that touches three. The declared unit is more likely the multi-aggregate operation, with the pair as a default it inherits (MSA-Q2).
- **A read as of a position needs positions that compare across stores.** Each store orders its own writes. "What the source held at the decision time" needs the source's watermark to have passed that time, which is the dataset tier of the patterns guide with its late-arrival hazard. A source with no watermark can serve only the best-known row.
- **The best-known row moves a correctness question to an audit.** A decision taken on evidence that had already changed is found later and has to be answered by the domain, as a correction or a new act. Whether that is acceptable belongs to the deployment and never to LATTICE, so the row must be chosen by name and never be a default.
- **A saga needs a compensation the domain accepts.** A ledger has one, since a credit reverses a debit. A recorded act often has none, and PDD-14 already found that reversing a settled draw is unworkable. The saga row will be refused for many crossings, which narrows the real choice to the other four.

**What would settle it.** MSA-I6 models each row with a crash, a partition and a reader, and states each guarantee as the property the model checks. MSA-I9 probes what the broker gives.

### 4.3 Evaluation in a pure core, with the stores holding records

**Leaning, revised.** A guard is evaluated in a pure core and never in a store. The core takes state, a stimulus and evidence, and yields decisions, effects and postings. A store persists the runtime records through generated operations, and atomicity comes from the guard on the write, as option B of the ledger folds sketch §6 has it. Where a deployment splits its stores, versioned meaning stays in RDF and mutable runtime records may be held elsewhere, in a relational store or in memory.

The first draft of this section assumed a guard runs where the state is stored. That made Behaviour in SQL wait for an SQL backend of Eligibility. With the core outside the store it does not wait, and evaluation inside a store becomes an optional derived engine.

```mermaid
flowchart LR
    R[("RDF store: instruments, wordings, vocabularies")] -->|"evidence, as of a position"| C["pure core"]
    ST[("runtime records: RDF, SQL or memory")] -->|"state"| C
    S["stimulus, with its decision time"] --> C
    C -->|"records, in one guarded write"| ST
    ST -->|"commit events"| Q["broker"]
```

**An in-memory realisation.** Behaviour's runtime may be held in memory, following the runtime document in structure and shaped for its language. The default is that the core is a pure function between a read and a guarded write, which raises no new consistency question. A deployment's shell may instead hold the state, which is the serialised-writer row with a log as the record. We expect to build reference implementations of that state management, as examples and as a baseline that later implementations are tested against.

**The case against.**

- **Evidence in another store can change between the read and the commit.** The core's guard on its own write does not cover it. §4.2's last two rows are the answer, and the first of them needs a watermark the source may not have.

```mermaid
sequenceDiagram
    participant C as core
    participant R as RDF store
    participant O as other writer
    participant P as records store
    C->>R: read evidence, role is held
    O->>R: end the role, committed
    C->>P: guard on own state passes, commit
    Note over P,R: under the best-known row an audit finds this. Under the watermark row the core would have waited
```

- **Reads then writes cost round trips.** In-store evaluation is one request. A core outside reads state and evidence, then writes. The ledger folds sketch estimates two round trips a pass with balance records, against one a draw in the store, and holds that as a hypothesis.
- **The performance case for a relational store is unmeasured.** The workload note finds throughput is no risk in the cases it sized, and the RDF ledger's read is already flat. What SQL would buy is ordered folds, native uniqueness and row locks.
- **Records with legal weight leave the graph.** Postings and occupancies are derived artefacts with read sets and evidence links (ADR-A92). Outside RDF those links are fields that name RDF nodes, and a reader of the record needs both stores or the generated view.
- **This depends on work other units own.** The core is the subject of the `evaluator-implementation` plan, and its laws wait on a concrete ledger design. §4.14 sets out the order.

**What would settle it.** MSA-I2 says which guards read evidence outside their own aggregate and whether that evidence is versioned. MSA-I7 measures the ledger's records on PostgreSQL against the RDF arms, with the core outside the store in both.

### 4.4 Records held in SQL are never stored as triples, and MS-Q7 narrows

**Leaning.** Under a placement that puts a family in SQL, the rows are the record. Each record keeps the IRI its minting recipe gives it, and an RDF reading is generated on demand. MS-Q7 becomes the rule that a derived copy of mutable state is never on the correctness path, and a copy of a pinned version may be.

**The case against.**

- **A graph reference's hash has to agree across realisations.** ADR-A30's contract carries a revision hash. `"1.0"` and `"1.00"` are different terms in RDF and one value in a `numeric` column. Either both realisations write canonical lexical forms or the hash is defined over values. LF-Q4's rule that an amount is held at its unit's scale helps for money and settles nothing for other literals.
- **Shapes no longer run where the data is.** The ledger's conservation shapes validate an RDF graph. In SQL each becomes a `CHECK`, a deferred trigger or a run over the generated view. The law to hold is that the store accepts a state exactly when the shapes conform, in both directions, and a deferred trigger is unsound under concurrency unless every child write serialises on the root.
- **Pinned is narrower than it sounds.** A concept scheme's membership resolved at a time is deterministic. Its governance state is mutable. A copy of vocabulary in SQL for foreign keys is therefore partly pinned and partly a copy of mutable state, which the narrowed rule forbids on the correctness path.
- **Direct SPARQL over the family is lost.** Eligibility's and Behaviour's direct SPARQL profiles (ADR-A15) cannot run in the store against rows. They run over a snapshot or through a virtual view, and a view is read-only.

**What would settle it.** MSA-I1 measures how much of the shapes estate is closed and bounded, which the round trip depends on. MSA-I8 checks hash agreement and constraint preservation on one family.

### 4.5 Mapping, authority and crossing are three declarations, and the mapping reads both ways

**Leaning.** A mapping says how a shape-closed aggregate is laid out in a store and has no direction. An authority declaration says which side is the record (ADR-A74). A crossing declaration says how the other side is kept. RDF as authority with SQL derived is a Surface target in another store. SQL as authority with RDF derived is a persistence realisation with a view. The synchronisation contract that ADR-A16 names is the crossing declaration. Placement and authority belong in Persistence, and the mapping in a module that SQL and GQL share.

```mermaid
flowchart LR
    M["mapping, no direction"] --- E["encode: graph to rows"]
    M --- D["decode: rows to graph"]
    AU{"authority"} -->|"RDF is the record"| X1["rows are derived, kept by a crossing"]
    AU -->|"SQL is the record"| X2["graph view is derived, generated on read"]
    E --> X1
    D --> X2
```

**Targets are open, and a target is more than a layout.** Tables and labels are two targets. A language is another, and its idiom may carry more than structure. For example an Erlang realisation of a state space may be a state machine behaviour, a Prolog or Datalog one a set of clause heads, and a Haskell one may derive part of the mapping from its own types. So a target is a lowering of a configuration and its runtime document in that target's idiom, of which a structural mapping is one kind. What holds them together is the shared conformance corpus (ADR-A15) and the model of §4.6, never a common structure.

**The case against.**

- **The round trip holds only for conforming, covered graphs.** `sh:closed` restricts focus nodes. A triple about a node no shape targets validates and has nowhere to go. The mapping needs a coverage condition, and nobody has measured how much of LATTICE's shapes meet it.
- **Encoding is not injective for several types.** `timestamptz` drops the offset, a discrete range is canonicalised, an empty range loses its bounds, and `P1M` equals `P30D` as an interval. Each needs a rule or a refusal, and each is a place the two directions disagree.
- **R2RML cannot say everything the decode needs.** It has no list constructor and one constant language tag per map. The decode is more likely RML or a generated codec.
- **Most Surface contracts do not invert.** A promotion along a path is many to one, and a lossy one by declaration. Only a derived family's own shape maps both ways. So "the reverse of Surface" is the mapping of a family whose authority is elsewhere, and a promotion stays one-directional.
- **Reading the configuration both ways is the easy half.** Changing a family's authority while both stores are live is a cutover with a window in which two records exist. That procedure is where a write is lost or applied twice.

**What would settle it.** MSA-I10 writes one ledger family and one promotion's derived family in one mapping vocabulary. MSA-I1 gives the coverage figure. The cutover is model X4 of MSA-I6.

### 4.6 A neutral IR defined in Isabelle, lowered to SPARQL, SQL and GQL

**Leaning, revised.** The state model and the neutral IR are defined in Isabelle. The IR is a datatype of guarded commands over logical resources, with one `exec` function over it. Laws are proved about `exec`, for example one receipt for each target, epoch and sequence, a resend that changes nothing, and outcomes that are total and disjoint. The interpreter is exported and executes the same IR values the lowerings consume. It is the oracle, and it is also an in-memory realisation of the port. SPARQL, SQL and GQL are lowerings, each with its own dialect IR, printer and type rules. Eligibility conditions, ledger folds and read paths have small IRs of their own. Arbitrary SHACL-SPARQL is refused or ported by hand.

This does not clash with the formal-methods work. The laws are those FMH-6 outlines for `Positions.thy`, `Encoding.thy` and `Outcomes.thy`, and the ledger's theories under `tools/proofs/ledger` are the precedent. Concurrency stays with the protocol models, since `exec` is one atomic step.

**Options considered.**

| Option | Shape | Operations written | Where a misreading hides |
|---|---|---|---|
| (a) neutral IR with three lowerings | about 27 logical operations, lowered per dialect | 27 once, then a lowering per dialect | in the model's definitions, which the proved laws constrain |
| (b) independent builders per dialect over the resolved profile | the relational note's design, with its own logical IR | 52 SPARQL builders today, about as many again per dialect | in each dialect alone, found by comparison |
| (c) translate the SPARQL text at run time | a facade | none | in a translator as large as a query engine, and writes meet the view-update problem |

**What a proved model covers.**

| | Covered | Not covered |
|---|---|---|
| the model keeps its stated laws | proved | that the laws are the right ones. A wrong specification still proves |
| the exported code matches the model | trusted, since Isabelle's code generator is unverified | Rocq has a verified extraction path |
| a lowering agrees with the model | tested, by reading each store's state back into the model after every operation | the function that reads it back, unless the mapping's decode generates it |
| concurrency | nothing | the protocol models |

**The provers.** Isabelle is the canonical home (ADR-A-FM1), exporting Scala for the oracle, which runs in the JVM beside the Jena test kit. Rocq returns as a second formalisation of the same operations, extracted to OCaml through its verified path, so that two models written apart are compared by running both. The machinery is in the tree from the prover comparison, `spikes/formal-prover/rocq` with the `bootstrap:formal-images` and `bootstrap:formal-native-rocq` tasks. Whether Rocq stays after the spike is MSA-Q16.

**One state model, declared once.** Isabelle and the protocol models both need the state. The leaning is to declare its closed datatypes once in the literate source, as `Kernel.thy` is generated today, and to generate the Isabelle records and the model checker's type declarations from that. Only the types are generated. The transitions are written by hand in each, since one is an atomic step and the other interleaves steps under an isolation level. They are held together by trace validation, in which each committed operation in a model checker's trace is replayed through the exported `exec` and must give the same state.

**The case against (a).**

- **It may turn out thin.** What makes the SPARQL realisation hard, the guard's own group, the sweep along the owned path, rows against templates, lives in the lowering. If every interesting rule stays there, the neutral IR buys a contract, a proved model and an in-memory realisation, and little of the lowering's difficulty.
- **It was designed with one realisation in hand.** The paper check of FMH-2.6 found five places where the contract is silent for SQL, among them the transaction claim's table, the retention mark and the tombstone.
- **Every change to the IR is a change to a theory.** That friction is right for a published contract and slows a design that is still moving, so the IR should be mechanised only after MSA-I4 has settled its shape on paper.
- **Two provers can become two sources.** A second formalisation helps only while it is written apart and compared. Kept as a parallel source of truth it is one more thing to drift.
- **The regression surface is large.** The conformance run has about 4,700 tests on three engines and a golden text per builder. The SPARQL text must not change when its builders move under the IR.
- **GQL is a third target with no stated need.** LPG-Q1 is unanswered, ISO GQL support is uneven, and exact decimals are doubtful on at least one major store. The door should stay open and nothing should be built.

**The proofs are built, and their cost is examined afterwards.** Decided by the maintainer on 2026-11-12. The spike has no abandonment condition and no fallback to a hand-written interpreter. It runs with a large budget, Isabelle's memory is already limited by configuration, and a cloud agent takes a build the laptop cannot. A theory is expected to change rarely once the IR reaches a stable major release, so the cost of repairing one is recorded and never used as a gate. One acceptance criterion remains. The exported interpreter is used as it comes, with no hand edit, and replays the existing behaviour tests' histories within ten times the time the RDF realisation takes on Oxigraph. MSA-I5 reports what was spent on each law, on the export and on the second prover, and that report informs how the remaining operations are planned.

**What would settle it.** MSA-I4 lowers four operations on paper to all three dialects and fails if the IR needs a construct only one dialect has. MSA-I5 mechanises those four. The switch itself is a strangler, with the contract derived both ways and held equal until the old derivation is removed.

### 4.7 Operation selection in two stages

**Leaning.** Semantic selection reads the resolved profile and yields logical operations. Realisation selection reads the dialect and the capability record and yields a form of each. An operation has a logical id, and a builder is named by logical id, dialect and form.

**The case against.** The line between the two is not fixed across dialects. `dal:firstWrite` decides whether a create can suffer write skew on a SPARQL store, and collapses in SQL where an insert with a conflict clause is atomic. The meta topology is a layout choice that changes the guarantee on a store whose conflict detection is coarser than a statement. So a dimension is semantic where any dialect's guarantee depends on it, and its effect is stated per dialect. The design standard gives the test, which is that a distinction earns its place only where some query or check answers differently because of it.

**What would settle it.** MSA-I3 classifies every dimension against every dialect.

### 4.8 The port over an executor

**Leaning.** The Core tier is a logical port, defined as a contract under `contracts/` with conformance by vectors and the conformance kit. An executor that runs generated statements is the adapter's internal seam.

**The case against.**

- **The guide's port is RDF-shaped.** Its `CasCommand` carries triples to delete and insert. A relational adapter given triples has to decode them into rows on every write, which is the mapping at run time. The port is more likely "execute this logical operation with these parameters and this payload", which is the generated ingress of the client SDK sketch.
- **Vectors cannot test concurrency.** Conformance by vectors suits digests and checks. Isolation needs a live store, so the conformance kit remains the larger half.
- **The transaction boundary differs.** A SPARQL operation is one request. An SQL operation is several statements in one transaction, with a row lock taken first. The port has to own the boundary, and outcome classification differs, a documented conflict state against a confirmation read.
- **Ports multiply.** Java and Python today, each against every store.

**What would settle it.** MSA-I11 writes the port and moves the studio's operations onto it on paper. MSA-I7 measures what a payload decode costs per write.

### 4.9 The outbox lives in the store, receipts are the RDF outbox, and log-first needs none

**Leaning.** The outbox row commits with the state change. In SQL it is a table. In RDF the receipts and patch log already written in the same request serve. Where a command goes to a stream first and one writer applies it, no outbox is needed.

**The case against.**

- **Receipts as an outbox need a patch log and a global read.** A receipt without a delta tells a consumer that something changed and nothing about what. A relay that reads every stream's receipts needs the dataset tier, with the late-arrival hazard the patterns guide records for an unbounded read. TDB2 has no change feed of its own.
- **Log-first makes the broker part of the record for a time.** A command is durable only in the stream until it is applied. The studio keeps a week or a gibibyte. Retention, backup and replay of the stream become correctness concerns.
- **Log-first bounds a key's throughput by one writer.** On TDB2 a commit costs more than the operations in it (TSD-44), which batching answers. The bound on another store is unmeasured.

**What would settle it.** MSA-I9 probes the stream's deduplication and failover. Model X3 of MSA-I6 checks a relay that reads receipts.

### 4.10 Emitted declarations

**Decided as D1.** What remains open is what is emitted and how its limit is held.

**The case against the scope.** A relational schema is part of the realisation and has to be emitted. A broker topology is one file in the broker's own import format. Past those, every provisioning tool has its own format, and emitting each is how a configuration vocabulary becomes an orchestration tool, which the multi-store runtime sketch §10 warned of. The leaning is one neutral deployment descriptor that names units, stores and crossings, from which an operator's own tooling is templated (MSA-Q9).

**A check this makes possible.** Architectural quanta are derived from coupling (STD-001), today from the compose files. A descriptor that names the crossings lets the quanta be derived from the declaration, and a crossing by a broker should separate two quanta where a shared store joins them. A disagreement between the two derivations is a finding.

**What would settle it.** MSA-I12 generates the studio's topology from one declaration and compares it with the three copies.

### 4.11 Audit the configuration space first

**Leaning.** The first slice classifies every dimension, extends the capability record to the full store record with three values, adds a transport record, and adds placement, authority, crossing and mapping declarations.

**The case against.** An audit with no end stalls the epic. The persistence review argues the enabling move is to hold the rules as data in one registry, from which shapes, the compiler's checks and the tables are generated. That is a larger change than an audit and may be the right one. The leaning is to time-box the audit as a paper exercise (MSA-I3) and to decide the registry on its result (MSA-Q11).

### 4.12 The RDF realisation as the oracle

**Leaning.** A relational realisation is compared with the RDF one, operation by operation.

**The case against.** Both come from one contract. The comparison finds a fault in a lowering and is blind to a fault in the contract. The two also differ by design, since a unique index prevents what four of the RDF audits only detect. So the comparison is of outcomes and logical state, never of infrastructure, and the independent oracles are the interpreter exported from the model and the protocol models.

### 4.13 What would reopen a consensus protocol

Decided as D4. Two findings would reopen it. The first is a crossing that needs atomic visibility across two stores and cannot be met by colocation. The second is a need for more than one writer of a key at once, across regions. In either case the first answer to try is a store that already provides it, never a protocol of our own.

### 4.14 The order of work across units

The evaluator's chain has an order that this epic must not disturb. A concrete ledger design in the canonical RDF realisation frees the formal work that states the model's laws. Those laws free the proofs for the evaluator. The proofs yield a generated evaluator in Haskell and Scala, with other targets undecided.

```mermaid
flowchart LR
    LG["ledger design, RDF, canonical"] --> LAWS["the ledger's laws mechanised"]
    LAWS --> EVP["evaluator proofs"]
    EVP --> GEN["generated evaluator, Haskell and Scala"]
    PA["this epic: paper analyses"] --> PM["persistence model: version rows, receipts, claims"]
    PM --> LOW["lowerings and the port"]
    LG --> REL["a relational realisation of the ledger's records"]
    LOW --> REL
    GEN --> REL
```

The persistence model of §4.6 is about version rows, receipts and claims. It rests on no ledger law, so it can proceed beside the ledger's design. Everything that names the ledger waits for that design, which is why MSA-I4 lowers no ledger operation and MSA-I7 and MSA-I8 follow the ledger's own slices.

**One prelude for both developments.** Agreed by the maintainer on 2026-11-12. The evaluator's theories and this model both want one prelude and one treatment of positions and amounts, and built apart they can disagree on a shared definition. They share `tools/proofs/base` and agree the shared types before either mechanises them.

### 4.15 The in-memory realisation

**Leaning.** The interpreter exported from the model is an in-memory realisation of the port. It serves as every consumer's test store and as the persistence of an in-memory Behaviour.

**The oracle stays plain.** Agreed by the maintainer on 2026-11-12. An oracle that is also used as a store acquires users, and users ask for speed and features. An oracle changed for speed is no longer the plain reading of the model, and this epic builds no in-memory database. The exported code is used as generated, and a fast in-memory store, should one be wanted, is a separate realisation tested against it.

## 5. Space and time

Figures marked measured are from the benchmarks cited in §2. The rest are judgements from the notes, to be replaced by MSA-I7.

| Cost | RDF realisation | Relational realisation | Basis |
|---|---|---|---|
| a guarded write changing n facts | about 20 + 3n quad operations | one row update, n row changes, a receipt row and a claim row | judgement, compiled-profiles note §9.6 and the review of the relational note §8.1 |
| an aggregate balance read | 0.34 to 0.54 ms, flat in the history | unmeasured | measured on Oxigraph, CAP-84 |
| a capped restoration over k postings | k squared pattern matches | k rows through a window | by the algebra, ledger-folds §5 |
| a guard's read of a pinned version in another store | none | one round trip, of the order of 2 ms in one data centre, or none where copied | judgement, distributed-queries note §6.2 |
| a write through a serialised writer | one broker hop and a share of a batched commit | the same | TSD-44 for TDB2, unmeasured elsewhere |
| a payload decoded from canonical triples to rows | none | linear in the payload, per write | unmeasured, MSA-I7 |
| storage per record of k attributes | k triples with their indexes | one row | judgement |

## 6. Investigations

Nothing is built until the paper analyses have had their chance to falsify a leaning cheaply. Estimates are in tokens.

```mermaid
flowchart LR
    I1["I1 shape census"] --> I10["I10 mapping both ways"]
    I2["I2 read-set census"] --> I6["I6 protocol models"]
    I3["I3 dimension classification"] --> I4["I4 paper lowering"]
    I4 --> I5["I5 prover spike"]
    I4 --> I11["I11 port on paper"]
    I9["I9 broker probes"] --> I6
    I5 --> I8["I8 vertical slice"]
    I10 --> I8
    I6 --> I8
    I7["I7 ledger benchmark"] --> I8
    LG["the ledger's design, another unit"] --> I7
    LG --> I8
    I12["I12 emitted topology"]
```

| ID | Kind | What it does | Tests | Falsified when | Estimate |
|---|---|---|---|---|---|
| MSA-I1 | script | a census of every shapes graph: closed shapes, bounded counts, path kinds, logical constraints, targets, and the share of a sample graph's subjects that a closed shape covers | §4.4, §4.5 | the share that maps is too small to be worth a mapping, at a threshold agreed first | 60k |
| MSA-I2 | paper | for every guard and effect in the Behaviour, Ledger and Eligibility examples, what it reads, in which aggregate, and whether that is pinned or mutable | §4.1, §4.3, §4.4 | a common guard reads mutable state that a natural placement would put in another store | 80k |
| MSA-I3 | paper | every dimension against SPARQL, SQL and GQL: semantic, a layout choice, a parameter or without meaning, with the capability fields each depends on | §4.7, §4.11 | no stable classification exists, so two-stage selection has no line to draw | 100k |
| MSA-I4 | paper | four operations lowered to the neutral IR and from it to all three dialects: a create, a delta replace under a patch log, an event append and a key claim write. No ledger operation, which waits for the ledger's design (§4.14) | §4.6 | the IR needs a construct only one dialect has, or a resource has no relational counterpart | 150k |
| MSA-I5 | prover spike | the state model and those four operations in Isabelle with their laws, the interpreter exported to Scala and run against the existing behaviour tests' histories, and the same four in Rocq extracted to OCaml and compared by running both. It reports its costs afterwards and has no abandonment condition (§4.6) | §4.6, §4.12, §4.15 | the exported interpreter needs a hand edit, is slower than §4.6's criterion allows, or cannot reproduce the RDF realisation's outcomes without SPARQL-specific state | 450k, an estimate and no limit |
| MSA-I6 | models | the toolchain spike and model A of FMH-5, then four new models: X1 a two-store serialised apply with a crash and a reader, X2 a core reading evidence across stores under each of §4.2's last two rows, X3 a relay reading receipts, X4 a change of authority while live. Each grounded by isolation probes on PostgreSQL and Fuseki, and held to the Isabelle model by trace validation | §4.2, §4.3, §4.5, §4.9 | a row of the catalogue cannot state a guarantee the model keeps | 400k |
| MSA-I7 | benchmark | the ledger's arms of ledger-folds §9 with a PostgreSQL arm on the same corpus, every constraint and receipt enabled, the core outside the store in every arm, plus the payload decode per write. Reads the ledger unit's benchmarks of read cost on every backend first, which are built and not yet merged, and follows the ledger's design | §4.3, §4.8 | PostgreSQL shows no gain on the ordered folds, or the decode dominates a write | 250k |
| MSA-I8 | proof of concept | once the ledger's design allows, one ledger family held in PostgreSQL behind the port, with its instrument pinned in RDF, compared with the RDF ledger, and checked for round trip, hash agreement and constraint preservation on mutated graphs | all of §4 | any law fails with no rule or refusal that restores it | 500k |
| MSA-I9 | probes | the super stream under failover and partition: whether two consumers are ever active, publisher deduplication, offset tracking after a crash | §4.2, §4.9 | the transport gives less than the serialised-writer row assumes | 80k |
| MSA-I10 | paper | one ledger family and one promotion's derived family written in one mapping vocabulary, each read in both directions, with what R2RML and RML can and cannot say | §4.5 | the two need different vocabularies | 100k |
| MSA-I11 | paper | the logical port written out, with the studio's create, replace and tombstone moved onto it and the outcome classification of each store set side by side | §4.8 | the studio needs something the port cannot say | 80k |
| MSA-I12 | proof of concept | the studio's broker topology generated from one declaration and compared with the three hand copies, and quanta derived from the declaration compared with those derived from compose | §4.10 | the declaration cannot express the topology the studio runs | 80k |

Six of the twelve are paper or script and cost about 570k tokens together. They can refute the neutral IR, the mapping, the placement and the selection split before any code or theory is written.

## 7. Questions

Each leaning below was ratified by the maintainer as their own leaning on 2026-11-12. None is answered.

| ID | Question | Options | Leaning | Settled by |
|---|---|---|---|---|
| **MSA-Q1** | Is the aggregate the unit of placement, with no aggregate spanning stores? | (a) yes. (b) an aggregate may span stores under a declared crossing | (a) | MSA-I2 |
| **MSA-Q2** | What is the declared unit of a crossing? | (a) a pair of families. (b) a multi-aggregate operation. (c) the operation, with the pair as its default | (c), since guarantees belong to operations and pairs do not compose | MSA-I6 |
| **MSA-Q3** | Which mechanisms may a crossing name? | (a) ADR-A48's three. (b) those and the serialised writer and the two reads of evidence, each with the guarantee its model keeps | (b), with the serialised writer stated as ordered and eventually applied, and the read of evidence as two rows, as of a position or best known | MSA-I6, MSA-I9 |
| **MSA-Q4** | How does MS-Q7 read once a family's authority may be a relational store? | (a) unchanged. (b) a derived copy of mutable state is never on the correctness path, and a copy of a pinned version may be. (c) reversed | (b) | MSA-I2 |
| **MSA-Q5** | Where do placement, authority, crossing and mapping live? | (a) all in `dal:`. (b) placement, authority and crossing in `dal:`, the mapping in a new module shared by SQL and GQL. (c) outside the ontology | (b), which needs a decision record for the module | MSA-I10 |
| **MSA-Q6** | Is the published contract a neutral IR from which every dialect is lowered? | (a) yes. (b) independent builders per dialect. (c) a run-time translation of SPARQL | (a), defined in Isabelle, with the exported interpreter as the oracle | MSA-I4, MSA-I5 |
| **MSA-Q7** | Is GQL built? | (a) designed for and not built until LPG-Q1 names a need. (b) built beside SQL | (a) | MSA-I4 |
| **MSA-Q8** | What is the Core tier's port? | (a) the guide's `compareAndSet` over triples. (b) execute a logical operation, with a statement executor beneath as the adapter's seam | (b) | MSA-I11 |
| **MSA-Q9** | What does the compiler emit for provisioning? | (a) the schema and broker topology only. (b) those and one neutral deployment descriptor. (c) a format per provisioning tool | (b) | MSA-I12 |
| **MSA-Q10** | Where is a guard evaluated? | (a) in a pure core outside every store, with in-store evaluation an optional derived engine. (b) in the store that holds the state | (a), which frees Behaviour from waiting on an SQL backend of Eligibility | MSA-I2, MSA-I7 |
| **MSA-Q11** | Does the audit of the configuration space become a registry of rules held as data? | (a) an audit on paper, the registry decided on its result. (b) the registry now | (a) | MSA-I3 |
| **MSA-Q12** | How does a graph reference's hash agree across realisations? | (a) canonical lexical forms written by every realisation. (b) a hash over values. (c) a hash per realisation, named in the reference | (a) | MSA-I8 |
| **MSA-Q13** | What does this epic take from other units? | FMH-5 (decided, D5). The ledger's LF-Q5 and LF-Q7 with its investigation slice. The part of FMH-6 that states the laws of positions, encodings and outcomes. PDD-06, as the SPARQL dialect IR beneath the neutral one. BL-06, the client SDK, as the port's ingress. BL-01 where a setting names a store. The core's interface from `evaluator-implementation`, in the order of §4.14 | take each as listed, agreed with its owning unit | the plan |
| **MSA-Q15** | Does the in-memory realisation hold state? | (a) the core is a pure function between a read and a guarded write, and holding state is a deployment's shell. (b) LATTICE specifies a state-holding runtime | (a) as the default, with reference implementations of state management built as examples and as a baseline to test against | MSA-I6 |
| **MSA-Q16** | Which prover holds the model, and what is exported? | (a) Isabelle alone, exporting Scala. (b) Isabelle as the canonical model exporting Scala, with Rocq as a second formalisation extracted to OCaml and compared by running both. (c) Rocq alone | (b) for the spike, and whether Rocq stays is decided on its result | MSA-I5 |
| **MSA-Q17** | How do the Isabelle model and the protocol models keep one state model? | (a) the closed datatypes declared once in the literate source and generated into both, with transitions written in each and held together by trace validation. (b) each written by hand. (c) the protocol models generated from Isabelle | (a) | MSA-I5, MSA-I6 |
| **MSA-Q18** | What is a mapping target? | (a) a structural layout only, tables, labels or records. (b) a lowering in the target's own idiom, of which a layout is one kind | (b), so a language target is not narrowed to records | MSA-I10 |
| **MSA-Q19** | How does a compiled profile state where a relational realisation's data lands? Added on 2026-11-19. The studio's unit is giving each write access of a compiled profile a place of its own, a graph or a family of graphs with its role, collected from the SPARQL operations, and the access keeps only logical facts | (a) a place of another class beside the graph place, under one general class that the access's link ranges over, stating a table and its key columns and emitted from the mapping, never from lowered SQL. (b) no place for a relational realisation, which the mapping alone states. (c) one place class holding the properties of both | (a), the maintainer's leaning of 2026-11-19, so one reader asks every realisation where an access lands and the access stays as it is | MSA-I10 |
| **MSA-Q20** | Where does a supersession live in a partitioned store? Added on 2026-11-23. The ledger's LG-29 records a later version of a definition as one record a pass, on no account, naming its owner. A partition's unit is named from a root account and a close position on the recorded axis, and a supersession's period key is on the effective axis, so it has no root's unit. A read of a balance now looks for the owner's supersessions beside the root's units | (a) with the ledger's own node and its passes, in a family keyed by owner, which every balance read of that owner then reads. (b) in the unit open when it is recorded, copied into each root's unit it reaches, which a keyed root multiplies. (c) on an account, which the ledger's LG-Q58 (c) would make possible and LG-Q52 decided against for a keyed root | (a), a hypothesis of 2026-11-23, since a pass and its supersession are written in one request. It waits on LG-Q58 and on the ledger's record families being declared | MSA-I10 |
| **MSA-Q21** | Which guard makes a studio command whole? Added on 2026-11-23. A command that writes several aggregates guards each step apart today, so a step can land without the others (TD-169) | (a) as built, with a sweep of rows no description reaches. (b) one guard for each command, its receipt first and every other operation needing that receipt. (c) wait for the logical port's unit | Answered 2026-11-24, (c) built once as (b)'s lowering. The persistence compiler gains a unit, whose first statement inserts the unit's receipt under the joint guard of every row and whose later operations each require that receipt, and the studio's writer is generated from it (PRI-60). Both probes of the lowering pass on rdflib, Oxigraph and Jena (I14-P1, I14-P2). Points 1 and 2 of the addendum of 2026-11-25 to ADR-A149. The unit construct is the addendum of 2026-11-25 to ADR-A123, which raises MSA-Q30 and MSA-Q31. [MSA-I14](../notes/multi-store/MSA-I14-whole-commands.md) section 5 | the maintainer |
| **MSA-Q22** | Is the partition's order part of what the studio's writer keeps, and so is a writer that lost its partition refused by the store? Added on 2026-11-23. With one guard two writers cannot tear a command, and an older command with no expected revision can still take effect after a newer one (MSAI9-02) | (a) no token, the order is not kept for those commands. (b) a writer token, one row for each partition, checked in every command's guard. (c), added 2026-11-24, no token, and the read a batch is planned from takes the batch's receipts with the rows | Answered 2026-11-25, (b) with (c)'s read, point 6 of the addendum of 2026-11-25 to ADR-A149, with point 7 for the stream's order. The store keeps a writer token, one row for each partition, every unit's guard checks it, and the read a batch is planned from takes the batch's receipts and the token with the rows. Held to R2 as first written the token bought nothing in any run of X5, X7, X8 or X9. Held to R2 as option (a) of MSA-Q29 restates it, two writers that start from any position answer a command as not applied after it applied with no token, and never with it (`X7_AnyWholeAnswerFinal`, `X7_AnyFencedAnswerFinal`, and the same pair in X8). (c) alone is sound only while every writer starts from the offset the store holds and takes the stream in order, which is a requirement of the studio's writer and is what the broker's activation signal, not probed, would have to keep. The token is one pattern in the unit's guard and one row for each partition. The first leaning was (b), a hypothesis of 2026-11-23. Model X7 of 2026-11-24 changes the ground. With writers in the stream's order from the stored offset, the order holds with no token once a refused batch is planned again, and breaks only where it is never planned again. The answers disagree under (a) and under a token alone, and agree under (c) and under a token with the same read, in its configurations. [MSA-I14](../notes/multi-store/MSA-I14-whole-commands.md) section 6 | the maintainer, after the model |
| **MSA-Q23** | What is a studio command's answer read from when a later command of the same batch deletes its workspace? Added on 2026-11-23, for TD-172 | (a) the deletion spares the receipts of its own batch. (b) no command removes a receipt, and retention removes them by age | Answered 2026-11-24, (b), with retention as the port's `housekeep`, point 8 of the addendum of 2026-11-25 to ADR-A149. Model X7 reproduces TD-172 with one writer under the receipts as built, finds that (a) answers a sender's resend of a creation as not applied after its deletion, with the token too, and finds no error under (b). [MSA-I14](../notes/multi-store/MSA-I14-whole-commands.md) section 7 | the maintainer |
| **MSA-Q24** | Does a creation under an id with a version row stay allowed where that row is the command's own first step? Added on 2026-11-24. Point 5 of ADR-A149's addendum of 2026-11-19 as written broke MSA-F9's verified F9-T1, a resend completing its own creation, so MSA-F15 excepts it | (a) keep the exception as built. (b) take point 5 as written and give up F9-T1. (c) leave it to the guard MSA-Q21 decides | Answered 2026-11-25, (c). Under the unit of MSA-Q21 a creation applies whole or not at all, so no creation is left half applied for a resend to complete, and a resend is answered from the unit's receipt. MSA-F15's exception stays as built until the writer moves onto the unit, and is removed with that move. Point 5 of the addendum of 2026-11-25 to ADR-A149. [MSA-F15](../validation/MSA-F15.md) and the [handover](../notes/machine-r-handover-2026-11-24.md) section 4 | the maintainer |
| **MSA-Q25** | Where are findings about a relational store's behaviour recorded? Added on 2026-11-24. MSAI6-10 to MSAI6-14 found five assumptions PostgreSQL keeps only in a stated form or at serializable, and no register holds relational store behaviour | (a) a register of our own beside the triple-store findings. (b) a domain of Вивід's for relational stores. (c) the triple-stores domain widened to stores | none yet. [MSA-I6](../validation/MSA-I6.md) and the [handover](../notes/machine-r-handover-2026-11-24.md) section 4 | the maintainer |
| **MSA-Q26** | Is the Fuseki finding of MSA-I6 filed in the triple-stores domain? Added on 2026-11-24. It is written in the domain's shape as the appendix of the MSA-I6 pack, and a new store finding takes the domain's identifier | (a) file it in the domain and cite it from here. (b) keep it in the pack | (a), since the domain is where a store finding is asked for. The [handover](../notes/machine-r-handover-2026-11-24.md) section 4 | the maintainer |
| **MSA-Q27** | Which questions keep the ids MSA-Q19 and MSA-Q20? Added on 2026-11-24. This table and the plan's decisions of 2026-11-18 use the two ids for different questions, found by MSA-I10 | (a) the sketch's keep them and the plan's are renumbered. (b) the plan's keep them | (a), first in wins. [MSA-I10](../validation/MSA-I10.md) and the [handover](../notes/machine-r-handover-2026-11-24.md) section 4 | the maintainer |
| **MSA-Q28** | Which fix does TD-153 take, and does TD-31's row go? Added on 2026-11-24, after machine S's measurement showed the shared archive does not explain the stall | (a) a test kit built on first use (BL-17). (b) JVMs run from a copy of the jar. (c) an archive named by the jar's size and time. (d) the kit's readers run after `check:java` | none yet. TD-153's row holds the figures, and the [handover](../notes/machine-r-handover-2026-11-24.md) section 4 | the maintainer |
| **MSA-Q29** | What does a command refused by its own check leave, so that a resend of it gets the same answer? Added on 2026-11-24. Nothing is recorded for a refusal, so a change sent before the creation it needs is answered as not applied, and its resend applies once the workspace exists. One command id is then answered both ways, with or without a writer token (`X7_RefusedThenApplies`, `X7_AnyWholeAnswer`, `X7_AnyFencedAnswer`, `X8_AnyWholeAnswer`) | (a) nothing, and R2 is restated so that only an answer of applied is final. (b) a receipt of the refusal, written under the guard that the command has no receipt and read with the others, so a resend is answered as refused. (c) the sender's concern, a new attempt takes a new command id | Answered 2026-11-25, (a), point 9 of the addendum of 2026-11-25 to ADR-A149. A refused command leaves nothing, and R2 reads that only an answer of applied is final. It is what an HTTP client expects of a 404 followed by a retry, and (b) costs a write for each refusal and is not modelled. The restated R2 is modelled as `AppliedIsFinal` and `NoRefusalAfterApplied`. It holds with one writer (`X7_RefusedThenAppliesFinal`) and with the writer token under any delivery, and fails with two writers, no token and a writer that starts from any position, so (a) rests on MSA-Q22's answer, the token | the maintainer |
| **MSA-Q30** | Does a member of a unit still write its own receipt and transaction claim? Added on 2026-11-25, by the Proposed addendum of that day to ADR-A123. Each write operation writes them today, and inside a unit the unit's receipt says the same thing once | (a) keep them, no builder changes. (b) drop them, a member form of each receipt model | Answered 2026-11-25, (a). It changes no builder and keeps `resolve` by transaction id working. A patch-log family's receipt holds its log's head, so (b) would need another home for that. The cost is about ten triples and a claim for each member, kept until retention removes them with the unit's receipt, and two records of one outcome that agree by construction and that retention has to remove together. (b) can follow once the unit is measured. Point 3 of the addendum of 2026-11-25 to ADR-A123 | the maintainer |
| **MSA-Q31** | Does every write operation get a member form, or only those of a family that asks for it? Added on 2026-11-25, by the same addendum | (a) every one. (b) a family's opt-in, a property on the profile | Answered 2026-11-25, (a). The member form is derived by one function, so the cost is recorded outputs and compile time, not code, and (b) adds a term to the vocabulary for a saving not yet measured. Point 7 of the addendum of 2026-11-25 to ADR-A123 | the maintainer |
| **MSA-Q32** | What shape does the writer's back-off take, and with which defaults? Added on 2026-11-25, for MSA-F17. Today it waits one second, for ever | (a) exponential with full jitter, first wait, multiplier and ceiling as settings. (b) a fixed wait as a setting. (c) a list of waits | (a), a leaning of 2026-11-25, with defaults of 1 s, 2 and 30 s. Jitter keeps several writers from calling a recovering store together, and the three numbers cover (b) as a multiplier of 1 | the maintainer |
| **MSA-Q33** | What opens the writer's circuit breaker? Added on 2026-11-25, for MSA-F17 | (a) a count of consecutive failed requests. (b) a failure rate over a window. (c) the store's health endpoint | (a), a leaning of 2026-11-25, with a default of 5 and one trial request after the ceiling's wait. One writer sends one request at a time for a partition, so a rate has few samples, and a health endpoint is not something every store gives | the maintainer |
| **MSA-Q34** | Does MSA-F17 ship with settings read from the environment ahead of ADM-3? Added on 2026-11-25 | (a) yes, as `WriterConfig.fromEnv` reads every other setting today, and ADM-3 gives them another route later. (b) wait for ADM-3 | (a), a leaning of 2026-11-25. The environment is one of the three routes ADM-Q4 names, a file beside the component read at start, so nothing built is thrown away | the maintainer |
| **MSA-Q35** | Does the tombstone test of a generated guard move out of the `GRAPH` block that holds the version row? Added on 2026-12-04 with slice MSA-F18. The persistence specification shows it inside the block, in its example of a guard and in its diagram of what every generated operation writes, and dotNetRDF lets the write through there when the row's sequence does not match (TSD-81). Probe MSC5-25 runs both forms as the `WHERE` of an insert over 240 cells on four engines. rdflib, Oxigraph and Jena write only for the live row at the right sequence in every cell. dotNetRDF agrees in every cell only where the test stands after the block and the guard group is absent or holds a `BIND`, so this question and MSA-Q36 are decided together. The form with the test after the block and the guard group of today still writes on dotNetRDF for a stale sequence and for a missing row | (a) the filter stands after the block's closing brace, still naming its graph in its body, with MSA-Q36 (a). The specification's example and diagram change, three builders change (`_row_where`, `_append_version`, `_record_state_digest`), and each builder's recorded version moves. (b) the form stays, and dotNetRDF's rows stay expected failures | Answered 2026-12-05, (a) with MSA-Q36 (a), since a guard that passes when it should fail is a correctness fault on an engine an application runs. Now the addendum of 2026-12-05 to ADR-A123, which argues that the two forms mean the same, with the specification's example and diagram changed in the same slice. The rows freed and the benchmark times are in the Validation Pack of MSA-F18 | the maintainer |
| **MSA-Q36** | Does the parameter guard's group gain a `BIND`? Added on 2026-12-04 with slice MSA-F18. ADR-A123 decision 5 states the guard as `{ FILTER(...) }` in its own group at the top of `WHERE`, and dotNetRDF returns that group's one solution whatever follows it (TSD-81). Probe MSC5-26 shows it beside one ground pattern that fails, where dotNetRDF writes and the others do not, and shows that `{ BIND(1 AS ?guardAnchor) FILTER(...) }` writes on no engine there, nor for a false guard or a guard that names an unbound parameter under either form | (a) `{ BIND(1 AS ?guardAnchor) FILTER(...) }`, by an addendum that narrows decision 5, with the name reserved so that no builder can declare it. A `SELECT *` would project it on rdflib, Oxigraph and Jena, and dotNetRDF returns no variable at all for `SELECT *` there, but no generated select is `SELECT *` (none of the fixtures holds one), so no result changes. Every operation with guards on changes its text, so every builder's recorded version moves. (b) the form stays | Answered 2026-12-05, (a) with MSA-Q35 (a). Now the addendum of 2026-12-05 to ADR-A123 | the maintainer |
| **MSA-Q37** | Does the rows form's last branch bind an anchor? Added on 2026-12-04 with slice MSA-F18. ADR-A123's addendum of 2026-11-01, point 1, states the rows form "with an empty branch last", and dotNetRDF gives an empty group in a `UNION` no solution (TSD-91). Probe MSC5-27 counts the solutions for four cases of stored and payload rows. With `{ }` dotNetRDF is one solution short in each, and with `{ BIND(1 AS ?rowsAnchor) }` the four engines agree. rdflib refuses a `VALUES` block with no rows, so it runs the two cases with a payload row, and the rows form is not selected on rdflib (TSD-01) | (a) `{ BIND(1 AS ?rowsAnchor) }`, by an addendum that narrows that point, with the name reserved. (b) the form stays | Answered 2026-12-05, (a). Now the addendum of 2026-12-05 to ADR-A123 | the maintainer |
| **MSA-Q38** | May a caller pass the name of an aggregate's graph where a store cannot compute it? Added on 2026-12-04 with slice MSA-F18. The generated text derives the name with `ENCODE_FOR_URI` (ADR-A122 decision 8), dotNetRDF returns an unusable term for the function (TSD-82), no form of the query avoids it, and 77 conformance rows rest on it. `compile --caller-graph-names` already has the caller pass the name as `$g`. With guards on, the guard still tests `$g` against the same rule, so the function is still evaluated | (a) nothing changes. A store without a working `ENCODE_FOR_URI` is not one the named-graph families run on with computed names, and the 77 rows stay expected failures that say so. (b) the conformance run on dotNetRDF compiles with caller graph names and guards off, which the compiler has today. It changes tests alone, frees only the rows whose test can run that way, and tests no guard on that engine. (c) a capability the store's specification declares, under which `compile` requires caller graph names and the guard's test of `$g` is replaced by one that needs no encoding, such as a prefix and suffix test. A caller could then name another root's graph inside the same family, which the equality test refuses today, so the write's isolation rests on the caller. (d) the encoding written out as nested `REPLACE` calls. It has no bounded form for every character, and is not proposed | Answered 2026-12-05, (a). The generator does not change. An application that runs on dotNetRDF handles the function on its own side with a shim, and the fault is reported upstream. The question reopens if that shim proves unworkable. (c) would be a change to ADR-A122 decision 8 and to the capability record, in its own slice | the maintainer |
| **MSA-Q39** | Does the IR gain `MINUS`, for the payload check's test of reachability? Added on 2026-12-04 with slice MSA-F18. The check tests each subject with `FILTER NOT EXISTS` over the owned path, and dotNetRDF returns no subject where the path has three steps and ends in an optional one (TSD-90). ADR-A123 closes the IR's fragment, which holds no `MINUS`, and `templatecheck` reads the algebra of what the IR renders. Probe MSC5-29 runs four paths. `MINUS` inside the block or after it agrees on four engines for `(a\|b\|c)*`, `a/b/c?` and `a/b/c*`. For `a?/b?/c?` dotNetRDF still returns no subject, under `MINUS` and under an `OPTIONAL` with `!BOUND` alike | (a) a `Minus` element, by an addendum to ADR-A123, with its type rules and its place in `templatecheck`, used by the payload check alone. (b) `OPTIONAL` with a filter and `!BOUND`, which needs no new element, gives the same rows as `MINUS` on every engine and path probed, and is the form the query-writing rules advise against (rule R4). (c) the form stays, and the one row stays | Answered 2026-12-05, (c). One row rests on it, `MINUS` would be a new element of a closed IR, and `a?/b?/c?` still departs under it | the maintainer |
| **MSA-Q40** | Does the gap scan count in a sub-select? Added on 2026-12-04 with slice MSA-F18. The form of today is the accepted pattern PAT-13 of the patterns guide, and `test_gap_scan_is_row_driven_with_low_water_mark` holds the generated text to it. dotNetRDF reports no gap with it (TSD-88, TSD-83). The form that counts in a sub-select, names the low-water mark by its `COALESCE` in the receipts' filter and tests `COALESCE(?c, 0)` outside gives the same rows on four engines (probe MSC5-28). Tried in the generator and set aside, it freed the three rows the plan names, it cost the same as the form of today on Oxigraph 0.5.13 (3,221 ms against 3,301 ms for 1,000 targets of 10 receipts) and on Jena (17,406 ms against 17,620 ms), and it changed the compiled profile, where the column `n` became `dal:TermColumn` from `dal:CountColumn` in all 14 expected profiles and in the caller library's fixtures | (a) the new form, with the contract's rule for a column widened so that a variable bound from a sub-select's `COUNT` stays a `dal:CountColumn`, so the compiled profile does not change. PAT-13 and the test that holds the text to it change. (b) the new form, and `n` becomes a `dal:TermColumn`, a change to the compiled profile of every family. (c) the form stays, and the three rows stay | Answered 2026-12-05, (a), on the condition that `n` stays a `dal:CountColumn`. PAT-13 and the test that holds the text to it change | the maintainer |
| **MSA-Q41** | Do the store-reading guards of a generated operation go into a group of their own with the version row's block? Added on 2026-12-05 with slice MSA-F18. Form A (MSA-Q35) moved the tombstone test out of the version row's `GRAPH` block to the top of the `WHERE`, where the idempotency test already stood. In the rows replace the union that carries the payload is in that same group, with about three solutions for each triple replaced, and on Oxigraph 0.5.13 the rows replace is 3 to 5 per cent slower for it at 100 to 10,000 triples, for both families, with two copies of one text within 1.2 per cent (TSD-93). Form C adds nothing measurable. A text with the version row's block and both tests in one group before the union, made by hand and not by the generator, gave the right result on Oxigraph and took 2.7 to 3.5 per cent less than the text before the slice. That form is not probed on rdflib, Jena or dotNetRDF, where TSD-81 is about what a group at the top of a `WHERE` gives | (a) form A stays as built and the rows replace costs 3 to 5 per cent more on Oxigraph. (b) the group of its own, as a further form of MSA-F18 before its merge, with a probe on four engines, the equivalence argued as for form A, and builder versions and goldens moved again. (c) the same form as a slice of its own after the merge, with (a) until then | (b), a leaning of 2026-12-05, if the probe shows four engines read it alike, since the brief holds a form that costs more on Oxigraph back from a merge and the candidate is faster than the text before the slice. Otherwise (a), since no other form passes TSD-81 | the maintainer |
| **MSA-Q14** | What are the unit's name and slice prefix? | `multi-store-architecture` and MSA, or the maintainer's choice | none | the maintainer |

## 8. What this changes elsewhere

| Text | Effect |
|---|---|
| ADR-A75 and PRI-51 | the Core tier restated as the logical port (D3). Both are Proposed |
| ADR-A48 | two rows added and the catalogue made a declaration (D6). Proposed |
| ADR-A74 | its consequence that LATTICE provides no mapping for a non-default authority is reversed by MSA-Q5 |
| ADR-A30 | "RDF remains semantic source of truth" narrows to meaning, since records may be held elsewhere. Accepted, so by addendum |
| ADR-A16 and the Surface README §4 | the synchronisation contract they name gains a definition, the crossing declaration |
| ADR-A-FM4 decision 1 | relational work was out of Track H's scope. This epic owns it, and adopts FMH-5 (D5) and the laws of FMH-6 that §4.6 names |
| PRI-47 and PDD-19 | an interpreter exported from a proof and used as a test oracle and a test store is within PRI-47 as it stands. Its use as a deployment's in-memory store waits on PDD-19 |
| `evaluator-implementation` plan | the pure core and its codec are its subject. This epic takes the interface and follows the order of §4.14 |
| `spikes/formal-prover/rocq` and its mise tasks | brought back into use by MSA-I5 |
| ADR-A79 decision 6 and ADR-A123 decision 4 | the store port and a contract that is the source of every lowering, where today it is derived from one |
| `AGENTS.md`, the platform guardrails | the lines for PRI-51 and PRI-52 still speak of the RDF store and of rebuilding from the graph |
| multi-store runtime sketch | MS-Q5 restated (D1), MS-Q7 narrowed if MSA-Q4 is answered (b) |
| projection maintenance sketch and plan | PM-Q5 reversed (D2) |
| the LPG and relational notes | LPG-Q2, LPG-Q3, LPG-Q4 and RS-D4, RS-D5 are taken up by MSA-Q5 to MSA-Q8 |
| `tools/persistence` | selection splits in two, the contract becomes an input, and the builders become the SPARQL lowering |
| `platform/semantic-dataset-spi` | grows into, or is replaced by, the port |

## 9. Not in this sketch

A unified SPARQL view over several stores, which the distributed-queries note treats and which a read-only virtual layer can serve later. A custom engine. Federation across tenants. Any domain's worked example beyond the ledger and a state machine.
