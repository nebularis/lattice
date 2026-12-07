<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Rebus for LATTICE's .NET runtime

2026-12-07

We studied Rebus, the MIT-licensed service bus library for .NET, its 62 organisation repositories, its RabbitMQ, Azure Service Bus, Azure Tables and Amazon SQS integrations, its persistence and outbox, its wire format, its advisory record and its supply chain, by reading the source at the commits named in the references, the wiki, NuGet metadata, the issue trackers, OSV and the vendor's pages. Rebus core is current (8.11.0 on 2026-11-26, targets `net8.0`, `net10.0`, `net11.0` and `netstandard2.0`) and has one direct dependency, Newtonsoft.Json. No advisory has ever been published for a Rebus package. The RabbitMQ and Azure Service Bus transports are maintained and use current client majors (RabbitMQ.Client 7.3.0, Azure.Messaging.ServiceBus 7.20.1). Amazon SQS has a maintained transport without SNS. The project is in practice one maintainer, who holds the only NuGet owner account and publishes from a workstation by script, and its commercial arm sells support and a closed monitoring tool, Fleet Manager, while the library stays free. Against LATTICE's needs, Rebus is small and explicit and testable without a broker, but its own envelope (`rbs2-*` headers and .NET type names), its fixed RabbitMQ topology, its lack of stream support and an outbox only for SQL Server and PostgreSQL with no inbox are the points a reviewer has to weigh. Section 15 places it against the requirements in [note 01](01-lattice-runtime-requirements.md) [30]. Section 19 records a second pass that checked the note against full clones of every repository at the release tags.

This is a research note. It decides nothing.

Nothing was built or run. Clones were read only. A statement marked **hypothesis** is our inference from code or documents and was not tested. "Not verified" means we looked and could not confirm. A finding "from the source" is what the code says, not observed run-time behaviour.

## 1. The two Code Maze articles

| Article | Author | Published | Updated | Tested with |
|---|---|---|---|---|
| "MassTransit Alternatives: Rebus and NServiceBus Compared" [1] | Michal Kaminski | 2024-12-16 | 2026-08-17 | .NET 10.0.10, MassTransit 8.5.10 |
| "Rebus in C#: The Lightweight .NET Service Bus" [2] | Phil Broderick | 2023-01-10 | 2026-08-30 | .NET 10.0.10 |

Both were read in full. What they say about Rebus that we checked against the source:

| Claim | What we found |
|---|---|
| Rebus is MIT and free at any size, with Fleet Manager the paid part [1][2] | Correct. The licence file is the MIT text in every organisation repository we cloned [3][35]. Fleet Manager ships as `Rebus.FleetManager` with no licence in its package metadata and no public repository [7] |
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
- **Activity.** Core commits per year since 2019 are 95, 40, 50, 67, 72, 60, 18 and 15 (2026 to date), merges included. By author name on the default branch, the maintainer wrote 13 of the 15 commits of the last 12 months (87%, 3 authors), 80 of the 100 of the last 36 months (80%, 10 authors) and 2,956 of 3,506 of all time (84%, 98 author names) [3]. Integration repositories follow the same pattern, the maintainer being the main committer in each one active in 2026 [3][8][9][12][35].
- **Open work.** 22 open issues in core, the oldest Native AOT (#1095, 2023-06-06), 5 in Rebus.RabbitMq, 3 in Rebus.AzureServiceBus [18][19][20]. 7 of the 13 discussions listed are marked unanswered [21].
- **Maintainer and governance.** Mogens Heller Grabe created Rebus and is named in `LICENSE.md` as copyright holder, and the vendor Rebus FM ApS is named as company and copyright holder in the project files [3][27]. Every official package on NuGet has one owner account, `mookid8000` [6]. We found no governance document, no `SECURITY.md` in any of the 57 organisation repositories cloned, and no second maintainer with publishing rights [3][22][35]. The bus factor is one (finding from [3][6], the rights of other organisation members on GitHub are not visible from a clone and not verified).
- **Funding.** `.github/FUNDING.yml` has one active line, `custom: ["https://pro.rebus.fm"]`, pointing at Rebus Pro [3]. Rebus FM sells Rebus Pro (a support agreement with bug fixing begun within 24 hours, a Fleet Manager licence, cloud-hosted with a 10 to 40 GB monthly ingestion quota or self-hosted without limit, and a private Slack channel) at EUR 350, 490 and 630 a month or by quote, with consulting and training [26][27]. The vendor's site says the business area of power-trading software moved to another company in February 2025 [27].
- **Licence.** `LICENSE.md` carries the MIT text, whose SPDX identifier is `MIT`, with a closing paragraph (line 27 at 8.11.0) "If the license has the opposite effect for your specific usage/organization/whatever, please contact me". Every package we read declares `<PackageLicenseExpression>MIT</PackageLicenseExpression>` [3][7]. The README and vendor say "Rebus is FREE as in beer 🍺 and speech 💬, and it will stay that way forever" [3][27]. We found no announced change of any package's licence in the changelogs, issues, discussions, vendor pages or a web search [3][18][21][27]. The commercial parts are Fleet Manager and the support agreement.

## 3. The organisation's packages

Sixty-two repositories match `rebus.` in the organisation [5]. Versions, dates and downloads are NuGet's on 2026-12-07 [6][7]. Last commits, tags and authors come from full-history clones of each repository's default branch on 2026-12-07 [35], and the commit in the "Last commit" column is the one we read. "Highest tag" is the highest stable version tag and the date of its commit. The commit columns count commits on the default branch in the 12 and 36 months to 2026-12-07, then the number of distinct author names and the maintainer's share. Author names are counted as written, so one person under two names counts twice, and bot branches that were never merged are not counted. Every repository's licence file is the MIT text (SPDX `MIT`), named `LICENSE.md` in all but Rebus.Consul, whose file is `LICENSE`. The archived flag is not visible from a clone. The organisation's web listing marks only Rebus.Owin archived, and in the clones only Rebus.AzureStorage ("THIS REPO IS TO BE DEPRECATED!") and Rebus.Msmq.Experimental ("DEPRECATED", pointing to Rebus.Msmq.Messaging) say so in their README. The repository of each package is taken from the `repository` element of its nuspec where that names one, and otherwise from the name.

| Package (repository) | Purpose | Latest NuGet release | Last commit | Highest tag | Commits 12 m / 36 m (authors, maintainer's share) | Downloads |
|---|---|---|---|---|---|---|
| Rebus | core | 8.11.0, 2026-11-26 | `965a379`, 2026-11-26 | 8.11.0, 2026-11-26 | 15 (3, 87%) / 100 (10, 80%) | 88,870,989 |
| Rebus.Tests.Contracts (Rebus) | contract tests for implementers | 8.11.1, 2026-11-26 | as Rebus | none for 8.11.1, built from `db10f49` | as Rebus | 206,112 |
| Rebus.RabbitMq | transport | 11.0.0, 2026-11-26 | `7e8933d`, 2026-11-26 | 11.0.0, 2026-11-26 | 10 (3, 80%) / 68 (7, 87%) | 18,512,869 |
| Rebus.AzureServiceBus | transport | 10.7.1, 2026-08-17 | `82a2acf`, 2026-08-17 | 10.7.1, 2026-08-17 | 6 (2, 83%) / 41 (7, 63%) | 8,889,100 |
| Rebus.AmazonSqs (Rebus.AmazonSQS) | transport, SQS only | 8.1.0, 2026-08-19 | `a270df2`, 2026-08-19 | 8.1.0, 2026-08-19 | 9 (2, 67%) / 11 (2, 73%) | 2,084,752 |
| Rebus.AzureQueues | Azure Storage Queues transport | 4.1.0, 2026-06-02 | `56f4ae3`, 2026-06-02 | 4.1.0, 2026-06-02 | 3 (2, 67%) / 3 (2, 67%) | 520,681 |
| Rebus.GoogleCloudPubSub | transport, version 0.0.x | 0.0.12, 2024-10-01 | `4e2e9a5`, 2024-10-01 | 0.0.12, 2024-10-01 | 0 / 16 (2, 50%) | 78,833 |
| Rebus.Msmq | MSMQ transport, `net461` | 7.0.0, 2023-11-15 | `bf4cfde`, 2023-11-15 | 7.0.0, 2023-11-15 | 0 / 0 | 244,763 |
| Rebus.Msmq.Messaging | MSMQ transport, `netstandard2.0` | 1.0.0, 2023-11-15 | `a5e7ad4`, 2024-10-03 | 1.0.0, 2023-11-15 | 0 / 1 (1, 100%) | 29,771 |
| Rebus.Msmq.Experimental | deprecated in its README | 3.0.0, 2023-11-15 | `5806fb5`, 2024-10-03 | 3.0.0, 2023-11-15 | 0 / 1 (1, 100%) | 15,967 |
| Rebus.SqlServer | transport, sagas, subscriptions, timeouts, data bus, outbox | 8.4.2, 2026-10-01 | `8050bf5`, 2026-10-01 | 8.4.2, 2026-10-01, at `26638a6`, which is not on the default branch | 8 (2, 88%) / 27 (4, 85%) | 12,489,025 |
| Rebus.PostgreSql | transport, sagas, subscriptions, timeouts, outbox | 9.1.1, 2024-05-20 | `b483514`, 2024-05-20 | 9.1.1, 2024-05-20 | 0 / 4 (1, 100%) | 1,519,346 |
| Rebus.MySql | transport and persistence | 4.0.0, 2023-11-15 | `e1b08c7`, 2023-11-15, bot branch 2026-11-03 | 4.0.0, 2023-11-15 | 0 / 0 | 734,290 |
| Rebus.Oracle | transport and persistence | 3.0.0, 2023-11-15 | `3a38cd6`, 2023-11-15 | 3.0.0, 2023-11-15 | 0 / 0 | 92,940 |
| Rebus.Oracle.Devart (Rebus.Oracle) | Oracle with the Devart driver, a project in Rebus.Oracle built from the same commit | 3.0.0, 2023-11-15 | as Rebus.Oracle | as Rebus.Oracle | as Rebus.Oracle | 44,229 |
| Rebus.MongoDb | sagas, subscriptions, timeouts, data bus | 9.0.0, 2024-12-18 | `328abf8`, 2024-12-18 | 9.0.0, 2024-12-18 | 0 / 17 (2, 29%, a contributor wrote 12) | 1,571,930 |
| Rebus.RavenDb | persistence | 7.0.1, 2023-11-16 | `08e2024`, 2023-11-16 | 7.0.1, 2023-11-16 | 0 / 0 | 704,426 |
| Rebus.AzureTables | sagas and subscriptions | 1.1.0, 2026-06-02 | `a74ac60`, 2026-06-02 | 1.1.0, 2026-06-02 | 4 (2, 75%) / 4 (2, 75%) | 116,387 |
| Rebus.AzureBlobs | data bus | 1.1.0, 2025-06-06 | `af104f6`, 2025-07-28 | 1.1.0, 2025-06-06 | 0 / 4 (2, 75%) | 605,279 |
| Rebus.AzureStorage | deprecated in its README | 4.3.1, 2020-02-17 | `8221513`, 2022-06-10 | 5.0.0, 2019-02-14, never released as stable | 0 / 0 | 347,185 |
| Rebus.AmazonS3 | data bus | 3.0.0, 2023-11-15 | `a847f11`, 2023-11-15 | 3.0.0, 2023-11-15 | 0 / 0 | 208,703 |
| Rebus.ServiceProvider | Microsoft.Extensions.DependencyInjection and hosting | 10.8.0, 2026-11-11 | `6549b59`, 2026-11-11 | 10.8.0, 2026-11-11 | 8 (2, 75%) / 43 (8, 65%) | 18,737,087 |
| Rebus.Autofac | container adapter | 9.0.0, 2023-11-15 | `d9a01f0`, 2023-11-15 | 9.0.0, 2023-11-15 | 0 / 0 | 13,201,644 |
| Rebus.Castle.Windsor (Rebus.CastleWindsor) | container adapter | 6.1.0, 2020-12-01 | `c21b4a6`, 2022-06-10 | 6.1.0, 2020-12-01 | 0 / 0 | 3,387,636 |
| Rebus.StructureMap | container adapter | 5.0.1, 2019-12-16 | `b0d8ce6`, 2022-06-10 | 5.0.1, 2019-12-16 | 0 / 0 | 3,592,022 |
| Rebus.Unity | container adapter | 6.0.0, 2021-07-06 | `115f339`, 2022-06-10 | 6.0.0, 2021-07-06 | 0 / 0 | 650,214 |
| Rebus.Ninject | container adapter | 4.1.0, 2020-10-25 | `e4733c5`, 2022-06-10 | 4.1.0, 2020-10-25 | 0 / 0 | 637,053 |
| Rebus.LightInject | container adapter | 6.0.0, 2023-11-15 | `d225179`, 2023-11-15 | 6.0.0, 2023-11-15 | 0 / 0 | 388,087 |
| Rebus.SimpleInjector | container adapter | 9.0.0, 2023-11-15 | `fee8898`, 2023-11-15 | 9.0.0, 2023-11-15 | 0 / 0 | 340,354 |
| Rebus.DryIoc | container adapter | 5.0.0, 2023-11-15 | `f61e9eb`, 2023-11-15 | 5.0.0, 2023-11-15 | 0 / 0 | 122,156 |
| Rebus.Wire | container adapter | 5.0.0, 2018-10-08 | `644de76`, 2022-06-10 | 5.0.0, 2018-10-09 | 0 / 0 | 80,605 |
| Rebus.Serilog | logging | 8.1.0, 2025-08-17 | `85bd3cd`, 2025-08-17 | 8.1.0, 2025-08-17 | 0 / 1 (1, 100%) | 16,130,751 |
| Rebus.Log4net | logging | 6.0.0, 2023-11-15 | `0a2f0f1`, 2023-11-15, bot branch 2026-04-14 | 6.0.0, 2023-11-15 | 0 / 0 | 8,133,377 |
| Rebus.Microsoft.Extensions.Logging | logging | 5.2.0, 2025-11-15 | `7e2f04b`, 2025-11-15 | 5.2.0, 2025-11-15 | 0 / 7 (3, 57%) | 7,496,785 |
| Rebus.NLog | logging | 6.0.0, 2023-11-15 | `0cc4959`, 2023-11-15 | 6.0.0, 2023-11-15 | 0 / 0 | 2,921,527 |
| Rebus.Diagnostics (Rebus.OpenTelemetry) | `ActivitySource` and `Meter` | 1.5.0, 2026-11-11 | `f9c0446`, 2026-11-11 | 1.5.0, 2026-11-11 | 9 (3, 44%) / 24 (8, 46%) | 2,717,007 |
| Rebus.OpenTelemetry | OpenTelemetry SDK registration | 1.5.0, 2026-11-11 | as Rebus.Diagnostics | as Rebus.Diagnostics | as Rebus.Diagnostics | 2,520,851 |
| Rebus.TestHelpers | fake bus, saga fixture | 9.3.0, 2025-10-21 | `115c261`, 2025-10-21 | 9.3.0, 2025-10-21 | 0 / 9 (2, 89%) | 2,243,762 |
| Rebus.Async | request and reply awaited in process | 10.0.0, 2023-11-15 | `fcb4e34`, 2023-11-15 | 10.0.0, 2023-11-15 | 0 / 0 | 2,274,120 |
| Rebus.Events | event callbacks on bus hooks | 6.0.0, 2023-11-15 | `1efdd19`, 2023-11-15 | 6.0.0, 2023-11-15 | 0 / 0 | 2,156,627 |
| Rebus.TransactionScopes | `System.Transactions` enlistment | 7.0.1, 2024-02-23 | `fdb1633`, 2024-02-23 | 7.0.1, 2024-02-23 | 0 / 4 (2, 75%) | 1,020,728 |
| Rebus.UnitOfWork | unit of work plugin | 7.0.1, 2023-11-15 | `11faaaa`, 2024-08-10 | 7.0.1, 2023-11-15 | 0 / 3 (2, 67%) | 843,211 |
| Rebus.Jil | serializer | 5.0.0, 2023-11-15 | `288915b`, 2023-11-15 | 5.0.0, 2023-11-15 | 0 / 0 | 266,492 |
| Rebus.Protobuf | serializer, protobuf-net | 5.0.0, 2023-11-15 | `0bbff7d`, 2023-11-15 | 5.0.0, 2023-11-15 | 0 / 0 | 180,307 |
| Rebus.MsgPack | serializer, MessagePack 2.5.192 | 7.1.0, 2024-11-15 | `2e15081`, 2024-11-15 | 7.1.0, 2024-11-15 | 0 / 1 (1, 100%) | 95,446 |
| Rebus.Ceras | serializer | 1.0.1, 2023-11-16 | `ee37c29`, 2023-11-16 | 1.0.1, 2023-11-16 | 0 / 0 | 5,454 |
| Rebus.Hyperion | serializer | 0.0.2, 2023-11-15 | `fa8d913`, 2023-11-15 | 0.0.2, 2023-11-15 | 0 / 0 | 2,563 |
| Rebus.XmlConfig | endpoint mappings from `app.config` | 5.1.0, 2024-10-02 | `359a72d`, 2024-10-02 | 5.1.0, 2024-10-02 | 0 / 1 (1, 100%) | 223,174 |
| Rebus.Microsoft.Extensions.Configuration | endpoint mappings from configuration | 1.2.0, 2025-11-19 | `9a34270`, 2025-11-19 | 1.2.0, 2025-11-19 | 0 / 4 (2, 75%) | 102,535 |
| Rebus.SignalR | SignalR backplane, `net5.0` | 1.0.0, 2023-11-15 | `2be2191`, 2023-11-15 | 1.0.0, 2023-11-15 | 0 / 0 | 184,325 |
| Rebus.AutoScaling | experimental worker scaling | 5.0.0, 2023-11-15 | `cea6c54`, 2023-11-15 | 5.0.0, 2023-11-15 | 0 / 0 | 83,281 |
| Rebus.CircuitBreaker | circuit breaker, version 0.0.x | 0.0.5, 2024-11-16 | `f1551bb`, 2024-11-16 | 0.0.5, 2024-11-16 | 0 / 10 (3, 50%) | 7,327 |
| Rebus.Owin | OWIN hosting, archived in the web listing | 3.0.0, 2017-01-05 | `cda8503`, 2022-06-10 | 3.0.0, 2017-01-05 | 0 / 0 | 65,990 |
| Rebus.Recipes | helpers, unlisted on NuGet | 3.0.0, unlisted | `e3aa5c7`, 2017-01-05 | 3.0.0, 2017-01-05 | 0 / 0 | not shown |
| Rebus.ActiveMq, Rebus.Amqp, Rebus.Consul, Rebus.MessageValidation, Rebus.LegacyCompatibility, Rebus.SqlServerCe | never published or no longer on NuGet | none | 2016-12-19 to 2022-06-10 | none | 0 / 0 | none |
| Rebus.FleetManager (no public repository, clone refused) | commercial Fleet Manager client, no licence in metadata | 8.2.2, 2026-03-04 | not public | not public | not public | 1,984,455 |
| Rebus.Forklift.Common (no repository in its nuspec, `rebus-org/Rebus.Forklift` not found) | tooling, 2017 | 3.1.5, 2017-06-12 | not found | not found | not found | 49,837 |

The other matches are samples, demos, a build tool and a 2016 message viewer. Third-party packages extend the set, of which `Rebus.AwsSnsAndSqs` (SNS and SQS on AWS SDK v4, 8.0.25 on 2026-12-06, section 7) and `Rebus.Kafka` (5.0.0, 2025-03-12, MIT, last commit `2438c34` on 2025-03-12, no tags, 41 commits by 5 author names in 36 months) bear on this note [29][32][6]. Of the 55 official packages in the table with a NuGet release, 12 had one in the twelve months to 2026-12-07, Fleet Manager included. Most 2023-11-15 releases were the port to Rebus 8 and nothing since, and 27 of the 51 public repositories with a NuGet package have had no commit in the 36 months to 2026-12-07.

## 4. Rebus.RabbitMq

Read at tag 11.0.0, commit `7e8933d`, which is the default branch's head [8]. Line numbers below are at that tag.

| Aspect | Behaviour |
|---|---|
| Client | `RabbitMq.Client` 7.3.0 (`Rebus.RabbitMq.csproj` line 21), the current release on NuGet on 2026-12-07 (7.x is the async API) [7][8]. Moved to 7.x in transport 10.0.0. Core floor `rebus` 8.10.0 (line 20), targets `netstandard2.0`, `net8.0`, `net10.0` and `net11.0` |
| Topology | Two durable exchanges, direct `RebusDirect` and topic `RebusTopics`, names configurable by `ExchangeNames`. The input queue is durable, named by the endpoint, bound to `RebusDirect` with its own name as routing key. The error queue `error` is declared on first use. `Declarations(declareExchanges, declareInputQueue, bindInputQueue)` switches each off. In `RabbitMqTransport.cs`, `DeclareExchanges` (lines 373 to 387) declares the two exchanges, `DeclareQueue` (lines 389 to 413) declares the input queue with the input queue options and any other queue, the error queue included, with the default options, and `BindInputQueue` (line 417) binds the input queue to the direct exchange by its own name |
| Default queue arguments | Every queue is declared with `x-ha-policy: all`, the initial value of `Arguments` in `RabbitMqQueueOptionsBuilder.cs` lines 98 to 101, used for both the input and the default queue options. `AddArgument` adds to it and only `SetArguments` replaces it. It is a classic mirroring argument from old RabbitMQ versions that RabbitMQ 4 no longer has. We expect the broker to ignore it (**hypothesis**, broker behaviour cannot be settled from Rebus's source and was not tested on 4.x) |
| Publish and subscribe | A topic is the event type's simple assembly-qualified name, `Namespace.Type, Assembly`, by the default `ITopicNameConvention`. `Subscribe<T>()` binds the input queue to `RebusTopics` with that routing key. `topic@exchange` addresses another exchange. Subscriptions live in the broker, so no subscription store is needed |
| Send and routing | `Send` uses type-based routing from configuration (`Map<T>`, `MapAssemblyOf<T>`, `MapAssemblyNamespaceOf<T>`) to a queue name. `queue@exchange` targets another exchange |
| Delivery | Manual acknowledgement after the handler and the transaction context commit (`BasicConsumeAsync` with `autoAck: false`, line 841, `BasicAckAsync` in the ack callback, line 559). A failure nacks with `requeue: true` (line 577), the only nack in the transport. Rebus never rejects without requeue, so a broker dead-letter exchange is not used. Rebus moves a poison message to `error` itself |
| Ordering | No ordering guarantee beyond the queue's. Requeue after a failure changes order. No consistent-hash or partitioned consumer |
| Publisher confirms | On by default, 60 s timeout, configurable. Messages marked express go on a channel without confirms and non-persistent |
| Prefetch and concurrency | `Prefetch(n)`. Core defaults are 1 worker and a parallelism of 5 [3]. Optional batching of sends with `SetBatchSize` |
| Retries | In-process, by core's retry step, counted by the in-memory error tracker unless the queue supplies `x-delivery-count`. Second-level retry hands `IFailed<T>` to a handler that may defer or dead-letter |
| Deferred messages | Need a timeout store (`Timeouts(...)`) or the delayed-message-exchange plugin (`UseDelayedMessageExchange`, the plugin's exchange type `x-delayed-message`) |
| Large messages | No native handling. The data bus stores attachments elsewhere (SQL Server, file system, Azure Blobs, S3) [4] |
| Transactions and outbox | Outgoing messages are sent when the transaction context commits. No AMQP transactions |
| Connection recovery | `AutomaticRecoveryEnabled = true` and `NetworkRecoveryInterval` 30 s on the client (`ConnectionManager.cs` lines 150 and 151). Consumers are recreated on channel errors. Issue #138 reports a fixed one-minute delay before reconnecting after a node failure since 10.x. The code has that delay, since a failed consumer initialisation logs "waiting 1 m before trying again" and waits `TimeSpan.FromMinutes(1)` (lines 866 to 870), and a closed channel on receive waits 30 s (line 597). Issue #122 reports a message retried indefinitely after `unknown delivery tag` and acknowledgement timeouts, open since 2024-10-22 with a second report on 2026-11-24 [19]. The code path it describes exists, since a failed ack is retried three times and then the consumer is disposed (lines 552 to 566) without the failure reaching the error tracker, so the redelivered message is handled again (finding from the source, not reproduced) |
| Quorum queues | Supported through `InputQueueOptions(q => q.AddArgument("x-queue-type", "quorum"))`, covered by a test. `x-delivery-count` becomes `rbs2-delivery-count`, and is cleared when dead-lettered |
| Streams | None. The transport's sources at 11.0.0 contain no `x-stream`, `x-single-active-consumer`, offset or super stream code, and the only consume call is a classic `BasicConsumeAsync` |
| Priority, TTL, mandatory | `PriorityQueue`, `StrictPriorityQueue`, `SetQueueTTL`, `Mandatory` with a return callback. Per-message expiration from the `rbs2-time-to-be-received` header |
| TLS and identity | `Ssl(SslSettings)` and `CustomizeConnectionFactory`. A list of `ConnectionEndpoint` values in place of one connection string, for several nodes |
| Local testing | Its tests use Testcontainers for RabbitMQ in reconnection tests and a local broker otherwise |
| Open issues that matter | #122 (infinite retry), #138 (reconnect delay), #139 (upgrade to 10.x breaks `onCreated`), #137 (client update request) [19] |

## 5. Rebus.AzureServiceBus

Read at tag 10.7.1, commit `82a2acf`, the default branch's head, `netstandard2.0` only [9].

| Aspect | Behaviour |
|---|---|
| Client | `Azure.Messaging.ServiceBus` 7.20.1 (7.21.0 is current) and `Azure.Identity` 1.21.0 (current) as direct dependencies, with a core floor of Rebus 8.9.2 (`Rebus.AzureServiceBus.csproj` lines 19 to 21) [7][9] |
| Tier | The README says Standard tier is required, because pub/sub uses topics |
| Topology | One queue per endpoint. One topic per event type, its name the type name with characters outside letters, digits, `.`, `-`, `_` and `/` replaced by `_`. One subscription per subscribing endpoint on each topic, named after the input queue, with `ForwardTo` the input queue. Queues are created with `MaxDeliveryCount = 100` and optional partitioning, duplicate detection, lock duration, auto-delete on idle and default time to live. Name formatters include two legacy ones. In `AzureServiceBusTransport.cs`, subscriptions are created with `ForwardTo` the input queue (line 232) and corrected when it differs (lines 172 to 177), topics by `CreateTopicAsync` (line 264), queues by `CreateQueueAsync` (line 348) with `MaxDeliveryCount = 100` (line 320) |
| Publish and subscribe | Native. Subscription state is the broker's |
| Delivery | Peek-lock. Complete after commit, abandon on failure. `AutomaticallyRenewPeekLock()` renews locks for long handlers and, since 10.5.0, cancels a message's token when renewal fails |
| Ordering and sessions | A `SessionId` header is copied to and from the native property, but the receiver is not session-aware, so a session-enabled queue cannot be consumed by Rebus. The only receiver is `_client.CreateReceiver(Address, receiverOptions)` (`AzureServiceBusTransport.cs` line 779), and the sources contain no session receiver or session processor (finding from the source, not run against a session-enabled queue) |
| Prefetch | `EnablePrefetching(n)` |
| Retries and dead letters | Core retry as on RabbitMQ, the native delivery count optional (`UseNativeMessageDeliveryCount`). Poison messages go to a Rebus `error` queue by default. `UseNativeDeadlettering()`, documented as experimental, sends them to the native dead-letter subqueue with the reason and the exception text instead (`AdditionalAzureServiceBusConfigurationExtensions.cs` lines 14 to 26 and 74) |
| Deferred messages | Native through `ScheduledEnqueueTime`. The configuration installs a disabled timeout manager |
| Large messages | `SetMessagePayloadSizeLimit` and batching by `ServiceBusMessageBatch`. Bodies beyond the tier's limit need the data bus |
| Identity | A `TokenCredential` overload, so managed identity through `Azure.Identity`. `DoNotCreateQueues`, `DoNotCheckQueueConfiguration` and `DoNotConfigureTopic` allow running without Manage rights |
| Emulator | Since 10.6.0 a connection string with `UseDevelopmentEmulator=true` disables all management operations, so queues and topics must be in the emulator's configuration. Issue #118 asks for a separate management connection [20] |
| Open issues | 3, none on correctness [20] |

## 6. Rebus.AzureTables

Read at tag 1.1.0, commit `a74ac60`, the default branch's head [10]. Paths below are under `Rebus.AzureTables/`. It provides saga storage and subscription storage. It provides no timeouts, data bus, outbox or transport. Azure Table storage guarantees atomic batches only within one partition, at most 100 entities and 4 MiB, optimistic concurrency by ETag, no cross-partition transaction, no secondary index, and a target of 2,000 entities a second per partition [31].

- **Tables and partitions.** Every saga entity's partition key is the constant `Saga` (`AzureTables/Sagas/TableStorageSagaStorage.cs` line 18) and its row key the saga id (line 142). By default `StoreInAzureTables` registers one table, named `SagaData` unless configured, for every saga data type (`Config/AzureTablesSagaStorageConfigurationExtensions.cs` lines 21 to 39, and `TableClientFactory.GetTableClient` returns that default for any unregistered type, `AzureTables/Sagas/TableClientFactory.cs` lines 17 to 24). So by default every saga instance of every type sits in one partition of one table. With `automaticallyGenerateClients: true` each saga data type gets its own table named by the type's simple name (`AzureTables/Sagas/Internals/AutroCreateTableClientFactory.cs` line 16), still with one partition. This corrects our first reading, which said one partition per saga type.
- **Lookup.** `Find` queries with `filter: $"{tableEntityPropertyKey} eq '{propertyValue?.ToString() ?? ""}'"` (`TableStorageSagaStorage.cs` lines 64 to 68), with no escaping, no partition key and no saga type in the filter, and takes the first match. A value containing `'` therefore changes the query (finding from the source, effect not tested). In the default shared table, two saga data types that correlate on a property of the same name and value can match each other's entities, and the entity is then deserialised as the requested type (**hypothesis** from the source, not tested). The entities carry no type discriminator, only `SagaData`, the correlation properties, `SagaId` and `Revision` (lines 140 to 152, 175 to 190).
- **Concurrent starts.** `Insert` is `AddEntityAsync` keyed by the saga id alone (lines 92 to 107). Two messages that start a saga with the same correlation value each get a fresh id and can create two instances, since nothing makes the correlation value unique and core's `EnforceExclusiveAccess` locks only within one process (finding from the source, not run).
- **Update and delete.** `Update` reads the revision and ETag, then replaces with that ETag (lines 118 to 130), which is sound optimistic concurrency. `Delete` reads and compares the revision (lines 40 to 48) and then calls `DeleteEntityAsync(PartitionKey, sagaData.Id.ToString())` with no ETag (line 51), a check-then-act window in which a concurrent update is lost (finding from the source, effect not tested). Its changelog entry 1.0.1 says it fixed "inability to throw concurrency exception in saga storage when a race was detected during delete", which is the check, not the window.
- **Subscription storage.** One partition per topic, one row per subscriber address, upserted with `UpsertEntityAsync(new TableEntity(topic, subscriberAddress), ...)` and read by `s.PartitionKey == topic` (`AzureTables/Subscriptions/AzureTablesSubscriptionStorage.cs` lines 46 and 68). Usable for transports without native pub/sub, such as Azure Storage Queues.
- **Maintenance.** Eight versions in its changelog, five of them crediting contributors, the last on 2026-06-02 to update dependencies, 36 commits in all, one GitHub star in the web listing [5][10].
- **When sound.** Low-volume sagas on a transport without pub/sub, with one saga type per table or correlation property names that no two types share, where one partition's throughput suffices and duplicate saga starts cannot occur or are harmless. **When not.** High saga throughput, correlation values that may contain quotes, several saga types sharing the default table, concurrent initiators, or a need to commit saga state with outgoing messages, which nothing here provides.

## 7. AWS

- **Rebus.AmazonSQS** [11], version 8.1.0 on `AWSSDK.SQS` 4.0.0.5 (4.1.0.3 is current) and a core floor of Rebus 8.8.0 (`Rebus.AmazonSQS/Rebus.AmazonSQS.csproj` lines 22 and 23 at tag 8.1.0). Native deferral by delay. SQS has no pub/sub, so publishing needs a subscription store (SQL, MongoDB, Azure Tables) and becomes one send per subscriber. 8.1.0 copies a `MessageGroupId` header to the native property on standard queues for SQS fair queues (`AmazonSQS/AmazonSqsTransport.cs` lines 34 and 320 to 323). Maintained, nine commits by two authors in twelve months. The README documents a least-privilege IAM policy. Core issue #1204 on the AWS SDK 4 breaking change is still open [18].
- **SNS.** No official package. The third-party `Rebus.AwsSnsAndSqs` 8.0.25 (2026-12-06) was read at its tag `v8.0.25`, commit `f1b254b`, the default branch's head [29][32]. It targets `netstandard2.0` and `net8.0` on Rebus 8.11.0, `AWSSDK.SimpleNotificationService` and `AWSSDK.SQS` 4.1.0.3 and `AWSSDK.Core` 4.1.1.3 (`Rebus.AwsSnsAndSqs/Rebus.AwsSnsAndSqs.csproj` lines 4 and 53 to 57), above the AWSSDK.Core advisory below. Publishing creates an SNS topic (`RebusAmazon/Extensions/SnsClientExtensions.cs` line 23) and publishes to it (`RebusAmazon/Send/SnsAmazonSendMessageProcessor.cs` line 43). Subscribing subscribes the endpoint's SQS queue to the topic with `RawMessageDelivery` set (`RebusAmazon/AmazonSqsTransport.cs` lines 147 to 158), so subscription state is the broker's. Its `LICENSE.md` is the MIT text copied from Rebus, naming Rebus's copyright holder, and the nuspec declares it as a licence file, not an SPDX expression. One author wrote 162 of its 165 commits, with 78 in 2018, none from 2023 to 2025 and 13 in 2026. A GitHub Actions workflow builds and pushes to NuGet (`.github/workflows/dotnet.yml` line 102). Its bus factor is one and its activity is recent after three silent years.
- **Lowest-version resolution.** `AWSSDK.SQS` 4.0.0.5 resolves `AWSSDK.Core` 4.0.0.7, which is in the range of GHSA-9cvc-h2w8-phrp (low, fixed in 4.0.3.3) unless the application pins higher [24].

## 8. Persistence, sagas, outbox and delivery guarantees

- **Stores.** Sagas, subscriptions and timeouts in SQL Server, PostgreSQL, MySQL, Oracle, MongoDB, RavenDB, Azure Tables (sagas and subscriptions), the file system and memory. Data bus in SQL Server, MongoDB, Azure Blobs, S3, file system and memory [4][5].
- **Sagas.** A saga is a class deriving `Saga<TData>` with `IAmInitiatedBy<T>` and `IHandleMessages<T>` and a `CorrelateMessages` method mapping message fields to data fields. Saga data carry `Id` and `Revision` and are saved with optimistic concurrency, with saga conflict resolution attempted up to 10 times by default (`MaxConflictResolutionAttempts`). `MarkAsComplete` deletes the data. `EnforceExclusiveAccess` serialises handling per correlation value in process, or across processes with a custom lock [3][4]. Since 8.8.0 saga data ids come from a configurable `ISagaDataIdFactory`. The default is `Guid.CreateVersion7()` only where the build constant `HASGUIDV7` is set, which `Rebus.csproj` sets for the `net10.0` and `net11.0` builds (lines 23 to 25), and otherwise a sequential `SqlServerSagaIdFactory` (`Rebus/Sagas/Ids/DefaultSagaIdFactory.cs` lines 14 to 21 at 8.11.0). The changelog and the code comment say .NET 9 and later, but an application on .NET 9 resolves the `net8.0` build and so gets the SQL Server style ids (finding from the build constants, not run) [3].
- **Idempotent sagas.** `EnableIdempotentSagas` stores handled message ids and their outgoing messages in the saga data and replays them on redelivery. The wiki warns that the stored outbox is deleted with the saga data on `MarkAsComplete` and that the saga's lifetime must be bounded [4].
- **Outbox.** For SQL Server and PostgreSQL, read at Rebus.SqlServer tag 8.4.2 (commit `26638a6`) and Rebus.PostgreSql tag 9.1.1 (commit `b483514`) [12][13]. Paths below are under each repository's project folder. For an incoming message, `OutboxIncomingStep` opens a new connection from the outbox connection string, begins a transaction, puts it in the transaction context under `current-outbox-connection` and commits it in a commit callback (SQL Server `SqlServer/Outbox/OutboxIncomingStep.cs` lines 19 to 40, `Config/Outbox/OutboxConnectionProvider.cs` lines 16 to 26). The application's own SQL joins that transaction only if it uses that connection. Outside a handler, `RebusTransactionScope.UseOutbox(connection, transaction)` supplies it (`Config/Outbox/OutboxExtensions.cs` line 76). Sends are queued by `OutboxClientTransportDecorator` and inserted in a commit callback (`SqlServer/Outbox/OutboxClientTransportDecorator.cs` lines 30 to 71).
  - **SQL Server.** `OutboxForwarder` polls every second and has a cleaner task every 120 s (`SqlServer/Outbox/OutboxForwarder.cs` lines 46 and 47). It reads up to 100 rows with `SELECT TOP {maxMessageBatchSize} ... WITH (UPDLOCK, READPAST) WHERE [Sent] = 0 ORDER BY [Id]` (`SqlServer/Outbox/SqlServerOutboxStorage.cs` line 220), sends them in a Rebus transaction with a fixed retry schedule, and marks them `UPDATE ... SET [Sent] = 1` (line 204) in the same database transaction. The cleaner's body only logs a debug line (`OutboxForwarder.cs` lines 101 to 104), and no code in the package deletes outbox rows, so sent rows stay in the table and it grows until the application purges it (finding from the source, not run). The table's only index is the primary key on `[Id]` (`SqlServerOutboxStorage.cs` lines 47 to 57). The eager-send path, `TryEagerSend` (`OutboxForwarder.cs` lines 106 to 128), is dead code. Its only call is in `SqlServer/Outbox/Archive/OutboxTransportDecorator.cs` line 71, a file that is commented out entirely. Its query, `WHERE [CorrelationId] = @correlationId [Sent] = 0` (`SqlServerOutboxStorage.cs` line 215), lacks an `AND` and would fail if reached (finding from the source, never run by us). Messages therefore leave the outbox only by polling.
  - **PostgreSQL.** `OutboxForwarder` polls every second and has no cleaner and no eager send (`PostgreSql/Outbox/OutboxForwarder.cs` lines 41 to 53). The batch is read by `DELETE FROM ... WHERE "Id" in (select ... order by "Id" asc for update skip locked limit 100) returning ...` (`PostgreSql/Outbox/PostgreSqlOutboxStorage.cs` lines 218 to 229), so rows are deleted in the transaction that sends them and the `Sent` column it creates (line 57) is not used by this path.
  - **Both.** The polling interval is a constant, not configurable. Delivery from the outbox is at least once, since a crash after sending and before the database commit repeats the batch. Issue #1217 asks how to change the polling interval and #1218 asks for multitenancy [18].
- **No inbox.** Neither outbox records incoming message ids for deduplication. The live write path, `Save(outgoingMessages, dbConnection)`, writes `CorrelationId`, `MessageId` and `SourceQueue` as `NULL` (`SqlServerOutboxStorage.cs` lines 93 to 98 and 172 to 191). Only the commented-out archive class passed a message id, and nothing reads those columns. The configuration method's documentation still says it stores "a (message ID, source queue) tuple for all processed messages", "enabling truly idempotent message processing" (`Config/Outbox/SqlServerOutboxConfigurationExtensions.cs` lines 17 to 19), which the code no longer does. Idempotency is the application's, or the idempotent saga's [4][12].
- **Saga state and outbox in one transaction.** `SqlServerSagaStorage` opens a connection from its own `DbConnectionProvider` for each operation (`SqlServer/Sagas/SqlServerSagaStorage.cs` lines 87, 211, 320 and 361) and never reads `current-outbox-connection`. The provider opens a new `SqlConnection` and enlists it in `System.Transactions.Transaction.Current` only when `enlistInAmbientTransaction` is set (`SqlServer/DbConnectionProvider.cs` lines 70 to 89). So saga data and outbox rows commit in separate transactions (finding from the source, not run). Whether an ambient `TransactionScope` could join them cannot be settled by reading, since the outbox connection is opened and its transaction begun by the outbox step itself, outside the saga storage's provider.
- **Claims.** The wiki says "_Exactly once_ has a (*) next to it, because in the general case, it is simply not possible" and promises "a strict _at least once_-delivery guarantee" by committing in the right order, receive, work, then delete [4]. If the work commits and the queue acknowledgement fails, the message is handled again and the handler must repeat its outgoing messages, which the wiki states [4].

## 9. Serialisation, the wire and other languages

- **Serializers.** System.Text.Json by default since 7.0, Newtonsoft.Json by `UseNewtonsoftJson`, with a `JsonInteroperabilityMode` of `FullTypeInformation` (`TypeNameHandling.All`, the default for Newtonsoft) or `PureJson`. Packages for protobuf-net, MessagePack, Jil, Ceras and Hyperion. A custom `ISerializer` maps a `Message` to a `TransportMessage` of string headers and a byte body [3][4].
- **Envelope.** A message is string headers plus bytes. Rebus's headers use the `rbs2-` prefix, among them `rbs2-msg-id`, `rbs2-msg-type`, `rbs2-content-type` (`application/json;charset=utf-8`), `rbs2-corr-id`, `rbs2-corr-seq`, `rbs2-return-address`, `rbs2-sender-address`, `rbs2-intent` (`p2p` or `pub`), `rbs2-senttime`, `rbs2-deferred-until`, `rbs2-defer-count`, `rbs2-error-details`, `rbs2-source-queue`, `rbs2-in-reply-to` and `rbs2-delivery-count`, all constants in `Rebus/Messages/Headers.cs` (lines 14 to 141 at 8.11.0) [3]. On RabbitMQ every header goes as an AMQP application header with string values, and a few also set AMQP properties (content type, delivery mode, expiration, priority, type) [8]. On Azure Service Bus they go as application properties, and message id, correlation id, content type and subject set native properties [9].
- **Type names.** `rbs2-msg-type` is the .NET simple assembly-qualified name, and the JSON serializer refuses a message whose type it cannot load. `CustomTypeNameConvention` maps types to short names, which removes .NET names from the wire [3].
- **Python without Rebus.** A Python consumer on RabbitMQ can bind its own queue to `RebusTopics` with the topic routing key and read JSON bodies and `rbs2-*` headers. A Python producer must set `rbs2-msg-type` to a name the receiver resolves and `rbs2-content-type`, and should set `rbs2-msg-id`, since a missing id is replaced by a hash of the body [8]. This is feasible with pika and the azure-servicebus SDK (**hypothesis**, not tested, and there is no schema or specification of the envelope beyond the wiki page and `Headers.cs` [4][3]). Consuming bodies with no Rebus headers needs a custom serializer.
- **Trace context.** `Rebus.Diagnostics` 1.5.0 writes `activity.Id`, which is in W3C `traceparent` form when the W3C id format is in use, to a header named `rbs-ot-tracestate`, and baggage to `rbs-ot-correlation-context`, not to `traceparent` or `baggage` (`Rebus.Diagnostics/Diagnostics/RebusDiagnosticConstants.cs` lines 8 and 9, `Rebus.Diagnostics/Diagnostics/Outgoing/OutgoingDiagnosticsStep.cs` line 93). Other languages need a mapping [15].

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
- **Release automation.** Core's `appveyor.yml` restores, builds and runs the tests (lines 15 to 23) and publishes nothing. Publishing is by `scripts/release.cmd`, which runs `dotnet pack` into a local `deploy` folder (line 35) and calls `scripts/push.cmd`, which pushes with the checked-in `tools/NuGet/NuGet.exe` to nuget.org (lines 19 and 30), so the API key is on the machine that runs it. Rebus.RabbitMq and Rebus.AzureServiceBus carry the same three scripts. The SourceLink map inside the 8.11.0 package's `lib/net10.0/Rebus.pdb` names the build path `C:\projects-rebus\Rebus\`, consistent with a workstation build. Of the 57 organisation repositories cloned, only Rebus.OpenTelemetry has a GitHub Actions workflow, which builds and tests on push and does not publish, and the third-party Rebus.AwsSnsAndSqs publishes from its workflow. There is no CI publishing, provenance attestation or reproducible-build check in any official repository [3][8][9][35]. Dependabot branches exist in some repositories and are not always merged [5].
- **Signing in the build.** Core's `Rebus.csproj` has no strong-name key, no signing property and no `Deterministic` or `ContinuousIntegrationBuild` setting, and no `.snk` file exists in the repository at 8.11.0 [3].
- **Metadata.** The nuspecs of 26 official packages built in their own repositories name `rebus-org/Rebus` as their repository, among them Rebus.PostgreSql, Rebus.MongoDb, Rebus.Async, Rebus.Autofac and Rebus.AzureQueues, and where they record a commit it is in the package's own repository. Five name no repository URL (Rebus.FleetManager, Rebus.MsgPack, Rebus.GoogleCloudPubSub, Rebus.CircuitBreaker, Rebus.Forklift.Common), and Rebus.Msmq.Messaging names `rebus-org/Rebus.Msmq` with a commit that is in `rebus-org/Rebus.Msmq.Messaging`. Rebus.Oracle.Devart names `rebus-org/Rebus.Oracle`, which holds its project [7][35]. Repository metadata cannot be relied on to locate the source of a package.

## 12. Hosting and dependency injection

- **Rebus.ServiceProvider** registers a bus with `services.AddRebus(configure => ..., onCreated: ..., isDefaultBus: ..., key: ..., startAutomatically: ...)`. Several buses per container are allowed, a keyed bus is found through `IBusRegistry`, and `startAutomatically: false` starts it with zero workers. `builder.Host.AddRebusService(...)` gives each bus its own container, for a modular monolith [14].
- **Handlers** are registered explicitly with `AddRebusHandler<T>()` or `AddRebusHandler<T>(factory)`, or by scanning with `AutoRegisterHandlersFromAssemblyOf<T>()`. Without a container, `BuiltinHandlerActivator.Handle<T>(Func<T, Task>)` registers a function as a handler [3][14].
- **One-way clients.** `Configure.OneWayClient()` and transport methods such as `UseRabbitMqAsOneWayClient` and `UseAzureServiceBusAsOneWayClient` give a bus with no input queue [3][8][9].
- **Configuration.** Fluent code. Endpoint mappings can come from `Microsoft.Extensions.Configuration` [5]. Other researchers cover dependency injection itself.

## 13. Observability, testing, performance, AOT and F#

- **Observability.** `Rebus.Diagnostics` emits an `ActivitySource` and a `Meter` named `Rebus.Diagnostics` with send and receive activities, message counts, sizes and delays, and `Rebus.OpenTelemetry` registers them [15]. Logging adapters for Microsoft.Extensions.Logging, Serilog, NLog and log4net [5]. Fleet Manager is the commercial dashboard [26].
- **Testing without a broker.** An in-memory transport (`InMemNetwork`), in-memory saga, subscription and timeout stores, `Rebus.TestHelpers` with `FakeBus`, `SagaFixture` and `FakeRebusTime`, and `Rebus.Tests.Contracts` for transport implementers [3][16]. Core reads time through `IRebusTime`, which a test can replace [16].
- **Performance.** The only figures we found from the project are the maintainer's 2016 speed test on RabbitMQ, 1,829 sends and 6,500 receives a second, which he calls "unscientifically" measured on a 2013 laptop in a virtual machine [28]. 8.5.0 and 8.6.0 note performance work [3]. No current benchmark found.
- **Native AOT and trimming.** No `IsAotCompatible`, `IsTrimmable`, `RequiresUnreferencedCode`, `RequiresDynamicCode` or `DynamicallyAccessedMembers` anywhere in the core repository at 8.11.0, and `Rebus.csproj` sets none of them [3]. Issue #1095 is open since 2023, and the maintainer wrote in 2024 that he would "love to support AOT, but I haven't tried it". A participant reported a working in-memory and SQS sample in late 2024 with System.Text.Json [18]. Not supported, not verified to fail.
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
| 3. `amq.rabbitmq.reply-to` | no. Rebus.Async 10.0.0 sends a request with a message id prefixed `request-reply`, the reply goes to the requester's input queue by `rbs2-return-address`, and `ReplyHandlerStep` completes a task held in a static in-process dictionary when `rbs2-in-reply-to` matches (`Rebus.Async/AsyncBusExtensions.cs` lines 23 and 87 to 100, `Rebus.Async/Internals/ReplyHandlerStep.cs` lines 26 to 54, default timeout 5 s). A reply that reaches another instance competing on the same queue finds no entry, is logged and passed on to the ordinary handlers [33] |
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
- Outbox only for SQL Server and PostgreSQL, polled every second at a fixed interval, with no inbox, saga state not committed with it in Rebus.SqlServer, and sent rows never deleted from the SQL Server table (findings from the source) [12][13].
- Fixed RabbitMQ and Azure Service Bus layouts, and no session consumption on Azure Service Bus [8][9].
- No AWS SNS support from the project, and many integrations unchanged since the 2023 port to Rebus 8 [5][11].
- Integration packages name old dependency floors that resolve to versions with advisories unless pinned [7][24].
- Rebus.AzureTables by default puts every saga of every type in one partition of one table, with an unescaped query filter that names neither the partition nor the saga type [10].

**Risks**

- Continuity rests on one person and a small company (finding [3][6][27]). A fork is possible under MIT, which bounds but does not remove the risk.
- Open RabbitMQ issues on infinite retry and reconnect delay may affect availability (#122, #138, [19]).
- Using the Newtonsoft serializer in its default mode with untrusted producers (**hypothesis**, section 10).
- Native AOT is unsupported, which matters only if LATTICE wants it [18][30].

## 17. What we could not verify

- Archived flags and stars, which a clone does not carry and the GitHub REST API did not serve. We used the organisation's web listing for them and README notices and silence in the clones as the evidence available.
- Who besides the maintainer can merge or publish, and the organisation's membership, which a clone does not show.
- Whether `x-ha-policy` is ignored by RabbitMQ 4.x, and whether quorum queues with Rebus behave under node loss, which need a broker.
- Whether an ambient `TransactionScope` can join SQL Server saga storage and the outbox, and the commit order of the SQL Server outbox noted in section 19, which need a run.
- The run-time behaviour of Rebus.AzureTables under concurrent saga starts, quoted correlation values and saga types sharing the default table. The code paths are confirmed by reading (section 6).
- The text of the RabbitMQ issues #122 and #138, which needs the web. The code paths they describe exist (section 4).
- Rebus.Forklift.Common's source. Its nuspec names no repository and `rebus-org/Rebus.Forklift` does not exist.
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

## 19. Verification from source, 2026-12-07

A second pass cloned every repository in section 3 with full history, 57 from `rebus-org` and the third-party `Rebus.AwsSnsAndSqs` and `Rebus.Kafka`, read the code at each package's release tag, and checked NuGet nuspecs and the core package's files [7][35]. Nothing was built or run. A verdict on code is a verdict on what the code says.

| Claim in the first pass | Verdict | Evidence |
|---|---|---|
| Every repository is MIT | confirmed | MIT text in each licence file, `LICENSE` in Rebus.Consul, `LICENSE.md` elsewhere [35] |
| Only Rebus.Owin is archived | still open | not visible from a clone. README notices mark Rebus.AzureStorage and Rebus.Msmq.Experimental deprecated, and 27 of 51 packaged repositories had no commit in 36 months (section 3) |
| Rebus.Oracle.Devart has no repository | corrected | its nuspec names `rebus-org/Rebus.Oracle`, which holds `Rebus.Oracle.Devart/` at `3a38cd6` [34] |
| Core activity and the maintainer's share | confirmed, made precise | 87%, 80% and 84% of commits over 12 months, 36 months and all time (section 2) [3] |
| No `SECURITY.md`, no CI publishing, releases pushed from a workstation | confirmed | no `SECURITY.md` in any clone, `appveyor.yml` builds and tests only, `scripts/release.cmd` line 35 and `scripts/push.cmd` line 30, `C:\projects-rebus\` in the 8.11.0 package's pdb (section 11) [3] |
| Only Rebus.PostgreSql's nuspec names the wrong repository | corrected | 26 packages name `rebus-org/Rebus`, five name none, one names the wrong MSMQ repository (section 11) [7] |
| Version 7 GUID saga ids on .NET 9 and later | corrected | only in the `net10.0` and `net11.0` builds, `Rebus.csproj` lines 23 to 25, `DefaultSagaIdFactory.cs` lines 14 to 21 [3] |
| Native AOT not declared | confirmed | no AOT or trimming property or attribute in core at 8.11.0 [3] |
| Outbox eager-send path is dead code with SQL missing `AND` | confirmed | `OutboxForwarder.cs` lines 106 to 128, sole caller commented out in `Archive/OutboxTransportDecorator.cs` line 71, query at `SqlServerOutboxStorage.cs` line 215, Rebus.SqlServer 8.4.2. Rebus.PostgreSql has no eager send [12][13] |
| Forwarder polls every second, cleaner every 120 s | corrected | the SQL Server cleaner only logs, sent rows are marked and never deleted. PostgreSQL deletes rows as it reads them and has no cleaner. The interval is a constant in both (section 8) [12][13] |
| The outbox `MessageId` column is written but not read | corrected | the live path writes it as `NULL` and nothing reads it. The configuration's documentation still claims idempotent processing (section 8) [12] |
| No inbox | confirmed | as above [12][13] |
| SQL Server saga storage does not share the outbox transaction | confirmed by reading, `TransactionScope` route still open | `SqlServerSagaStorage.cs` lines 87, 211, 320 and 361 use their own `DbConnectionProvider`, which never reads `current-outbox-connection` [12] |
| SQL Server outbox insert commits with the handler's transaction | still open | the incoming step registers the commit of the outbox transaction before the handler runs (`OutboxIncomingStep.cs` lines 26 to 31), the decorator registers the insert during the handler (`OutboxClientTransportDecorator.cs` lines 54 to 64), and core runs commit callbacks in registration order (`Rebus/Transport/TransactionContext.cs` lines 33 to 37 and 192 to 205). Read literally, the commit precedes the insert. The repository's tests exercise this path, so something we did not find may order it otherwise. Settling it needs a run [3][12] |
| Azure Tables, one partition per saga type | corrected | by default one table and one partition `Saga` for every saga type (section 6) [10] |
| Azure Tables, unescaped filter, unconditional delete after a check, concurrent starts possible | confirmed | `TableStorageSagaStorage.cs` lines 64 to 68, 40 to 51 and 92 to 107 at 1.1.0. Also found, the filter names neither partition nor type [10] |
| Azure Tables maintenance, half the versions credited | corrected | five of eight changelog versions credit contributors [10] |
| RabbitMQ `x-ha-policy` on declared queues | confirmed in code, broker effect still open | `RabbitMqQueueOptionsBuilder.cs` lines 98 to 101 at 11.0.0 [8] |
| RabbitMQ topology, nack with requeue, no streams or single active consumer | confirmed | `RabbitMqTransport.cs` lines 373 to 417, 577, no stream code [8] |
| RabbitMQ.Client 7.3.0 | confirmed | `Rebus.RabbitMq.csproj` line 21 [8] |
| Code paths of issues #122 and #138 | confirmed, issue text not read | `RabbitMqTransport.cs` lines 552 to 566, 597 and 866 to 870 [8] |
| Azure Service Bus topology and no session consumption | confirmed | `AzureServiceBusTransport.cs` lines 172 to 177, 232, 264, 320, 348 and 779 at 10.7.1 [9] |
| Azure Service Bus poison messages never use the native dead-letter subqueue | corrected | `UseNativeDeadlettering()` does, as an experimental option [9] |
| Azure.Messaging.ServiceBus 7.20.1 | confirmed | `Rebus.AzureServiceBus.csproj` line 20, 7.21.0 is current on NuGet [7][9] |
| Envelope headers and `rbs-ot-tracestate` | confirmed | `Headers.cs` at 8.11.0, `RebusDiagnosticConstants.cs` lines 8 and 9 and `OutgoingDiagnosticsStep.cs` line 93 at Rebus.OpenTelemetry 1.5.0 [3][15] |
| Rebus.Async replies (was a hypothesis) | confirmed | replies to the return address, matched in process (section 15) [33] |
| Rebus.AwsSnsAndSqs source and licence (was not read) | settled | MIT text copied from Rebus, one main author, SNS topic per publish with SQS subscriptions, AWS SDK 4.1 (section 7) [32] |
| Rebus.SqlServer was read at `8050bf5` | corrected | the 8.4.2 tag and its nuspec point at `26638a6`, a commit not on the default branch. The outbox files are the same at both [7][12] |

## References

1. Code Maze, "MassTransit Alternatives: Rebus and NServiceBus Compared", https://code-maze.com/aspnetcore-comparison-of-rebus-nservicebus-and-masstransit/, accessed 2026-12-07.
2. Code Maze, "Rebus in C#: The Lightweight .NET Service Bus", https://code-maze.com/rebus-dotnet/, accessed 2026-12-07.
3. rebus-org/Rebus, README, `LICENSE.md`, `CHANGELOG.md`, `.github/FUNDING.yml`, `appveyor.yml`, `scripts/`, source at tag 8.11.0, commit `965a3791`, https://github.com/rebus-org/Rebus, accessed 2026-12-07.
4. Rebus wiki at commit `085e44d`, pages Outbox, Delivery guarantees, Idempotence, Transactions, Transaction context, Wire level format of messages, Serialization, Routing, Timeouts, Data bus, https://github.com/rebus-org/Rebus/wiki, accessed 2026-12-07.
5. rebus-org repositories, https://github.com/orgs/rebus-org/repositories?q=rebus.&type=all (three pages), accessed 2026-12-07.
6. NuGet search API, https://azuresearch-usnc.nuget.org/query?q=Rebus&take=300&prerelease=true&semVerLevel=2.0.0, accessed 2026-12-07.
7. NuGet registration and flat container APIs, nuspecs and packages, https://api.nuget.org/v3/registration5-gz-semver2/ and https://api.nuget.org/v3-flatcontainer/, accessed 2026-12-07.
8. rebus-org/Rebus.RabbitMq at tag 11.0.0, commit `7e8933d`, https://github.com/rebus-org/Rebus.RabbitMq, accessed 2026-12-07.
9. rebus-org/Rebus.AzureServiceBus at tag 10.7.1, commit `82a2acf`, https://github.com/rebus-org/Rebus.AzureServiceBus, accessed 2026-12-07.
10. rebus-org/Rebus.AzureTables at tag 1.1.0, commit `a74ac60`, https://github.com/rebus-org/Rebus.AzureTables, accessed 2026-12-07.
11. rebus-org/Rebus.AmazonSQS at tag 8.1.0, commit `a270df2`, https://github.com/rebus-org/Rebus.AmazonSQS, accessed 2026-12-07.
12. rebus-org/Rebus.SqlServer at tag 8.4.2, commit `26638a6`, and default branch head `8050bf5`, https://github.com/rebus-org/Rebus.SqlServer, accessed 2026-12-07.
13. rebus-org/Rebus.PostgreSql at tag 9.1.1, commit `b483514`, https://github.com/rebus-org/Rebus.PostgreSql, accessed 2026-12-07.
14. rebus-org/Rebus.ServiceProvider at commit `6549b59`, https://github.com/rebus-org/Rebus.ServiceProvider, accessed 2026-12-07.
15. rebus-org/Rebus.OpenTelemetry at tag 1.5.0, commit `f9c0446`, https://github.com/rebus-org/Rebus.OpenTelemetry, accessed 2026-12-07.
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
32. P47Phoenix/Rebus.AwsSnsAndSqs at tag v8.0.25, commit `f1b254b`, https://github.com/P47Phoenix/Rebus.AwsSnsAndSqs, cloned 2026-12-07.
33. rebus-org/Rebus.Async at tag 10.0.0, commit `fcb4e34`, https://github.com/rebus-org/Rebus.Async, cloned 2026-12-07.
34. rebus-org/Rebus.Oracle at tag 3.0.0, commit `3a38cd6`, https://github.com/rebus-org/Rebus.Oracle, cloned 2026-12-07.
35. Full-history clones of each repository in section 3 from https://github.com/rebus-org/, and of glazkovalex/Rebus.Kafka at commit `2438c34`, each at the default-branch commit named in section 3's "Last commit" column, cloned 2026-12-07.
