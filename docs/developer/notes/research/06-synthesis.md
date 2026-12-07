<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Messaging and composition for LATTICE's .NET runtime, a synthesis of notes 01 to 05

2026-12-07

This is a research note. It decides nothing.

It sets the candidates of notes 02 to 05 against the maintainer's goals and constraints and against the requirements of note 01. The goals are de-coupled runtime components that can be mixed and matched, a micro-services style or a de-coupled backend messaging topology as in the studio, and, as a nice to have, an easy target for code generation that fits the TLA+-based approach to multi-store deployments modelled for consistency. The constraints are a non-commercial licence available, minimal advisory and supply-chain risk, and RabbitMQ and Azure messaging, ideally AWS too. The decision that a sister application is one ASP.NET application stands. This research is for LATTICE's platform layer later.

Every factual statement points to the note and section it rests on. A statement marked **hypothesis** is our inference. One contradiction was resolved by a fresh fetch, said where it occurs (section 7).

## 1. Summary

No library we read speaks the part of the studio's wire that carries its safety. None consumes a RabbitMQ super stream as a member of a single active consumer group with offsets the application stores (note 03, section 15, note 04, section 8, note 05, section 1.5). None keeps its outbox and inbox in an RDF store in the same request as the change (note 04, section 6, note 05, section 1.12). Each puts an envelope of its own on the wire unless a custom serialiser or mapper replaces it, and none was found to produce CloudEvents in the AMQP binary binding (note 03, section 9, note 04, section 2.3, note 05, section 1.8).

On licence, MassTransit 9 fails, NServiceBus passes only if RPL-1.5 is accepted, and MassTransit 8 passes on a line its vendor stops supporting on 2026-12-31 (note 04, section 10). Rebus, Wolverine, Brighter, CAP, Dapr and SlimMessageBus pass under MIT or Apache-2.0 (note 03, section 2, note 05, section 2.1). Rebus, Wolverine and SlimMessageBus rest on one dominant maintainer (note 03, section 2, note 05, sections 1.2, 2.5). The default .NET container is the contract every messaging library expects (note 02, section 8).

The routes in section 6 differ mainly in how much of the messaging layer we would write and own. A spike of the writes path and of one commodity path would show that cost.

## 2. The constraint screen

Marks are **pass**, **fail**, **cond.** (conditional, the condition stated) and **nv** (not verified). "Own" means the library's own packages, "pulled in" its dependency closure. For signing, pass means an author signature, cond. means NuGet's repository signature only.

