<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Rebus for LATTICE's .NET runtime

2026-12-07

We studied Rebus, the MIT-licensed service bus library for .NET, its 62 organisation repositories, its RabbitMQ, Azure Service Bus, Azure Tables and Amazon SQS integrations, its persistence and outbox, its wire format, its advisory record and its supply chain, by reading the source at the commits named in the references, the wiki, NuGet metadata, the issue trackers, OSV and the vendor's pages. Rebus core is current (8.11.0 on 2026-11-26, targets `net8.0`, `net10.0`, `net11.0` and `netstandard2.0`) and has one direct dependency, Newtonsoft.Json. No advisory has ever been published for a Rebus package. The RabbitMQ and Azure Service Bus transports are maintained and use current client majors (RabbitMQ.Client 7.3.0, Azure.Messaging.ServiceBus 7.20.1). Amazon SQS has a maintained transport without SNS. The project is in practice one maintainer, who holds the only NuGet owner account and publishes from a workstation by script, and its commercial arm sells support and a closed monitoring tool, Fleet Manager, while the library stays free. Against LATTICE's needs, Rebus is small and explicit and testable without a broker, but its own envelope (`rbs2-*` headers and .NET type names), its fixed RabbitMQ topology, its lack of stream support and an outbox only for SQL Server and PostgreSQL with no inbox are the points a reviewer has to weigh. Section 15 places it against the requirements in [note 01](01-lattice-runtime-requirements.md) [30].

This is a research note. It decides nothing.

Nothing was built or run. Clones were read only. A statement marked **hypothesis** is our inference from code or documents and was not tested. "Not verified" means we looked and could not confirm.

## 1. The two Code Maze articles

| Article | Author | Published | Updated | Tested with |
|---|---|---|---|---|
| "MassTransit Alternatives: Rebus and NServiceBus Compared" [1] | Michal Kaminski | 2024-12-16 | 2026-08-17 | .NET 10.0.10, MassTransit 8.5.10 |
| "Rebus in C#: The Lightweight .NET Service Bus" [2] | Phil Broderick | 2023-01-10 | 2026-08-30 | .NET 10.0.10 |

Both were read in full. What they say about Rebus that we checked against the source:

| Claim | What we found |
|---|---|
| Rebus is MIT and free at any size, with Fleet Manager the paid part [1][2] | Correct. `LICENSE.md` is MIT in every repository we cloned [3]. Fleet Manager ships as `Rebus.FleetManager` with no licence in its package metadata and no public repository [7] |
| Transport table lists Rebus with Amazon SQS, Azure Service Bus, MSMQ (.NET Framework only), RabbitMQ, SQL Server, and no ActiveMQ [1] | Incomplete. It omits Azure Storage Queues, PostgreSQL, MySQL, Oracle and Google Cloud Pub/Sub transports [5][7]. MSMQ also runs on modern .NET through `Rebus.Msmq.Messaging` (`netstandard2.0`), not only `Rebus.Msmq` (`net461`) [7]. An ActiveMQ repository exists but was never published to NuGet [5] |
| Rebus "handles sagas, retries, and the outbox", a "like-for-like swap" for MassTransit [1] | The outbox exists for SQL Server and PostgreSQL only, and the PostgreSQL package was last released 2024-05-20 [12][13]. Neither article says so |
| Retry defaults to 5 deliveries then a queue named `error` [2] | Correct, and the `RetryStrategy` parameters shown match the 8.x signature [3] |
| "all libraries support OpenTelemetry" [1] | Through the separate `Rebus.Diagnostics` and `Rebus.OpenTelemetry` packages [15]. Core issue #1163 "OpenTelemetry Support" is still open in the backlog [18] |
| Encryption covers the body and not the headers, and a bad key yields an exception carrying a new key [1] | Correct [3]. Neither article says the default `EnableEncryption` uses `RijndaelManaged`, and we found no message authentication code in the encryptors (**hypothesis**, unauthenticated CBC, section 10) |
| Rebus tracks message IDs to count failed deliveries [2] | True, and the default `InMemErrorTracker` counts per process, so competing instances each count separately [3]. Neither article mentions this |
| Rebus creates two exchanges and an `error` queue on RabbitMQ [2] | Correct, `RebusDirect` and `RebusTopics` [8] |
| Commercial support via Rebus Pro [1] | Correct. Price not stated in either article, EUR 350 to 630 a month in four tiers on the vendor page [26] |

Neither article discusses the bus factor, the wire envelope, interoperability with other languages, the transport-specific topology or release integrity. The comparison's verdicts ("strongest MassTransit alternative for most .NET teams", "ideal for small to medium applications") are opinion and we did not test them.

## 2. The state of the project

