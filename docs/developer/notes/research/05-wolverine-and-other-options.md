<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Wolverine and the other .NET messaging options

2026-12-07

We read Wolverine's licence, source, documentation, packages and advisories, then the other .NET messaging options that the notes on Rebus, MassTransit, NServiceBus and dependency injection do not cover, and the route of generating our own thin layer over the brokers' client libraries. Wolverine is MIT licensed, has no commercial-only package, and is sold around through paid support, a closed monitoring console and paid AI skills by the company of its lead maintainer, who wrote about 86 % of the last year's commits (81 % leaving out merge commits). It covers RabbitMQ, Azure Service Bus and Amazon SQS and SNS with an explicit topology API, a transactional inbox and outbox, sagas and broad interop, and it generates its own handler adapters, which can be pre-generated and committed. It has no advisory of its own, but its storage sibling Marten had two critical SQL injection advisories in 2026. None of the bus libraries we read consumes a RabbitMQ super stream as a single active consumer, which LATTICE's writes path needs, and their source confirms it (section 7). Among the rest, Brighter and Dapr are the candidates that meet the licence and transport constraints, though in Brighter and in the Dapr .NET SDK one person wrote about 73 % of the last year's commits, and the generate-our-own route is the one that fits a model-driven approach most directly, at the cost of writing and owning retries, dead letters, an outbox, idempotent consumers and sagas.

This is a research note. It decides nothing.

Statements cite numbered references. A statement marked **hypothesis** is our inference. Wolverine statements marked "7.0" come from the main branch at commit `202fa8014f1e` of 2026-12-07, which documents 7.0 release candidates, and not from a release [2]. The published documentation site still documents 6.x [4]. Nothing was built or run, and no code from a clone was executed. On 2026-12-07 we cloned each repository the note leans on and checked its claims against the source, tags and history. Section 7 lists each check, and the text below carries the corrections. A reading of code is evidence of what the code says, not of how it behaves at run time. The requirements this note judges against are those of [42].

## 1. Wolverine

### 1.1 The Code Maze article and what has changed since

The article [1] was first written for an early version and updated on 2026-08-12, tested with .NET 10.0.10 and WolverineFx 6.36.0. It shows the mediator (`IMessageBus.InvokeAsync`, `InvokeAsync<T>`), handlers found by convention (a public `Handle` or `Consume` method on a class whose name ends in `Handler`), local queues with `PublishAllMessages().ToLocalQueue(...)`, and names RabbitMQ, Azure Service Bus, SQS and Kafka transports without configuring one. It says the runtime Roslyn compiler ships separately as `WolverineFx.RuntimeCompilation` from 6.x, and compares licences of Wolverine, MediatR and MassTransit.

Since then, as of 2026-12-07:

- WolverineFx moved from 6.36.0 through 6.67.1 (2026-12-06), and 7.0.0 reached release candidate 7 the same day [6]. 7.0.0 itself is not released. NuGet's latest version is 7.0.0-rc.7, and the repository's 7.x tags run from `V7.0.0-alpha.1` (2026-11-12) to `V7.0.0-rc.7` (2026-12-06), apart from a stray `V7.36.1` tag on a commit of 2025-01-13 [2], [6].
- 7.0 targets `net10.0` and `net11.0` and drops `net9.0` (Directory.Build.props line 12, migration guide line 1419), moves to new majors of JasperFx 3, Weasel 10, Marten 10, Npgsql 11 and Microsoft.Data.SqlClient 7, and replaces Confluent.Kafka with a new client, Dekaf, which requires a Kafka 4.0 broker [5c].
- 7.0 changes the production default to pre-generated code (`TypeLoadMode.Static` with an assertion that every generated type exists) and fails start-up without it [5a].
- 7.0 turns message deduplication storage on by default and renames OpenTelemetry meters and metrics, both marked BREAKING, and makes broker-per-tenant tenancy strict and sends the user name with every message by default, two changed defaults the guide lists without that mark [5c] (lines 315, 344, 385, 1325).
- 7.0 runs each handler type for a message type as its own chain, with its own transaction, where 6.x combined them into one chain and one transaction by default, with no way back (marked BREAKING) [5c] (line 699).
- Since 6.41.0 (tag `V6.41.0`, 2026-09-27) a handler that writes through two persistence providers fails to build, because until then such a handler silently lost one of the two writes. The fix is commit `cc6aae194` of 2026-09-27. CHANGELOG.md still lists it under "Unreleased", because the file has not been updated since 2026-09-29, so it is not a guide to what is released [2], [14].

### 1.2 Licence, business model, maintainers, cadence

| Aspect | Finding | Source |
|---|---|---|
| Licence | MIT. The LICENSE file reads "The MIT License (MIT) Copyright (c) Jeremy D. Miller and Contributors". Every WolverineFx package carries the SPDX expression `MIT` on NuGet, in every version we listed. In the source, one `PackageLicenseExpression` of `MIT` in Directory.Build.props (line 11) covers every project, and no project sets another. `src/LICENSE.txt` holds the single line "TODO", unchanged since commit `0d1629709` of 2024-03-06, and no package refers to it. The three other LICENSE files in the tree are MIT texts for a test fixture, a sample and a third-party schema. No `.cs` file carries a licence header | [2], [3], [6] |
| Siblings | JasperFx, Weasel, Lamar and Marten are each MIT by their LICENSE files | [43] |
| Company | JasperFx Software LLC sells support plans at USD 3,000, 6,000 and 15,000 a year, with consulting hours and incident response, all including "AI Skills". Its commercial products are CritterWatch, a monitoring and operations console for Wolverine, Marten, Polecat and Fisher, and the AI Skills, sold alone or bundled | [8], [9] |
| Commercial-only code | None found among the 58 WolverineFx packages the NuGet search returned, all MIT, and no commercial directory or project in the tree at `202fa8014f1e`. CritterWatch is a separate product. The MIT code has a metrics mode for it, `WolverineMetricsMode.CritterWatch`. The 6.x documentation says one feature, distribution of Marten projections across a cluster, "was originally intended to be a commercial add on" and was put in the core instead | [7], [2] docs/tutorials/cqrs-with-marten.md |
| Announced licence change | None found in the repository, its documentation or the vendor pages we read. We could not read the maintainer's blog (rate-limited) or the GitHub discussions (not reachable from this session), so the absence is not verified beyond those sources | [2], [8] |
| Support policy | Community support for the current major only. The previous major gets high-priority and security fixes for 6 months after the next major. Older majors are supported only under a paid plan. The published site gives 5.x an end of life of October 2026, five months after 6.0 | [4], [5d] |
| Maintainers | The NuGet owner of every WolverineFx package, and of JasperFx and Lamar, is one account. Marten has three. Package authors list three people (Directory.Build.props line 5). In the year to 2026-12-07, 4,390 of 5,125 commits on main (86 %) are by the lead maintainer, or 3,004 of 3,728 (81 %) leaving out merge commits, and 143 people committed at least once. Over 36 months the share is 5,411 of 6,634 (82 %), or 4,022 of 5,228 (77 %) without merges, among 240 people. 2,889 of the 5,125 commits of the last year carry a `Co-authored-by` trailer naming an AI coding model, counted as commits with such a line matched case-insensitively. The same person wrote 94 % of JasperFx's and 84 % of Marten's commits without merges in the year | [7], [17], [2] git history, [45], [47] |
| Governance | A company-owned repository with no foundation, no CODEOWNERS file and no SECURITY.md (none in `git ls-files`). Funding is through GitHub Sponsors for the JasperFx organisation (.github/FUNDING.yml) | [2] |
| Release cadence | 388 versions on NuGet since 2022. 199 were published in 2026, 175 of them stable. Majors 1.0 (2023-06-18), 2.0 (2024-03-05), 3.0 (2024-10-16), 4.0 (2025-06-01), 5.0 (2025-10-23), 6.0 (2026-05-21), and 7.0 in release candidates from 2026-11-24. The tags `v1.0.0` and `V2.0.0` to `V6.0.0` sit on commits of those dates. The repository has 332 tags, 176 of them from 2026, so not every NuGet version is tagged. A major every five to nine months, each with items marked BREAKING | [6], [5c], [2] tags |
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