| Candidate | Licence, non-commercial available | Maintainers, bus factor | Advisories, own and pulled in | Package signing | RabbitMQ | Streams, super streams | Azure Service Bus | AWS SQS, SNS |
|---|---|---|---|---|---|---|---|---|
| Rebus 8.11 | **pass**, MIT, no change announced (note 03, section 2) | **cond.**, one maintainer and one NuGet owner, released from a workstation, a fork possible under MIT (note 03, sections 2, 11, 16) | own **pass**, none ever. Pulled in **cond.**, old floors in integration packages resolve to versions with advisories unless pinned (note 03, section 10) | **cond.** (note 03, section 11) | **pass**, fixed topology, always requeues on nack (note 03, section 4) | **fail** (note 03, section 4) | **pass**, no session consumer (note 03, section 5) | SQS **pass**, SNS **cond.** on a third-party package (note 03, section 7) |
| MassTransit 8.5 | **cond.**, Apache-2.0, vendor support ends 2026-12-31, forks with no release of their own (note 04, sections 1.1, 10) | **cond.**, one NuGet account and one dominant committer, one company (note 04, section 2.6) | own **pass**, pulled in **pass** at required versions (note 04, section 4). Usage telemetry on by default (note 04, section 2.6) | **cond.** (note 04, section 5) | **pass**, topology by convention from type names (note 04, section 2.1) | **fail** on 8.x (note 04, section 2.1) | **pass** (note 04, section 2.1) | **pass**, SQS and SNS (note 04, section 2.1) |
| MassTransit 9.3 | **fail**, commercial, a 100% discount for organisations under USD 1 million revenue on application, no redistribution by LATTICE, key on every machine (note 04, sections 1.1, 10) | **cond.**, one company, source not public (note 04, sections 1.1, 2.6) | own **pass** in OSV (note 04, section 4), source **nv** | **cond.** (note 04, section 5) | **pass** (note 04, section 2.1) | **cond.**, single stream with single active consumer in a prerelease package, no super stream (note 04, sections 2.1, 8) | **pass** | **pass** |
| NServiceBus 10.2 | **cond.**, RPL-1.5, reciprocal and reaching internal deployment, or a commercial licence free only in the Community tier (3 endpoints, 10,000 messages a day) or under USD 1 million financials on application (note 04, sections 1.2, 10) | **pass**, 28 authors in a year, a vendor with a published support policy (note 04, sections 3, 3.6) | own **pass** on current versions, five vendor advisories on older or platform products (note 04, section 4) | **pass**, author-signed (note 04, section 5) | **pass**, topology by convention (note 04, section 3.1) | **fail** (note 04, section 8) | **pass** (note 04, section 3.1) | **pass**, SQS and SNS (note 04, section 3.1) |
| Wolverine 6.67 | **pass**, MIT, no commercial-only package, no change announced, warning signs of drift present (note 05, sections 1.2, 3) | **cond.**, 86% of a year's commits by the lead maintainer, one NuGet owner, one company (note 05, section 1.2) | own **pass**. Pulled in **cond.**, the Marten sibling had two critical advisories in 2026, other resolved versions above fixes (note 05, section 1.10) | **cond.**, trusted publishing from CI (note 05, sections 1.2, 1.11) | **pass**, explicit topology, confirms off by default as of July 2026 (note 05, section 1.5) | **fail**, stream queues declarable, no offset consumer (note 05, section 1.5) | **pass** (note 05, section 1.5) | **pass**, SNS to SQS subscriptions only (note 05, section 1.5) |
| Brighter 10.8 | **pass**, MIT, contributors sign a CLA (note 05, sections 2.1, 2.2) | **pass**, 37 committers, four code owners (note 05, section 2.1) | own **pass**, pulled in **nv** (note 05, section 2.1) | **nv** | **pass** (note 05, section 2.2) | **fail** (note 05, section 2.2) | **pass** | **pass**, SQS and SNS (note 05, section 2.2) |
| CAP 10.1 | **pass**, MIT (note 05, section 2.3) | **cond.**, 34 commits by 15 people in a year (note 05, section 2.3) | own **pass**, pulled in **nv** (note 05, section 2.1) | **nv** | **pass** (note 05, section 2.3) | **fail** (note 05, opening summary) | **pass** | SQS **pass**, SNS **nv** (note 05, section 2.1) |
| Dapr SDK 1.19 and runtime | **pass**, Apache-2.0, CNCF graduated (note 05, section 2.4) | **pass**, foundation-governed (note 05, section 2.4) | SDK **pass**, runtime **cond.**, several high advisories in 2026 (note 05, section 2.4) | **nv** | **pass**, stable component (note 05, section 2.4) | **nv**, whether components express super streams (note 05, section 5) | **pass**, stable (note 05, section 2.4) | **pass**, stable (note 05, section 2.4) |
| SlimMessageBus 3.6 | **pass**, Apache-2.0 (note 05, section 2.1) | **cond.**, 58 of 62 commits by its author (note 05, section 2.5) | own **pass**, pulled in **nv** | **nv** | **pass** (note 05, section 2.5) | **fail** (note 05, opening summary) | **pass** | **pass**, SQS and SNS (note 05, section 2.5) |
| A thin layer of our own over the brokers' clients | **pass**, RabbitMQ.Client `Apache-2.0 OR MPL-2.0`, stream client `Apache-2.0 AND MPL-2.0`, Azure MIT, AWS Apache-2.0, CloudEvents SDK Apache-2.0 (note 05, section 2.6) | clients **pass**, broker vendors. The layer is ours (note 05, section 2.6) | **pass**, none on the clients, AWSSDK.Core low (note 05, section 2.6) | **cond.**, Azure.Messaging.ServiceBus author-signed, others repository only (note 05, sections 1.11, 2.6) | **pass** | **pass** by documentation (note 05, section 2.6), **cond.** on the probes note 01 names (note 01, section 4) | **pass** | **pass** |

The others, in one line. Silverback has no Azure or AWS transport, EasyNetQ is RabbitMQ only, OpenSleigh is little used, Foundatio is a toolbox without outbox or sagas, KafkaFlow is Kafka only, Azure Functions and Durable Task tie the host to Azure, Temporal replaces the broker topology, DBOS has no official .NET SDK, .NET Aspire is wiring and not a bus, the AWS Message Processing Framework is AWS only, MediatR 13 moved to RPL-1.5 or a commercial licence, and actor frameworks were not assessed (note 05, sections 2.5, 2.7).

## 3. The fit to LATTICE's requirements

The columns are the candidates that pass or conditionally pass the licence screen. MassTransit 9 is left out, and MassTransit 8 and NServiceBus stay with their conditions. "Ours" means the thin layer, where every row is work we write, and a dash means the notes do not assess it.

