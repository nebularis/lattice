<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Wolverine and the other .NET messaging options

2026-12-07

We read Wolverine's licence, source, documentation, packages and advisories, then the other .NET messaging options that the notes on Rebus, MassTransit, NServiceBus and dependency injection do not cover, and the route of generating our own thin layer over the brokers' client libraries. Wolverine is MIT licensed, has no commercial-only package, and is sold around through paid support, a closed monitoring console and paid AI skills by the company of its lead maintainer, who wrote about 86 % of the last year's commits. It covers RabbitMQ, Azure Service Bus and Amazon SQS and SNS with an explicit topology API, a transactional inbox and outbox, sagas and broad interop, and it generates its own handler adapters, which can be pre-generated and committed. It has no advisory of its own, but its storage sibling Marten had two critical SQL injection advisories in 2026. None of the libraries we read consumes a RabbitMQ super stream as a single active consumer, which LATTICE's writes path needs. Among the rest, Brighter and Dapr are the candidates that meet the licence and transport constraints with several maintainers, and the generate-our-own route is the one that fits a model-driven approach most directly, at the cost of writing and owning retries, dead letters, an outbox, idempotent consumers and sagas.

This is a research note. It decides nothing.

Statements cite numbered references. A statement marked **hypothesis** is our inference. Wolverine statements marked "7.0" come from the main branch at commit `202fa8014f1e` of 2026-12-07, which documents 7.0 release candidates, and not from a release [2]. The published documentation site still documents 6.x [4]. Nothing was built or run, and no code from a clone was executed. The requirements this note judges against are those of [42].

## 1. Wolverine

### 1.1 The Code Maze article and what has changed since

The article [1] was first written for an early version and updated on 2026-08-12, tested with .NET 10.0.10 and WolverineFx 6.36.0. It shows the mediator (`IMessageBus.InvokeAsync`, `InvokeAsync<T>`), handlers found by convention (a public `Handle` or `Consume` method on a class whose name ends in `Handler`), local queues with `PublishAllMessages().ToLocalQueue(...)`, and names RabbitMQ, Azure Service Bus, SQS and Kafka transports without configuring one. It says the runtime Roslyn compiler ships separately as `WolverineFx.RuntimeCompilation` from 6.x, and compares licences of Wolverine, MediatR and MassTransit.

Since then, as of 2026-12-07:

- WolverineFx moved from 6.36.0 through 6.67.1 (2026-12-06), and 7.0.0 reached release candidate 7 the same day [6].
- 7.0 targets `net10.0` and `net11.0` and drops `net9.0`, moves to new majors of JasperFx 3, Weasel 10, Marten 10, Npgsql 11 and Microsoft.Data.SqlClient 7, and replaces Confluent.Kafka with a new client, Dekaf, which requires a Kafka 4.0 broker [5c].
- 7.0 changes the production default to pre-generated code (`TypeLoadMode.Static` with an assertion that every generated type exists) and fails start-up without it [5a].
- 7.0 turns message deduplication storage on by default, makes broker-per-tenant tenancy strict, sends the user name with every message by default, and renames OpenTelemetry meters, each marked BREAKING [5c].
- An unreleased change makes a handler that writes through two persistence providers fail to build, because until now such a handler silently lost one of the two writes [14].

### 1.2 Licence, business model, maintainers, cadence

| Aspect | Finding | Source |
|---|---|---|
| Licence | MIT. The LICENSE file reads "The MIT License (MIT) Copyright (c) Jeremy D. Miller and Contributors". Every WolverineFx package carries the SPDX expression `MIT` on NuGet, in every version we listed | [3], [6] |
| Siblings | JasperFx, Weasel, Lamar and Marten are each MIT by their LICENSE files | [43] |
| Company | JasperFx Software LLC sells support plans at USD 3,000, 6,000 and 15,000 a year, with consulting hours and incident response, all including "AI Skills". Its commercial products are CritterWatch, a monitoring and operations console for Wolverine, Marten, Polecat and Fisher, and the AI Skills, sold alone or bundled | [8], [9] |
| Commercial-only code | None found among the 58 WolverineFx packages the NuGet search returned, all MIT. CritterWatch is a separate product. The 6.x documentation says one feature, distribution of Marten projections across a cluster, "was originally intended to be a commercial add on" and was put in the core instead | [7], [2] docs/tutorials/cqrs-with-marten.md |
| Announced licence change | None found in the repository, its documentation or the vendor pages we read. We could not read the maintainer's blog (rate-limited) or the GitHub discussions (not reachable from this session), so the absence is not verified beyond those sources | [2], [8] |
| Support policy | Community support for the current major only. The previous major gets high-priority and security fixes for 6 months after the next major. Older majors are supported only under a paid plan. The published site gives 5.x an end of life of October 2026, five months after 6.0 | [4], [5d] |
| Maintainers | The NuGet owner of every WolverineFx package is one account. Package authors list three people. In the year to 2026-12-07, 4,390 of 5,125 commits on main (86 %) are by the lead maintainer, and 143 people committed at least once. 2,886 of the 5,125 commits carry a co-author trailer naming an AI coding model | [7], [17], [2] git history |
| Governance | A company-owned repository with no foundation, no CODEOWNERS file and no SECURITY.md. Funding is through GitHub Sponsors for the JasperFx organisation | [2] |
| Release cadence | 388 versions on NuGet since 2022. 199 were published in 2026. Majors 1.0 (2023-06-18), 2.0 (2024-03-05), 3.0 (2024-10-16), 4.0 (2025-06-01), 5.0 (2025-10-23), 6.0 (2026-05-21), and 7.0 in release candidates from 2026-11-24. A major every five to nine months, each with items marked BREAKING | [6], [5c] |
| Downloads | WolverineFx 13.7 million in total. RabbitMQ transport 3.8 million, Azure Service Bus 2.2 million, Amazon SQS 1.1 million, PostgreSQL storage 7.0 million, Marten integration 3.7 million | [7] |
| Publishing | Packages are pushed by NuGet trusted publishing from a GitHub Actions workflow, under a policy owned by the maintainer's account. SourceLink is enabled and sources are embedded | [16], [17] |

**Bus factor.** We found that the project depends on one person for most of its design and change, with a company around that person. The 143 committers widen review and transport-specific work but not ownership. This is the single largest risk we found for Wolverine (**hypothesis** on weight, finding on the numbers).

### 1.3 What it is

Wolverine is both an in-process mediator and an asynchronous message bus over one handler model [1], [2]. A handler is a method, static or instance, found by naming conventions, by the `IWolverineHandler` interface or by the `[WolverineHandler]` attribute, in an allow-list of assemblies. Conventional discovery can be switched off and the discovery rules replaced entirely [5e]. A handler may return messages, which are "cascaded" as outgoing messages after the handler succeeds, and may return storage or event side effects as values [5f]. Middleware is woven into generated code rather than wrapped as a pipeline of interfaces [5a].

### 1.4 Run-time code generation

For each message type Wolverine generates a C# adapter class that pulls the message off the envelope, builds dependencies, runs middleware, calls the handler, applies transactions and the outbox, and cascades returned messages [5a], [5g]. The shared code-generation library is JasperFx's.