**For reasoning about what runs.** With `Static` mode the code that runs is source in our repository, readable, reviewable and diffable across Wolverine upgrades. `dotnet run -- describe`, `codegen preview` and `capabilities` (a JSON export of settings, message types, endpoints and stores, written to `wolverine.json` by default) report the configuration that conventions produced [5h]. The `capabilities` command is `src/Wolverine/Configuration/Capabilities/CapabilitiesCommand.cs` (line 15), first released in 5.8.0 [2]. The 7.0 production default is set in `src/Wolverine/WolverineOptions.ProductionCodeGeneration.cs` (lines 16 to 19 and 95), called from `HostBuilderExtensions.cs` line 160, and applies only where the application left the mode unset [2]. The behaviour inside the generated adapter still comes from Wolverine's rules and defaults, which change at majors, as `RestoreV5Defaults()` and `RestoreV6Defaults()` show [5c]. **Hypothesis.** A model of a handler step has to include the adapter's behaviour, not only the handler's.

### 1.5 Transports

| Transport | Package downloads | Maturity as we read it | Source |
|---|---|---|---|
| Local queues, TCP | in core | oldest and in core | [5j] |
| RabbitMQ | 3.8 M | mature, interop with MassTransit and NServiceBus | [7], [5k] |
| Azure Service Bus | 2.2 M | mature, sessions, native scheduling and dead letters | [7], [15] |
| Amazon SQS, SNS | 1.1 M, 0.3 M | mature for SQS, FIFO and fair queues, SNS publishes to SQS subscriptions only, other protocols not implemented as of July 2026 | [7], [15] |
| Kafka | 0.85 M | moved to the Dekaf client in 7.0, a single-maintainer MIT library first published in 2026 with 0.24 M downloads. The transport project references Dekaf on main and Confluent's packages at `V6.67.1` (`Wolverine.Kafka.csproj` line 24) | [5c], [7], [44], [2] |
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
- Gaps against [42]. Publisher confirms are off by default as of July 2026 [15]. `UseStreamsAsQueues()` declares application queues with the stream queue type (`RabbitMqTransportExpression.cs` line 566), and they are consumed over AMQP 0.9.1 like any queue. The source has no reference to RabbitMQ.Stream.Client, no `x-stream-offset`, no `x-single-active-consumer`, no super stream and no direct reply-to [2]. The maintainers' own design note lists "Super streams + single-active-consumer" as needing "a second client library and a second protocol" and defers it "indefinitely" [2] GLOBAL-PARTITIONING-NATIVE-MODE-DESIGN.md lines 58 and 173. LATTICE's writes path would need RabbitMQ.Stream.Client beside Wolverine.

**Azure Service Bus.** Azure.Messaging.ServiceBus 7.20.1 [17]. Queues, topics, subscriptions and SQL rules declared and reconciled, sessions for ordered groups, native scheduled enqueue (with cancellation from 7.0), native dead-letter queues with a recovery listener, broker per tenant. As of July 2026 it did not surface prefetch, deferral or the send-via cross-entity transaction [15].

**Amazon SQS and SNS.** AWSSDK.SQS and SNS 4.0.2.14 [17]. Explicit queue attributes, FIFO groups and deduplication, fair queues, native dead-letter queues via redrive, `Buffered` by default since SQS batches, native `DelaySeconds` for delays up to 15 minutes on standard queues with the database scheduler beyond that and for FIFO queues [5m], and a refusal to start when two endpoint names differ only in case, since AWS names are case-sensitive [5j].

### 1.6 Durability, sagas and the Critter Stack

**Inbox and outbox.** Incoming and outgoing envelopes are rows in Wolverine's own tables in the configured store. Stores are PostgreSQL, SQL Server, MySQL, SQLite, Oracle, RavenDB, CosmosDB, Redis (with a warning that a cache may lose saga data), and through integrations Marten (PostgreSQL), Polecat (SQL Server) and Fisher (SQLite), the three document and event stores of the "Critter Stack", and EF Core [5q], [5r]. In the relational stores they are `wolverine_incoming_envelopes`, `wolverine_outgoing_envelopes` and `wolverine_dead_letters` (`src/Persistence/Wolverine.RDBMS/DatabaseConstants.cs` lines 22 to 24). When a handler runs inside transactional middleware, its messages are stored in the same database transaction as its own work. A handler without that middleware stores each cascaded message after it returns, and a store failure discards the outgoing message, with an error logged, while the incoming one is marked handled [5q] (lines 147 to 155). This is still the default in 7.0. The opt-in `PersistOutgoingMessagesBeforeCompletion` stores them before completion, is off by default (`src/Wolverine/DurabilitySettings.cs` lines 267 to 277), and first appears in `V7.0.0-rc.2` (commit `f726019d9`, 2026-11-27), so no stable release has it [2]. Atomicity across two persistence providers in one handler "remains unsupported" [14]. Logical deduplication by a message id has its own table and is on by default in 7.0 [5c], [5s].

**Marten and PostgreSQL.** Wolverine does not require Marten or PostgreSQL. The download counts and the documentation's examples show they are the main path, with `WolverineFx.Postgresql` second only to the core package [7]. Marten integration adds event-sourced aggregates, projections distributed across nodes and event-sourced sagas.

**Sagas.** A saga is a class deriving from `Wolverine.Saga` with `Start`, `Handle`, `NotFound` and, from 7.0, `Compensate` methods by convention. Its state is the object itself, persisted by Marten, EF Core, "lightweight" tables in the relational stores, RavenDB, CosmosDB, or as an event stream in Marten, Polecat or Fisher [5g]. Timeouts are scheduled `TimeoutMessage` subclasses. Concurrency is optimistic (version, revision, change vector or ETag by store) or avoided by partitioned sequential processing [5g]. From 7.0, `dotnet run -- saga-flow` draws each saga as a Mermaid diagram of the messages it handles and what each method sends or schedules [5g].