| Requirements (note 01, section 6) | Rebus | MassTransit 8 | NServiceBus | Wolverine | Brighter, CAP, SlimMessageBus | Dapr | Ours |
|---|---|---|---|---|---|---|---|
| 1, 4, 5. AMQP 0-9-1 features, server-named exclusive queues, coexisting on one broker | partly, always nacks with requeue to its own `error` queue, queues named by endpoint (note 03, section 15) | durable queues, topic and direct exchanges opt-in, confirms, prefetch (note 04, section 8) | its own topologies (note 04, section 8) | explicit topology, native dead-letter exchanges (note 05, section 1.5) | RabbitMQ supported, details – | topology in components (note 05, section 2.4) | yes, a declarer per broker (note 05, section 2.6) |
| 2. Super stream, single active consumer, application-stored offsets | no | no (note 04, section 8) | no (note 04, section 8) | no (note 05, section 1.5) | no (note 05, opening summary) | nv (note 05, section 5) | the stream client (note 05, section 2.6), subject to probes (note 01, section 4) |
| 3. Direct reply-to, including through a stream | no, **hypothesis** (note 03, section 15) | request client option (note 04, section 8) | not found (note 04, section 8) | not found (note 05, section 1.5) | – | – | written by us |
| 6, 7. Azure, AWS | see section 2 | see section 2 | see section 2 | see section 2 | see section 2 | see section 2 | see section 2 |
| 8, 10, 11, 13. At-least-once with store guards, redelivery per message kind, retries as configuration, long handlers | partly, second-level retry, failures counted per process (note 03, sections 1, 15) | in-process retry and broker redelivery separate (note 04, section 2.1) | immediate and delayed retries, custom policy (note 04, section 3.1) | per-exception rules, circuit breaker (note 05, section 1.5) | – | at least once (note 05, section 2.4) | a policy runner (note 05, section 2.6) |
| 9, 12. Per-key order by a partition we choose, batches with one acknowledgement | no partitioned consumer, no batched consumption (note 03, sections 4, 15) | sessions on Service Bus, partitions on Kafka riders (note 04, section 2.1) | sessions on Service Bus (note 04, section 3.1) | partitioned sequential processing by group id (note 05, section 1.5) | – | – | written by us |
| 14, 15, 16. Outbox and inbox in the authoritative store, ordered relay, idempotency by command id and digest | own table in SQL Server or PostgreSQL, no inbox (note 03, section 8) | own tables in EF Core or MongoDB (note 04, sections 2.2, 6) | persister tables (note 04, sections 3.2, 6) | own tables, an RDF `IMessageStore` would be ours to write (note 05, section 1.12) | own stores, none RDF (note 05, sections 2.2, 2.3, 2.1) | only for state written through Dapr (note 05, section 2.4) | yes, the record shape exists in Java (note 05, section 2.6, note 01, section 1.1) |
| 17, 18, 19. Named saga with compensation, detector and reaper, state where we place it, time as input | class over mutable data, clock replaceable (note 03, sections 8, 13, 14) | declared state machine DSL with graph export (note 04, sections 2.2, 6) | data, not a state machine, virtual time in tests (note 04, sections 3.2, 3.4) | class by convention, `Compensate` from 7.0, `TimeProvider` from 7.0 but `LastModified` from the clock (note 05, sections 1.6, 1.12) | none, a small workflow package in Brighter (note 05, sections 2.2, 2.3, 2.5) | Dapr Workflow (note 05, section 2.4) | a runner we write (note 05, section 2.6) |
| 20, 21. Raw bodies of any media type, CloudEvents in the AMQP binary binding | custom serialiser needed (note 03, sections 9, 15) | custom serialiser, **hypothesis** (note 04, section 2.3) | `message-id` and a type header required (note 04, section 3.3) | custom envelope mapper, CloudEvents structured mode only (note 05, section 1.8) | Brighter has CloudEvents types, mode – (note 05, section 2.2) | CloudEvents envelope by default, can be turned off (note 05, section 2.4) | CloudEvents SDK with an AMQP binding (note 05, section 2.6) |
| 22, 23. Generated wire types, one broker with Java and Python | Python imitates `rbs2-*` headers, **hypothesis** (note 03, section 9) | envelope or raw JSON (note 04, section 8) | headers set by the sender (note 04, section 3.3) | `DefaultIncomingMessage<T>` or a mapper (note 05, section 1.8) | – | Python uses the same sidecar (note 05, section 2.4) | one generator for three languages (note 05, section 2.6) |
| 24, 25, 26. One composition root, our settings provider, explicit registration | `AddRebusHandler<T>`, function handlers (note 03, section 12) | `AddConsumer<T>`, endpoints by convention (note 04, section 2.4) | source-generated or manual since 10.2 (note 04, section 3.4) | discovery can be switched off, plain registrations rewarded (note 05, sections 1.7, 1.12) | Brighter registers explicitly or by scan (note 05, section 2.2) | – | yes |
| 27, 28. Tests without a broker, injectable clock and id source, trace-driven | in-memory transport, `FakeRebusTime`, id source nv (note 03, sections 13, 15) | in-memory harness with timeouts (note 04, section 2.5) | recording context, `TestableSaga` with virtual time (note 04, section 3.4) | tracked sessions, stubbed transports (note 05, section 1.9) | – | – | a harness we write (note 05, section 2.6) |
| 29. Correlation and metrics | trace in `rbs-ot-*` headers, not `traceparent` (note 03, section 9) | OpenTelemetry (note 04, section 2.5) | OpenTelemetry by default (note 04, section 3.4) | built in (note 05, section 1.9) | SlimMessageBus not yet (note 05, section 2.5) | – | written by us |
| 30, 31. `net10.0`, AOT not required | `net10.0`, no AOT (note 03, section 13) | `net10.0`, `Reflection.Emit` (note 04, sections 1.1, 2.5) | requires .NET 10, AOT on `master` (note 04, sections 3, 3.4) | `net10.0`, AOT in progress (note 05, section 1.4) | – | – | ours to decide |

Note 04 found no library that documents an injectable message id source (note 04, section 6), and note 03 did not verify one for Rebus (note 03, section 15).

### 3.1 The requirements no library meets