| Mode | What happens | Needs Roslyn at run time |
|---|---|---|
| `Dynamic` (development default) | Source generated and compiled in process with Roslyn on first use | yes |
| `Auto` | Uses pre-generated types if present, otherwise generates, compiles and writes the source to `Internal/Generated` | yes |
| `Static` (production default from 7.0) | Loads pre-generated types from the application assembly and fails at start-up naming any that are missing | no |

Pre-generation is `dotnet run -- codegen write`, which needs no broker or database and writes ordinary source to commit [5a], [5h]. From 6.0 the generated output is described as byte-stable and round-trips into `Static` mode [5b]. Since 6.0, core WolverineFx no longer references the Roslyn compiler, so a `Static` deployment can ship without about 100 MB of Roslyn assemblies, provided `WolverineFx.RuntimeCompilation` is referenced only in Debug [5a]. The documentation warns that nothing detects when committed generated code is stale after a handler signature or middleware change, so it must be regenerated by a build step [5a].

Native AOT and trimming are "in progress". Only a subset of the API (envelope, options, scheduling helpers) is held AOT-clean by a smoke project in CI, and other APIs may still emit trimming warnings [5b]. F# handlers are supported, and since about June 2026 Wolverine can emit the adapters as F# for a `Static` F# application, with stated gaps such as event-sourced sagas and strict header binding [5i].

**For reasoning about what runs.** With `Static` mode the code that runs is source in our repository, readable, reviewable and diffable across Wolverine upgrades. `dotnet run -- describe`, `codegen preview` and `capabilities` (a JSON export of settings, message types, endpoints and stores) report the configuration that conventions produced [5h]. The behaviour inside the generated adapter still comes from Wolverine's rules and defaults, which change at majors, as `RestoreV5Defaults()` and `RestoreV6Defaults()` show [5c]. **Hypothesis.** A model of a handler step has to include the adapter's behaviour, not only the handler's.

### 1.5 Transports

| Transport | Package downloads | Maturity as we read it | Source |
|---|---|---|---|
| Local queues, TCP | in core | oldest and in core | [5j] |
| RabbitMQ | 3.8 M | mature, interop with MassTransit and NServiceBus | [7], [5k] |
| Azure Service Bus | 2.2 M | mature, sessions, native scheduling and dead letters | [7], [15] |
| Amazon SQS, SNS | 1.1 M, 0.3 M | mature for SQS, FIFO and fair queues, SNS publishes to SQS subscriptions only, other protocols not implemented as of July 2026 | [7], [15] |
| Kafka | 0.85 M | moved to the Dekaf client in 7.0, a single-maintainer MIT library first published in 2026 with 0.24 M downloads | [5c], [7], [44] |
| GCP Pub/Sub | 0.38 M | present | [7] |
| NATS, Redis Streams, MQTT, Pulsar | 0.16 M, 0.13 M, 0.09 M, 0.07 M | present, used less | [7] |
| SQL-backed queues | PostgreSQL, SQL Server, MySQL, SQLite, Oracle | present, can also interoperate with NServiceBus and MassTransit over PostgreSQL and SQL Server queues | [5j], [5l] |
| SignalR | 0.41 M | present | [7] |

The maintainers' own gap analysis of 2026-07-18 [15] is a candid source on maturity. Parts of it have since been closed on main, for example native SQS `DelaySeconds` scheduling [5m].

**RabbitMQ.**

- Client. RabbitMQ.Client 7.2.2 on main and in 6.67.1 [17], [18].
- Topology. Explicit declaration of exchanges, queues and bindings, with exchanges `fanout` unless configured otherwise. `AutoProvision()` declares on demand and `AddResourceSetupOnStartup()` declares everything at start-up. Quorum queues and stream queues can be declared, and `x-delivery-limit` set [5n]. Conventional routing, which declares objects per message type, is opt-in [5k].
- Routing. Explicit per message type (`PublishMessage<T>().ToRabbitExchange(...)`) or by convention.
- Delivery. Each endpoint is `Inline` (acknowledged after the handler), `Buffered` (in memory, lost on a crash), `Durable` (through the inbox and outbox tables), or `NativeAck` [5j].
- Ordering. `Inline` with one listener, `ListenWithStrictOrdering()` (one node, one thread), and partitioned sequential processing by a group id, so order holds within a group and work runs in parallel between groups [5j], [5o].
- Errors. Per exception rules for retry, retry with cool-down, exponential back-off with jitter, requeue, schedule a retry, move to an error queue, discard, pause the listener, circuit breaker and `Fault<T>` events [5p].
- Dead letters. Native dead-letter exchanges with exception metadata, or the database dead-letter table, with a bridge from native dead letters to durable storage [5k].
- Scheduling. By Wolverine's database scheduler, since RabbitMQ has no native delay that Wolverine uses (`SupportsNativeScheduledSend` is false) [2] src/Transports/RabbitMQ.
- Gaps against [42]. Publisher confirms are off by default as of July 2026 [15]. We found no consumer of stream offsets, no super stream support, no single active consumer and no direct reply-to on main [2]. LATTICE's writes path would need RabbitMQ.Stream.Client beside Wolverine.

**Azure Service Bus.** Azure.Messaging.ServiceBus 7.20.1 [17]. Queues, topics, subscriptions and SQL rules declared and reconciled, sessions for ordered groups, native scheduled enqueue (with cancellation from 7.0), native dead-letter queues with a recovery listener, broker per tenant. As of July 2026 it did not surface prefetch, deferral or the send-via cross-entity transaction [15].

**Amazon SQS and SNS.** AWSSDK.SQS and SNS 4.0.2.14 [17]. Explicit queue attributes, FIFO groups and deduplication, fair queues, native dead-letter queues via redrive, `Buffered` by default since SQS batches, native `DelaySeconds` for delays up to 15 minutes on standard queues with the database scheduler beyond that and for FIFO queues [5m], and a refusal to start when two endpoint names differ only in case, since AWS names are case-sensitive [5j].

### 1.6 Durability, sagas and the Critter Stack

**Inbox and outbox.** Incoming and outgoing envelopes are rows in Wolverine's own tables in the configured store. Stores are PostgreSQL, SQL Server, MySQL, SQLite, Oracle, RavenDB, CosmosDB, Redis (with a warning that a cache may lose saga data), and through integrations Marten (PostgreSQL), Polecat (SQL Server) and Fisher (SQLite), the three document and event stores of the "Critter Stack", and EF Core [5q], [5r]. When a handler runs inside transactional middleware, its messages are stored in the same database transaction as its own work. A handler without that middleware stores each cascaded message after it returns, and until 7.0 a store failure could discard the outgoing message while the incoming one was marked handled. 7.0 adds an opt-in, `PersistOutgoingMessagesBeforeCompletion` [5q]. Atomicity across two persistence providers in one handler "remains unsupported" [14]. Logical deduplication by a message id has its own table and is on by default in 7.0 [5c], [5s].