**Multi-tenancy, leadership and agents.** A database per tenant, or a broker or virtual host per tenant. One node holds a leadership lock in the message store and assigns "agents" (inbox and outbox recovery, scheduled message polling per tenant database, exclusive listeners, projection distribution) across nodes. From 7.0 a node can be given HTTP-only, messaging or durability workloads [5t], [5u].

### 1.7 Dependency injection

Wolverine 1.x and 2.x replaced the container with Lamar, JasperFx's own. From 3.0 (2024-10) it uses the .NET `IServiceProvider` and can be bootstrapped with `AddWolverine()`. The guide says any container that conforms to the .NET DI behaviour should work, "but Wolverine has only been tested against the default `ServiceProvider`" [5c] (lines 1846 to 1848). WolverineFx 6.67.1 does not depend on Lamar [19], and the core project on main references no Lamar package [2]. Lamar itself had one release in 2026, 16.0.0 on 2026-05-29, targeting `net9.0` and `net10.0` [6], [46]. Its repository at its head commit, `7361b4c2` of 2026-05-28, announces no discontinuation. The README describes Lamar as a "Fast Inversion of Control Tool" and says "While Lamar is open source, JasperFx Software offers paid support and consulting contracts", and neither the README nor the documentation source has a deprecation or end-of-maintenance notice [46]. Its last tag is `v15.0.1` of 2025-07-20, so 16.0.0 is untagged.

The limit is that the code generator reads the service registrations to inline construction. From 6.0, a registration it cannot see through, such as a lambda factory with scoped or transient lifetime, makes start-up fail with `InvalidServiceLocationException` unless the type is listed for service location or the policy relaxed [5a], [5c]. In the source the default is `ServiceLocationPolicy.NotAllowed` (`src/Wolverine/WolverineOptions.cs` line 516), and the exception is thrown from `src/Wolverine/Configuration/Chain.cs` line 671 [2]. **Hypothesis.** This rewards one explicit composition root with plain registrations, which suits a generator, and penalises factories.

### 1.8 Serialisation, envelope and interop

The default serialiser is System.Text.Json. Newtonsoft.Json moved to `WolverineFx.Newtonsoft` in 6.0, but the RabbitMQ, Azure Service Bus and SQS packages still depend on it for MassTransit and NServiceBus wire compatibility [5c], [19]. MessagePack, MemoryPack and Protobuf serialisers exist as packages [7].

On the wire, Wolverine writes headers `id`, `correlation-id`, `conversation-id`, `causation-id`, `message-type`, `content-type`, `saga-id`, `tenant-id`, `reply-uri`, `attempts`, `sent-at`, `group-id`, `deduplication-id`, `partition-key`, `user-name` and others [2] src/Wolverine/EnvelopeConstants.cs. The message type name defaults to the .NET full type name and can be aliased [5v].

- **Python and other non-.NET peers.** A Python publisher can send plain JSON to a queue whose endpoint declares `DefaultIncomingMessage<T>()`, or set `message-type` to the alias. A Python consumer receives JSON with the headers above [5k]. Custom envelope mappers per transport allow any other header scheme.
- **CloudEvents.** Supported per endpoint on RabbitMQ, Azure Service Bus, SQS, SNS and Kafka, but only in the structured JSON mode, where the message is embedded in a CloudEvents JSON document [5l], [2] src/Wolverine/Runtime/Interop/CloudEventsMapper.cs. The mapper (line 107) is a serialiser that writes and reads the JSON document, and the only `ce_` or `ce-` attribute headers in the source are in tests that feed foreign records to the Kafka and NATS transports [2]. LATTICE publishes CloudEvents in the AMQP binary mode [42], which would need a custom mapper.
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
| Marten | GHSA-vmw2-qwm8-x84c, CVE-2026-45288, critical, published 2026-05-14 | SQL injection through the full-text search `regConfig` parameter. OSV gives fixed in 8.37.0 and NVD 8.36.1. The repository settles it. The fix is commit `626249656` of 2026-05-08, "Reject non-identifier regConfig values in full-text search (SQL injection fix)", and the first tags that contain it are `V8.37.0` (2026-05-09) and `V9.0.0`. `V8.36.0` does not, and no 8.36.1 exists as a tag or on NuGet, so the fixed version is 8.37.0 and NVD's is wrong [12], [45]. The same flaw came back on the `ts_rank` ordering path that, by the fixing commit's message, was added in 9.31.0. Commit `2f98a4e2f` of 2026-09-22 fixed it, first in `V9.39.0`, and OSV has no advisory for it, so 9.31.0 to 9.38.x are affected without a published advisory (by the commit message, not verified by a test) [45] |
| Marten | GHSA-rfx3-98h7-v3xp, CVE-2026-75513, critical, published 2026-09-17 | SQL injection through unescaped string literals in LINQ and tenant-management paths. Affected 7.0.0 to before 8.37.4 and 9.0.0 to before 9.13.0. Fixed versions were published on 2026-07-08, before disclosure. WolverineFx.Marten 6.0.0 allowed Marten 9.0.0, and 6.67.1 requires 9.58.0 [13], [19] |
| Npgsql | GHSA-x9vc-6hfv-hg8c, CVE-2024-32655, high | protocol message size overflow, fixed in 8.0.3 and backports. Wolverine 6.67.1 resolves 9.0.4 |
| RabbitMQ.Client, Azure.Messaging.ServiceBus, Azure.Core, AWSSDK.SQS, AWSSDK.SimpleNotificationService | none | OSV |
| Azure.Identity | CVE-2023-36414 high (fixed 1.10.2), CVE-2024-35255 moderate (fixed 1.11.4 for the NuGet package, by the OSV record), CVE-2024-29992 moderate (fixed 1.11.0) | the tree resolves 1.17.0 |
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

- Handlers. Conventional discovery can be turned off and handler types registered explicitly, so a generator can emit the exact list [5e], through `DisableConventionalDiscovery()` and `IncludeType()` (`src/Wolverine/Configuration/HandlerDiscovery.cs` lines 157, 411 and 420) [2].
- Routing. Per message type, to named exchanges, queues, topics or subscriptions, with conventional routing left off [5k]. `ToRabbitExchange` is `RabbitMqTransportExtensions.cs` line 323, conventional routing is the opt-in `UseConventionalRouting` (`RabbitMqTransportExpression.cs` line 205), and an exchange is `Fanout` unless set (`RabbitMqExchange.cs` line 63) [2].
- Topology. Exchanges, queues, bindings, queue types, dead-letter targets and SQL rules, declared in code or provisioned by a resource step, which a generator can write from a descriptor such as AsyncAPI or LATTICE's topology JSON [5n], [42].
- Policies. Endpoint mode, parallelism, ordering, error rules and retries per endpoint or message type, in code.
- Verification. `capabilities` exports the resolved configuration as JSON, which a check can compare with the model [5h]. **Hypothesis.** That gives a drift test between model and runtime that most libraries lack.