- **Releases.** Core 8.x since 2023 (8.0.1 the first 8.x in the changelog). 8.9.0 changed when a message is dead-lettered so user work and transport operations can share a transaction. 8.10.0 added a `net11.0` target with runtime async. 8.11.0 dropped `net6.0` and moved to System.Text.Json 11.0.0 [3]. No 9.0 is announced in the issues or discussions we read [18][21].
- **Activity.** Core commits per year since 2019 are 95, 40, 50, 67, 72, 60, 18 and 15 (2026 to date). Since 2023-12, 80 of the 103 core commits are the maintainer's. Integration repositories follow the same pattern, the maintainer being the main committer in each one active in 2026 [3][8][9][12].
- **Open work.** 22 open issues in core, the oldest Native AOT (#1095, 2023-06-06), 5 in Rebus.RabbitMq, 3 in Rebus.AzureServiceBus [18][19][20]. 7 of the 13 discussions listed are marked unanswered [21].
- **Maintainer and governance.** Mogens Heller Grabe created Rebus and is named in `LICENSE.md` as copyright holder, and the vendor Rebus FM ApS is named as company and copyright holder in the project files [3][27]. Every official package on NuGet has one owner account, `mookid8000` [6]. We found no governance document, no `SECURITY.md` and no second maintainer with publishing rights [3][22]. The bus factor is one (finding from [3][6], the rights of other organisation members on GitHub not verified).
- **Funding.** `FUNDING.yml` points only at Rebus Pro [3]. Rebus FM sells Rebus Pro (a support agreement with bug fixing begun within 24 hours, a Fleet Manager licence, cloud-hosted with a 10 to 40 GB monthly ingestion quota or self-hosted without limit, and a private Slack channel) at EUR 350, 490 and 630 a month or by quote, with consulting and training [26][27]. The vendor's site says the business area of power-trading software moved to another company in February 2025 [27].
- **Licence.** `LICENSE.md` carries the MIT text, whose SPDX identifier is `MIT`, with a preamble "If the license has the opposite effect for your specific usage/organization/whatever, please contact me". Every package we read declares `<PackageLicenseExpression>MIT</PackageLicenseExpression>` [3][7]. The README and vendor say "Rebus is FREE as in beer 🍺 and speech 💬, and it will stay that way forever" [3][27]. We found no announced change of any package's licence in the changelogs, issues, discussions, vendor pages or a web search [3][18][21][27]. The commercial parts are Fleet Manager and the support agreement.

## 3. The organisation's packages

Sixty-two repositories match `rebus.` in the organisation [5]. The GitHub REST API was not reachable from our environment, so archived flags and stars come from the organisation's web listing, and last commits from read-only clones of each repository's default branch. Versions, dates and downloads are NuGet's on 2026-12-07 [6][7]. Every repository's `LICENSE.md` is MIT. Only Rebus.Owin is archived. The listing's "last updated" differs from the last commit where a bot branch was pushed later, as noted.

| Package (repository) | Purpose | Latest NuGet release | Last commit | Downloads |
|---|---|---|---|---|
| Rebus | core | 8.11.0, 2026-11-26 | 2026-11-26 | 88,870,989 |
| Rebus.Tests.Contracts (Rebus) | contract tests for implementers | 8.11.1, 2026-11-26 | 2026-11-26 | 206,112 |
| Rebus.RabbitMq | transport | 11.0.0, 2026-11-26 | 2026-11-26 | 18,512,869 |
| Rebus.AzureServiceBus | transport | 10.7.1, 2026-08-17 | 2026-08-17 | 8,889,100 |
| Rebus.AmazonSqs (Rebus.AmazonSQS) | transport, SQS only | 8.1.0, 2026-08-19 | 2026-08-19 | 2,084,752 |
| Rebus.AzureQueues | Azure Storage Queues transport | 4.1.0, 2026-06-02 | 2026-06-02 | 520,681 |
| Rebus.GoogleCloudPubSub | transport, version 0.0.x | 0.0.12, 2024-10-01 | 2024-10-01 | 78,833 |
| Rebus.Msmq | MSMQ transport, `net461` | 7.0.0, 2023-11-15 | 2023-11-15 | 244,763 |
| Rebus.Msmq.Messaging | MSMQ transport, `netstandard2.0` | 1.0.0, 2023-11-15 | 2024-10-03 | 29,771 |
| Rebus.Msmq.Experimental | deprecated in its README | 3.0.0, 2023-11-15 | 2024-10-03 | 15,967 |
| Rebus.SqlServer | transport, sagas, subscriptions, timeouts, data bus, outbox | 8.4.2, 2026-10-01 | 2026-10-01 | 12,489,025 |
| Rebus.PostgreSql | transport, sagas, subscriptions, timeouts, outbox | 9.1.1, 2024-05-20 | 2024-05-20 | 1,519,346 |
| Rebus.MySql | transport and persistence | 4.0.0, 2023-11-15 | 2023-11-15, bot branch 2026-11-03 | 734,290 |
| Rebus.Oracle | transport and persistence | 3.0.0, 2023-11-15 | 2023-11-15 | 92,940 |
| Rebus.Oracle.Devart (no repository found) | Oracle with the Devart driver | 3.0.0, 2023-11-15 | not verified | 44,229 |
| Rebus.MongoDb | sagas, subscriptions, timeouts, data bus | 9.0.0, 2024-12-18 | 2024-12-18 | 1,571,930 |
| Rebus.RavenDb | persistence | 7.0.1, 2023-11-16 | 2023-11-16 | 704,426 |
| Rebus.AzureTables | sagas and subscriptions | 1.1.0, 2026-06-02 | 2026-06-02 | 116,387 |
| Rebus.AzureBlobs | data bus | 1.1.0, 2025-06-06 | 2025-07-28 | 605,279 |
| Rebus.AzureStorage | deprecated in its description | 4.3.1, 2020-02-17 | 2022-06-10 | 347,185 |
| Rebus.AmazonS3 | data bus | 3.0.0, 2023-11-15 | 2023-11-15 | 208,703 |
| Rebus.ServiceProvider | Microsoft.Extensions.DependencyInjection and hosting | 10.8.0, 2026-11-11 | 2026-11-11 | 18,737,087 |
| Rebus.Autofac | container adapter | 9.0.0, 2023-11-15 | 2023-11-15 | 13,201,644 |
| Rebus.Castle.Windsor (Rebus.CastleWindsor) | container adapter | 6.1.0, 2020-12-01 | 2022-06-10 | 3,387,636 |
| Rebus.StructureMap | container adapter | 5.0.1, 2019-12-16 | 2022-06-10 | 3,592,022 |
| Rebus.Unity | container adapter | 6.0.0, 2021-07-06 | 2022-06-10 | 650,214 |
| Rebus.Ninject | container adapter | 4.1.0, 2020-10-25 | 2022-06-10 | 637,053 |
| Rebus.LightInject | container adapter | 6.0.0, 2023-11-15 | 2023-11-15 | 388,087 |
| Rebus.SimpleInjector | container adapter | 9.0.0, 2023-11-15 | 2023-11-15 | 340,354 |
| Rebus.DryIoc | container adapter | 5.0.0, 2023-11-15 | 2023-11-15 | 122,156 |
| Rebus.Wire | container adapter | 5.0.0, 2018-10-08 | 2022-06-10 | 80,605 |
| Rebus.Serilog | logging | 8.1.0, 2025-08-17 | 2025-08-17 | 16,130,751 |
| Rebus.Log4net | logging | 6.0.0, 2023-11-15 | 2023-11-15, bot branch 2026-04-14 | 8,133,377 |
| Rebus.Microsoft.Extensions.Logging | logging | 5.2.0, 2025-11-15 | 2025-11-15 | 7,496,785 |
| Rebus.NLog | logging | 6.0.0, 2023-11-15 | 2023-11-15 | 2,921,527 |
| Rebus.Diagnostics (Rebus.OpenTelemetry) | `ActivitySource` and `Meter` | 1.5.0, 2026-11-11 | 2026-11-11 | 2,717,007 |
| Rebus.OpenTelemetry | OpenTelemetry SDK registration | 1.5.0, 2026-11-11 | 2026-11-11 | 2,520,851 |
| Rebus.TestHelpers | fake bus, saga fixture | 9.3.0, 2025-10-21 | 2025-10-21 | 2,243,762 |
| Rebus.Async | request and reply awaited in process | 10.0.0, 2023-11-15 | 2023-11-15 | 2,274,120 |
| Rebus.Events | event callbacks on bus hooks | 6.0.0, 2023-11-15 | 2023-11-15 | 2,156,627 |
| Rebus.TransactionScopes | `System.Transactions` enlistment | 7.0.1, 2024-02-23 | 2024-02-23 | 1,020,728 |
| Rebus.UnitOfWork | unit of work plugin | 7.0.1, 2023-11-15 | 2024-08-10 | 843,211 |
| Rebus.Jil | serializer | 5.0.0, 2023-11-15 | 2023-11-15 | 266,492 |
| Rebus.Protobuf | serializer, protobuf-net | 5.0.0, 2023-11-15 | 2023-11-15 | 180,307 |
| Rebus.MsgPack | serializer, MessagePack 2.5.192 | 7.1.0, 2024-11-15 | 2024-11-15 | 95,446 |
| Rebus.Ceras | serializer | 1.0.1, 2023-11-16 | 2023-11-16 | 5,454 |
| Rebus.Hyperion | serializer | 0.0.2, 2023-11-15 | 2023-11-15 | 2,563 |
| Rebus.XmlConfig | endpoint mappings from `app.config` | 5.1.0, 2024-10-02 | 2024-10-02 | 223,174 |
| Rebus.Microsoft.Extensions.Configuration | endpoint mappings from configuration | 1.2.0, 2025-11-19 | 2025-11-19 | 102,535 |
| Rebus.SignalR | SignalR backplane, `net5.0` | 1.0.0, 2023-11-15 | 2023-11-15 | 184,325 |
| Rebus.AutoScaling | experimental worker scaling | 5.0.0, 2023-11-15 | 2023-11-15 | 83,281 |
| Rebus.CircuitBreaker | circuit breaker, version 0.0.x | 0.0.5, 2024-11-16 | 2024-11-16 | 7,327 |
| Rebus.Owin | OWIN hosting, archived | 3.0.0, 2017-01-05 | 2022-06-10 | 65,990 |
| Rebus.Recipes | helpers, unlisted on NuGet | 3.0.0, unlisted | 2017-01-05 | not shown |
| Rebus.ActiveMq, Rebus.Amqp, Rebus.Consul, Rebus.MessageValidation, Rebus.LegacyCompatibility, Rebus.SqlServerCe | never published or no longer on NuGet | none | 2016-12-19 to 2022-06-10 | none |
| Rebus.FleetManager (no public repository) | commercial Fleet Manager client, no licence in metadata | 8.2.2, 2026-03-04 | not public | 1,984,455 |
| Rebus.Forklift.Common (no repository found) | tooling, 2017 | 3.1.5, 2017-06-12 | not verified | 49,837 |

The other matches are samples, demos, a build tool and a 2016 message viewer. Third-party packages extend the set, of which `Rebus.AwsSnsAndSqs` (SNS and SQS on AWS SDK v4, 8.0.25 on 2026-12-06, licence in a file) and `Rebus.Kafka` (5.0.0, 2025-03-12) bear on this note [29][6]. Of the 55 official packages in the table with a NuGet release, 12 had one in the twelve months to 2026-12-07, Fleet Manager included. Most 2023-11-15 releases were the port to Rebus 8 and nothing since.

## 4. Rebus.RabbitMq

Read at commit `7e8933d`, version 11.0.0 [8].

| Aspect | Behaviour |
|---|---|
| Client | `RabbitMq.Client` 7.3.0, the current release on NuGet on 2026-12-07 (7.x is the async API) [7][8]. Moved to 7.x in transport 10.0.0 |
| Topology | Two durable exchanges, direct `RebusDirect` and topic `RebusTopics`, names configurable by `ExchangeNames`. The input queue is durable, named by the endpoint, bound to `RebusDirect` with its own name as routing key. The error queue `error` is declared on first use. `Declarations(declareExchanges, declareInputQueue, bindInputQueue)` switches each off |
| Default queue arguments | Every queue is declared with `x-ha-policy: all`, a classic mirroring argument from old RabbitMQ versions that RabbitMQ 4 no longer has. We expect the broker to ignore it (**hypothesis**, not verified on 4.x) |
| Publish and subscribe | A topic is the event type's simple assembly-qualified name, `Namespace.Type, Assembly`, by the default `ITopicNameConvention`. `Subscribe<T>()` binds the input queue to `RebusTopics` with that routing key. `topic@exchange` addresses another exchange. Subscriptions live in the broker, so no subscription store is needed |
| Send and routing | `Send` uses type-based routing from configuration (`Map<T>`, `MapAssemblyOf<T>`, `MapAssemblyNamespaceOf<T>`) to a queue name. `queue@exchange` targets another exchange |
| Delivery | Manual acknowledgement after the handler and the transaction context commit. A failure nacks with `requeue: true`. Rebus never rejects without requeue, so a broker dead-letter exchange is not used. Rebus moves a poison message to `error` itself |
| Ordering | No ordering guarantee beyond the queue's. Requeue after a failure changes order. No consistent-hash or partitioned consumer |
| Publisher confirms | On by default, 60 s timeout, configurable. Messages marked express go on a channel without confirms and non-persistent |
| Prefetch and concurrency | `Prefetch(n)`. Core defaults are 1 worker and a parallelism of 5 [3]. Optional batching of sends with `SetBatchSize` |
| Retries | In-process, by core's retry step, counted by the in-memory error tracker unless the queue supplies `x-delivery-count`. Second-level retry hands `IFailed<T>` to a handler that may defer or dead-letter |
| Deferred messages | Need a timeout store (`Timeouts(...)`) or the delayed-message-exchange plugin (`UseDelayedMessageExchange`, the plugin's exchange type `x-delayed-message`) |
| Large messages | No native handling. The data bus stores attachments elsewhere (SQL Server, file system, Azure Blobs, S3) [4] |
| Transactions and outbox | Outgoing messages are sent when the transaction context commits. No AMQP transactions |
| Connection recovery | `AutomaticRecoveryEnabled = true` on the client. Consumers are recreated on channel errors. Issue #138 reports a fixed one-minute delay before reconnecting after a node failure since 10.x. Issue #122 reports a message retried indefinitely after `unknown delivery tag` and acknowledgement timeouts, open since 2024-10-22 with a second report on 2026-11-24 [19] |
| Quorum queues | Supported through `InputQueueOptions(q => q.AddArgument("x-queue-type", "quorum"))`, covered by a test. `x-delivery-count` becomes `rbs2-delivery-count`, and is cleared when dead-lettered |
| Streams | None. We found no stream, super stream, offset or single active consumer support |
| Priority, TTL, mandatory | `PriorityQueue`, `StrictPriorityQueue`, `SetQueueTTL`, `Mandatory` with a return callback. Per-message expiration from the `rbs2-time-to-be-received` header |
| TLS and identity | `Ssl(SslSettings)` and `CustomizeConnectionFactory`. A list of `ConnectionEndpoint` values in place of one connection string, for several nodes |
| Local testing | Its tests use Testcontainers for RabbitMQ in reconnection tests and a local broker otherwise |
| Open issues that matter | #122 (infinite retry), #138 (reconnect delay), #139 (upgrade to 10.x breaks `onCreated`), #137 (client update request) [19] |

## 5. Rebus.AzureServiceBus

Read at commit `82a2acf`, version 10.7.1, `netstandard2.0` only [9].

| Aspect | Behaviour |
|---|---|
| Client | `Azure.Messaging.ServiceBus` 7.20.1 (7.21.0 is current) and `Azure.Identity` 1.21.0 (current) as direct dependencies [7] |
| Tier | The README says Standard tier is required, because pub/sub uses topics |
| Topology | One queue per endpoint. One topic per event type, its name the type name with characters outside letters, digits, `.`, `-`, `_` and `/` replaced by `_`. One subscription per subscribing endpoint on each topic, named after the input queue, with `ForwardTo` the input queue. Queues are created with `MaxDeliveryCount = 100` and optional partitioning, duplicate detection, lock duration, auto-delete on idle and default time to live. Name formatters include two legacy ones |
| Publish and subscribe | Native. Subscription state is the broker's |
| Delivery | Peek-lock. Complete after commit, abandon on failure. `AutomaticallyRenewPeekLock()` renews locks for long handlers and, since 10.5.0, cancels a message's token when renewal fails |
| Ordering and sessions | A `SessionId` header is copied to and from the native property, but the receiver is not session-aware, so a session-enabled queue cannot be consumed by Rebus (finding from the source, no session receiver found) |
| Prefetch | `EnablePrefetching(n)` |
| Retries and dead letters | Core retry as on RabbitMQ, the native delivery count optional (`UseNativeMessageDeliveryCount`). Poison messages go to a Rebus `error` queue, not the native dead-letter subqueue |
| Deferred messages | Native through `ScheduledEnqueueTime`. The configuration installs a disabled timeout manager |
| Large messages | `SetMessagePayloadSizeLimit` and batching by `ServiceBusMessageBatch`. Bodies beyond the tier's limit need the data bus |
| Identity | A `TokenCredential` overload, so managed identity through `Azure.Identity`. `DoNotCreateQueues`, `DoNotCheckQueueConfiguration` and `DoNotConfigureTopic` allow running without Manage rights |
| Emulator | Since 10.6.0 a connection string with `UseDevelopmentEmulator=true` disables all management operations, so queues and topics must be in the emulator's configuration. Issue #118 asks for a separate management connection [20] |
| Open issues | 3, none on correctness [20] |

## 6. Rebus.AzureTables

Read at commit `a74ac60`, version 1.1.0 [10]. It provides saga storage and subscription storage. It provides no timeouts, data bus, outbox or transport. Azure Table storage guarantees atomic batches only within one partition, at most 100 entities and 4 MiB, optimistic concurrency by ETag, no cross-partition transaction, no secondary index, and a target of 2,000 entities a second per partition [31].

- **Saga storage.** Every saga instance of a type sits in one partition, `Saga`, keyed by the saga id. Correlation properties are copied as entity properties and found with an OData filter built by string interpolation, `{property} eq '{value}'`, with no escaping (a value containing `'` breaks the query, **hypothesis** on its effect). A lookup by a correlation property scans the partition. Insert relies on the row key's uniqueness for the id alone, so two messages that start a saga with the same correlation value can create two instances (**hypothesis**, Table storage has no unique secondary index, and core's `EnforceExclusiveAccess` locks only within one process). Update reads the revision and then replaces with the read ETag, which is sound optimistic concurrency. Delete checks the revision and then deletes without an ETag, a check-then-act window (finding from the source, effect not tested).
- **Subscription storage.** One partition per topic, one row per subscriber address, upserted. Usable for transports without native pub/sub, such as Azure Storage Queues.
- **Maintenance.** Eight versions in its changelog, half credited to contributors, the last on 2026-06-02 to update dependencies, one GitHub star [5][10].
- **When sound.** Low-volume sagas on a transport without pub/sub, where one partition's throughput suffices and duplicate saga starts cannot occur or are harmless. **When not.** High saga throughput, correlation values that may contain quotes, concurrent initiators, or a need to commit saga state with outgoing messages, which nothing here provides.

## 7. AWS

- **Rebus.AmazonSQS** [11], version 8.1.0 on `AWSSDK.SQS` 4.0.0.5 (4.1.0.3 is current). Native deferral by delay. SQS has no pub/sub, so publishing needs a subscription store (SQL, MongoDB, Azure Tables) and becomes one send per subscriber. 8.1.0 sets `MessageGroupId` on standard queues for SQS fair queues. Maintained, nine commits in twelve months. The README documents a least-privilege IAM policy. Core issue #1204 on the AWS SDK 4 breaking change is still open [18].
- **SNS.** No official package. The third-party `Rebus.AwsSnsAndSqs` targets Rebus 8.11.0 and AWS SDK v4 with a release on 2026-12-06 [29]. We did not read its source.
- **Lowest-version resolution.** `AWSSDK.SQS` 4.0.0.5 resolves `AWSSDK.Core` 4.0.0.7, which is in the range of GHSA-9cvc-h2w8-phrp (low, fixed in 4.0.3.3) unless the application pins higher [24].

## 8. Persistence, sagas, outbox and delivery guarantees

- **Stores.** Sagas, subscriptions and timeouts in SQL Server, PostgreSQL, MySQL, Oracle, MongoDB, RavenDB, Azure Tables (sagas and subscriptions), the file system and memory. Data bus in SQL Server, MongoDB, Azure Blobs, S3, file system and memory [4][5].
- **Sagas.** A saga is a class deriving `Saga<TData>` with `IAmInitiatedBy<T>` and `IHandleMessages<T>` and a `CorrelateMessages` method mapping message fields to data fields. Saga data carry `Id` and `Revision` and are saved with optimistic concurrency, with saga conflict resolution attempted up to 10 times by default (`MaxConflictResolutionAttempts`). `MarkAsComplete` deletes the data. `EnforceExclusiveAccess` serialises handling per correlation value in process, or across processes with a custom lock [3][4]. Saga data ids are version 7 GUIDs on .NET 9 and later since 8.8.0 [3].
- **Idempotent sagas.** `EnableIdempotentSagas` stores handled message ids and their outgoing messages in the saga data and replays them on redelivery. The wiki warns that the stored outbox is deleted with the saga data on `MarkAsComplete` and that the saga's lifetime must be bounded [4].
- **Outbox.** For SQL Server and PostgreSQL. Outgoing messages are inserted into an outbox table in the handler's database transaction, which the application must use through `current-outbox-connection` in the transaction context, or through `RebusTransactionScope.UseOutbox(connection, transaction)` outside a handler. A forwarder polls every second, reads up to 100 rows with `UPDLOCK, READPAST`, sends them in a Rebus transaction and marks them sent, and a cleaner runs every 120 s [12][13]. Delivery from the outbox is at least once, since a crash after sending and before marking repeats the batch. The eager-send path in `OutboxForwarder` is dead code, called only from an archived class, and its SQL, `WHERE [CorrelationId] = @correlationId [Sent] = 0`, lacks an `AND` (finding from the source at `8050bf5`, never run by us). Messages therefore leave the outbox only by polling. Issue #1217 asks how to change the polling interval and #1218 asks for multitenancy [18].
- **No inbox.** Neither outbox records incoming message ids for deduplication (the `MessageId` column is written but not consulted on receive). Idempotency is the application's, or the idempotent saga's [4][12].
- **Saga state and outbox in one transaction.** `SqlServerSagaStorage` opens its own connection per operation and does not use the outbox connection, so saga data and outbox rows commit in separate transactions unless an ambient `TransactionScope` joins them (**hypothesis** from the source, not tested).
- **Claims.** The wiki says "_Exactly once_ has a (*) next to it, because in the general case, it is simply not possible" and promises "a strict _at least once_-delivery guarantee" by committing in the right order, receive, work, then delete [4]. If the work commits and the queue acknowledgement fails, the message is handled again and the handler must repeat its outgoing messages, which the wiki states [4].

## 9. Serialisation, the wire and other languages

- **Serializers.** System.Text.Json by default since 7.0, Newtonsoft.Json by `UseNewtonsoftJson`, with a `JsonInteroperabilityMode` of `FullTypeInformation` (`TypeNameHandling.All`, the default for Newtonsoft) or `PureJson`. Packages for protobuf-net, MessagePack, Jil, Ceras and Hyperion. A custom `ISerializer` maps a `Message` to a `TransportMessage` of string headers and a byte body [3][4].
- **Envelope.** A message is string headers plus bytes. Rebus's headers use the `rbs2-` prefix, among them `rbs2-msg-id`, `rbs2-msg-type`, `rbs2-content-type` (`application/json;charset=utf-8`), `rbs2-corr-id`, `rbs2-corr-seq`, `rbs2-return-address`, `rbs2-sender-address`, `rbs2-intent` (`p2p` or `pub`), `rbs2-senttime`, `rbs2-deferred-until`, `rbs2-defer-count`, `rbs2-error-details`, `rbs2-source-queue` and `rbs2-delivery-count` [3]. On RabbitMQ every header goes as an AMQP application header with string values, and a few also set AMQP properties (content type, delivery mode, expiration, priority, type) [8]. On Azure Service Bus they go as application properties, and message id, correlation id, content type and subject set native properties [9].
- **Type names.** `rbs2-msg-type` is the .NET simple assembly-qualified name, and the JSON serializer refuses a message whose type it cannot load. `CustomTypeNameConvention` maps types to short names, which removes .NET names from the wire [3].
- **Python without Rebus.** A Python consumer on RabbitMQ can bind its own queue to `RebusTopics` with the topic routing key and read JSON bodies and `rbs2-*` headers. A Python producer must set `rbs2-msg-type` to a name the receiver resolves and `rbs2-content-type`, and should set `rbs2-msg-id`, since a missing id is replaced by a hash of the body [8]. This is feasible with pika and the azure-servicebus SDK (**hypothesis**, not tested, and there is no schema or specification of the envelope beyond the wiki page and `Headers.cs` [4][3]). Consuming bodies with no Rebus headers needs a custom serializer.
- **Trace context.** `Rebus.Diagnostics` carries the W3C activity id in a header named `rbs-ot-tracestate` and baggage in `rbs-ot-correlation-context`, not in `traceparent`, so other languages need a mapping [15].

## 10. Advisories

We queried OSV for each package below with `{"package":{"name":"<id>","ecosystem":"NuGet"}}` on 2026-12-07 [24], the GitHub Advisory Database for "rebus" [23], NVD for the keyword "rebus" [25] and the security page of the core repository [22].

**Rebus packages.** None found. OSV returned no record for Rebus, Rebus.ServiceProvider, Rebus.RabbitMq, Rebus.AzureServiceBus, Rebus.AmazonSqs, Rebus.AzureTables, Rebus.AzureQueues, Rebus.AzureBlobs, Rebus.SqlServer, Rebus.PostgreSql, Rebus.MongoDb, Rebus.MySql, Rebus.RavenDb, Rebus.Oracle, Rebus.OpenTelemetry, Rebus.Diagnostics, Rebus.TestHelpers, Rebus.MsgPack, Rebus.Protobuf, Rebus.Serilog, Rebus.Microsoft.Extensions.Logging, Rebus.TransactionScopes, Rebus.FleetManager or Rebus.AwsSnsAndSqs. The Advisory Database shows 0 matches, NVD 0 results, and the repository has no `SECURITY.md` and no published advisory.

**Dependencies.** No record for RabbitMQ.Client, Azure.Messaging.ServiceBus, Azure.Core, Azure.Data.Tables, Microsoft.Azure.Amqp, AWSSDK.SQS, OpenTelemetry, System.Diagnostics.DiagnosticSource, protobuf-net or System.Memory. Records that touch a version Rebus's packages can resolve:

| Advisory | Package | Severity | Affected | Fixed | Reached through |
|---|---|---|---|---|---|
| GHSA-9cvc-h2w8-phrp, CVE-2026-22611 | AWSSDK.Core | low | 4.0.0 to below 4.0.3.3 | 4.0.3.3 | Rebus.AmazonSqs 8.1.0 at lowest resolution |
| GHSA-g94r-2vxg-569j, CVE-2026-40894 | OpenTelemetry.Api | moderate | 0.5.0-beta.2 to below 1.15.3 | 1.15.3 | Rebus.OpenTelemetry 1.5.0 depends on OpenTelemetry 1.6.0 |
| GHSA-2fmv-rv2c-59x7 (CVE-2026-70162) and GHSA-846f-f764-76mx (CVE-2026-84008) | System.Security.Cryptography.Pkcs | moderate and high | 9.0.0 to below 9.0.21 | 9.0.21 | Rebus.SqlServer 8.4.2 through Microsoft.Data.SqlClient 6.1.2, which names 9.0.4 |
| fifteen records from GHSA-7q36-4xx7-xcxf (2020) to GHSA-qhrr-8q5h-9q3h (2026-10-15), nine of them 2026-06-25 | MessagePack | up to high | below 2.5.301 or 2.5.303 | 2.5.303 | Rebus.MsgPack 7.1.0 names 2.5.192 |

Older records on Newtonsoft.Json (GHSA-5crp-9r3c-p9vr, fixed 13.0.1), System.Text.Json (three, fixed in 8.0.5 and 11.0.0), Azure.Identity (three, fixed by 1.11.4), Microsoft.Data.SqlClient (two, fixed by 5.1.3), Npgsql (GHSA-x9vc-6hfv-hg8c, fixed 8.0.3), MongoDB.Driver (two, fixed by 2.19.0) and Microsoft.IdentityModel.JsonWebTokens (GHSA-59j7-ghrg-fj52, fixed 7.1.2) are below the versions Rebus's current packages name [7][24]. Core raised its floors for System.Text.Json and Newtonsoft.Json when weaknesses were published (8.0.1, 8.7.0) [3].

**Design-level exposure** (hypotheses from the source, no advisory exists):

- Newtonsoft mode `FullTypeInformation`, the default when Newtonsoft is chosen, deserialises with `TypeNameHandling.All`, a known pattern for unsafe deserialisation when a producer is untrusted [3].
- `EnableEncryption` uses `RijndaelManaged` (obsolete in .NET 6 and later) and we found no message authentication code, so encrypted bodies are not authenticated [3].

## 11. Supply chain

- **Dependency tree.** Rebus 8.11.0 on `net10.0` depends only on Newtonsoft.Json 13.0.4 (MIT). On `netstandard2.0` it adds System.Text.Json 11.0.0 and Microsoft.CSharp. We resolved the lowest versions the nuspecs name for `net10.0`. Rebus, Rebus.ServiceProvider, Rebus.RabbitMq and Rebus.AzureServiceBus give 31 distinct packages, adding Rebus.SqlServer gives 50, some of which the .NET 10 SDK would prune as part of the platform [7]. The added publishers are Microsoft (dotnet/runtime, Azure SDK, SqlClient, IdentityModel), the RabbitMQ team (RabbitMQ.Client, `Apache-2.0 OR MPL-2.0`) and Newtonsoft.Json. All are MIT or Apache-2.0 except RabbitMQ.Client's dual licence and Npgsql's PostgreSQL licence where PostgreSQL is used [7].
- **Integration packages lag core.** They depend on older Rebus floors, for example Rebus.OpenTelemetry on Rebus 8.0.1 and OpenTelemetry 1.6.0, Rebus.PostgreSql on Rebus 8.4.2 and Npgsql 8.0.3 (11.0.0 is current), Rebus.SqlServer on Microsoft.Data.SqlClient 6.1.2 (8.0.0 is current) [7]. A lock file and explicit pins in the application decide what runs.
- **Signing.** The packages carry NuGet.org's repository signature only, no author signature (certificate subjects read from `.signature.p7s` of five packages) [7].
- **SourceLink and symbols.** Core ships `.pdb` files whose SourceLink maps to the exact commit. Rebus.RabbitMq, Rebus.AzureServiceBus, Rebus.ServiceProvider and Rebus.SqlServer ship no `.pdb` and no symbol package, though their nuspecs record the repository and commit [7]. Core issue #1201 reports missing PDBs [18].
- **Release automation.** AppVeyor builds and tests. Publishing is by `scripts/release.cmd`, which packs locally and pushes with `NuGet.exe` from the maintainer's machine (the embedded paths are `C:\projects-rebus\...`). There is no CI publishing, provenance attestation or reproducible-build check [3][8]. Dependabot branches exist in some repositories and are not always merged [5].
- **Metadata.** Rebus.PostgreSql's nuspec names `rebus-org/Rebus` as its repository rather than `rebus-org/Rebus.PostgreSql` [7].

## 12. Hosting and dependency injection

- **Rebus.ServiceProvider** registers a bus with `services.AddRebus(configure => ..., onCreated: ..., isDefaultBus: ..., key: ..., startAutomatically: ...)`. Several buses per container are allowed, a keyed bus is found through `IBusRegistry`, and `startAutomatically: false` starts it with zero workers. `builder.Host.AddRebusService(...)` gives each bus its own container, for a modular monolith [14].
- **Handlers** are registered explicitly with `AddRebusHandler<T>()` or `AddRebusHandler<T>(factory)`, or by scanning with `AutoRegisterHandlersFromAssemblyOf<T>()`. Without a container, `BuiltinHandlerActivator.Handle<T>(Func<T, Task>)` registers a function as a handler [3][14].
- **One-way clients.** `Configure.OneWayClient()` and transport methods such as `UseRabbitMqAsOneWayClient` and `UseAzureServiceBusAsOneWayClient` give a bus with no input queue [3][8][9].
- **Configuration.** Fluent code. Endpoint mappings can come from `Microsoft.Extensions.Configuration` [5]. Other researchers cover dependency injection itself.

## 13. Observability, testing, performance, AOT and F#

- **Observability.** `Rebus.Diagnostics` emits an `ActivitySource` and a `Meter` named `Rebus.Diagnostics` with send and receive activities, message counts, sizes and delays, and `Rebus.OpenTelemetry` registers them [15]. Logging adapters for Microsoft.Extensions.Logging, Serilog, NLog and log4net [5]. Fleet Manager is the commercial dashboard [26].
- **Testing without a broker.** An in-memory transport (`InMemNetwork`), in-memory saga, subscription and timeout stores, `Rebus.TestHelpers` with `FakeBus`, `SagaFixture` and `FakeRebusTime`, and `Rebus.Tests.Contracts` for transport implementers [3][16]. Core reads time through `IRebusTime`, which a test can replace [16].
- **Performance.** The only figures we found from the project are the maintainer's 2016 speed test on RabbitMQ, 1,829 sends and 6,500 receives a second, which he calls "unscientifically" measured on a 2013 laptop in a virtual machine [28]. 8.5.0 and 8.6.0 note performance work [3]. No current benchmark found.
- **Native AOT and trimming.** No `IsAotCompatible`, `IsTrimmable` or trimming annotations in core. Issue #1095 is open since 2023, and the maintainer wrote in 2024 that he would "love to support AOT, but I haven't tried it". A participant reported a working in-memory and SQS sample in late 2024 with System.Text.Json [18]. Not supported, not verified to fail.
- **F#.** No F# wrapper. RebusSamples holds an F# saga sample using classes, `IHandleMessages<T>` and TaskBuilder.fs [17]. Handlers as functions work through `BuiltinHandlerActivator.Handle`, and sagas need a class deriving `Saga<TData>` with mutable data [3].

## 14. Rebus as a target for generated code

- **Explicit.** Transport, routing (`Map<T>` to a queue), retry, timeouts, sagas, outbox and serializer are configured in one fluent chain a generator can emit. Handlers can be registered explicitly. Topology declaration can be switched off on RabbitMQ (`Declarations`) and Azure Service Bus (`DoNotCreateQueues`, `DoNotConfigureTopic`), so a provisioner can own it [8][9].
- **Decided by convention or at run time.** Topic and type names come from .NET type names unless `ITopicNameConvention` and `CustomTypeNameConvention` are set. Handler dispatch, polymorphic dispatch and saga correlation use reflection at run time. The RabbitMQ exchange layout (one direct and one topic exchange, a queue per endpoint, `error`) is fixed by the transport, and the Azure Service Bus layout (a topic per event type, `ForwardTo` subscriptions) likewise. A model could state these, but only as the transport's convention, not as declarations it controls.
- **Sagas against a TLA+ specification.** A Rebus saga is an event-driven handler class over mutable data with a revision, not a declared state machine. States are whatever the data says. A TLA+ action maps to one handler invocation, whose effect is the saga data write plus the outgoing messages. Those commit together only under the conditions of section 8, and otherwise in order saga write, then sends, then acknowledgement, with redelivery possible after any step (**hypothesis** from the pipeline order and the wiki [3][4]). Timeouts are deferred messages carrying `rbs2-deferred-until` computed from `IRebusTime`, which a test can fix.
- **Outbox and transaction context as an atomic step.** Within one handler, the transaction context collects sends and runs commit callbacks, then acknowledges. With the SQL outbox the outbox insert and the application's own SQL commit together. The forward to the broker is a separate step at least once. This matches the catalogue's "outbox" row in [30] when the authoritative store is SQL Server or PostgreSQL and the application uses Rebus's connection. It does not apply to an RDF store.
- **Deterministic tests.** The in-memory transport, `FakeRebusTime`, `SagaFixture` and contract tests give repeatable unit tests. Workers and parallelism are threads, so interleavings are not controlled by the library (**hypothesis**).

## 15. Against the requirements in note 01

Selected requirements from [30] section 6, judged from the source. "Partly" means possible with custom code.

| Requirement in [30] | Rebus |
|---|---|
| 1. AMQP 0-9-1 features, per-queue dead-letter exchange, nack with a requeue choice | partly. Queue arguments are free, but Rebus always nacks with requeue and dead-letters to its own queue |
| 2. Super stream, single active consumer, application-stored offsets | no |
| 3. `amq.rabbitmq.reply-to` | no, replies go to the sender's queue by `rbs2-return-address` (**hypothesis** for Rebus.Async, not read) |
| 4. Server-named exclusive auto-delete queues | partly, exclusive and auto-delete are options but the queue is named by the endpoint |
| 6, 7. Azure Service Bus and AWS | yes and SQS only, SNS by a third party |
| 10. No retry per message kind | partly, through second-level retry and fail-fast checkers |
| 12. Batched consumption with one acknowledgement | no |
| 14. Outbox in the authoritative store's own request | SQL Server and PostgreSQL only, in Rebus's own table |
| 16. Inbox idempotency keyed by command id and digest | no, the application's own |
| 20. Raw bodies without a library envelope | partly, needs a custom serializer and tolerates missing ids by hashing |
| 26. Explicit registration without scanning | yes |
| 27. Broker-free tests with injectable clock | yes, id source not verified |
| 30. `net10.0` | yes |
| 32. Licence usable from MPL-2.0 code, non-commercial | yes, MIT |

## 16. Strengths, weaknesses and risks

**Strengths**

- MIT for the library and every integration, with no change announced, and the commercial offer limited to support and Fleet Manager [3][26][27].
- No advisory ever published for a Rebus package, and one direct dependency in core on `net10.0` [7][23][24].
- Both required brokers are covered by maintained transports on current client majors, released within the last four months [8][9].
- Small, explicit configuration, explicit handler registration and function handlers, which suit generation and F# [3][14].
- Broker-free testing with an in-memory transport, a replaceable clock and a saga fixture [16].
- Pub/sub on RabbitMQ and Azure Service Bus uses the broker's own routing, so no subscription store [8][9].

**Weaknesses**

- One maintainer, one NuGet owner account, releases pushed from a workstation, no author signing, no provenance and no security policy [3][6][7][22].
- Its own envelope with .NET type names, and no envelope specification, so other languages must imitate it [3][4].
- No RabbitMQ streams, single active consumer or broker dead-letter exchange use [8].
- Outbox only for SQL Server and PostgreSQL, polled every second, with no inbox, and saga state not committed with it in Rebus.SqlServer (**hypothesis**) [12][13].
- Fixed RabbitMQ and Azure Service Bus layouts, and no session consumption on Azure Service Bus [8][9].
- No AWS SNS support from the project, and many integrations unchanged since the 2023 port to Rebus 8 [5][11].
- Integration packages name old dependency floors that resolve to versions with advisories unless pinned [7][24].
- Rebus.AzureTables puts every saga of a type in one partition with an unescaped query filter [10].

**Risks**

- Continuity rests on one person and a small company (finding [3][6][27]). A fork is possible under MIT, which bounds but does not remove the risk.
- Open RabbitMQ issues on infinite retry and reconnect delay may affect availability (#122, #138, [19]).
- Using the Newtonsoft serializer in its default mode with untrusted producers (**hypothesis**, section 10).
- Native AOT is unsupported, which matters only if LATTICE wants it [18][30].

## 17. What we could not verify

- Archived flags, stars and licences through the GitHub REST API, which was not reachable. We used the organisation's web listing and cloned licence files.
- Who besides the maintainer can merge or publish, and the organisation's membership.
- Whether `x-ha-policy` is ignored by RabbitMQ 4.x, and whether quorum queues with Rebus behave under node loss.
- The effect of the outbox's malformed eager-send query (dead code as read) and whether saga storage and outbox share a transaction under `TransactionScope`.
- The behaviour of Rebus.AzureTables under concurrent saga starts and quoted correlation values.
- Rebus.Async's reply mechanism, `Rebus.AwsSnsAndSqs`'s source and licence text, and `Rebus.Oracle.Devart`'s repository.
- Any current performance figure, and Native AOT on real transports.
- Python interoperability in practice.
- The Code Maze authors' statements about MassTransit and NServiceBus, left to the other notes.

## 18. Open questions

1. Is a library envelope (`rbs2-*` headers and type names) acceptable on a broker shared with Java and Python, or must .NET speak the existing wire of [30] section 2.2, which in Rebus needs a custom serializer and leaves streams and direct reply-to outside the library?
2. Would LATTICE take Rebus for Azure Service Bus and AWS and use RabbitMQ.Client directly for the studio's streams, and is a mixed approach consistent with one topology emitter?
3. Is a single-maintainer dependency acceptable, and would LATTICE pin, mirror or be ready to fork it?
4. Does an outbox in a SQL table of the library's own fit PRI-52 as coordination state, given the authoritative store is RDF?
5. Should the emitter of MSA-I12 set `ITopicNameConvention`, `CustomTypeNameConvention` and switch off topology declaration, so the emitted descriptor stays the one source?
6. Is AWS SNS needed, and would a third-party package be acceptable for it?

## References

1. Code Maze, "MassTransit Alternatives: Rebus and NServiceBus Compared", https://code-maze.com/aspnetcore-comparison-of-rebus-nservicebus-and-masstransit/, accessed 2026-12-07.
2. Code Maze, "Rebus in C#: The Lightweight .NET Service Bus", https://code-maze.com/rebus-dotnet/, accessed 2026-12-07.
3. rebus-org/Rebus, README, `LICENSE.md`, `CHANGELOG.md`, `.github/FUNDING.yml`, `appveyor.yml`, `scripts/`, source at commit `965a3791`, https://github.com/rebus-org/Rebus, accessed 2026-12-07.
4. Rebus wiki at commit `085e44d`, pages Outbox, Delivery guarantees, Idempotence, Transactions, Transaction context, Wire level format of messages, Serialization, Routing, Timeouts, Data bus, https://github.com/rebus-org/Rebus/wiki, accessed 2026-12-07.
5. rebus-org repositories, https://github.com/orgs/rebus-org/repositories?q=rebus.&type=all (three pages), and read-only clones of each, accessed 2026-12-07.
6. NuGet search API, https://azuresearch-usnc.nuget.org/query?q=Rebus&take=300&prerelease=true&semVerLevel=2.0.0, accessed 2026-12-07.
7. NuGet registration and flat container APIs, nuspecs and packages, https://api.nuget.org/v3/registration5-gz-semver2/ and https://api.nuget.org/v3-flatcontainer/, accessed 2026-12-07.
8. rebus-org/Rebus.RabbitMq at commit `7e8933d`, https://github.com/rebus-org/Rebus.RabbitMq, accessed 2026-12-07.
9. rebus-org/Rebus.AzureServiceBus at commit `82a2acf`, https://github.com/rebus-org/Rebus.AzureServiceBus, accessed 2026-12-07.
10. rebus-org/Rebus.AzureTables at commit `a74ac60`, https://github.com/rebus-org/Rebus.AzureTables, accessed 2026-12-07.
11. rebus-org/Rebus.AmazonSQS at commit `a270df2`, https://github.com/rebus-org/Rebus.AmazonSQS, accessed 2026-12-07.
12. rebus-org/Rebus.SqlServer at commit `8050bf5`, https://github.com/rebus-org/Rebus.SqlServer, accessed 2026-12-07.
13. rebus-org/Rebus.PostgreSql at commit `b483514`, https://github.com/rebus-org/Rebus.PostgreSql, accessed 2026-12-07.
14. rebus-org/Rebus.ServiceProvider at commit `6549b59`, https://github.com/rebus-org/Rebus.ServiceProvider, accessed 2026-12-07.
15. rebus-org/Rebus.OpenTelemetry at commit `f9c0446`, https://github.com/rebus-org/Rebus.OpenTelemetry, accessed 2026-12-07.
16. rebus-org/Rebus.TestHelpers at commit `115c261`, https://github.com/rebus-org/Rebus.TestHelpers, accessed 2026-12-07.
17. rebus-org/RebusSamples at commit `1a11983`, `FSharp/OnboardingSaga`, https://github.com/rebus-org/RebusSamples, accessed 2026-12-07.
18. Rebus issues, https://github.com/rebus-org/Rebus/issues, and issue #1095, https://github.com/rebus-org/Rebus/issues/1095, accessed 2026-12-07.
19. Rebus.RabbitMq issues, https://github.com/rebus-org/Rebus.RabbitMq/issues, #122 and #138, accessed 2026-12-07.
20. Rebus.AzureServiceBus issues, https://github.com/rebus-org/Rebus.AzureServiceBus/issues, accessed 2026-12-07.
21. Rebus discussions, https://github.com/rebus-org/Rebus/discussions, accessed 2026-12-07.
22. Rebus security overview, https://github.com/rebus-org/Rebus/security, accessed 2026-12-07.
23. GitHub Advisory Database, https://github.com/advisories?query=rebus, accessed 2026-12-07.
24. OSV query API, https://api.osv.dev/v1/query, queried per package as in section 10, accessed 2026-12-07.
25. NVD CVE API, https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=rebus, accessed 2026-12-07.
26. Rebus Pro and Fleet Manager, https://pro.rebus.fm/ (redirected from https://rebus.fm/rebus-pro/), accessed 2026-12-07.
27. Rebus FM, https://rebus.fm/ and https://rebus.fm/what-is-rebus/, accessed 2026-12-07.
28. RebusRabbitMqSpeedTest README, committed 2016-08-01, https://github.com/mookid8000/RebusRabbitMqSpeedTest, accessed 2026-12-07.
29. Rebus.AwsSnsAndSqs 8.0.25 nuspec, https://api.nuget.org/v3-flatcontainer/rebus.awssnsandsqs/8.0.25/rebus.awssnsandsqs.nuspec, accessed 2026-12-07.
30. [What LATTICE's runtime needs from a .NET messaging and dependency injection library](01-lattice-runtime-requirements.md), this directory, 2026-12-07.
31. Microsoft, "Scalability and performance targets for Table storage", https://learn.microsoft.com/en-us/azure/storage/tables/scalability-targets, and "Performing entity group transactions", https://learn.microsoft.com/en-us/rest/api/storageservices/performing-entity-group-transactions, accessed 2026-12-07.