**Marten and PostgreSQL.** Wolverine does not require Marten or PostgreSQL. The download counts and the documentation's examples show they are the main path, with `WolverineFx.Postgresql` second only to the core package [7]. Marten integration adds event-sourced aggregates, projections distributed across nodes and event-sourced sagas.

**Sagas.** A saga is a class deriving from `Wolverine.Saga` with `Start`, `Handle`, `NotFound` and, from 7.0, `Compensate` methods by convention. Its state is the object itself, persisted by Marten, EF Core, "lightweight" tables in the relational stores, RavenDB, CosmosDB, or as an event stream in Marten, Polecat or Fisher [5g]. Timeouts are scheduled `TimeoutMessage` subclasses. Concurrency is optimistic (version, revision, change vector or ETag by store) or avoided by partitioned sequential processing [5g]. From 7.0, `dotnet run -- saga-flow` draws each saga as a Mermaid diagram of the messages it handles and what each method sends or schedules [5g].

**Multi-tenancy, leadership and agents.** A database per tenant, or a broker or virtual host per tenant. One node holds a leadership lock in the message store and assigns "agents" (inbox and outbox recovery, scheduled message polling per tenant database, exclusive listeners, projection distribution) across nodes. From 7.0 a node can be given HTTP-only, messaging or durability workloads [5t], [5u].

### 1.7 Dependency injection

Wolverine 1.x and 2.x replaced the container with Lamar, JasperFx's own. From 3.0 (2024-10) it uses the .NET `IServiceProvider` and can be bootstrapped with `AddWolverine()`. The guide says any container that conforms to the .NET DI behaviour should work, "but Wolverine has only been tested against the default `ServiceProvider`" [5c]. WolverineFx 6.67.1 does not depend on Lamar [19]. Lamar itself had one release in 2026 [6].

The limit is that the code generator reads the service registrations to inline construction. From 6.0, a registration it cannot see through, such as a lambda factory with scoped or transient lifetime, makes start-up fail with `InvalidServiceLocationException` unless the type is listed for service location or the policy relaxed [5a], [5c]. **Hypothesis.** This rewards one explicit composition root with plain registrations, which suits a generator, and penalises factories.

### 1.8 Serialisation, envelope and interop

The default serialiser is System.Text.Json. Newtonsoft.Json moved to `WolverineFx.Newtonsoft` in 6.0, but the RabbitMQ, Azure Service Bus and SQS packages still depend on it for MassTransit and NServiceBus wire compatibility [5c], [19]. MessagePack, MemoryPack and Protobuf serialisers exist as packages [7].

On the wire, Wolverine writes headers `id`, `correlation-id`, `conversation-id`, `causation-id`, `message-type`, `content-type`, `saga-id`, `tenant-id`, `reply-uri`, `attempts`, `sent-at`, `group-id`, `deduplication-id`, `partition-key`, `user-name` and others [2] src/Wolverine/EnvelopeConstants.cs. The message type name defaults to the .NET full type name and can be aliased [5v].

- **Python and other non-.NET peers.** A Python publisher can send plain JSON to a queue whose endpoint declares `DefaultIncomingMessage<T>()`, or set `message-type` to the alias. A Python consumer receives JSON with the headers above [5k]. Custom envelope mappers per transport allow any other header scheme.
- **CloudEvents.** Supported per endpoint on RabbitMQ, Azure Service Bus, SQS, SNS and Kafka, but only in the structured JSON mode, where the message is embedded in a CloudEvents JSON document [5l], [2] src/Wolverine/Runtime/Interop/CloudEventsMapper.cs. LATTICE publishes CloudEvents in the AMQP binary mode [42], which would need a custom mapper.
- **MassTransit and NServiceBus.** Built-in mappers on RabbitMQ, Azure Service Bus, SQS and SNS, and over PostgreSQL and SQL Server queues. The guide warns that some of these paths "may not have widely been used in real applications" [5l].

### 1.9 Testing, telemetry, performance, F#

- Tracked sessions wait until all cascading work across local and external transports settles, and can assert on sent, received and dead-lettered messages. External transports can be stubbed wholesale, handlers stubbed, storage reset, and scheduled messages advanced by "letting time pass" in 7.0 [5w]. A test package, `WolverineFx.Bobcat`, adds specification-style tests [7].
- OpenTelemetry traces and metrics are built in, and the meter names change in 7.0 [5c], [5x].
- We found no independent benchmark. The repository has the maintainers' own local measurements, for example a RabbitMQ listener going from 164 to 1,999 msg/s with more parallel listeners under a 2,000 msg/s load, and a PostgreSQL inbox from 1,086 to 3,101 msg/s after batching, all 2026 and on one machine [2] docs/guide/messaging/transports/rabbitmq/performance.md, RELEASE-NOTES-DRAFT-MESSAGING-PERF.md. They show where defaults cost throughput, not how Wolverine compares.
- F# support is documented and tested by its own CI workflow [5i], [2] .github/workflows/fsharp.yml.

### 1.10 Advisories

We queried OSV for each package by name in the NuGet ecosystem, NVD by keyword, and the GitHub advisory identifiers OSV returned [10], [11].

| Package | Advisories | Detail |
|---|---|---|
| WolverineFx, .Http, .RabbitMQ, .AzureServiceBus, .AmazonSqs, .AmazonSns, .Marten, .Postgresql, .SqlServer, .EntityFrameworkCore | none | OSV and NVD ("WolverineFx") |
| JasperFx, JasperFx.Events, JasperFx.RuntimeCompiler, Weasel.Core, Weasel.Postgresql, Lamar | none | OSV, NVD ("JasperFx") |
| Marten | GHSA-vmw2-qwm8-x84c, CVE-2026-45288, critical, published 2026-05-14 | SQL injection through the full-text search `regConfig` parameter. OSV gives fixed in 8.37.0, NVD says fixed in 8.36.1, so the sources disagree [12] |
| Marten | GHSA-rfx3-98h7-v3xp, CVE-2026-75513, critical, published 2026-09-17 | SQL injection through unescaped string literals in LINQ and tenant-management paths. Affected 7.0.0 to before 8.37.4 and 9.0.0 to before 9.13.0. Fixed versions were published on 2026-07-08, before disclosure. WolverineFx.Marten 6.0.0 allowed Marten 9.0.0, and 6.67.1 requires 9.58.0 [13], [19] |
| Npgsql | GHSA-x9vc-6hfv-hg8c, CVE-2024-32655, high | protocol message size overflow, fixed in 8.0.3 and backports. Wolverine 6.67.1 resolves 9.0.4 |
| RabbitMQ.Client, Azure.Messaging.ServiceBus, Azure.Core, AWSSDK.SQS, AWSSDK.SimpleNotificationService | none | OSV |
| Azure.Identity | CVE-2023-36414 high (fixed 1.10.2), CVE-2024-35255 moderate (fixed 1.12.2), CVE-2024-29992 moderate (fixed 1.11.0) | the tree resolves 1.17.0 |
| AWSSDK.Core | GHSA-9cvc-h2w8-phrp, CVE-2026-22611, low | fixed 4.0.3.3, the tree resolves 4.0.3.9 |
| Newtonsoft.Json | GHSA-5crp-9r3c-p9vr, CVE-2024-21907, high | fixed 13.0.1, the tree resolves 13.0.3 |
| System.Linq.Dynamic.Core (through JasperFx) | CVE-2023-32571 critical (fixed 1.3.0), CVE-2024-51417 high (fixed 1.6.0) | the tree resolves 1.7.4 |
| Microsoft.Identity.Client | CVE-2024-35255 moderate, CVE-2024-27086 low | the tree resolves 4.76.0, above both fixes |
| FastExpressionCompiler, ImTools, Cronos, NewId, Spectre.Console, Polly.Core, Microsoft.Azure.Amqp, Dekaf | none | OSV |