**What stays implicit.** The adapter Wolverine generates carries defaults (transactions applied automatically, cascading after commit, retries, deduplication on by default in 7.0) that change at majors. Committed generated code makes them visible but not ours. A generator of ours and Wolverine's generator are then stacked, and a Wolverine upgrade can change behaviour without a change to our model (**hypothesis**, supported by the BREAKING lists in [5c]).

**Sagas against a TLA+ state machine.** A Wolverine saga has no declared state set or transition relation. States are whatever fields the class holds, transitions are method bodies, and the only structural description is the `saga-flow` diagram of messages in and out [5g]. A generator could emit a saga class whose state is an explicit enumeration and whose `Handle` methods switch on it, one method per action of the specification, with timeouts as `TimeoutMessage`s. Wolverine would not enforce the transition relation, so a test generated from the model would have to. Scheduling reads the registered `TimeProvider` from 7.0 [5c], so time can be an input as PRI-56 requires, though the generated saga code sets `LastModified` from the clock [5g], as `DateTimeOffset.UtcNow` (`src/Wolverine/Persistence/Sagas/StampSagaLastModifiedFrame.cs` line 58). The `Saga` base class (`src/Wolverine/Saga.cs` lines 11 to 71) holds only a version, `LastModified`, `CompletedAt` and timeout ids, with no state or transition construct [2].

**Outbox and cascading messages against a modelled atomic step.** With a durable inbox, transactional middleware and the saga or state in the same database as Wolverine's envelope tables, one handler invocation commits the state change, the outgoing messages and the inbox mark together. That maps to one atomic action in a model, followed by a separate relay action per outgoing message. Outside that configuration it does not hold. Without transactional middleware, outgoing messages can be lost unless 7.0's opt-in, off by default, is set [5q]. Across two stores it is unsupported [14]. From 7.0, several handler types for one message type each run in their own transaction, so one message is then several atomic steps [5c]. Where the authoritative state lives in an RDF store, as in LATTICE, Wolverine's outbox would sit in a separate relational store, which is the dual write that requirement 14 of [42] rules out, unless we wrote an `IMessageStore` for the RDF store (**hypothesis** on effort, a large piece of work).

**Pure-function handlers.** A static `Handle` that takes the message and loaded state and returns new state, events, side-effect values and outgoing messages is the documented style, including in F# [5f], [5i]. That is close to a decider, a function a model can name as an action and a property test can drive. The pure function covers the handler only. Loading, saving, cascading, retry and deduplication are in the generated adapter, so model-based tests of the whole step need tracked sessions or the generated code under test.

## 2. Other options

### 2.1 Summary

| Option | Licence (from the licence file) | Maintenance as of 2026-12 | RabbitMQ | Azure | AWS | Outbox | Sagas or workflow | Advisories found |
|---|---|---|---|---|---|---|---|---|
| Brighter, Darker | MIT, MIT [21] | Brighter 10.8.2 on 2026-11-23, 18 releases in 12 months, 37 committers, four code owners, one of whom wrote 73 % of the year's commits [48]. Darker 5.0.0 on 2026-11-30 | yes, two clients | Service Bus | SQS and SNS, SDK v3 and v4 | yes, many stores | a small workflow package, Paramore.Brighter.Mediator | none |
| DotNetCore.CAP | MIT [22] | 10.1.0 on 2026-12-02, 34 commits by 15 people in 12 months [49] | yes | Service Bus | SNS to publish, SQS to consume [56] | yes, its own tables | none | none |
| Dapr (.NET SDK and runtime) | Apache-2.0 [23] | SDK 1.19.1 on 2026-11-10, CNCF graduated 2024-10-30. One author wrote 73 % of the SDK's year of commits [51] | component, stable, classic or quorum queues only [52] | Service Bus queues and topics, stable | SNS and SQS, stable | yes, for state written through Dapr | Dapr Workflow | runtime has several, SDK none |
| Silverback | MIT [24] | 5.10.2 on 2026-12-05, one main author | stopped at 4.7.0 | no | no | yes | no | none |
| SlimMessageBus | Apache-2.0 [25] | 3.6.1 on 2026-11-02 on NuGet, with tags 3.6.2 and 3.7.0 since, one main author [50] | yes | Service Bus, Event Hubs | SQS and SNS | yes, SQL, PostgreSQL, MongoDB | no | none |
| EasyNetQ | MIT [26] | 8.1.11 on 2026-10-14, 9.0 in beta | only RabbitMQ | no | no | no | no | none |
| OpenSleigh | Apache-2.0 [27] | 3.3.0 on 2026-02-13, 3.3 thousand downloads | yes | not in 3.x | no | yes | sagas only | none |
| Foundatio | Apache-2.0 [28] | 13.0.5 on 2026-10-14 | messaging | Service Bus | SQS queues | no | no | none |
| KafkaFlow | MIT [29] | 4.2.0 on 2026-03-12 | no | no | no | no | no | none |
| Azure Functions, Durable Task | MIT [30] | active | trigger, extension last released 2025-06 | native | no | no | orchestrations | none |
| Temporal .NET SDK | MIT, server MIT [31] | 1.22.0 on 2026-11-10 | not applicable | not applicable | not applicable | not applicable | workflows | server has several |
| DBOS | no official .NET SDK [32] | community alpha | not applicable | not applicable | not applicable | not applicable | workflows | not applicable |
| .NET Aspire integrations | MIT [33] | 17.0.1 on 2026-12-03 | client wiring | client wiring | AWS hosting | no | no | none |
| AWS Message Processing Framework | Apache-2.0 [34] | 1.6.0 on 2026-08-10 | no | no | SQS, SNS, EventBridge | no | no | none |
| Raw clients and our own layer | Apache-2.0 OR MPL-2.0, MIT, Apache-2.0 [18], [35], [36] | maintained by the broker vendors | yes, also streams | yes | yes | we write it | we write it | see 2.6 |

### 2.2 Brighter and Darker

Brighter is a command processor and message bus with a mediator, outbox and inbox, and "service activator" consumers. Darker is its query-side counterpart. Its transports are RabbitMQ (separate synchronous and asynchronous gateways), Azure Service Bus, SQS and SNS for AWS SDK v3 and v4, Kafka, GCP Pub/Sub, Redis, MQTT, PostgreSQL and SQL Server queues and RocketMQ. Outboxes and inboxes exist for PostgreSQL, SQL Server, MySQL, SQLite, DynamoDB, MongoDB, Firestore and Spanner, and schedulers for Quartz, Hangfire, AWS, Azure and TickerQ. It has CloudEvents support in both the binary and the JSON content modes (`src/Paramore.Brighter/Transforms/Transformers/CloudEventFormat.cs` lines 13 to 29), writing the attributes on RabbitMQ as `cloudEvents_*` headers (`src/Paramore.Brighter.MessagingGateway.RMQ.Async/HeaderNames.cs` lines 105 to 140), as the AMQP binding names them, and on Azure Service Bus as `cloudEvents:*` properties [48]. It also has an AsyncAPI package and a MassTransit message transformer. The workflow package, `src/Paramore.Brighter.Mediator`, is 12 source files first committed on 2025-07-07, with an in-memory state store and an in-memory job channel as its only implementations in the repository, about 28 test files under `tests/Paramore.Brighter.Core.Tests/Workflows`, and 9 commits by five people [48]. **Hypothesis.** That is early, not production-hardened, since no durable state store ships with it. Its RabbitMQ queue types are `Classic` and `Quorum` only (`QueueType.cs` lines 41 and 51), and the source has no stream, super stream or single active consumer support [48]. Contributors sign a CLA [21]. Its clause 2.3, "Outbound License", binds the project to license each contribution "only under the terms of the license or licenses which We are using on the Submission Date" (CLA.txt line 36) [48]. No saga in the MassTransit or Wolverine sense. Handlers are registered explicitly through `SubscriberRegistry` or by assembly scan, and pipelines are attribute-declared middleware.