- **Requirement 2, the super stream.** No bus consumes a super stream as a single active consumer with offsets the application stores after a batch (note 05, section 6, question 3). This is the writes path, where safety comes from the guard in each store and the offset stored as applied (note 01, sections 2.4, 5.2). Whatever is chosen, the .NET writer stays on `RabbitMQ.Stream.Client`, and the plan already lists resuming from a stored offset, the group and credit as questions for a probe (note 01, section 4).
- **Requirement 3 through a stream, and requirement 12.** Direct reply-to for a command that travelled through a stream, and batches of up to 64 commands with one offset, belong to the same path (note 01, section 2.3) and stay with it.
- **Requirements 20 and 21, raw bodies and CloudEvents in the binary binding.** Every library writes its own headers and type name, and each would need a custom serialiser or mapper to send a job IRI as `text/plain`, a command as N-Quads, or a frame as a binary-mode CloudEvent (note 03, section 9, note 04, sections 2.3, 3.3, note 05, section 1.8). **Hypothesis.** Where the custom serialiser is most of what the library does for a message kind, the library adds little for that kind.
- **Requirements 14 and 16, outbox and inbox in the authoritative store.** Every library keeps them in tables of its own, in relational, document or key-value stores (note 04, section 6, note 05, sections 1.12, 2.3). In an RDF store that is the dual write ADR-A48's catalogue forbids, unless the maintainer allows a library store declared as coordination state under PRI-52 (note 01, sections 3, 6, question 4).

**What this means, as a hypothesis.** The studio's messaging splits in three. The writes path (super stream, receipts, direct reply-to, batches) stays on the raw stream client. The events exchange (binary CloudEvents, server-named queues per instance) and the job and run queues (plain bodies, per-kind redelivery, runs at most once) could be carried by a library only through custom serialisers and per-kind policies, so they sit at the margin. New .NET-to-.NET messaging, Azure and AWS transports, and sagas between new services are where a library could carry most of the work, and only if its outbox may live outside the authoritative store or is written for it.

## 4. Dependency injection

Note 02 found that `Microsoft.Extensions.DependencyInjection` is the contract every messaging library assumes. NServiceBus and MassTransit dropped their own container adapters, Wolverine moved from Lamar to the contract and is tested only against the default provider, and Rebus alone keeps adapters for other containers and a container-free mode (note 02, sections 3.6, 5.2). Several containers have stopped moving, and two stale adapters pull in transitive dependencies with known advisories (note 02, sections 3.1, 3.2). Microsoft has said it will not build a source-generated container, so compile-time composition comes from third parties or our own generator, and source generators do not run on F# (note 02, sections 2.2, 3.5).

For messaging this means the container is fixed by the library more than the reverse (note 02, section 3.6). Wolverine fails at start-up on registrations its code generator cannot see through (note 02, section 3.6, note 05, section 1.7), which rewards one explicit composition root. Note 02's combination A, the default container with one explicit registration module per component and no scanning, is compatible with every candidate here (note 02, section 9). A generated route can emit those modules or the root itself (note 02, section 6.1). Note 02 recommends a spike of one component in combinations A, C and D (note 02, section 10).

## 5. Code generation and the TLA+-based approach

### 5.1 What is planned to be generated

Note 01 records the generation that is planned (note 01, sections 4, 5.4):

- constants, tables, topology, the frame type and validator, the command codec and settings for Java, Python and C#, from contract files (DN-4a, DN-4b)
- the studio's broker topology from one logical declaration, through the MSA-I12 emitter, whose JSON is byte-identical to the hand copies
- SPARQL, SQL and possibly GQL from a neutral IR, and an in-memory realisation exported from Isabelle
- declarations a provisioner applies, never the compiler (decision D1)
- test cases from the write and run protocol models (DN-11, DN-12)

Nothing plans to generate handlers, sagas or consumer code from the TLA+ models. The models are design-time evidence, and the code that runs is hand-written around generated operations (note 01, section 5.4). Generating handlers or sagas would therefore be a new step, not one the plan already takes.

### 5.2 How each route fares

The criteria are the hypotheses of note 01, section 5.5.

| Route | Explicit topology a generator emits | Handlers without run-time discovery | Saga as a state machine | Outbox matches a modelled atomic step | Tests without a broker |
|---|---|---|---|---|---|
| Rebus | declaration can be switched off on RabbitMQ and Service Bus, but the layout is the transport's convention (note 03, section 14) | yes, explicit registration, dispatch by reflection (note 03, section 14) | no, a handler class over data, one TLA+ action per invocation (note 03, section 14) | yes for SQL Server or PostgreSQL with Rebus's connection, not for RDF (note 03, section 14) | yes, threads not controlled (note 03, section 14) |
| MassTransit 8 | explicit per type, but polymorphic publish creates objects per base type, so a model must carry the type hierarchy (note 04, section 6) | `AddConsumer<T>`, endpoints by convention (note 04, section 6) | yes, a declared DSL with graph export, behaviour bodies arbitrary (note 04, section 6) | two actions, in library tables (note 04, section 6) | an asynchronous harness with timeouts (note 04, section 6) |
| NServiceBus | commands routed explicitly as a table, names from types (note 04, section 6) | yes since 10.2, the closest fit to a generated root, **hypothesis** (note 04, section 6) | no, a field to switch on (note 04, section 6) | two actions, in persister tables (note 04, section 6) | handler tests with a recording context, virtual time (note 04, section 6) |
| Wolverine | yes, declared in code from a descriptor, and `capabilities` exports the resolved configuration for a drift test (note 05, section 1.12) | yes, but its own generated adapter carries defaults that change at majors (note 05, section 1.12) | no, a generator could emit an enumeration and switch (note 05, section 1.12) | one action plus a relay when state and envelopes share a database, not for RDF (note 05, section 1.12) | tracked sessions (note 05, section 1.9) |
| Dapr | topology in components, **hypothesis** on how far they express ours (note 05, section 2.4) | – | Dapr Workflow (note 05, section 2.4) | only for Dapr state (note 05, section 2.4) | – |
| Our own generated layer | all declarations from the topology JSON or AsyncAPI, the same file for Java and Python (note 05, section 2.6) | yes, one binding per message kind (note 05, section 2.6) | yes, states, transitions and compensations from the specification (note 05, section 2.6) | yes, the record written in the same request as the change and a relay per stream, matching models X3 and the outbox row (note 05, section 2.6, note 01, section 5.2) | yes, cases from model traces (note 05, section 2.6) |