The repository's build audits the whole package graph and fails on high and critical advisories, after a high advisory in a transitive package went unreported in one target framework [17].

### 1.11 Supply chain

We resolved the NuGet dependency closure of WolverineFx, .RabbitMQ, .AzureServiceBus, .AmazonSqs, .AmazonSns and .Postgresql 6.67.1 for `net10.0` from the `.nuspec` files, at each lower bound [19]. It holds 58 packages, 39 of them outside the .NET runtime and `Microsoft.Extensions` families.

| Group | Packages | Licences |
|---|---|---|
| Wolverine and JasperFx | WolverineFx and 7 sub-packages, JasperFx, JasperFx.Events, JasperFx.SourceGenerator, Weasel.Core, Weasel.Postgresql | MIT |
| Broker SDKs | RabbitMQ.Client, Azure.Messaging.ServiceBus, Azure.Core, Azure.Core.Amqp, Microsoft.Azure.Amqp, Azure.Identity, Microsoft.Identity.Client and two more, AWSSDK.Core, .SQS, .SimpleNotificationService | Apache-2.0 OR MPL-2.0, MIT, Apache-2.0 |
| Database | Npgsql, Npgsql.NetTopologySuite, NetTopologySuite and its PostGIS reader | PostgreSQL, BSD-3-Clause |
| Utilities | Newtonsoft.Json, Polly.Core, Spectre.Console, System.Linq.Dynamic.Core, FastExpressionCompiler, ImTools, Cronos, NewId | MIT, BSD-3-Clause, Apache-2.0 |

Points we noted:

- JasperFx brings a command-line toolkit (Spectre.Console), a dynamic LINQ parser and an expression compiler into every Wolverine process, and WolverineFx brings `JasperFx.Events` even without event sourcing [19].
- Several packages have a single owner on NuGet, FastExpressionCompiler and ImTools (one person), NewId (the MassTransit author, last released 2023, Apache-2.0), Dekaf in 7.0 (one person) [7].
- PostgreSQL storage pulls in NetTopologySuite through Npgsql.NetTopologySuite.
- Signing. Every NuGet package we checked carries only the nuget.org repository signature, except Azure.Messaging.ServiceBus, which also has a Microsoft author signature. This includes WolverineFx, JasperFx, Marten, RabbitMQ.Client and AWSSDK.SQS [20].
- Owners. WolverineFx, JasperFx, Lamar and the transports have one NuGet owner. Marten has three [7].

### 1.12 Wolverine as a target for generated code

Wolverine generates code itself and leans on conventions, so we looked at both directions.

**What an outside generator could state explicitly.**

- Handlers. Conventional discovery can be turned off and handler types registered explicitly, so a generator can emit the exact list [5e].
- Routing. Per message type, to named exchanges, queues, topics or subscriptions, with conventional routing left off [5k].
- Topology. Exchanges, queues, bindings, queue types, dead-letter targets and SQL rules, declared in code or provisioned by a resource step, which a generator can write from a descriptor such as AsyncAPI or LATTICE's topology JSON [5n], [42].
- Policies. Endpoint mode, parallelism, ordering, error rules and retries per endpoint or message type, in code.
- Verification. `capabilities` exports the resolved configuration as JSON, which a check can compare with the model [5h]. **Hypothesis.** That gives a drift test between model and runtime that most libraries lack.

**What stays implicit.** The adapter Wolverine generates carries defaults (transactions applied automatically, cascading after commit, retries, deduplication on by default in 7.0) that change at majors. Committed generated code makes them visible but not ours. A generator of ours and Wolverine's generator are then stacked, and a Wolverine upgrade can change behaviour without a change to our model (**hypothesis**, supported by the BREAKING lists in [5c]).

**Sagas against a TLA+ state machine.** A Wolverine saga has no declared state set or transition relation. States are whatever fields the class holds, transitions are method bodies, and the only structural description is the `saga-flow` diagram of messages in and out [5g]. A generator could emit a saga class whose state is an explicit enumeration and whose `Handle` methods switch on it, one method per action of the specification, with timeouts as `TimeoutMessage`s. Wolverine would not enforce the transition relation, so a test generated from the model would have to. Scheduling reads the registered `TimeProvider` from 7.0 [5c], so time can be an input as PRI-56 requires, though the generated saga code sets `LastModified` from the clock [5g].

**Outbox and cascading messages against a modelled atomic step.** With a durable inbox, transactional middleware and the saga or state in the same database as Wolverine's envelope tables, one handler invocation commits the state change, the outgoing messages and the inbox mark together. That maps to one atomic action in a model, followed by a separate relay action per outgoing message. Outside that configuration it does not hold. Without transactional middleware, before 7.0's opt-in, outgoing messages could be lost [5q]. Across two stores it is unsupported [14]. Where the authoritative state lives in an RDF store, as in LATTICE, Wolverine's outbox would sit in a separate relational store, which is the dual write that requirement 14 of [42] rules out, unless we wrote an `IMessageStore` for the RDF store (**hypothesis** on effort, a large piece of work).

**Pure-function handlers.** A static `Handle` that takes the message and loaded state and returns new state, events, side-effect values and outgoing messages is the documented style, including in F# [5f], [5i]. That is close to a decider, a function a model can name as an action and a property test can drive. The pure function covers the handler only. Loading, saving, cascading, retry and deduplication are in the generated adapter, so model-based tests of the whole step need tracked sessions or the generated code under test.

## 2. Other options

### 2.1 Summary