**Verdict.** Meets the licence and transport constraints, with four code owners and 37 committers in the year, though one of them wrote 73 % of the year's commits without merges (70 % over 36 months), so the bus factor is closer to Wolverine's than the code owners suggest [48]. An explicit registration style and CloudEvents binary mode. Missing sagas, and no RabbitMQ stream consumer. A candidate.

### 2.3 DotNetCore.CAP

CAP is an outbox-first event bus. Publishing within an `ICapTransaction` writes the message to CAP's own "published" table in the application database, and a dispatcher sends it. Subscribers are attribute-marked methods, and received messages are stored for retry. Transports include RabbitMQ, Kafka, Azure Service Bus, AWS, NATS, Redis Streams and Pulsar, and storage includes SQL Server, PostgreSQL, MySQL, MongoDB and SQLite. It has delayed publishing and a dashboard, and no sagas [22]. Downloads are high (15.8 million). Commits in the last year are few, 34 by 15 people, 32 without merges, of which the main author wrote 19 under several names. Over 36 months that author wrote 141 of 205 [49]. The RabbitMQ transport takes a free-form `QueueType` string passed as `x-queue-type` (`src/DotNetCore.CAP.RabbitMQ/CAP.RabbiMQOptions.cs` line 136, `RabbitMQConsumerClient.cs` line 127), so a stream-type queue could be declared and read over AMQP 0.9.1, but nothing uses the stream protocol, super streams or single active consumer, and the source has no CloudEvents support [49]. The AWS transport, package `DotNetCore.CAP.AmazonSQS`, uses both SNS and SQS. It publishes each message to an SNS topic named after the message, creating the topic if absent, and consumes from one SQS queue per consumer group, which it creates, subscribes to those topics with protocol `sqs` and grants SNS a send policy on. A message is acknowledged by deleting it from the queue and rejected by setting its visibility time-out to 3 seconds [56].

**Verdict.** Meets licence and transports. Its outbox is its own tables, so it cannot write the outbox into an RDF store. Low recent activity and no sagas. Possible for simple event publishing, weak for LATTICE's modelled steps.

### 2.4 Dapr

Dapr is a sidecar runtime with language SDKs. The .NET SDK talks to the sidecar over HTTP or gRPC, and the sidecar talks to the broker through components. The pub/sub components for RabbitMQ, Azure Service Bus queues and topics, and AWS SNS and SQS are all certified stable, and Kafka, Pulsar, MQTT and others are available [23]. Every message is wrapped in a CloudEvents 1.0 envelope by default, which can be turned off for peers that do not use Dapr. Delivery is at least once [23]. The SDK knows CloudEvents only as the structured `application/cloudevents+json` content type (`src/Dapr.Client/Constants.cs` line 22) [51]. The runtime's RabbitMQ component accepts only `classic` and `quorum` queue types (`pubsub/rabbitmq/metadata.go` lines 188 to 190) and sets `x-single-active-consumer` on a subscription's queue when its metadata asks (`pubsub/rabbitmq/rabbitmq.go` lines 507 to 509), with no stream or super stream support [52]. So Dapr offers single active consumer on an ordinary queue, not on a super stream. Its transactional outbox covers state written through Dapr's state API, by writing an intent to an internal topic, committing the state and a marker together, then publishing after checking the marker [23]. Dapr Workflow is built on the Durable Task engine. Dapr is Apache-2.0 and a CNCF project since 2021, graduated on 2024-10-30 [23].