### 5.3 The cost of generating our own thin layer

We treat this as a first-class route. What we would write or generate, and then maintain, is the list below (note 05, section 2.6, note 01, sections 3 and 6).

- **Retries and back-off**, a policy runner with policies per message kind from deployment configuration (requirement 11).
- **Dead letters**, routing to a dead-letter exchange on RabbitMQ, the dead-letter sub-queue on Service Bus and redrive on SQS.
- **Outbox relay**, per stream in sequence order, tolerating republication after a restart (model X3).
- **Idempotent consumers**, a receipt keyed by command id and digest, written with the effect.
- **Sagas with compensation**, a state machine runner with persisted state and time as input, plus the **detector and reaper** ADR-A48 requires for every saga, each with its own alarm.
- **Topology declaration on three brokers**, exchanges, queues, bindings and streams on RabbitMQ, entities and rules on Service Bus, queues and redrive policies on SQS.
- **Consumers and publishers**, confirms, prefetch or credit, heartbeats for long work, connection recovery.
- **Scheduling**, TTL and dead letters or a store-backed scheduler on RabbitMQ, native on Service Bus, `DelaySeconds` up to 15 minutes on SQS.
- **A test harness**, an in-memory transport, a clock and an id source.

Note 05 judges the hand-written core at thousands of lines per broker, as a hypothesis not measured (note 05, section 2.6). The part that does not shrink is ownership of redelivery, confirm handling, connection recovery and the outbox relay, which the RabbitMQ client itself was still fixing in 7.3.0 (note 05, section 2.6). Some of it exists in Java. `CloudEvent` and `RabbitMqEventPublisher` run in every studio process, the transactional outbox and relay exist only in memory for a test, the writer carries the multi-store plan's fixes through its finding F19, and the topology emitter is a spike (note 01, sections 1.1, 5.3). **Hypothesis.** A .NET layer would port this shape rather than design it, and the generator that emits it could also emit the Python and Java counterparts, which no library offers.

## 6. The routes worth considering

Unordered. Each is a position, not a library.

### Route A. A generated thin layer over the brokers' clients, with CloudEvents and a contract file, and no bus library

- **Against the goals.** Components meet only at the contract file and the broker, so a Java, Python or .NET component of one role can replace another, as the mixed topologies of the plan require (note 01, section 4). It suits a micro-services or a backend topology equally, since the topology is ours. It is the route whose generated code matches the model most directly (section 5.2).
- **Against the constraints.** Licences are the broker vendors' only (note 05, section 2.6). It covers RabbitMQ including streams, Service Bus and SQS and SNS. The advisory surface is the clients'.
- **Cost.** Everything in section 5.3, for three brokers, in .NET and in the generator.
- **Risks.** Correctness of redelivery, confirms and recovery is ours (note 05, section 4). A small team carries the maintenance a library's community would. No licence drift.
- **What would have to be true.** The commodity paths need little that a library offers beyond what the writes path already forces us to write, and the generator can emit .NET, Java and Python from one declaration, as MSA-I12 does for JSON (note 01, section 5.4).
- **Experiment.** Generate a .NET publisher and consumer for the job queue and the events exchange from `amqp-topology.json`, run them in the `mixed-writers` topology beside the Java components, and count the lines written by hand and generated.

### Route B. A bus library for the commodity paths, with the raw stream client for the writes path

- **Against the goals.** A library carries new .NET services, Azure and AWS, sagas and retries, while the writes path keeps its wire. Mixing is possible on the commodity paths only where the library's envelope is replaced or Java and Python imitate it (section 3).
- **Against the constraints.** Depends on the library. Rebus, Wolverine and Brighter pass the licence screen. MassTransit 8 passes only with an unsupported line (section 2).
- **Cost.** A custom serialiser or envelope mapper per library for plain bodies and binary CloudEvents (note 03, section 9, note 05, section 1.8), a second topology owner unless the library's declaration is switched off and the emitter writes its configuration (note 03, question 5, note 04, question 6), and the raw stream code of route A for writes.
- **Risks.** Licence drift and bus factor (note 05, section 3), outbox in the library's tables (section 3.1), two code paths for one kind of guarantee, and library defaults that change at majors (note 05, section 1.12).
- **What would have to be true.** The maintainer accepts a library outbox as coordination state, or the commodity paths need no outbox. The library's convention can be reduced to declarations our emitter writes.
- **Experiment.** Run one job queue through Rebus and through Wolverine with topology declaration switched off, plain `text/plain` bodies and a Python pika peer, and measure the custom code each needs.