| Option | Licence (from the licence file) | Maintenance as of 2026-12 | RabbitMQ | Azure | AWS | Outbox | Sagas or workflow | Advisories found |
|---|---|---|---|---|---|---|---|---|
| Brighter, Darker | MIT, MIT [21] | Brighter 10.8.2 on 2026-11-23, 18 releases in 12 months, 37 committers, four code owners. Darker 5.0.0 on 2026-11-30 | yes, two clients | Service Bus | SQS and SNS, SDK v3 and v4 | yes, many stores | a small workflow package, Paramore.Brighter.Mediator | none |
| DotNetCore.CAP | MIT [22] | 10.1.0 on 2026-12-02, 34 commits by 15 people in 12 months | yes | Service Bus | SQS | yes, its own tables | none | none |
| Dapr (.NET SDK and runtime) | Apache-2.0 [23] | SDK 1.19.1 on 2026-11-10, CNCF graduated 2024-10-30 | component, stable | Service Bus queues and topics, stable | SNS and SQS, stable | yes, for state written through Dapr | Dapr Workflow | runtime has several, SDK none |
| Silverback | MIT [24] | 5.10.2 on 2026-12-05, one main author | stopped at 4.7.0 | no | no | yes | no | none |
| SlimMessageBus | Apache-2.0 [25] | 3.6.1 on 2026-11-02, one main author | yes | Service Bus, Event Hubs | SQS and SNS | yes, SQL, PostgreSQL, MongoDB | no | none |
| EasyNetQ | MIT [26] | 8.1.11 on 2026-10-14, 9.0 in beta | only RabbitMQ | no | no | no | no | none |
| OpenSleigh | Apache-2.0 [27] | 3.3.0 on 2026-02-13, 3.3 thousand downloads | yes | not in 3.x | no | yes | sagas only | none |
| Foundatio | Apache-2.0 [28] | 13.0.5 on 2026-10-14 | messaging | Service Bus | SQS queues | no | no | none |
| KafkaFlow | MIT [29] | 4.2.0 on 2026-03-12 | no | no | no | no | no | none |
| Azure Functions, Durable Task | MIT [30] | active | trigger, extension last released 2025-06 | native | no | no | orchestrations | none |
| Temporal .NET SDK | MIT, server MIT [31] | 1.22.0 on 2026-11-10 | not applicable | not applicable | not applicable | not applicable | workflows | server has several |
| DBOS | no official .NET SDK [32] | community alpha | not applicable | not applicable | not applicable | not applicable | workflows | not applicable |
| .NET Aspire integrations | MIT [33] | 17.0.1 on 2026-12-03 | client wiring | client wiring | AWS hosting | no | no | none |
| AWS Message Processing Framework | Apache-2.0 [34] | 1.6.0 on 2026-08-10 | no | no | SQS, SNS, EventBridge | no | no | none |
| Raw clients and our own layer | Apache-2.0 OR MPL-2.0, MIT, Apache-2.0 [18], [35], [36] | maintained by the broker vendors | yes, also streams | yes | yes | we write it | we write it | see 2.11 |

### 2.2 Brighter and Darker

Brighter is a command processor and message bus with a mediator, outbox and inbox, and "service activator" consumers. Darker is its query-side counterpart. Its transports are RabbitMQ (separate synchronous and asynchronous gateways), Azure Service Bus, SQS and SNS for AWS SDK v3 and v4, Kafka, GCP Pub/Sub, Redis, MQTT, PostgreSQL and SQL Server queues and RocketMQ. Outboxes and inboxes exist for PostgreSQL, SQL Server, MySQL, SQLite, DynamoDB, MongoDB, Firestore and Spanner, and schedulers for Quartz, Hangfire, AWS, Azure and TickerQ. It has CloudEvents types, an AsyncAPI package and a MassTransit message transformer. A workflow package exists with few downloads, so its maturity is not verified [21]. Contributors sign a CLA [21]. No saga in the MassTransit or Wolverine sense. Handlers are registered explicitly through `SubscriberRegistry` or by assembly scan, and pipelines are attribute-declared middleware.

**Verdict.** Meets the licence and transport constraints, with a broader maintainer base than Wolverine and an explicit registration style. Missing sagas, and no RabbitMQ stream consumer. A candidate.

### 2.3 DotNetCore.CAP

CAP is an outbox-first event bus. Publishing within an `ICapTransaction` writes the message to CAP's own "published" table in the application database, and a dispatcher sends it. Subscribers are attribute-marked methods, and received messages are stored for retry. Transports include RabbitMQ, Kafka, Azure Service Bus, Amazon SQS, NATS, Redis Streams and Pulsar, and storage includes SQL Server, PostgreSQL, MySQL, MongoDB and SQLite. It has delayed publishing and a dashboard, and no sagas [22]. Downloads are high (15.8 million). Commits in the last year are few (34).

**Verdict.** Meets licence and transports. Its outbox is its own tables, so it cannot write the outbox into an RDF store. Low recent activity and no sagas. Possible for simple event publishing, weak for LATTICE's modelled steps.

### 2.4 Dapr

Dapr is a sidecar runtime with language SDKs. The .NET SDK talks to the sidecar over HTTP or gRPC, and the sidecar talks to the broker through components. The pub/sub components for RabbitMQ, Azure Service Bus queues and topics, and AWS SNS and SQS are all certified stable, and Kafka, Pulsar, MQTT and others are available [23]. Every message is wrapped in a CloudEvents 1.0 envelope by default, which can be turned off for peers that do not use Dapr. Delivery is at least once [23]. Its transactional outbox covers state written through Dapr's state API, by writing an intent to an internal topic, committing the state and a marker together, then publishing after checking the marker [23]. Dapr Workflow is built on the Durable Task engine. Dapr is Apache-2.0 and a CNCF project since 2021, graduated on 2024-10-30 [23].