Advisories are in the runtime, not the SDK. CVE-2026-41491 (high, service invocation ACL bypass by path traversal, fixed in 1.15.14, 1.16.14, 1.17.5), CVE-2026-59096 (high, Sentry OIDC discovery poisoning when not configured with allowed hosts), GO-2026-6990 (the operator disclosed other apps' secrets, fixed in 1.17.18, 1.18.9, 1.19.0-rc.7), and three older moderate ones on API tokens [10], [11].

**Verdict.** Neutral across languages, since Python and .NET talk to the same sidecar, and governed by a foundation. The outbox does not cover state in our own stores, the sidecar is an extra process with its own security surface, and the topology belongs to components rather than to our descriptor (**hypothesis** on how far component metadata can express LATTICE's topology). A candidate for de-coupling across languages, not for RabbitMQ streams.

### 2.5 The rest

- **Silverback.** Kafka and MQTT first, with outbox, storage-backed offsets and locks and in-memory test brokers. The RabbitMQ package stopped at 4.7.0, and there are no Azure or AWS transports [24]. Out on transports.
- **SlimMessageBus.** A light bus with transports for Kafka, RabbitMQ, Azure Service Bus and Event Hubs, SQS and SNS, Redis, MQTT, NATS, PostgreSQL and SQL, an outbox plugin and an AsyncAPI plugin. No sagas, and OpenTelemetry is on its roadmap (docs/Roadmap.md line 12). 58 of 62 commits in the last year are by its author, and 187 of 233 over 36 months [25], [50]. Its RabbitMQ consumer passes free-form queue arguments (`RabbitMqConsumerBuilderExtensions.cs` line 40), so `x-single-active-consumer` could be set on an ordinary queue, but the source has no stream client, super stream or CloudEvents support [50]. Licence and transports fit, bus factor one.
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

- RabbitMQ.Client 7 is dual-licensed Apache-2.0 or MPL-2.0. The LICENSE file says the library "is dual-licensed under the Apache License v2 and the Mozilla Public License v2.0", with both texts beside it, and the project declares `Apache-2.0 OR MPL-2.0` (`projects/RabbitMQ.Client/RabbitMQ.Client.csproj` line 16) [54]. Version 7 has an asynchronous API (`IChannel`, `BasicPublishAsync`), publisher confirmation tracking in the client, and OpenTelemetry tracing reviewed in 7.3.0 (tag of 2026-11-18). Only the latest 7.x minor is supported, and 6.x is end of life (README.md line 24) [18], [54]. One maintainer wrote 76 % of the year's commits without merges, among 18 authors [54].
- RabbitMQ.Stream.Client (1.13.0, tag of 2026-11-16) and RabbitMQ.AMQP.Client (1.5.0, for AMQP 1.0 on RabbitMQ 4) are declared `Apache-2.0 AND MPL-2.0` on NuGet [7], [18]. For the stream client the expression contradicts its own files. Its LICENSE file uses the same "dual-licensed" wording as RabbitMQ.Client's, each source file's header says "This source code is dual-licensed under the Apache License, version 2.0, and the Mozilla Public License, version 2.0", and the `AND` expression entered the project file in commit `b833506` of 2025-05-21, "switch to license expression" (`RabbitMQ.Stream.Client/RabbitMQ.Stream.Client.csproj` line 16) [53]. **Hypothesis.** The vendor means a choice, as for RabbitMQ.Client, and the `AND` is a slip, but only the vendor can settle it, and until then the package metadata asks for both licences. We did not clone the AMQP 1.0 client. One maintainer wrote 75 % of the stream client's commits in the year, among 7 authors [53]. The stream client consumes super streams with a single active consumer (`RabbitMQ.Stream.Client/Reliable/Consumer.cs` lines 56 and 92, `IsSuperStream` and `IsSingleActiveConsumer`) [53], which none of the bus libraries we read does (section 7), as the writes path needs [42].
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
| ImageSharp | 3.0.0 under the Six Labors Split License | 2023-03-01 | 2.x stayed Apache-2.0, still patched in 2025. In the repository, commit `cb3d073fa` of 2022-06-28 replaced the Apache-2.0 LICENSE with the Split License, first released in tag `v3.0.0` (2023-03-01), and tag `v2.1.13` (2025-11-25) still has Apache-2.0 | [41], [55] |
| QuestPDF | 2023.4.0 under a Community and Professional dual licence | 2023-05-04 | 2022.12.x stayed MIT, patched into 2024. Commit `6796d4a1` of 2023-04-28 replaced the MIT LICENSE.md with community and professional licence files, first in tag `2023.4`, and tag `2022.12.15` (2024-02-07) has MIT | [41], [55] |
| Moq | 4.20.0 to 4.20.2 unlisted, 4.20.69 republished with BSD-3-Clause unchanged | 2023-08 | not a licence change, license.txt is BSD-3-Clause at `v4.18.4` and `v4.20.69`. The repository shows commit `6057dd2` of 2023-08-04, "Add SponsorLink support", in tags `v4.20.0` and `v4.20.1`, and commit `a7dcd43` of 2023-08-09, "Remove SponsorLink since it breaks MacOS restore", in `v4.20.2`. NuGet lists 4.20.0 to 4.20.2 as unlisted. The reason for unlisting is not recorded in the repository | [41], [55] |
| FluentAssertions | 8.0.0 under the Xceed Community License Agreement for non-commercial use | 2025-01-14 | 7.x stays Apache-2.0, 7.2.1 published 2026-02-07. Commit `df7e9bf8` of 2025-01-14, "Update ownership and license", replaced the Apache-2.0 LICENSE with the Xceed agreement, and tag `7.2.1` has Apache-2.0 | [41], [55] |
| MediatR, AutoMapper | 13.0.0 and 15.0.x under RPL-1.5 or a commercial licence, announced 2025-04-02 | 2025-07-02, 2025-07-11 | 12.5.0 and 14.x stayed Apache-2.0 and MIT. Commits `3c7ae4d` (MediatR) and `0d390e5a` (AutoMapper), both "vNext" of 2025-07-02, replaced Apache-2.0 and MIT with a LICENSE.md naming RPL-1.5, and added a licence key validator to the code | [39], [55] |
| MassTransit | 9.0.0 under a commercial subscription licence by Massient, Inc. with perpetual rights to the last version licensed, and a 100 % discount for which organisations under USD 1 million gross annual revenue "may qualify", on application, as the vendor's FAQ read in note 04's first pass states. No source in reach on 2026-12-07 restates it (note 04, sections 1.1, 14) | 2026-01-06 | 8.x stays Apache-2.0, "unsupported" under the new agreement, and 8.5.12 was still published on 2026-10-21. The public repository has no 9.x tag. Its default branch ends at `v8.5.12` (2026-10-09) with `Apache-2.0` in Directory.Build.props, so 9.x is not developed there | [39], [55] |

**Warning signs that preceded them.** In every case we found one owner, a person or a company, holding the copyright and the NuGet account. Most had a paid tier first, consulting or support (MassTransit, MediatR, AutoMapper) or a commercial sibling product (ImageSharp). Several had wide adoption with few active maintainers. Wolverine shows the same signs, with one company, one dominant maintainer, paid support, commercial companion products, and one feature once planned as a paid add-on [8], [2]. No change is announced. Its MIT licence would let anyone fork the last MIT version, as the earlier licences of MassTransit 8 and MediatR 12 allow for those.

**Ways to limit exposure.**

- Keep an abstraction of our own over the bus, so a change of library touches adapters, not handlers. **Hypothesis.** It is cheaper when handlers are pure functions.
- Pin exact versions with lock files and review upgrades, which LATTICE already records [42].
- Prefer permissive licences with several maintainers or a foundation (the broker vendors' SDKs, Dapr in CNCF, Brighter with four code owners), and check that a fork is practical (MIT or Apache-2.0, buildable, no proprietary build step).
- Generate the integration code from our model, so the code that a licence would govern is ours and only the brokers' client SDKs are third party.

## 4. Findings, weaknesses and risks against the goals

| Option | Strengths | Weaknesses | Risks |
|---|---|---|---|
| Wolverine | MIT with no commercial-only package [3], [7]. RabbitMQ, Service Bus and SQS with explicit topology, delivery modes, ordering by group, rich error policies [5j]-[5p]. Committed generated code and a configuration export [5a], [5h]. Pure-function handlers including F# [5f], [5i]. MassTransit, NServiceBus and structured CloudEvents interop [5l] | outbox in its own tables, not the RDF store [5q]. No RabbitMQ stream consumer or super stream [2]. CloudEvents binary mode not built in [2]. Sagas without an explicit state machine [5g]. AOT incomplete [5b] | one maintainer and one company [17], a major every five to nine months with breaking changes [6], [5c], two silent-loss defects, one fixed in 6.41.0 and the other only an opt-in that is off by default in 7.0 [14], [5q], critical advisories in the Marten sibling and an unadvised recurrence of one [12], [13], [45], commercial companion products (**hypothesis** on licence drift, nothing announced) |
| Brighter | MIT, four code owners, CLA [21]. All three clouds, many outbox stores, CloudEvents binary and JSON modes, AsyncAPI package [21], [48] | no saga in the usual sense, workflow package with in-memory stores only [48]. No RabbitMQ stream consumer [48] | one author wrote 73 % of the year's commits [48]. The CLA's outbound clause limits each contribution to the licence in use when it was submitted, so it does not on its own permit relicensing contributions [48] |
| DotNetCore.CAP | MIT, all three clouds, simple outbox [22] | own outbox tables, no sagas, low recent activity [22] | maintenance slowing (**hypothesis** from 34 commits in a year, against 205 without merges over 36 months [49]) |
| Dapr | Apache-2.0, CNCF graduated, the same API from Python and .NET, CloudEvents by default, stable components for RabbitMQ, Service Bus and SNS/SQS [23] | outbox only for Dapr state, a sidecar to run and secure, topology in components [23] | runtime advisories in 2026 [10], [11] |
| SlimMessageBus | Apache-2.0, all three clouds, outbox and AsyncAPI plugins [25] | no sagas, no OpenTelemetry yet [25] | bus factor one [25] |
| Temporal | MIT SDK and server, a workflow model close to a trace [31] | replaces the broker for workflows, native Rust core in the SDK [31] | server advisories [10], a separate service to run |
| Raw clients and our own layer | every behaviour named by our model, one generator for .NET, Python and Java, licences of broker vendors only [18], [35], [36], [37] | we write and own retries, dead letters, outbox, idempotency, sagas, scheduling and a harness | correctness of redelivery, confirms and recovery is ours (**hypothesis** on effort, see 2.6) |

## 5. What we could not verify

- The GitHub web pages and API were not reachable from this session, so Wolverine's releases page, discussions, issue tracker and repository security advisories were not read directly. Releases were read from NuGet and the repository's tags, and advisories from OSV and NVD, which include reviewed GitHub advisories. A clone cannot show discussions, issues or unpublished advisories.
- The maintainer's blog returned rate-limit errors, so any licence statement made there is not verified. The repository holds none.
- Why Moq's 4.20.0 to 4.20.2 were unlisted. The repository shows SponsorLink added in 4.20.0 and removed in 4.20.2 because it "breaks MacOS restore", but unlisting is a NuGet action the repository does not record.
- Whether RabbitMQ.Stream.Client's `Apache-2.0 AND MPL-2.0` expression is intended, against its LICENSE file and source headers, which say dual-licensed. Only the vendor can settle it.
- Run-time behaviour. Every finding from source in section 7 is a reading of code and documentation, not a test.
- Performance of any option under comparable load. No independent benchmark was found.
- Whether Dapr component metadata can express LATTICE's topology (dead-letter targets, super streams, direct reply-to).

## 6. Open questions

1. Is an outbox in a store other than the authoritative RDF store acceptable for any message kind, which would let Wolverine, Brighter or CAP manage it, or must every outbox record sit in the authoritative store, which points to our own layer or a custom message store (requirement 14 of [42])?
2. Is a sidecar per process (Dapr) acceptable for LATTICE's deployments, given that it would also serve the Python components?
3. Should the writes path use RabbitMQ.Stream.Client directly whatever bus is chosen for the rest, since no bus we read consumes super streams?
4. Would we accept a library whose generated adapter is committed beside our generated handlers, or should only our generator emit code?
5. How much weight does a dominant single maintainer carry against features, given that the MIT licence allows a fork?
6. Should LATTICE's model name the message kinds that need sagas, so that the cost of hand-written sagas can be estimated before choosing?

## 7. Verification from source, 2026-12-07

We cloned each repository with `git clone`, read files at the commits named in the references, and read tags and history with `git log`, `git tag --contains` and `git merge-base --is-ancestor`. Author counts are `git shortlog -sn` over 12 months (since 2025-12-07) and 36 months (since 2023-12-07) on the default branch, with and without merge commits, merging one person's several names where the email address showed it. Nothing was built or run.

| Claim | Verdict | Evidence |
|---|---|---|
| Wolverine is MIT, with no commercial-only directory or package | confirmed | LICENSE, Directory.Build.props line 11, no other licence expression or licence header in the tree [2] |
| `src/LICENSE.txt` holds only "TODO" | confirmed, and it is unused by packaging | the file, unchanged since `0d1629709` (2024-03-06) [2] |
| Majors 1.0 to 6.0 on the dates given | confirmed | tags `v1.0.0`, `V2.0.0` to `V6.0.0` [2] |
| 199 releases in 2026 | confirmed from NuGet | 199 versions, 175 stable. Tags in 2026 number 176, so tags are incomplete [2], [6] |
| 7.0 is in release candidates | confirmed, not released | latest NuGet version and tag `V7.0.0-rc.7` (2026-12-06) [2], [6] |
| 7.0 breaking changes in the migration guide | corrected | user name relay and strict broker tenancy are changed defaults without the BREAKING mark. Added the BREAKING change to one chain and transaction per handler type [5c] |
| Lead maintainer share 86 % of 5,125 commits, 143 committers | confirmed, refined | 4,390 of 5,125, 81 % without merges, 77 % over 36 months without merges [2] |
| 2,886 of 5,125 commits with an AI co-author trailer | corrected to 2,889 | commits with a `Co-authored-by` line naming an AI model, matched case-insensitively. We could not reproduce the earlier figure's method [2] |
| Pre-generated code is the 7.0 production default | confirmed | `WolverineOptions.ProductionCodeGeneration.cs` lines 16 to 19 and 95 [2] |
| `capabilities` export | confirmed | `CapabilitiesCommand.cs` line 15, in releases since 5.8.0 [2] |
| Explicit handler registration and routing | confirmed | `HandlerDiscovery.cs` lines 157 and 411, `RabbitMqTransportExtensions.cs` line 323 [2] |
| Sagas have no declared state machine | confirmed | `Saga.cs` lines 11 to 71 [2] |
| Outbox tables, atomic only with transactional middleware in one database | confirmed | `DatabaseConstants.cs` lines 22 to 24, durability guide lines 147 to 155 [2], [5q] |
| Silent loss of a cascaded message, fixed in 7.0 | corrected | still the default at the head of main. The opt-in, off by default, first appears in `V7.0.0-rc.2` (`f726019d9`) [2] |
| Silent loss of one of two providers' writes, unreleased | refuted | fixed by `cc6aae194`, released in 6.41.0 (2026-09-27). CHANGELOG.md's "Unreleased" heading is stale [2], [14] |
| CloudEvents structured JSON only | confirmed | `CloudEventsMapper.cs` line 107, no binary-mode headers outside tests [2] |
| Kafka moves from Confluent.Kafka to Dekaf in 7 | confirmed | `Wolverine.Kafka.csproj` line 24 on main and at `V6.67.1` [2] |
| Default container only, service location refused | confirmed | migration guide lines 1846 to 1848, `WolverineOptions.cs` line 516, `Chain.cs` line 671 [2] |
| RabbitMQ streams | refined | stream-type queues declared and read over AMQP 0.9.1, no stream client, super stream or single active consumer, deferred by the maintainers [2] |
| Marten CVE-2026-45288 fixed version | settled, 8.37.0 | fix `626249656`, first in `V8.37.0` and `V9.0.0`, no 8.36.1 exists [45] |
| Marten regConfig injection | new | recurred on the ordering path from 9.31.0, fixed by `2f98a4e2f` in 9.39.0, with no advisory in OSV [45] |
| Lamar discontinued | refuted at the repository head | README at `7361b4c2` offers paid support and has no discontinuation notice, 16.0.0 released 2026-05-29 [46] |
| Brighter workflow maturity | settled as early (**hypothesis** on maturity) | 12 files, in-memory stores only, first committed 2025-07-07 [48] |
| Brighter's CLA permits relicensing | refuted for contributions | CLA.txt clause 2.3, line 36 [48] |
| Brighter several maintainers | refined | four code owners, one author at 73 % [48] |
| CAP's recent activity | confirmed | 34 commits by 15 people in 12 months [49] |
| CAP's AWS transport, SQS only or SNS with SQS | settled, SNS to publish and SQS to consume | at `v10.1.0`, `DotNetCore.CAP.AmazonSQS.csproj` lines 15 and 16 reference `AWSSDK.SimpleNotificationService` and `AWSSDK.SQS` 4.0.100.26. `ITransport.AmazonSQS.cs` line 60 publishes with `_snsClient!.PublishAsync`, and lines 138 to 151 create a missing topic. `AmazonSQSConsumerClient.cs` line 207 creates the group's queue, lines 263 to 278 subscribe it to each topic with `Protocol = "sqs"`, lines 238 to 259 set the queue's access policy, line 90 receives with `ReceiveMessageAsync`, line 129 deletes on commit and line 142 changes visibility on reject. The 10.1.0 nuspec lists both AWS SDK packages as dependencies and names commit `601a52a` [56] |
| No bus reads a super stream as a single active consumer | confirmed | no reference to RabbitMQ.Stream.Client, super streams or stream offsets in Wolverine, Brighter, CAP, SlimMessageBus or the Dapr SDK. Dapr's RabbitMQ component and CAP's and SlimMessageBus's free-form queue arguments allow single active consumer on an ordinary queue only [2], [48] to [52] |
| CloudEvents binary mode | refined | Brighter has it, Wolverine and Dapr are structured only, CAP and SlimMessageBus have no CloudEvents support [2], [48] to [51] |
| RabbitMQ.Client dual licence | confirmed | LICENSE and `Apache-2.0 OR MPL-2.0` [54] |
| RabbitMQ.Stream.Client `Apache-2.0 AND MPL-2.0` | still open | the expression, from `b833506`, contradicts the LICENSE file and source headers, which say dual-licensed [53] |
| MassTransit 9 discount, "up to 100 %" | corrected to note 04's wording, not verifiable from our environment | the FAQ, as note 04 first read it, says organisations under USD 1 million gross annual revenue "may qualify for a 100% license discount". The vendor's sites were not requested again, the Internet Archive did not answer, and the repository's announcement and the 9.3.0 package name no discount (note 04, sections 1.1, 14) |
| Licence drift instances | confirmed | before and after licence files and change commits for ImageSharp, QuestPDF, FluentAssertions, MediatR and AutoMapper. MassTransit 9 is not in the public repository [55] |
| Moq unlisting reason | still open | SponsorLink added and removed in the repository, the unlisting not recorded there [55] |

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
14. Wolverine CHANGELOG.md, "Unreleased", last changed 2026-09-29, so its "Unreleased" entries include changes released since. https://github.com/JasperFx/wolverine/blob/main/CHANGELOG.md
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
45. JasperFx, Marten repository, master at commit 29c3d1305cfeb8d07f6e17a57254d43b38730e57 of 2026-12-07, with its tags and history, cloned read-only. https://github.com/JasperFx/marten
46. JasperFx, Lamar repository, master at commit 7361b4c20cabb227a0c1d61d2bcb90ee672248ff of 2026-05-28, README.md, LICENSE, docs and tags, and the NuGet registration index for Lamar. https://github.com/JasperFx/lamar
47. JasperFx, JasperFx repository, main at commit e0802c75dac3a30816654eab7d043ba166556bb0 of 2026-12-06, history only. https://github.com/JasperFx/jasperfx
48. Brighter repository, master at commit e92c4aca808c504fe834a20e058d597f316e5d60 of 2026-12-03, LICENCE.txt, CLA.txt, CODEOWNERS, source and history. https://github.com/BrighterCommand/Brighter
49. CAP repository, master at commit 601a52ac251dc971391b0c0da68b5897226563a5 of 2026-12-02, LICENSE.txt, source and history. https://github.com/dotnetcore/CAP
50. SlimMessageBus repository, master at commit ed840503ac766733265b49f8aa1f298d5c40b1a7 of 2026-11-26, LICENSE, docs/Roadmap.md, source, tags and history. https://github.com/zarusz/SlimMessageBus
51. Dapr .NET SDK repository, master at commit 3b6116daf7c09cc75b567710c00717273469d703 of 2026-11-16, LICENSE, source and history. https://github.com/dapr/dotnet-sdk
52. Dapr components repository, main at commit d8d8baba11c8288eb609fac2f48bb65829783376 of 2026-12-04, pubsub/rabbitmq. https://github.com/dapr/components-contrib
53. RabbitMQ Stream .NET client repository, main at commit 70e5540773e5e9ef0a950fd1fb583dd0197971a9 of 2026-12-03, LICENSE, LICENSE-APACHE2, LICENSE-MPL-RabbitMQ, source, tags and history. https://github.com/rabbitmq/rabbitmq-stream-dotnet-client
54. RabbitMQ .NET client repository, main at commit fc517c109bb704db90093894fa8ac9d29f69411b of 2026-12-04, LICENSE files, README.md, project files, tags and history. https://github.com/rabbitmq/rabbitmq-dotnet-client
55. Licence files at tags and the change commits in https://github.com/SixLabors/ImageSharp (main at a447c3fc19e2497e00bfa4a2b765ec3bbf2c4abf), https://github.com/QuestPDF/QuestPDF (main at 02dd25122c5772530610fd6462eafbdeace1b8d0), https://github.com/devlooped/moq (main at 4c9888efed4a79f31e23f5d7ea627aa2b5aabf59), https://github.com/fluentassertions/fluentassertions (main at d8bec20160ca40102c92d847b226b596ea9efee8), https://github.com/LuckyPennySoftware/MediatR (main at 1fad4c7a35c8dd4e733a0f8d43e28eddc1aa5f5b), https://github.com/LuckyPennySoftware/AutoMapper (main at 6fb123e235695267d63355a5871773c206db200b) and https://github.com/MassTransit/MassTransit (develop at d9f61f764c802785cc9a4be92547d8f5b63018d4), and the NuGet registration index for Moq
56. DotNetCore.CAP AWS transport, `src/DotNetCore.CAP.AmazonSQS/` at tag `v10.1.0`, commit `601a52ac251dc971391b0c0da68b5897226563a5` (2026-12-02), https://github.com/dotnetcore/CAP, and the `DotNetCore.CAP.AmazonSQS` 10.1.0 nuspec, https://api.nuget.org/v3-flatcontainer/dotnetcore.cap.amazonsqs/10.1.0/dotnetcore.cap.amazonsqs.nuspec, read 2026-12-07.