### Route C. A sidecar for neutrality across languages, with the stream path raw

- **Against the goals.** Python and .NET talk to the same sidecar, so components are de-coupled from the broker as well as from each other (note 05, section 2.4). Mixing across languages is the point of this route.
- **Against the constraints.** Apache-2.0 under a foundation, stable components for RabbitMQ, Service Bus and SNS and SQS (note 05, section 2.4). The runtime had high advisories in 2026 (note 05, section 2.4).
- **Cost.** A process per component to run and secure, and topology expressed in component metadata rather than our descriptor (note 05, section 2.4). The writes path stays raw, since super stream support is not verified (note 05, section 5).
- **Risks.** The outbox covers only state written through Dapr, not our stores (note 05, section 2.4). A sidecar changes the deployment model for every role profile (note 01, section 1.2), **hypothesis**.
- **What would have to be true.** The studio's topology, its dead-letter targets and its binary CloudEvents can be expressed in components, and a sidecar per process is acceptable (note 05, question 2).
- **Experiment.** Express `amqp-topology.json` as Dapr components for the job queue and the events exchange and compare what reaches the broker with the emitted descriptor.

### Route D. A bus library behind an abstraction of our own, so that it can be replaced

- **Against the goals.** Handlers are pure functions over our ports, as DN-5a already shapes the writer, and the library is an adapter (note 01, section 4, note 05, section 3). Replacing it touches adapters, not handlers (note 05, section 3).
- **Against the constraints.** Licence drift is bounded to the adapter, **hypothesis** (note 05, section 3).
- **Cost.** The abstraction, an adapter per library, and the parts of section 5.3 the abstraction exposes that the library does not cover. The abstraction tends to the features all adapters share, the effect note 02 calls the lowest common denominator (note 02, section 5.2).
- **Risks.** Two layers to maintain, and the library's semantics leak through the abstraction where retries, ordering and outbox timing differ (note 02, section 5.3 for the parallel case of containers, **hypothesis** for messaging).
- **What would have to be true.** The port can be narrow enough to implement on two libraries and on the raw client without losing a guarantee a model names.
- **Experiment.** Define the port from the job and event message kinds, implement it on one library and on the raw client, and run one generated ordering test against both (ADR-A59's single ordering suite, note 01, section 3).

### Our reading

The evidence weighs against any route that expects a library to carry the writes path, since none consumes a super stream with stored offsets (section 3.1). It weighs against MassTransit 9 under the stated constraint, and against NServiceBus unless RPL-1.5 is accepted, on licence (note 04, section 10). It weighs, more weakly, against making a single-maintainer library the centre of route B or D, given the drift pattern note 05 records (note 05, section 3). That is our reading, not a decision. The choice between routes A, B, C and D turns on questions 1, 3 and 21 below and on the experiments.

## 7. Contradictions and corrections between the notes

1. **Azure.Identity, CVE-2024-35255.** Note 04 gives the fix as 1.11.4 (note 04, section 4), note 03 gives three records fixed by 1.11.4 (note 03, section 10), and note 05 gives 1.12.2 (note 05, section 1.10). We fetched OSV record GHSA-m5vv-6r4h-3vj9 on 2026-12-07 to resolve it. For the NuGet package `Azure.Identity` it gives fixed 1.11.4, and 1.12.2 is the fix for the Java package `com.azure:azure-identity` in the same record. Note 05's figure is the Java one. No conclusion changes, since the trees resolve 1.17.0 or 1.21.0.
2. **Lamar.** Note 02 records a search engine's attribution of a discontinuation notice that the README and repository page do not carry, so this is unresolved (note 02, section 3.2). Notes 02 and 05 agree that Lamar had one release in 2026 and that Wolverine left it at 3.0 (note 02, section 3.6, note 05, section 1.7).
3. **The MassTransit 9 discount.** Note 05 states a 100% discount for organisations under USD 1 million revenue (note 05, section 3). Note 04 quotes the vendor's FAQ that such organisations "may qualify", making it a discount granted on application (note 04, section 1.1). Note 04 is better sourced.
4. **MassTransit 8 end of support.** A tutorial says the vendor publishes no end date, and the vendor's FAQ says 2026-12-31 (note 04, section 1.1). Note 04 prefers the FAQ, and notes 02 and 05 agree that 8.x stays Apache-2.0 (note 02, section 3.6, note 05, section 3).
5. **MassTransit 9 as "source-available".** A comparison article says so, and the licence requires source to be treated as confidential (note 04, section 1.1). Unresolved.
6. **Marten CVE-2026-45288.** OSV gives the fix as 8.37.0 and NVD as 8.36.1 (note 05, section 1.10). A disagreement between sources within one note, unresolved.
7. **Hosts.** Note 02 could not reach learn.microsoft.com or the MassTransit and Particular sites (note 02, opening), while note 04 read `docs.particular.net` and `masstransit.massient.com`, and notes 03 and 05 cite pages on learn.microsoft.com (note 03, reference 31, note 05, reference 30). **Hypothesis.** Reachability differed between sessions. Note 02's MassTransit statements rest on a search summary, and note 04 read the announcement from the repository at a tag (note 04, section 1.1), so note 04 is better sourced on MassTransit.
8. **Author signatures.** Note 05 calls Azure.Messaging.ServiceBus the only package it checked with an author signature (note 05, section 2.6), while note 02 finds `Microsoft.Extensions.*` author-signed (note 02, section 2.1) and note 04 finds NServiceBus author-signed (note 04, section 5). The package sets differ, so this is a difference of scope, not of fact.
9. **The delayed-message plugin.** Note 05 says RabbitMQ has no maintained delay plugin, citing Wolverine's own gap document (note 05, section 2.6), while notes 03 and 04 describe Rebus and MassTransit using that plugin (note 03, section 4, note 04, section 2.1). Use is not maintenance, so these are compatible, but note 05's statement rests on a secondary source. Unresolved.
10. **MessagePack.** Note 03 counts fifteen records fixed in 2.5.303 and note 04 fifteen with a fix in 3.1.9 (note 03, section 10, note 04, section 4). These are the 2.x and 3.x lines, and consistent.

## 8. What is not verified

| What | Why | What would verify it |
|---|---|---|
| Bus factor beyond NuGet ownership, committer counts and publishing rights (note 02, section 3.2, note 03, section 17) | the GitHub API was unreachable (notes 02 to 05) | reading contributors and organisation membership from a session with GitHub access |
| Repository advisories for Rebus, MassTransit, NServiceBus and Wolverine (note 04, section 11, note 05, section 5) | the GitHub advisory API was unreachable, OSV used instead | the GitHub advisory pages for each repository |
| Licence statements on the Wolverine maintainer's blog, Wolverine's discussions (note 05, section 5) | rate-limited and unreachable | reading them, or asking the maintainer |
| Container documentation, .NET Foundation membership, F# authors' sites (note 02, opening and sections 3.1, 4.2) | hosts unreachable | reading them where reachable |
| MassTransit 9 source and behaviour at start without a key (note 04, section 11) | a private repository | a licensee's view, or a run of 9.3.0 without a key |
| MassTransit's current prices (note 04, section 1.1) | rendered behind a payment form | asking the vendor |
| The NServiceBus production licence and Community tier terms (note 04, section 11) | not published at a URL found | asking the vendor |
| Lamar's discontinuation (note 02, section 3.2) | sources disagree | the maintainer's statement |
| Advisory closure at resolved versions (note 02, section 1) | our resolver simplifies NuGet's | `dotnet list package --vulnerable --include-transitive` on a spike project per candidate |
| Severity of GHSA-gqfq-8749-hgcf, the fixed version of CVE-2026-45288 (note 04, section 11, note 05, section 5) | absent or disagreeing sources | the vendor advisory and the fixed release |
| Licences of AutoRegisterInject, BitFaster.Caching, Rebus.AwsSnsAndSqs, and Wolverine's `src/LICENSE.txt` reading "TODO" (note 02, section 3.1, note 04, section 11, note 03, section 17, note 05, section 5) | licence files not read or unclear | reading the files and per-file headers |
| Rebus behaviours, `x-ha-policy` on RabbitMQ 4, quorum queues under node loss, the outbox's malformed eager-send query, saga and outbox in one `TransactionScope`, Rebus.AzureTables under concurrent starts (note 03, section 17) | read from source, never run | a broker test with Testcontainers or the studio broker |
| Custom serialisers for N-Quads, TriG and binary CloudEvents in any library (note 04, section 11, note 05, section 1.8) | not exercised | the route B experiment |
| Python interoperability with any library's envelope (note 03, section 17) | not exercised | a pika peer in the route B experiment |
| Whether Dapr components express super streams, dead-letter targets and direct reply-to (note 05, section 5) | not exercised | the route C experiment |
| The .NET stream client's resume from a stored offset, single active consumer group and credit (note 01, section 4) | planned probe, not run | the probe the .NET plan names |
| AOT in a released NServiceBus and in Rebus on real transports (note 04, section 11, note 03, section 17) | not run | a trimmed publish of a spike |
| Performance of any option under comparable load (note 02, section 3.4, note 03, section 13, note 04, section 11, note 05, section 5) | no independent benchmark found | a benchmark under `benchmark/` on one workload |
| Brighter's workflow package and whether its CLA permits relicensing (note 05, section 5) | not read in depth | reading the CLA and the package |
| Whether NServiceBus sends telemetry (note 04, section 11), whether any MassTransit 8 release follows 8.5.12 (note 04, section 11) | not found | source reading and NuGet after 2026-12-31 |
| Container features marked "nv" (note 02, section 3.3) | reputation, not a source | each project's documentation |
| The Moq unlisting reason (note 05, section 5) | no primary source | the project's own statement |

## 9. Open questions for the maintainer

### About LATTICE's own architecture

1. Is the library for the studio's existing wire, mixed with Java and Python, or only for new .NET-only services? Requirements 2, 3, 20 and 23 hold only in the first case (note 01, question 1, note 03, question 1). (a) existing wire, (b) new services only, (c) both, with the existing wire on the raw clients.
2. Must the super stream, its single active consumer group and the application-computed partition stay, or may a .NET component use ADR-A59's PostgreSQL alternative or a library's partitioning (note 01, question 2)?
3. May outbox, inbox or saga state live in a store of the library's own, declared as coordination under PRI-52, or must all of it sit in the authoritative store (note 01, question 4, note 03, question 4, note 04, question 4, note 05, question 1)? (a) all in the authoritative store, (b) library stores allowed for message kinds that change no authoritative state, (c) library stores allowed generally.
4. Should ADR-A48, ADR-A59, ADR-A74 and ADR-A75, all Proposed, be settled before a library is chosen (note 01, question 5)?
5. Are runtime components selected per deployment, so composition can happen at build time, or per process start from configuration (note 02, question 1)?
6. Should lifetimes and scopes be stated in the model the generator reads, or in hand-written host code (note 02, question 2)?
7. Should the MSA-I12 emitter also emit C# registration, routing and naming conventions for a chosen library, and switch off the library's own declarations (note 01, question 7, note 03, question 5, note 04, question 6)?
8. Would we accept a library's generated adapter committed beside our generated code, or should only our generator emit code (note 05, question 4)?
9. Should the model name the message kinds that need sagas, so the cost of hand-written sagas can be estimated first (note 05, question 6)?
10. Is the .NET host and container part of DN-1's decision record, and is the default container acceptable (note 01, question 6)? Should cross-cutting concerns such as commit metadata use decorators or explicit wrappers (note 02, question 4), and how is a composition root with factories verified in CI (note 02, question 6)?
11. C# or F#, and is an all-F# service a goal, which would rule out source-generated containers (note 01, question 12, note 02, question 3)?
12. Is a tracing standard wanted across the three languages (note 01, question 9), and is AOT a goal for any component (note 01, question 10)?
13. Is a sidecar per process acceptable for LATTICE's deployments (note 05, question 2)?

### About licences

14. What does "a non-commercial licence available" mean for adopters who run LATTICE's .NET services commercially, given LATTICE's code is MPL-2.0 (note 01, question 8)?
15. Does RPL-1.5 count, given its reach into internal deployment (note 04, question 1)?
16. Is a licence each adopter must hold, with a revenue-based discount, acceptable for components LATTICE publishes (note 04, question 3)?
17. Would LATTICE maintain MassTransit 8, or follow a fork, after 2026-12-31 (note 04, question 2)?
18. How much weight does a dominant single maintainer carry, and would we pin, mirror or be ready to fork (note 03, question 3, note 05, question 5)?
19. Should LATTICE record a vulnerability and supply-chain policy for packages (note 01, question 11), and does usage telemetry on by default disqualify a library or only require switching off (note 04, question 5)?

### About the brokers

20. Which Azure service is meant, Service Bus or Event Hubs, and which AWS services, including SNS and whether a third-party package is acceptable for it (note 01, question 3, note 03, question 6)? Which RabbitMQ-specific features, super streams, single active consumer, direct reply-to and Web MQTT, need an equivalent there (note 01, question 3)?
21. Should the writes path use `RabbitMQ.Stream.Client` directly whatever is chosen for the rest (note 05, question 3, note 03, question 2)?
22. Is a library's envelope acceptable on a broker shared with Java and Python (note 03, question 1)?

### About the experiment to run next

23. Which experiment first? (a) the stream client probes and a .NET writer in the `mixed-writers` topology, needed by every route, (b) one commodity path on a library and on a generated thin layer (routes A and B), (c) the composition spike of note 02, section 10, (d) the advisory check on a spike project per candidate.
24. Which libraries, if any, take part in the commodity-path experiment (note 02, question 5)? Note 05 names Brighter and Dapr as the candidates with several maintainers that meet the licence and transport constraints (note 05, opening summary).

## 10. Index gaps

The knowledge index answered these questions weakly or not at all during the research (note 01, section 9, note 04, section 13), and again when we asked it while writing this note. Nothing was recorded in the index. Each line names the register entry that would have carried the answer.

| Question asked | What came back | Entry that would have carried it |
|---|---|---|
| messaging between runtime components, the studio's topology | below 0.74, ADR-A30 and others (note 01, section 9) | a mechanism entry for the topology contract `amqp-topology.json` and, once merged, the MSA-I12 emitter |
| outbox, saga and idempotent consumer | ADR-A48 and ADR-A59 did not rank (note 01, section 9) | a pattern entry linking ADR-A48's catalogue, ADR-A59's ordering classes and PAT-18 |
| outbox record in the authoritative store | ADR-A48 at 0.68, and CAP-73 states an Accepted transactional outbox | a corrected CAP-73, since note 01 found the outbox and relay only in memory for a test (note 01, section 1.1), **hypothesis** that CAP-73's claim overstates it |
| dependency injection and composition root | 0.70, no entry on the subject (note 01, section 9) | a question entry under DN-1 for the host and container (note 01, question 6) |
| supply-chain and vulnerability policy | no entry (note 01, sections 3, 9) | a standard, or a backlog entry until one is written |
| licence compatibility of a third-party package | no strong match (note 04, section 13) | a register column for a dependency's licence and an edge from requirement 32 of note 01 to a licence-policy entry (note 04, section 13) |
| a .NET messaging library, MassTransit, NServiceBus | under 0.69 (note 04, section 13) | a question entry in the `dotnet-services` sketch for the messaging library |
| CloudEvents envelopes and the binary binding | CAP-73 at 0.69 to 0.72 | a mechanism entry for the studio's CloudEvents binary binding on the events exchange |
| the write command's headers | no entry (note 01, section 9) | a contract entry, once a schema exists under DN-4a |
| the super stream and single active consumer | MEC-88 at 0.78 | answered well, no gap |