Advisories are in the runtime, not the SDK. CVE-2026-41491 (high, service invocation ACL bypass by path traversal, fixed in 1.15.14, 1.16.14, 1.17.5), CVE-2026-59096 (high, Sentry OIDC discovery poisoning when not configured with allowed hosts), GO-2026-6990 (the operator disclosed other apps' secrets, fixed in 1.17.18, 1.18.9, 1.19.0-rc.7), and three older moderate ones on API tokens [10], [11].

**Verdict.** Neutral across languages, since Python and .NET talk to the same sidecar, and governed by a foundation. The outbox does not cover state in our own stores, the sidecar is an extra process with its own security surface, and the topology belongs to components rather than to our descriptor (**hypothesis** on how far component metadata can express LATTICE's topology). A candidate for de-coupling across languages, not for RabbitMQ streams.

### 2.5 The rest

- **Silverback.** Kafka and MQTT first, with outbox, storage-backed offsets and locks and in-memory test brokers. The RabbitMQ package stopped at 4.7.0, and there are no Azure or AWS transports [24]. Out on transports.
- **SlimMessageBus.** A light bus with transports for Kafka, RabbitMQ, Azure Service Bus and Event Hubs, SQS and SNS, Redis, MQTT, NATS, PostgreSQL and SQL, an outbox plugin and an AsyncAPI plugin. No sagas, and OpenTelemetry is on its roadmap. 58 of 62 commits in the last year are by its author [25]. Licence and transports fit, bus factor one.
- **EasyNetQ.** A RabbitMQ-only API with 50 million downloads, now on RabbitMQ.Client 7 in 9.0 beta [26]. Out on Azure and AWS.
- **OpenSleigh.** A saga library with RabbitMQ and Kafka transports and SQL, PostgreSQL and MongoDB persistence in 3.x, used little [27]. Out.
- **Foundatio.** Building blocks for caching, queues, messaging, storage, locks and jobs over Redis, Azure, AWS and RabbitMQ, without outbox or sagas [28]. A toolbox, not a bus.
- **KafkaFlow.** Kafka only [29]. Out.
- **Azure Functions and Durable Task.** Functions can host consumers through Service Bus and RabbitMQ triggers, and Durable Functions or the Durable Task SDK run orchestrations. The recommended backend, the Durable Task Scheduler, is an Azure managed service. The bring-your-own backends are Azure Storage, Netherite and SQL Server [30]. Ties the host to Azure, out for AWS.
- **Temporal .NET SDK.** A workflow-first route. Deterministic workflow code and activities, with the queueing done by the Temporal service rather than RabbitMQ or Service Bus. The SDK wraps a Rust core library [31]. The server is MIT and has had several authorisation advisories in 2025 and 2026, for example CVE-2026-5724 (moderate) [10]. Its state model, an event history replayed by deterministic code, is close to a model's trace (**hypothesis**). It replaces the broker topology rather than serving it.
- **DBOS.** Official SDKs are Python, TypeScript, Go, Java and Rust. A community .NET port is at 0.0.0-alpha.0.47 [32]. Out.
- **.NET Aspire.** Client and hosting integrations that wire RabbitMQ.Client, Azure.Messaging.ServiceBus and AWS resources into a host and a local orchestration. Not a bus, and complementary to any option here [33].
- **AWS Message Processing Framework (`AWS.Messaging`).** A first-party AWS library for SQS, SNS and EventBridge that wraps messages in CloudEvents [34]. AWS only.
- **Actor frameworks** (Akka.NET, Orleans, Proto.Actor) also offer messaging, but over their own clustering rather than a shared broker with Python peers. We did not assess them further.

### 2.6 Raw client libraries with a thin layer of our own

**The clients.**

- RabbitMQ.Client 7 is dual-licensed Apache-2.0 or MPL-2.0. Version 7 has an asynchronous API (`IChannel`, `BasicPublishAsync`), publisher confirmation tracking in the client, and OpenTelemetry tracing reviewed in 7.3.0 (2026-11-18). Only the latest 7.x minor is supported, and 6.x is end of life [18].
- RabbitMQ.Stream.Client (1.13.0) and RabbitMQ.AMQP.Client (1.5.0, for AMQP 1.0 on RabbitMQ 4) are declared `Apache-2.0 AND MPL-2.0` on NuGet, a conjunction where RabbitMQ.Client has a choice [7], [18]. The stream client is the one .NET library that consumes super streams with a single active consumer, as the writes path needs [42].
- Azure.Messaging.ServiceBus 7.21.0 is MIT and the only package we checked with an author signature [20], [35].
- AWSSDK.SQS and SNS 4.1.0.3 are Apache-2.0 [36].
- CloudNative.CloudEvents 2.9.0 (Apache-2.0) has formatters and an AMQP binding package, and sibling SDKs exist for Python and Java [37].
- AsyncAPI on .NET has several community libraries (Saunter, last released 2024-01, Neuroglia.AsyncApi, ByteBard.AsyncAPI.NET, AsyncAPI.NET), and Brighter and SlimMessageBus have AsyncAPI plugins [38]. None is backed by a vendor.

No advisory was found for RabbitMQ.Client, the stream and AMQP 1.0 clients, Azure.Messaging.ServiceBus, AWSSDK.SQS, AWSSDK.SNS or CloudNative.CloudEvents. AWSSDK.Core has the low CVE-2026-22611 [10].

**What we would write ourselves.** Each item states what a library otherwise gives and how a generator fed from a model could write it, as **hypotheses**.

| Concern | Hand-written core | What a generator could emit from the model |
|---|---|---|
| Topology declaration | a small declarer per broker (exchanges, queues, bindings, DLX, streams, Service Bus entities and rules, SQS queues and redrive policies) | all declarations, from LATTICE's topology JSON or AsyncAPI, the same file for Java and Python |
| Publishing | confirms, persistence flag, headers, CloudEvents binary binding | typed publishers per message kind |
| Consuming | a consumer loop per broker with manual ack, prefetch or credit, heartbeats for long work | one handler binding per message kind with its acknowledgement policy |
| Retries and back-off | a policy runner (Polly is BSD-3-Clause) | the policy per message kind as data, from deployment configuration |
| Dead letters | routing to DLX, Service Bus dead-letter sub-queue, SQS redrive | the target per queue |
| Scheduling | RabbitMQ has no maintained delay plugin [15], so TTL and DLX or a store-backed scheduler. Service Bus has native scheduled enqueue. SQS has `DelaySeconds` up to 15 minutes | which messages are delayed, from the model's timers |
| Outbox and relay | a record in the authoritative store, written in the same request as the change, and a relay per stream. LATTICE already has the shape in Java [42] | the record shape and the relay's order key |
| Idempotent consumer | a receipt keyed by command id and digest, written with the effect | the key and digest per message kind |
| Sagas | an explicit state machine runner with persisted state and timeouts as inputs | the states, transitions and compensations, from the TLA+ specification |
| Test harness | an in-memory transport, a clock and an id source | cases from model traces |

We judge the hand-written core to be thousands of lines per broker rather than tens of thousands, since each concern is narrow (**hypothesis**, not measured). The cost that does not shrink is ownership of the subtle parts, redelivery, confirm handling, connection recovery and the outbox relay, which the libraries above have spent years on and which the RabbitMQ client's own 7.3.0 changelog shows are still being fixed in the client [18]. In return, every behaviour is one our model names, the same generator can emit Python and Java, and no third-party bus can change licence under us.

### 2.7 MediatR and in-process mediators

MediatR 13.0.0 (2025-07-02) moved from Apache-2.0 to a choice between the Reciprocal Public License 1.5 and a commercial licence, by Lucky Penny Software [39]. Its free Community licence requires all of annual revenue under USD 5 million, outside capital under USD 10 million and further conditions, and excludes some public bodies [39]. Wolverine, Brighter and the source-generated `Mediator` library (MIT) [40] are in-process mediators without that licence. An in-process mediator is a thin layer that a generator can write directly, so it is the cheapest place to avoid licence drift (**hypothesis**).

## 3. Licence and supply-chain drift

| Library | Change | Date | Earlier versions | Source |
|---|---|---|---|---|
| ImageSharp | 3.0.0 under the Six Labors Split License | 2023-03-01 | 2.x stayed Apache-2.0, still patched in 2025 | [41] |
| QuestPDF | 2023.4.0 under a Community and Professional dual licence | 2023-05-04 | 2022.12.x stayed MIT, patched into 2024 | [41] |
| Moq | 4.20.0 to 4.20.2 unlisted, 4.20.69 republished with BSD-3-Clause unchanged | 2023-08 | not a licence change. The reason, a sponsorship check bundled into the package, is widely reported but not verified from a primary source in this session | [41] |
| FluentAssertions | 8.0.0 under the Xceed Community License Agreement for non-commercial use | 2025-01-14 | 7.x stays Apache-2.0, 7.2.1 published 2026-02-07 | [41] |
| MediatR, AutoMapper | 13.0.0 and 15.0.x under RPL-1.5 or a commercial licence, announced 2025-04-02 | 2025-07-02, 2025-07-11 | 12.5.0 and 14.x stayed Apache-2.0 and MIT | [39] |
| MassTransit | 9.0.0 under a commercial subscription licence by Massient, Inc. with perpetual rights to the last version licensed, and a 100 % discount for organisations under USD 1 million revenue | 2026-01-06 | 8.x stays Apache-2.0, "unsupported" under the new agreement, and 8.5.12 was still published on 2026-10-21 | [39] |

**Warning signs that preceded them.** In every case we found one owner, a person or a company, holding the copyright and the NuGet account. Most had a paid tier first, consulting or support (MassTransit, MediatR, AutoMapper) or a commercial sibling product (ImageSharp). Several had wide adoption with few active maintainers. Wolverine shows the same signs, with one company, one dominant maintainer, paid support, commercial companion products, and one feature once planned as a paid add-on [8], [2]. No change is announced. Its MIT licence would let anyone fork the last MIT version, as the earlier licences of MassTransit 8 and MediatR 12 allow for those.

**Ways to limit exposure.**

- Keep an abstraction of our own over the bus, so a change of library touches adapters, not handlers. **Hypothesis.** It is cheaper when handlers are pure functions.
- Pin exact versions with lock files and review upgrades, which LATTICE already records [42].
- Prefer permissive licences with several maintainers or a foundation (the broker vendors' SDKs, Dapr in CNCF, Brighter with four code owners), and check that a fork is practical (MIT or Apache-2.0, buildable, no proprietary build step).
- Generate the integration code from our model, so the code that a licence would govern is ours and only the brokers' client SDKs are third party.

## 4. Findings, weaknesses and risks against the goals

| Option | Strengths | Weaknesses | Risks |
|---|---|---|---|
| Wolverine | MIT with no commercial-only package [3], [7]. RabbitMQ, Service Bus and SQS with explicit topology, delivery modes, ordering by group, rich error policies [5j]-[5p]. Committed generated code and a configuration export [5a], [5h]. Pure-function handlers including F# [5f], [5i]. MassTransit, NServiceBus and structured CloudEvents interop [5l] | outbox in its own tables, not the RDF store [5q]. No RabbitMQ stream consumer or super stream [2]. CloudEvents binary mode not built in [2]. Sagas without an explicit state machine [5g]. AOT incomplete [5b] | one maintainer and one company [17], a major every five to nine months with breaking changes [6], [5c], silent-loss bugs fixed late [14], [5q], critical advisories in the Marten sibling [12], [13], commercial companion products (**hypothesis** on licence drift, nothing announced) |
| Brighter | MIT, several maintainers, CLA [21]. All three clouds, many outbox stores, CloudEvents and AsyncAPI packages [21] | no saga in the usual sense, workflow package immature [21]. No RabbitMQ stream consumer | the CLA concentrates rights in the project, which permits relicensing (**hypothesis**, not stated by the project) |
| DotNetCore.CAP | MIT, all three clouds, simple outbox [22] | own outbox tables, no sagas, low recent activity [22] | maintenance slowing (**hypothesis** from 34 commits in a year) |
| Dapr | Apache-2.0, CNCF graduated, the same API from Python and .NET, CloudEvents by default, stable components for RabbitMQ, Service Bus and SNS/SQS [23] | outbox only for Dapr state, a sidecar to run and secure, topology in components [23] | runtime advisories in 2026 [10], [11] |
| SlimMessageBus | Apache-2.0, all three clouds, outbox and AsyncAPI plugins [25] | no sagas, no OpenTelemetry yet [25] | bus factor one [25] |
| Temporal | MIT SDK and server, a workflow model close to a trace [31] | replaces the broker for workflows, native Rust core in the SDK [31] | server advisories [10], a separate service to run |
| Raw clients and our own layer | every behaviour named by our model, one generator for .NET, Python and Java, licences of broker vendors only [18], [35], [36], [37] | we write and own retries, dead letters, outbox, idempotency, sagas, scheduling and a harness | correctness of redelivery, confirms and recovery is ours (**hypothesis** on effort, see 2.6) |

## 5. What we could not verify

- The GitHub web pages and API were not reachable from this session, so Wolverine's releases page, discussions, issue tracker and repository security advisories were not read directly. Releases were read from NuGet, and advisories from OSV and NVD, which include reviewed GitHub advisories.
- The maintainer's blog returned rate-limit errors, so any licence statement made there is not verified.
- Whether any Wolverine source file is under a licence other than MIT. The root LICENSE is MIT and every package's NuGet licence expression is MIT, but `src/LICENSE.txt` holds only the word "TODO", and we did not read per-file headers.
- The two sources for CVE-2026-45288 disagree on the fixed Marten version.
- The SponsorLink reason for the Moq unlisting.
- Brighter's workflow package maturity, and whether Brighter's CLA permits relicensing.
- Performance of any option under comparable load. No independent benchmark was found.
- Whether Dapr component metadata can express LATTICE's topology (dead-letter targets, super streams, direct reply-to).

## 6. Open questions

1. Is an outbox in a store other than the authoritative RDF store acceptable for any message kind, which would let Wolverine, Brighter or CAP manage it, or must every outbox record sit in the authoritative store, which points to our own layer or a custom message store (requirement 14 of [42])?
2. Is a sidecar per process (Dapr) acceptable for LATTICE's deployments, given that it would also serve the Python components?
3. Should the writes path use RabbitMQ.Stream.Client directly whatever bus is chosen for the rest, since no bus we read consumes super streams?
4. Would we accept a library whose generated adapter is committed beside our generated handlers, or should only our generator emit code?
5. How much weight does a dominant single maintainer carry against features, given that the MIT licence allows a fork?
6. Should LATTICE's model name the message kinds that need sagas, so that the cost of hand-written sagas can be estimated before choosing?

## References

All accessed 2026-12-07.

1. Code Maze, "Wolverine in .NET: Lightweight Messaging and CQRS", updated 2026-08-12. https://code-maze.com/dotnet-wolverine-library/
2. JasperFx, Wolverine repository, main at commit 202fa8014f1eef7c2e5ed763569d553451c1882b, cloned read-only. https://github.com/JasperFx/wolverine
3. Wolverine LICENSE. https://github.com/JasperFx/wolverine/blob/main/LICENSE
4. Wolverine documentation site and support policy (6.x). https://wolverinefx.net/ and https://wolverinefx.net/introduction/support-policy.html
5. Wolverine documentation on main, under https://github.com/JasperFx/wolverine/tree/main/docs
   - 5a. guide/codegen.md
   - 5b. guide/aot.md
   - 5c. guide/migration.md
   - 5d. introduction/support-policy.md
   - 5e. guide/handlers/discovery.md
   - 5f. guide/handlers/cascading.md and guide/handlers/side-effects.md
   - 5g. guide/durability/sagas.md
   - 5h. guide/command-line.md
   - 5i. tutorials/fsharp.md
   - 5j. guide/messaging/transports/index.md, guide/messaging/listeners.md, guide/runtime.md
   - 5k. guide/messaging/transports/rabbitmq/ (index, interoperability, deadletterqueues, conventional-routing)
   - 5l. tutorials/interop.md
   - 5m. guide/messaging/transports/sqs/scheduled.md
   - 5n. guide/messaging/transports/rabbitmq/object-management.md
   - 5o. guide/messaging/partitioning.md
   - 5p. guide/handlers/error-handling.md
   - 5q. guide/durability/index.md
   - 5r. guide/durability/ (postgresql, sqlserver, mysql, sqlite, oracle, ravendb, cosmosdb, redis, marten, polecat, fisher, efcore)
   - 5s. guide/durability/idempotency.md
   - 5t. guide/durability/leadership-and-troubleshooting.md
   - 5u. guide/durability/node-roles.md
   - 5v. guide/messages.md
   - 5w. guide/testing.md
   - 5x. guide/logging.md
6. NuGet registration index for WolverineFx, Lamar and Marten. https://api.nuget.org/v3/registration5-gz-semver2/wolverinefx/index.json
7. NuGet search API for downloads and owners. https://azuresearch-usnc.nuget.org/query?q=packageid:WolverineFx
8. JasperFx Software, support plans. https://jasperfx.net/support-plans/
9. CritterWatch. https://critterwatch.jasperfx.net
10. OSV query API, NuGet, Go and PyPI ecosystems. https://api.osv.dev/v1/query
11. NVD CVE API 2.0. https://services.nvd.nist.gov/rest/json/cves/2.0
12. GHSA-vmw2-qwm8-x84c, CVE-2026-45288. https://osv.dev/vulnerability/GHSA-vmw2-qwm8-x84c and https://nvd.nist.gov/vuln/detail/CVE-2026-45288
13. GHSA-rfx3-98h7-v3xp, CVE-2026-75513. https://osv.dev/vulnerability/GHSA-rfx3-98h7-v3xp
14. Wolverine CHANGELOG.md, "Unreleased". https://github.com/JasperFx/wolverine/blob/main/CHANGELOG.md
15. Wolverine, TRANSPORT-CAPABILITY-RESEARCH-2026-07-18.md. https://github.com/JasperFx/wolverine/blob/main/TRANSPORT-CAPABILITY-RESEARCH-2026-07-18.md
16. Wolverine, .github/workflows/publish_nugets.yml. https://github.com/JasperFx/wolverine/blob/main/.github/workflows/publish_nugets.yml
17. Wolverine, Directory.Build.props, Directory.Packages.props and git history from 2025-12-07. https://github.com/JasperFx/wolverine
18. RabbitMQ .NET client, LICENSE, README and CHANGELOG. https://github.com/rabbitmq/rabbitmq-dotnet-client
19. NuGet `.nuspec` files for WolverineFx 6.67.1 and its dependencies, and WolverineFx.Marten 6.0.0 and 6.67.1. https://api.nuget.org/v3-flatcontainer/wolverinefx/6.67.1/wolverinefx.nuspec
20. Package signatures read from `.signature.p7s` in each `.nupkg` from https://api.nuget.org/v3-flatcontainer/
21. Brighter repository, LICENCE.txt, CLA.txt, CODEOWNERS, README. https://github.com/BrighterCommand/Brighter and Darker LICENSE.md https://github.com/BrighterCommand/Darker
22. CAP repository, LICENSE.txt and README. https://github.com/dotnetcore/CAP
23. Dapr LICENSE https://github.com/dapr/dapr and https://github.com/dapr/dotnet-sdk, supported pub/sub https://docs.dapr.io/reference/components-reference/supported-pubsub/, pub/sub overview https://docs.dapr.io/developing-applications/building-blocks/pubsub/pubsub-overview/, outbox https://docs.dapr.io/developing-applications/building-blocks/state-management/howto-outbox/, CNCF https://www.cncf.io/projects/dapr/
24. Silverback repository and README. https://github.com/BEagle1984/silverback
25. SlimMessageBus repository, README and docs/Roadmap.md. https://github.com/zarusz/SlimMessageBus
26. EasyNetQ licence.txt and README. https://github.com/EasyNetQ/EasyNetQ
27. OpenSleigh repository. https://github.com/mizrael/OpenSleigh
28. Foundatio LICENSE.txt and README. https://github.com/FoundatioFx/Foundatio
29. KafkaFlow LICENSE and README. https://github.com/Farfetch/kafkaflow
30. Durable Task .NET SDK LICENSE and README https://github.com/microsoft/durabletask-dotnet, Durable Functions extension LICENSE https://github.com/Azure/azure-functions-durable-extension, storage providers https://learn.microsoft.com/en-us/azure/azure-functions/durable/durable-functions-storage-providers
31. Temporal .NET SDK LICENSE and README https://github.com/temporalio/sdk-dotnet, Temporal server LICENSE https://github.com/temporalio/temporal
32. DBOS documentation https://docs.dbos.dev/ and the Dbos.Transact package https://www.nuget.org/packages/Dbos.Transact
33. Aspire LICENSE.TXT https://github.com/microsoft/aspire and packages Aspire.RabbitMQ.Client, Aspire.Azure.Messaging.ServiceBus, Aspire.Hosting.AWS on NuGet
34. AWS Message Processing Framework for .NET, README and LICENSE. https://github.com/aws/aws-dotnet-messaging
35. Azure SDK for .NET, LICENSE.txt. https://github.com/Azure/azure-sdk-for-net
36. AWS SDK for .NET, License.txt. https://github.com/aws/aws-sdk-net
37. CloudEvents C# SDK, LICENSE. https://github.com/cloudevents/sdk-csharp
38. NuGet entries for Saunter, Neuroglia.AsyncApi.Core, ByteBard.AsyncAPI.NET, AsyncAPI.NET, Paramore.Brighter.AsyncAPI, SlimMessageBus.Host.AsyncApi. https://www.nuget.org/
39. MediatR and AutoMapper LICENSE.md https://github.com/LuckyPennySoftware/MediatR, Lucky Penny Software licence and Community licence terms https://luckypennysoftware.com/, "AutoMapper and MediatR Going Commercial", 2025-04-02 https://www.jimmybogard.com/automapper-and-mediatr-going-commercial/, MassTransit 9.3.0 `.nuspec` licence URL, Massient licence (updated 2026-09-17) https://massient.com/license and site https://massient.com/, NuGet version histories for MassTransit, MediatR, AutoMapper
40. Mediator (source-generated) LICENSE. https://github.com/martinothamar/Mediator
41. FluentAssertions LICENSE https://github.com/fluentassertions/fluentassertions, ImageSharp LICENSE https://github.com/SixLabors/ImageSharp, QuestPDF LICENSE.md https://github.com/QuestPDF/QuestPDF, NuGet version histories for FluentAssertions, SixLabors.ImageSharp, QuestPDF and Moq
42. LATTICE, "What LATTICE's runtime needs from a .NET messaging and dependency injection library", docs/developer/notes/research/01-lattice-runtime-requirements.md, 2026-12-07
43. LICENSE files of JasperFx/marten, JasperFx/lamar, JasperFx/jasperfx, JasperFx/weasel. https://github.com/JasperFx
44. Dekaf LICENSE and NuGet entry. https://github.com/thomhurst/Dekaf
