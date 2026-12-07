<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# MassTransit and NServiceBus for LATTICE's .NET runtime

2026-12-07

We read the licence texts, vendor pages, documentation, NuGet metadata and source of MassTransit and NServiceBus, and queried OSV and NVD, to give the maintainer a research base for LATTICE's .NET runtime components. MassTransit 8.x is Apache-2.0 and targets .NET 10, but its vendor ends support for it on 2026-12-31, and 9.x, current since 2026-01-06, is a commercial product whose source we could not reach and whose licence forbids redistribution apart from the licensee's own application, with a 100% discount that organisations under USD 1 million revenue may apply for. NServiceBus is published under the Reciprocal Public License 1.5 or a commercial licence, priced per logical endpoint in production, and free in production only inside a three-endpoint, 10,000-messages-a-day Community tier or for organisations with financials under USD 1 million. Neither framework nor its transports has a recorded advisory in OSV or NVD. Both create broker topology by convention from .NET type names and keep their outbox in tables of their own. NServiceBus now offers source-generated registration and an ahead-of-time compatible core, and MassTransit offers a declarative saga state machine whose graph can be exported. Measured against the companion note [60], neither speaks LATTICE's existing wire without adaptation.

This is a research note. It decides nothing.

Every fact carries a numbered source, read on 2026-12-07 unless the reference says otherwise. Nothing was built or run. We cloned the public repositories read-only and read source and package metadata, never executing either. A statement marked **hypothesis** is our inference.

## 1. Licence position today

### 1.1 MassTransit

**Versions and licences.**

| Line | Last or current release | Licence | Source |
|---|---|---|---|
| 8.x | 8.5.12, 2026-10-21 | Apache-2.0, SPDX expression in the package | [24], [3] |
| 9.x | 9.3.0, 2026-11-18, first release 9.0.0 on 2026-01-06 | "MassTransit Commercial Software License Agreement", package licence URL `https://massient.com/license` | [24], [6] |

The public repository `MassTransit/MassTransit` holds only the 8.x line. Its newest tag is `v8.5.12` and its last commit, 2026-10-09, reads "Ported RabbitMQ reconnect fixes from version 9" [3]. The 9.3.0 package names `https://github.com/Massient/MassTransit` as its repository, which we could not reach anonymously or through our session's GitHub access [24]. The licence agreement requires the licensee to "treat any source code, license keys, support materials, and related non-public information as confidential" [6]. Our hypothesis is that 9.x source is visible only to licensees, which contradicts the comparison article's description of 9.x as "source-available" [1] only if that phrase means public.

**The announcement.** The announcement was first published in early April 2025, with a Q&A updated 2025-04-03 and a header updated 2025-11-03 [4]. Its decisive sentences:

> "With MassTransit v9, we are transitioning to a commercial licensing model. This change ensures long-term sustainability, continued innovation, and enterprise-grade support — while leaving MassTransit v8 open-source and available to the community." [4]

> "Patches and updates to v8 through at least the end of 2026." [4]

Its timeline gave "Q1 2026 MassTransit v9 official release under a commercial license" and "After 2026 End of official maintenance for MassTransit v8" [4]. Its answer to "Will the v9 code be open source?" was "Probably", which the present licence and repository do not bear out [4], [6].

**The present terms.** The vendor is Massient, Inc., a Delaware corporation [6]. From its pages:

> "MassTransit v9 (and beyond) requires a license to use, which gives you a license key file." [7]

> "MassTransit v9 and later require a MassTransit license. MassTransit v8 and earlier remain available under their original open-source licenses. Support for v8 ends December 31, 2026." [5]

> "MassTransit v8 and earlier remain free and open source under their original licenses. However, they are unsupported under this Agreement. This Agreement applies only to MassTransit v9 and later." [6], Last Updated 2026-09-17

> "Licensee may not: Distribute, sell, sublicense, publish, or otherwise make the Software available as a standalone product or independently of Licensee’s applications." [6]

- **Scopes.** A Single-Product Line licence covers "a cohesive product or system ... developed, versioned, and delivered together as a single offering", including customer-specific installations. A Multi-Line licence covers all product lines of the licensee and its affiliates. Neither is priced by developers, endpoints, deployments or messages [5], [6].
- **Prices.** The pricing section renders its amounts through an embedded payment button, so the page source holds no figures and we could not read them [5]. The April 2025 targets, USD 4,000 a year for small and medium businesses and USD 12,000 a year for large organisations, are struck through in the announcement and superseded [4]. Current prices are not verified.
- **Free tier.** "Organizations with less than $1 million USD in gross annual revenue may qualify for a 100% license discount. The discounted license includes the licensed software but does not include commercial support." Nonprofits with annual expenses under USD 1 million may qualify likewise [5]. The wording "may qualify" makes it a discount granted on application, not a licence anyone holds by default [5], [2]. No tier for open-source projects is offered [5].
- **Expiry.** Subscriptions carry perpetual rights to versions released during the term. An expired subscription logs a warning and "does not disable running services". Validation is local, with no licence server [7], [6].
- **Key at run time.** The key "must be accessible at runtime on any machine or container that executes MassTransit code", including developer laptops and CI agents [7]. The 9.3.0 assembly carries the message "must be specified with SetLicense/SetLicenseLocation or by setting the MT_LICENSE/MT_LICENSE_PATH environment variables" [59]. Whether 9.x refuses to start without a key is not verified, and our hypothesis from that string is that it does.
- **Contractors.** A contractor may deploy under its own licence while it maintains the application, and the client needs its own licence once it takes over [6].

**Support window of the open line.** The vendor's FAQ ends v8 support on 2026-12-31 [5], which matches the announcement's "at least the end of 2026" [4]. The RabbitMQ tutorial says the vendor "publishes no end date" [2], which the FAQ contradicts. The repository's SECURITY.md still lists "8.x" as supported and asks for vulnerabilities to be reported "by submitting an issue" [3]. Whether any 8.x release follows 8.5.12 is not verified.

**.NET 10.** 8.5.12 ships `lib/net10.0` and its build targets `netstandard2.0;net8.0;net9.0;net10.0` [24], [3]. 9.3.0 targets `netstandard2.0`, `net10.0`, `net11.0` and `net472`, and dropped the dedicated `net8.0` and `net9.0` builds [8].

**Forks.**

| Fork | State on 2026-12-07 | Source |
|---|---|---|
| OpenTransit (`OpenTransitLab/OpenTransit`) | announced 2025-12-05 as "a fully open-source, community-led fork of MassTransit v8", targeting .NET 10. Its `develop` branch merges upstream 8.x, latest merge 2026-10-29, and adds documentation commits. Its README is upstream's unchanged. No NuGet package under `OpenTransit` exists. The announcement promises a first production release when v8 support ends | [26] |
| PublicTransit (`PublicTransitTeam/PublicTransit`) | NuGet package "A public, non-commercial fork of the excellent MassTransit framework", Apache-2.0, last version 8.5.2 on 2025-07-31, 8,388 downloads, package not author-verified | [27], [25] |

Neither fork has released a build of its own since upstream's 8.5.2. Our hypothesis is that neither yet provides maintenance beyond what upstream 8.x gives until its end date.

**What "a non-commercial licence available" means for MassTransit today.** MassTransit 8.5.12 and earlier are available under Apache-2.0 permanently, and that licence permits LATTICE to depend on, modify and redistribute them [3]. That line receives no vendor fixes after 2026-12-31 [5], so it would become LATTICE's to maintain, or a fork's. MassTransit 9 has no non-commercial licence. It has a commercial licence with a discount, granted to small organisations and nonprofits that apply, which does not let LATTICE redistribute it and binds each adopter to its own licence and key [5], [6], [7].

### 1.2 NServiceBus

**The licence of the source.** `LICENSE.md` in `Particular/NServiceBus` reads:

> "Your license to Particular Software source code and/or binaries is governed by the Reciprocal Public License 1.5 (RPL1.5) license ... If you do not wish to release the source of software you build using Particular Software source code and/or binaries under the terms above, you may use Particular Software source code and/or binaries under the License Agreement described here: https://particular.net/LicenseAgreement" [28]

It also says "By accessing code under the Particular Software GitHub Organization ... you are agreeing to the following licensing terms" [28]. Every NServiceBus package we read carries `LICENSE.md` as a file licence, not an SPDX expression [56].

**What RPL-1.5 requires.** RPL-1.5 is OSI-approved, approved 2009-09-01 [29]. It defines "Deploy" to include "any and all internal use or distribution of Licensed Software within Your business or organization other than for Research and/or Personal Use" (1.2), and requires that "Any Extensions that You create or to which You contribute must be Deployed under the terms of this License" (6.0) and that "You must make available ... the Source Code of any Extensions that You Deploy, via an Electronic Distribution Mechanism ... within one (1) month of when you Deploy and must remain available for no less than twelve (12) months" (6.1) [29]. "Derivative Works" is defined under U.S. copyright law (1.3) [29]. The vendor reads this as applying to "software you build using" NServiceBus [28].

**The commercial licence.** `https://particular.net/LicenseAgreement` now serves a "Non-Production License Agreement", last updated 2025-01-09. It grants a 14-day "Initial Evaluation Period" and a 90-day "Development Period", extendable on written request and approval, for use "solely to develop, analyse and test in non-production environments", and states "The Software is licensed for Licensee’s internal and non-commercial use, and neither the Software nor any derivative of the Software may be used by, sub-licensed, re-sold, transferred, rented or distributed to any other party" [34]. The production licence agreement itself is not published at a URL we found. Not verified.

**Prices and free tiers.** The pricing page states "Free for development, only pay for production" [30]. Prices are per logical endpoint in production, from the plan data the page loads [30]:

| Tier | USD per logical endpoint per year | Max logical endpoints | Max messages a day | Development support |
|---|---|---|---|---|
| Community | free | 3 | 10,000 | forum only |
| Basic | 273.75 (0.75 a day) | 10 | 100,000 | 1 request a month |
| Professional | 456.25 (1.25 a day) | 25 | 1,000,000 | 3 a month |
| Premium | 730 (2 a day) | 100 | 10,000,000 | 5 a month |
| Ultimate | 1,095 (3 a day) | unlimited | unlimited | 10 a month |

"ISV’s require the Ultimate tier" [30], [32]. Send-only endpoints "require a valid license but [are] free on all tiers", throughput counts only successfully processed user messages across "the entire organization", and a logical endpoint scaled over containers or tenants with the same code counts once [31], [32]. The Small Business Program gives 100% off below USD 1 million of "financials", defined as "The larger of the organization's income, expenses, or assets", falling to 20% off at USD 4 to 5 million, with forum support only [33]. Both free routes are applied for through a contact form [30], [33]. No tier for open-source projects is offered [30], [33]. The Community tier's licence terms are not published at a URL we found. Not verified.

**Without a licence at run time.** "No technical limitations are enforced at runtime when either no license is found, invalid or corrupt license data is provided, or a license has expired." The endpoint logs that the licence is expired, and reads the licence once at startup [35]. The vendor's FAQ adds "Your production environment will never stop processing messages even if you exceed your license limits" [32]. ServicePulse, by contrast, disables all features except licence renewal when its licence is expired or missing [54].

**May an open-source project build on it and ship?** Under RPL-1.5, yes, if the project's own code that is an Extension is itself Deployed under RPL-1.5 and its source kept available [29]. LATTICE's code is MPL-2.0 [60]. **Hypothesis**: a LATTICE .NET component that is a Derivative Work of NServiceBus would have to be offered under RPL-1.5, at least in addition to MPL-2.0, and every adopter that runs it inside its business, which RPL counts as Deploying, would take on RPL's source-publication duty for its own Extensions or need a commercial licence. Whether code that only calls NServiceBus's API is a Derivative Work is a legal question we cannot settle.

**Does NServiceBus meet "a non-commercial licence available"?** An OSI-approved licence, RPL-1.5, is available, and it is reciprocal and reaches internal use [28], [29]. Free commercial-licence routes exist only inside the Community limits or under USD 1 million financials, on application [30], [33]. The non-production agreement is time-limited [34]. Whether RPL-1.5 counts as acceptable is for the maintainer.

## 2. MassTransit capabilities

The vendor's documentation site now describes 9.x. Where a fact may differ for 8.x we say so.

### 2.1 Transports and topology

| Transport | Package, dependency on 8.5.12 | Topology and conventions | Ordering, sessions, delivery | Errors and delay |
|---|---|---|---|---|
| RabbitMQ | `MassTransit.RabbitMQ` → `RabbitMQ.Client` 7.2.2 [24] | durable fanout exchanges by default. A receive endpoint gets a queue and an exchange of the same name bound to it. Publishing goes to an exchange per message type named `Namespace:TypeName`, bound to the endpoint's exchange, with exchanges for every implemented interface and base type [14], [13]. Direct and topic exchanges with routing keys are opt-in [14] | publisher confirms on by default. Quorum queues per endpoint. Request client can use the connection's reply-to address [14]. Native stream consumption with single active consumer is only in 9.x, in `MassTransit.RabbitMQ.Stream`, which targets .NET 10, is described as "new", and is published only as prerelease `9.3.1-develop` builds [14], [24]. Super streams are not mentioned [14] | `_error` and `_skipped` queues per endpoint. Delayed delivery uses the delayed-message-exchange plugin, or a TTL and dead-letter scheme [14] |
| Azure Service Bus | `MassTransit.Azure.ServiceBus.Core` → `Azure.Messaging.ServiceBus` 7.21.0 and `Azure.Identity` 1.21.0 [24] | topic per message type, subscriptions that forward with `ForwardTo` to the endpoint queue [15] | sessions for ordered delivery, partition keys and session ids set by convention, lock renewal [15], [13] | `_error` and `_skipped` queues by default, or the built-in dead-letter queue by option. Native scheduled delivery [15] |
| Amazon SQS and SNS | `MassTransit.AmazonSQS` → `AWSSDK.SQS`, `AWSSDK.SimpleNotificationService` 4.0.100.x [24] | SNS topic per published type subscribed to SQS queues, a `Scope` prefix per service. "Amazon SNS does not support polymorphic message dispatch" [16] | standard or FIFO queues, group and deduplication ids [16], [8] | `_error` queue, optional SQS redrive policy, delays capped by SQS at 15 minutes [16], [8] |
| SQL (PostgreSQL, SQL Server) | `MassTransit.SqlTransport.*` | tables and stored functions in the database [12], [9] | delivery count, expiration, dead letter [9] | built-in |
| Kafka, Event Hubs | riders beside a bus [12] | topic consumers and producers | partition order | 9.2 adds delayed redelivery and an `_error` topic for Kafka [8] |
| ActiveMQ, in-memory | [12] | | | |

**How explicit.** Topology is conventional and derived from .NET types at bus start. Names can be overridden per type (`SetEntityName`, `[EntityName]`, `IEntityNameFormatter`), consume topology can be switched off per type (`[ConfigureConsumeTopology(false)]`) and the whole topology can be deployed without consuming (`DeployTopologyOnly`) [13]. Endpoint names come from consumer type names through an endpoint name formatter when `ConfigureEndpoints` is called [23].

**Retries and redelivery.** In-process retry (`UseMessageRetry`) and broker redelivery (`UseDelayedRedelivery`) are separate, and fault events `Fault<T>` are published on final failure [18], [1].

### 2.2 Sagas, routing slips, outbox, request and job consumers

- **Saga state machines** derive from `MassTransitStateMachine<TInstance>` and declare `State`, `Event<T>`, `Initially`, `During`, `TransitionTo` and `Finalize`. Correlation is by `CorrelationId` or by a query expression, and a query may match several instances [19]. Consumer sagas exist for migration [19]. Repositories include Entity Framework Core, MongoDB, Marten, NHibernate, Dapper, Redis, Cosmos DB, Azure Table, DynamoDB and Azure Service Bus sessions, with identity-only and query kinds [19], site navigation. `MassTransit.StateMachineVisualizer` exports a machine as Graphviz or Mermaid [3].
- **Routing slips** (Courier) carry an itinerary of activities with compensation [12], [8].
- **Outbox.** An in-memory outbox buffers sends until the consumer succeeds. The transactional outbox has a Bus Outbox for sends outside a consumer and a Consumer Outbox that is "a combination of an inbox and an outbox" for exactly-once consumer behaviour, stored in three tables, `InboxState`, `OutboxMessage` and `OutboxState`, for Entity Framework Core (PostgreSQL, SQL Server, MySQL, SQLite, Oracle) or MongoDB. Isolation defaults to Serializable [18].
- **Request and response** through a request client [12].
- **Job consumers** run long work outside the broker lock, using saga state machines, a scheduler and a shared saga repository [20].

### 2.3 Serialisation, envelope and interoperation

System.Text.Json is the default, with an envelope of content type `application/vnd.masstransit+json` holding `messageId`, `correlationId`, addresses, `messageType` as URNs such as `urn:message:Namespace:TypeName`, `message`, `headers` and `host` [17]. Raw JSON (`application/json`) is available, with options to accept any message type and to copy `MT-*` headers to the transport [17]. Newtonsoft JSON, BSON, XML, encrypted and MessagePack serialisers are separate packages [17].

**Python.** A Python component can read the envelope as JSON, or publish to the `Namespace:TypeName` exchange with that content type and a URN, or exchange raw JSON with an endpoint configured for it [17], [14]. **Hypothesis**: N-Quads, TriG or CloudEvents binary-mode bodies need a custom serialiser and header mapping, which the serialiser factory allows but which we did not verify in source.

### 2.4 Hosting, dependency injection, discovery

`AddMassTransit` registers on `Microsoft.Extensions.DependencyInjection` and adds a hosted service [9]. Since 8.0 the third-party container packages are gone [9]. Consumers are registered with `AddConsumer<T>` or found by assembly and namespace scanning (`AddConsumers(assembly)`), and 9.2.1 adds attribute-marked conventional consumers [23], [8]. MultiBus runs several buses in one container, and the mediator runs consumers in process [8].

### 2.5 Testing, observability, performance, AOT, F#

- **Test harness.** `AddMassTransitTestHarness` runs the in-memory transport and asserts with awaited queries such as `harness.Consumed.Any<T>()`, bounded by test and inactivity timeouts [22], [8].
- **OpenTelemetry.** An `ActivitySource` and a `Meter`. The direct Prometheus integration is deprecated [21].
- **Performance.** The vendor reports a 20 to 25% throughput gain from `RabbitMQ.Client` 7 in 8.3.2 (late 2024) and about 20 to 25% from PostgreSQL notify throttling in 9.2 (2026) [9], [8]. No absolute figures were found.
- **Native AOT and trimming.** The 8.x source carries no `IsAotCompatible` or trimming annotations and uses `System.Reflection.Emit` in `DynamicImplementationBuilder` [3]. 9.x is not verified.
- **F#.** The serialiser detects F# types by `CompilationMappingAttribute` [3]. The documentation has no F# guidance.

### 2.6 Maintainers, governance, cadence, downloads, telemetry

- **Maintainer.** The NuGet owner of every MassTransit package is one account, `phatboyg`, and the packages name Chris Patterson as author [25], [24]. On the public 8.x branch he wrote 229 of 267 commits since 2024-12-01 [3]. 9.x development is not visible.
- **Governance.** A single company owns the product [6]. Support is by email for subscribers, with 72-hour and 48-hour response times by tier, and community help on Discord and GitHub Discussions [5], [11].
- **Cadence.** Thirteen 9.x releases from 2026-01-06 to 2026-11-18, and five 8.x releases in 2026 [24].
- **Downloads.** `MassTransit` 271.7 million, `MassTransit.RabbitMQ` 160.1 million, `MassTransit.Azure.ServiceBus.Core` 61.0 million, `MassTransit.EntityFrameworkCore` 33.1 million, `MassTransit.AmazonSQS` 26.9 million, all versions [25].
- **Usage telemetry.** Since 8.4.0 MassTransit reports bus, endpoint and host data once, five minutes after start, to `usage-tracking.masstransit.io`, including time zone, cloud provider and region read from environment variables or the GCP metadata service, and a customer id taken from the licence key when present [10]. `UsageTelemetryOptions.Enabled` defaults to `true`, and the switch-offs are `DisableUsageTelemetry()` or `MASSTRANSIT_USAGE_TELEMETRY=false` [10]. In 8.x source the host name is assembled at run time with `string.Join(".", "usage-tracking", "masstransit", "io")` [10].

## 3. NServiceBus capabilities

Current major version 10, 10.2.x current, 9.2.x in mainstream support to 2028-01-29 and extended to 2030-01-29 [36]. NServiceBus 10 requires .NET 10 [53].

### 3.1 Transports and topology

Supported transports are Azure Service Bus, Azure Queue Storage, Amazon SQS, RabbitMQ, SQL Server, PostgreSQL, IBM MQ, MSMQ, Learning and Non-Durable [37].

| Transport | Topology | Transactions supported [42] |
|---|---|---|
| RabbitMQ | conventional topology, recommended. A fanout exchange and queue per endpoint, and a fanout exchange per event type named `Namespace:TypeName` with bindings that model the type hierarchy and interfaces. Direct topology through `amq.topic` for existing systems. Classic or quorum queues, durable by default. The `stream_queue` and `quorum_queue` feature flags must be on for its delay infrastructure [38], [37] | Receive Only |
| Azure Service Bus | topic per concrete event type since 6.x, subscriptions with a match-all rule. Publishers create missing topics from 6.5 unless told not to, and "Azure Service Bus discards events published before a subscription exists" [39]. Sessions for ordered delivery [37] | Sends atomic with Receive, Receive Only, None |
| Amazon SQS | SQS standard queues, SNS topics named from the full type name, created by subscribers. Inheritance at the subscriber needs an explicit `MapEvent`. Bodies above the SQS or SNS limits go to S3. "The SQS Transport never deletes any resource" [40] | Receive Only, None |
| SQL Server, PostgreSQL | tables | SQL Server all four modes, PostgreSQL all but distributed [42] |
| Non-Durable | in-memory broker shared by endpoints in one process. No installers, scripting or native integration [52] | None, Receive Only, Sends atomic with Receive |

**Routing.** Commands are routed explicitly by `RouteToEndpoint` at assembly, namespace or type level, and ambiguous routes stop the endpoint from starting. Events use native publish and subscribe on multicast transports, or `RegisterPublisher` on unicast ones [41].

**Recoverability.** Immediate retries, delayed retries with a time increase, a custom policy, and an error queue [1], [37].

### 3.2 Persistence, sagas, outbox, transactional session

- **Sagas** derive from `Saga<TData>`, start with `IAmStartedByMessages<T>`, map correlation with `MapSaga(...).ToMessage<T>(...)`, request timeouts, and end with `MarkAsComplete()` [45]. Saga state is data, not a declared state machine [45]. Creation uses optimistic concurrency, and updates use optimistic or pessimistic concurrency by persister [45].
- **Outbox.** Deduplication and outgoing messages in the persister's database within the business transaction, then dispatch in a second phase. Messages sent with `IMessageSession` or immediate dispatch bypass it [43].
- **Transactional session** gives outbox atomicity outside a handler, for SQL, NHibernate, RavenDB, MongoDB, DynamoDB, Cosmos DB and Azure Table persistence [44]. It is free [32].

### 3.3 Serialisation and native integration

System.Text.Json is the recommended serialiser with content type `application/json` [47]. Message type is taken from the `NServiceBus.EnclosedMessageTypes` header, an assembly-qualified or full type name, or inferred by some serialisers from the body [46]. On RabbitMQ the AMQP `message-id` is required unless a custom `MessageIdStrategy` is supplied, and an outgoing native message can be customised before sending [46]. A Python producer can therefore send to an NServiceBus endpoint by setting `message-id`, a content type and `NServiceBus.EnclosedMessageTypes` [46]. **Hypothesis**: bodies other than JSON or XML need a custom serialiser and type-inference behaviour.

### 3.4 Hosting, registration, AOT, testing, observability

- **Hosting.** Since 10.2 `AddNServiceBusEndpoint` on `IServiceCollection` is built in, and several logical endpoints may share one host, each keyed and each with assembly scanning disabled [49], [1].
- **Registration.** 10.2 adds source-generated registration that is "trimming and AOT-friendly because it references handler and saga types directly from the composition root", and manual `AddHandler<T>`, `AddSaga<T>` and `EnableFeature<T>`. Assembly scanning is "optional starting in NServiceBus version 10.2" [48].
- **AOT.** On `master` (2026-12-04) `NServiceBus.Core.csproj` sets `IsAotCompatible`, and a `TrimmedEndpoint` project publishes trimmed and, in a validation run, native AOT [28]. Which released version carries this is not verified. The serialiser is AOT-friendly with a source-generated `JsonSerializerContext` [47].
- **Testing.** `NServiceBus.Testing` invokes a handler with a `TestableMessageHandlerContext` and records sent, published and replied messages and timeouts. `TestableSaga` runs scenarios and advances time, and depends on `Microsoft.Extensions.TimeProvider.Testing` [50], [56].
- **OpenTelemetry.** Traces, metrics and logs, on by default since version 10 [51].
- **F#.** No guidance found. Not verified.

### 3.5 The Particular Service Platform

ServiceControl collects audit, error and monitoring data and runs in containers. ServicePulse shows endpoint health, failed messages and message flows. ServiceInsight "has been sunset and will be deprecated on February 10, 2027" [54]. All are under the same licence. The platform license is read by ServiceControl at start and every 8 hours, and ServicePulse disables its features without one [54].

### 3.6 Vendor, support, cadence, downloads

NServiceBus Ltd, doing business as Particular Software [34]. Support is tied to the tier, with paid support plans beside it [30]. A published support policy gives each minor version mainstream and extended dates [36]. Core had 31 releases in 2026 across its 9.x and 10.x lines [24]. The core repository had 324 commits from 28 authors in the year to 2026-12-07 [28]. Downloads are `NServiceBus` 92.9 million, `NServiceBus.Persistence.Sql` 16.9 million, `NServiceBus.Extensions.Hosting` 13.4 million, `NServiceBus.RabbitMQ` 13.1 million, `NServiceBus.Transport.AzureServiceBus` 12.3 million and `NServiceBus.AmazonSQS` 3.5 million [25]. All packages are owned by the `ParticularSoftware` account [25]. Performance figures were not found. Not verified.

## 4. Advisories

We queried OSV with `{"package":{"name":<id>,"ecosystem":"NuGet"}}` and NVD's keyword search [57], [58]. GitHub's advisory API was not reachable from our session, and OSV includes the reviewed GitHub advisories for NuGet.

**The frameworks.** No advisory in OSV for `MassTransit`, `MassTransit.Abstractions`, `.RabbitMQ`, `.Azure.ServiceBus.Core`, `.AmazonSQS`, `.EntityFrameworkCore`, `.MongoDb`, `.Newtonsoft`, `.SqlTransport.PostgreSQL`, `.Kafka`, `NewId`, `NServiceBus`, `NServiceBus.RabbitMQ`, `.Transport.AzureServiceBus`, `.AmazonSQS`, `.SqlServer`, `.Transport.SqlServer`, `.Transport.PostgreSql`, `.Persistence.Sql`, `.TransactionalSession`, `.Extensions.Hosting`, `.Newtonsoft.Json` or `.MessageInterfaces` [57]. NVD returns no CVE for "MassTransit" or "NServiceBus" [58]. Particular publishes its own advisories [55]:

| Date | Product | Issue | Affected | Fixed |
|---|---|---|---|---|
| 2026-10-09 | ServiceControl | GHSA-gqfq-8749-hgcf, API accepts requests without a valid token when authentication is on and role-based authorisation off (the default), and returns the stored SMTP password | 6.18.0 to 6.21.1 | 6.21.2. Severity not in OSV, not verified |
| 2022-12-06 | NServiceBus | CVE-2022-34716 through `System.Security.Cryptography.Xml` 4.7.0 | 7.7.x to 7.7.4, 7.8.0 | reference 4.7.1 or later |
| 2020-03-11 | ServicePulse | directory traversal | 1.24, 1.24.1 | later release |
| 2017-01-10 | NServiceBus | MSMQ queue permissions | up to 5.2.19 and 6.0.2 | hotfix |
| 2016-07-05 | SQL Server transport | SQL injection | up to 3.0.0-beta0002 | later release |

Particular also tracks dependency advisories with a GitHub issue per affected repository and branch, and lists those fixed [55]. MassTransit's 8.x policy asks for reports through public issues [3]. We found no MassTransit advisory page.

**Main transitive dependencies** [57]:

| Package | Advisories in OSV | Versions the frameworks use |
|---|---|---|
| `RabbitMQ.Client`, `Azure.Messaging.ServiceBus`, `Azure.Core`, `AWSSDK.SQS`, `.SimpleNotificationService`, `.S3`, `.SecurityToken`, `BitFaster.Caching`, `Confluent.Kafka`, `System.IO.Hashing`, `Microsoft.Extensions.Hosting`, `Microsoft.EntityFrameworkCore` | none | |
| `Azure.Identity` | GHSA-5mfx-4wcx-rv27 (CVE-2023-36414, high, fixed 1.10.2), GHSA-wvxc-855f-jvrv (CVE-2024-29992, moderate, fixed 1.11.0), GHSA-m5vv-6r4h-3vj9 (CVE-2024-35255, moderate, fixed 1.11.4) | MassTransit 8.5.12 and 9.3.0 require 1.21.0 [24] |
| `Microsoft.Identity.Client` | GHSA-m5vv-6r4h-3vj9 (fixed 4.60.4, 4.61.3), GHSA-x674-v45j-fwxw (low, fixed 4.59.1, 4.60.3) | via `Azure.Core`, current 4.92 or later [56] |
| `AWSSDK.Core` | GHSA-9cvc-h2w8-phrp (CVE-2026-22611, low, 4.0.0 to before 4.0.3.3) | MassTransit 8.5.12's `AWSSDK.SQS` requires `AWSSDK.Core` 4.0.102.6 or later [56]. MassTransit's commit of 2026-01-31 updated it "to resolve vulnerable AWS Core package" [3] |
| `Newtonsoft.Json` | GHSA-5crp-9r3c-p9vr (CVE-2024-21907, high, fixed 13.0.1) | both use 13.0.4 [24], [56] |
| `System.Text.Json` | GHSA-hh2w-p6rv-4g7w (CVE-2024-30105, high, fixed 8.0.4), GHSA-8g4q-xg66-9fp4 (CVE-2024-43485, high, fixed 8.0.5), GHSA-cpw3-h88j-9f6x (CVE-2026-120796, moderate, .NET 11 previews) | MassTransit's `netstandard2.0` build requires 8.0.6, `net10.0` uses the framework's [24] |
| `Microsoft.Data.SqlClient` | GHSA-98g6-xh36-x2p7 (CVE-2024-0056, high, fixed 5.1.3), GHSA-8g2p-5pqh-5jmc (CVE-2022-41064, moderate) | MassTransit 8.x pins 5.2.3, NServiceBus SQL Server transport 6.1.8 [3], [56] |
| `Npgsql` | GHSA-x9vc-6hfv-hg8c (CVE-2024-32655, high, fixed 8.0.3) | MassTransit 8.x pins 8.0.7, NServiceBus PostgreSQL transport 10.0.4 [3], [56] |
| `MongoDB.Driver` | GHSA-7j9m-j397-g4wx (CVE-2022-48282, high, fixed 2.19.0), GHSA-p9rv-qgqw-jx2w (CVE-2021-20331, moderate) | MassTransit 3.12.0 and 3.14.0 [24] |
| `MessagePack` | fifteen, eleven of them from 2026, the latest GHSA-qhrr-8q5h-9q3h (CVE-2026-92707, moderate, fixed 3.1.9) | optional `MassTransit.MessagePack` 8.5.12 requires 3.1.10 [24] |
| `Microsoft.Extensions.Caching.Memory` | GHSA-qj66-m88j-hmgj (CVE-2024-43483, high, fixed 8.0.1) | MassTransit EF Core 8.5.12 requires 10.0.0 [24] |
| `System.Net.Http` | five from 2017 and 2018, all fixed by 4.3.4 | MassTransit's `net472` build requires 4.3.4 [24] |

None of the versions the current releases require falls in an affected range we found.

## 5. Supply chain

**A realistic set on `net10.0`**, read from the nuspec files [24], [56]:

- MassTransit 8.5.12 → `MassTransit.Abstractions`, and `Microsoft.Extensions.DependencyInjection.Abstractions`, `.Diagnostics.HealthChecks`, `.Hosting.Abstractions`, `.Logging.Abstractions` and `.Options` at 10.0.0. `MassTransit.RabbitMQ` → `RabbitMQ.Client` 7.2.2 → `System.IO.Pipelines`, `System.Threading.RateLimiting`. `MassTransit.Azure.ServiceBus.Core` → `Azure.Messaging.ServiceBus` 7.21.0 (→ `Azure.Core`, `Azure.Core.Amqp`, `Microsoft.Azure.Amqp`) and `Azure.Identity` 1.21.0 (→ `Azure.Core` → `Microsoft.Identity.Client`, `Microsoft.Identity.Client.Extensions.Msal`, `System.ClientModel` and others). `MassTransit.AmazonSQS` → `AWSSDK.SQS`, `AWSSDK.SimpleNotificationService` → `AWSSDK.Core`. `MassTransit.EntityFrameworkCore` → `Microsoft.EntityFrameworkCore.Relational` 10.0.0, `Microsoft.Extensions.Caching.Memory` 10.0.0, plus a provider. 9.3.0 has the same shape with newer versions [24].
- NServiceBus 10.2.10 → `Microsoft.Extensions.Hosting` 10.0.9 (the full host, not only abstractions), `NServiceBus.MessageInterfaces` [1.0.0, 2.0.0), `System.IO.Hashing`. `NServiceBus.RabbitMQ` 11.2.2 → `RabbitMQ.Client` [7.2.1, 8.0.0), `BitFaster.Caching`. `NServiceBus.Transport.AzureServiceBus` 6.6.2 → `Azure.Messaging.ServiceBus` [7.21.0, 8.0.0), `BitFaster.Caching`, and no direct `Azure.Identity`. `NServiceBus.AmazonSQS` 9.1.1 → `AWSSDK.S3`, `.SQS`, `.SecurityToken`, `.SimpleNotificationService`, `BitFaster.Caching`. `NServiceBus.Persistence.Sql` 9.1.1 → `Newtonsoft.Json` [13.0.4, 14.0.0), plus the database driver the application chooses [56].

Every third-party package above is from the cloud or broker vendor or the .NET team, except `BitFaster.Caching`, whose package carries a licence file that we did not read [56]. `RabbitMQ.Client` is `Apache-2.0 OR MPL-2.0`, the Azure packages MIT, the AWS packages Apache-2.0 [56].

| | MassTransit | NServiceBus |
|---|---|---|
| Package signature | repository signature by NuGet.org only on 8.5.12 and 9.3.0 | author signature by NServiceBus Ltd and repository signature on 10.2.10 and `NServiceBus.RabbitMQ` 11.2.2 [59] |
| Strong naming | `MassTransit.snk` [3] | `NServiceBus.snk` [28] |
| Source link | 8.x build sets embedded PDBs, `ContinuousIntegrationBuild`, `PublishRepositoryUrl` and `EmbedUntrackedSources`, and the nuspec names the commit [3], [24]. 9.x names a repository we could not reach [24] | nuspec names repository and commit, `ContinuousIntegrationBuild` under CI, NuGet audit at level low for all dependencies [56], [28]. Embedded or symbol-server PDBs not verified |
| Owners | one account, `phatboyg` [25] | `ParticularSoftware` [25] |
| Outbound calls | usage telemetry on by default since 8.4.0 [10] | none found. Not verified |

## 6. As a target for generated code

**Routing and topology.** Both derive broker names from .NET type names and create objects at start when allowed. MassTransit can be made explicit per type and per endpoint and can deploy topology alone, but polymorphic publish creates an exchange or topic per base type and interface, so a generator would have to model the message type hierarchy to predict the broker objects [13], [14]. NServiceBus routes commands explicitly per type, which a generator can emit as a table, and its Azure Service Bus topology can be provisioned by infrastructure as code with topic names from type names [41], [39]. Endpoint names in NServiceBus are explicit strings, and in MassTransit they come from a formatter unless set [23], [49].

**What a model could not see.** In MassTransit, `ConfigureEndpoints` and `AddConsumers(assembly)` decide endpoints by reflection at start, and consume topology follows each consumer's message types [23], [13]. In NServiceBus before 10.2, assembly scanning found handlers, sagas, features and installers in the bin directory, and since 10.2 source generation or manual registration can replace it entirely [48]. **Hypothesis**: NServiceBus 10.2 with scanning disabled is the closer fit to "the composition root is generated and complete".

**Sagas and a TLA+ state machine.** MassTransit's DSL names states, events and transitions declaratively, so a generator could emit one `During(state, When(event) ... TransitionTo(next))` per action of a specification's next-state relation, and `MassTransit.StateMachineVisualizer` can export the compiled graph for comparison with the model [19], [3]. Its limits, as we read them:

- behaviour inside `Then`, `If` and activities is arbitrary C#, so the model covers control state and not data effects unless the generator also emits those bodies [19]
- the step "load instance, run behaviour, persist, deliver outbox, acknowledge" is the library's, and its atomicity depends on repository and outbox choice, optimistic or pessimistic, which the model must state as an assumption [19], [18]
- correlation by query may match several instances [19], which a model with a single instance per key would not represent
- redelivery, retries and the missing-instance path are configured beside the machine, not in it [19], [8]

NServiceBus sagas have no state machine form. States would be a field the generator switches on in each handler, and correlation is a single mapped property per message [45]. **Hypothesis**: MassTransit's form is the easier to generate and to check against a graph, and NServiceBus's form leaves more to generated imperative code.

**The outbox as a modelled atomic step.** Both outboxes make "deduplicate, change data, record outgoing messages" one database transaction, followed by a separate dispatch and acknowledge step [18], [43]. That maps to two actions in a model. Both keep the outbox and inbox in tables they own, in relational, document or key-value stores they support, and neither supports an RDF store [18], [43], [44]. LATTICE's requirement 14 wants the outbox to be the authoritative store's own record [60]. Neither meets it without a persister or outbox store written for LATTICE.

**Determinism of tests.** MassTransit's harness runs the real in-memory transport asynchronously and waits with timeouts and inactivity detection [22], [8]. NServiceBus's handler tests call a handler directly with a recording context, and `TestableSaga` advances virtual time [50]. **Hypothesis**: driving handlers from a model trace in a repeatable order is closer to NServiceBus's testing package. Neither library documents an injectable message id source.

## 7. Mix and match

MassTransit consumers are transport-independent, the same consumer runs on the in-memory transport, a broker or the mediator, and MultiBus puts several buses in one process [12], [8]. Moving a consumer to another process changes where `AddConsumer` is called and, by convention, the endpoint it lands on [23]. NServiceBus's unit is the logical endpoint. Since 10.2 several endpoints share one host, and the Non-Durable transport joins endpoints in one process without a broker [49], [52]. Moving a handler between endpoints changes routing configuration and, on SQS, leaves old subscriptions to remove by hand [41], [40]. NServiceBus prices each logical endpoint, so splitting a component into more endpoints raises the cost outside the free tiers [30]. `MassTransit.Interop.NServiceBus` lets the two exchange messages [3].

## 8. Against the companion note's requirements

Numbers refer to section 6 of [60]. A dash means not found.

| Req. | MassTransit | NServiceBus |
|---|---|---|
| 1 AMQP 0-9-1 features | durable named queues, topic and direct exchanges opt-in, confirms, prefetch, quorum [14] | own topologies, quorum, non-persistent option [38], [37] |
| 2 super stream, single active consumer, own offsets | 9.x prerelease only, single stream with SAC and an external offset store, no super stream [14], [24] | — |
| 3 direct reply-to | request client option [14] | — |
| 6, 7 Azure, AWS | Service Bus, Event Hubs, SQS and SNS [12] | Service Bus, Queue Storage, SQS and SNS [37] |
| 14 outbox in the authoritative store | library tables [18] | persister tables [43] |
| 20, 21 raw bodies, CloudEvents binary | raw JSON and XML, custom serialiser **hypothesis** [17] | JSON and XML, `message-id` and type header needed [46], [47] |
| 23 Python on one broker | envelope or raw JSON [17] | headers set by the sender [46] |
| 26 explicit registration | `AddConsumer<T>` explicit, endpoints by convention [23] | source-generated or manual since 10.2 [48] |
| 27 tests without a broker | in-memory harness [22] | testing package, Non-Durable transport [50], [52] |
| 31 AOT | 8.x uses `Reflection.Emit` [3] | core marked AOT compatible on `master` [28] |
| 32 licence | see 1.1 | see 1.2 |
| 33 advisories | none on the framework [57] | none on the framework, five vendor advisories on older or platform versions [55] |

## 9. Strengths, weaknesses and risks

**MassTransit**

- Strength. Broad transports including Azure Service Bus, SQS and SNS and a SQL transport, a declarative saga state machine with graph export, routing slips and job consumers [12], [19], [3].
- Strength. 8.5.12 is Apache-2.0, targets .NET 10 and has no recorded advisory [24], [57].
- Weakness. Topology is convention from type names and polymorphism, so a model must carry the type hierarchy [13].
- Weakness. 8.x is not AOT-ready [3].
- Risk. Vendor support of the open line ends 2026-12-31, the forks have no release of their own, and LATTICE would carry 8.x maintenance, including fixes now made only in 9.x [5], [26], [27], [3].
- Risk. 9.x cannot be redistributed by LATTICE, needs a key on every machine including CI, and its source is not public [6], [7], [24].
- Risk. Usage telemetry is on by default and calls an outside host [10].
- Risk. One maintainer account owns every package [25].

**NServiceBus**

- Strength. Explicit command routing, source-generated registration, an AOT-compatible core in progress, deterministic handler and saga test tools with virtual time [41], [48], [28], [50].
- Strength. Author-signed packages, a published support policy with dates, a vendor advisory process for its own code and dependencies, and a larger contributor base [59], [36], [55], [28].
- Strength. No runtime enforcement without a licence [35].
- Weakness. Sagas are not a declared state machine [45].
- Weakness. Neither RabbitMQ streams nor direct reply-to were found [37].
- Weakness. The outbox lives in the persister's tables [43].
- Risk. RPL-1.5 reaches internal deployment and requires reciprocal licensing of Extensions, which may not sit with MPL-2.0 publication **hypothesis** [29], [60].
- Risk. Commercial cost scales with logical endpoints, which a micro-services split increases [30].
- Risk. Free production use depends on a Community limit or a revenue threshold that adopters may outgrow [30], [33].

## 10. The licence constraint

- **MassTransit 8.x passes**, under Apache-2.0, on condition that LATTICE accepts an unsupported line after 2026-12-31 and maintains it or follows a fork [3], [5].
- **MassTransit 9.x does not pass** as a non-commercial licence. It passes only as a commercial licence with a 100% discount for adopters under USD 1 million revenue who apply, and LATTICE could not redistribute it [5], [6].
- **NServiceBus passes only if RPL-1.5 is accepted** as the non-commercial licence, with its reciprocity and internal-deployment reach [28], [29]. Otherwise it passes only for adopters inside the Community tier or the Small Business Program [30], [33].

## 11. What we could not verify

- MassTransit 9.x source, whether it is visible to licensees only, and how 9.x behaves at start without a key
- MassTransit's current prices
- whether any 8.x release follows 8.5.12, and the 8.x documentation as distinct from the 9.x site, which now serves only 9.x
- GitHub Security Advisories for both repositories through GitHub's API, and the GitHub Discussions of MassTransit, unreachable from our session
- the NServiceBus production licence agreement and the Community tier's licence terms
- the severity of GHSA-gqfq-8749-hgcf
- which released NServiceBus version is AOT compatible, and whether NServiceBus sends any telemetry
- absolute performance figures for either
- custom serialisers for N-Quads, TriG and CloudEvents binary mode in either
- the licence of `BitFaster.Caching`
- F# use beyond MassTransit's serialiser detecting F# types

## 12. Open questions

1. Does RPL-1.5 count as "a non-commercial licence available" for LATTICE, given LATTICE publishes MPL-2.0 code and RPL reaches internal deployment?
2. Would LATTICE maintain MassTransit 8.x, or depend on a fork, after 2026-12-31?
3. Is a licence that each adopter must hold, with a revenue-based discount, acceptable for components LATTICE publishes?
4. May a library's outbox and inbox tables be declared coordination state under PRI-52, since neither library writes its outbox into an RDF store?
5. Should usage telemetry that is on by default disqualify a library, or be switched off in LATTICE's composition root?
6. Should the topology emitter of MSA-I12 emit either library's explicit topology and routing, given both otherwise derive names from .NET types?

## 13. Where the knowledge index answered weakly

The index holds no entry on third-party .NET messaging libraries, their licences or a dependency licence policy. `find messaging broker MassTransit NServiceBus` scored under 0.69, and `find .NET messaging library licence commercial MassTransit` returned no strong match. A register column for a dependency's licence and an edge from requirement 32 of [60] to a licence-policy entry would have carried both answers.

## References

1. Michal Kaminski, "MassTransit Alternatives: Rebus and NServiceBus Compared", first published 2024-12-16, updated 2026-08-17, https://code-maze.com/aspnetcore-comparison-of-rebus-nservicebus-and-masstransit/, accessed 2026-12-07. The 2024 version predates MassTransit 9, and the update reflects 9.x, the Community tier and ServiceInsight's sunset. Its MassTransit 9.2 and NServiceBus 10.2 details match the primary sources.
2. "How to Use MassTransit with RabbitMQ in ASP.NET Core", first published 2022-03-09, updated 2026-08-29, https://code-maze.com/masstransit-rabbitmq-aspnetcore/, accessed 2026-12-07.
3. MassTransit repository, `README.md`, `LICENSE`, `NOTICE`, `SECURITY.md`, `Directory.Packages.props`, `src/Directory.Build.props`, `src/MassTransit/Internals/Reflection/DynamicImplementationBuilder.cs`, `src/MassTransit.StateMachineVisualizer/`, `src/MassTransit.Abstractions/Internals/Extensions/TypeExtensions.cs`, branch `develop` at `d9f61f7` (2026-10-09), tags, and commit history since 2024-12-01, https://github.com/MassTransit/MassTransit, accessed 2026-12-07.
4. "Announcing MassTransit v9", `doc/content/1.introduction/v9-announcement.md` at tag `v8.5.8`, header updated 2025-11-03, https://github.com/MassTransit/MassTransit/blob/v8.5.8/doc/content/1.introduction/v9-announcement.md, accessed 2026-12-07. The former page `https://masstransit.io/introduction/v9-announcement` now redirects to the new documentation site.
5. Massient, MassTransit product page, pricing and FAQ, https://massient.com/, accessed 2026-12-07.
6. Massient, "MassTransit Commercial Software License Agreement", Last Updated 2026-09-17, https://massient.com/legal#license, accessed 2026-12-07.
7. MassTransit documentation, "License Configuration", https://masstransit.massient.com/configuration/license/, accessed 2026-12-07.
8. MassTransit documentation, "Change Log", https://masstransit.massient.com/reference/change-log/, accessed 2026-12-07.
9. MassTransit documentation, "Upgrade History", https://masstransit.massient.com/reference/upgrade-history/, accessed 2026-12-07.
10. MassTransit documentation, "Usage Telemetry", https://masstransit.massient.com/reference/usage-telemetry/, and `src/MassTransit/UsageTracking/UsageTracker.cs`, `src/MassTransit.Abstractions/Configuration/UsageTelemetryOptions.cs` in [3], accessed 2026-12-07.
11. MassTransit documentation, "Customer Support", https://masstransit.massient.com/reference/support/, accessed 2026-12-07.
12. MassTransit documentation, "Transports", https://masstransit.massient.com/concepts/transports/, accessed 2026-12-07.
13. MassTransit documentation, "Topology", https://masstransit.massient.com/configuration/topology/, accessed 2026-12-07.
14. MassTransit documentation, "RabbitMQ Configuration", https://masstransit.massient.com/configuration/transports/rabbitmq/, accessed 2026-12-07.
15. MassTransit documentation, "Azure Service Bus Configuration", https://masstransit.massient.com/configuration/transports/azure-service-bus/, accessed 2026-12-07.
16. MassTransit documentation, "Amazon SQS/SNS Configuration", https://masstransit.massient.com/configuration/transports/amazon-sqs/, accessed 2026-12-07.
17. MassTransit documentation, "Message Serialization Configuration", https://masstransit.massient.com/configuration/serialization/, accessed 2026-12-07.
18. MassTransit documentation, "Outbox", https://masstransit.massient.com/concepts/outbox/, and "Outbox" configuration, https://masstransit.massient.com/configuration/middleware/outbox/, accessed 2026-12-07.
19. MassTransit documentation, "Saga State Machines", https://masstransit.massient.com/concepts/saga-state-machines/, accessed 2026-12-07.
20. MassTransit documentation, "Job Consumers", https://masstransit.massient.com/concepts/job-consumers/, accessed 2026-12-07.
21. MassTransit documentation, "Observability", https://masstransit.massient.com/configuration/observability/, accessed 2026-12-07.
22. MassTransit documentation, "Test a consumer", https://masstransit.massient.com/guides/unit-testing/consumer/, accessed 2026-12-07.
23. MassTransit documentation, "Consumers" configuration, https://masstransit.massient.com/configuration/consumers/, accessed 2026-12-07.
24. NuGet registration and package metadata for `MassTransit`, `MassTransit.Abstractions`, `.RabbitMQ`, `.RabbitMQ.Stream`, `.Azure.ServiceBus.Core`, `.AmazonSQS`, `.EntityFrameworkCore`, `.MongoDb`, `.Newtonsoft`, `.MessagePack`, versions 8.5.12 and 9.3.0, https://api.nuget.org/v3/registration5-semver1/masstransit/index.json and https://api.nuget.org/v3-flatcontainer/, and the packages' `lib/` listings and assembly strings, accessed 2026-12-07.
25. NuGet search API, downloads, owners and verification, https://azuresearch-usnc.nuget.org/query, accessed 2026-12-07.
26. "Introducing OpenTransit: A Free, Open-Source Fork of MassTransit v8", 2025-12-05, https://dev.to/nakib/introducing-opentransit-a-free-open-source-fork-of-masstransit-v8-2eb3, and https://github.com/OpenTransitLab/OpenTransit branch `develop`, accessed 2026-12-07.
27. NuGet package `PublicTransit` 8.5.2, https://www.nuget.org/packages/PublicTransit, accessed 2026-12-07.
28. NServiceBus repository, `LICENSE.md`, `README.md`, `src/Directory.Build.props`, `src/NServiceBus.Core/NServiceBus.Core.csproj`, `src/TrimmedEndpoint/`, branch `master` at `341274c` (2026-12-04) and commit history to 2025-12-07, https://github.com/Particular/NServiceBus, accessed 2026-12-07.
29. Open Source Initiative, "Reciprocal Public License 1.5", https://opensource.org/license/rpl-1-5/, accessed 2026-12-07.
30. Particular Software, "Pricing", https://particular.net/pricing, and the plan data it loads, https://particular.net/js/plans.js, accessed 2026-12-07.
31. Particular Software, "Licensing definitions", https://particular.net/pricing/definitions, accessed 2026-12-07.
32. Particular Software, "Frequently asked questions", https://particular.net/pricing/faq, accessed 2026-12-07.
33. Particular Software, "Small Business Program", https://particular.net/pricing/small-business-program, accessed 2026-12-07.
34. Particular Software, "Non-Production License Agreement", last updated 2025-01-09, https://particular.net/LicenseAgreement, accessed 2026-12-07.
35. Particular documentation, "License file information", https://docs.particular.net/nservicebus/licensing/, accessed 2026-12-07.
36. Particular documentation, "NServiceBus Packages Supported Versions", https://docs.particular.net/nservicebus/upgrades/supported-versions, accessed 2026-12-07.
37. Particular documentation, "Transports", https://docs.particular.net/transports/, and "RabbitMQ transport", https://docs.particular.net/transports/rabbitmq/, accessed 2026-12-07.
38. Particular documentation, "Routing topology" (RabbitMQ), https://docs.particular.net/transports/rabbitmq/routing-topology, accessed 2026-12-07.
39. Particular documentation, "Azure Service Bus Transport Topology", https://docs.particular.net/transports/azure-service-bus/topology, accessed 2026-12-07.
40. Particular documentation, "Topology" (Amazon SQS), https://docs.particular.net/transports/sqs/topology, accessed 2026-12-07.
41. Particular documentation, "Message routing", https://docs.particular.net/nservicebus/messaging/routing, accessed 2026-12-07.
42. Particular documentation, "Transport Transactions", https://docs.particular.net/transports/transactions, accessed 2026-12-07.
43. Particular documentation, "Outbox", https://docs.particular.net/nservicebus/outbox/, accessed 2026-12-07.
44. Particular documentation, "Transactional session", https://docs.particular.net/nservicebus/transactional-session/, accessed 2026-12-07.
45. Particular documentation, "Sagas", https://docs.particular.net/nservicebus/sagas/, and "Saga concurrency", https://docs.particular.net/nservicebus/sagas/concurrency, accessed 2026-12-07.
46. Particular documentation, "Message type detection", https://docs.particular.net/nservicebus/messaging/message-type-detection, and "RabbitMQ native integration", https://docs.particular.net/transports/rabbitmq/native-integration, accessed 2026-12-07.
47. Particular documentation, "System.Text.Json serializer", https://docs.particular.net/nservicebus/serialization/system-json, accessed 2026-12-07.
48. Particular documentation, "Registering Handlers and Sagas", https://docs.particular.net/nservicebus/handlers-and-sagas-registration, and "Assembly scanning", https://docs.particular.net/nservicebus/hosting/assembly-scanning, accessed 2026-12-07.
49. Particular documentation, "Hosting with Microsoft.Extensions.Hosting", https://docs.particular.net/nservicebus/hosting/core-hosting, accessed 2026-12-07.
50. Particular documentation, "Testing NServiceBus", https://docs.particular.net/nservicebus/testing/, and "Saga scenario testing", https://docs.particular.net/nservicebus/testing/saga-scenario-testing, accessed 2026-12-07.
51. Particular documentation, "OpenTelemetry", https://docs.particular.net/nservicebus/operations/opentelemetry, accessed 2026-12-07.
52. Particular documentation, "Non-Durable Transport", https://docs.particular.net/transports/non-durable/, accessed 2026-12-07.
53. Particular documentation, "Upgrade Version 9 to 10", https://docs.particular.net/nservicebus/upgrades/9to10/, accessed 2026-12-07.
54. Particular documentation, "Licensing ServiceControl", https://docs.particular.net/servicecontrol/license, "Licensing ServicePulse", https://docs.particular.net/servicepulse/license, and "ServiceInsight", https://docs.particular.net/serviceinsight/, accessed 2026-12-07.
55. Particular documentation, "Security Advisories", https://docs.particular.net/security-advisories/, "Published Advisories", https://docs.particular.net/security-advisories/published-advisories/, "Dependency Vulnerabilities", https://docs.particular.net/security-advisories/dependency-vulnerabilities/, and "Security Advisory 2026-10-09", https://docs.particular.net/security-advisories/published-advisories/servicecontrol-api-authentication, accessed 2026-12-07.
56. NuGet package metadata (`.nuspec`) for `NServiceBus` 10.2.10, `NServiceBus.RabbitMQ` 11.2.2, `.Transport.AzureServiceBus` 6.6.2, `.AmazonSQS` 9.1.1, `.Persistence.Sql` 9.1.1, `.Transport.SqlServer` 9.3.0, `.Transport.PostgreSql` 9.3.0, `.Transport.AzureStorageQueues` 14.1.0, `.Testing` 11.0.0, `.TransactionalSession` 4.1.0, `.Extensions.Hosting` 4.1.0, `.Newtonsoft.Json` 5.0.2, and for `RabbitMQ.Client` 7.2.2, `Azure.Messaging.ServiceBus` 7.21.0, `Azure.Identity` 1.21.0, `Azure.Core`, `Microsoft.Identity.Client`, `AWSSDK.SQS`, `AWSSDK.SimpleNotificationService`, `AWSSDK.Core`, `BitFaster.Caching` 2.6.1, https://api.nuget.org/v3-flatcontainer/, accessed 2026-12-07.
57. OSV, `POST https://api.osv.dev/v1/query` with `{"package":{"name":<id>,"ecosystem":"NuGet"}}` for every package named in section 4, queried 2026-12-07.
58. NVD CVE API 2.0, keyword searches "MassTransit", "NServiceBus" and "ServiceControl Particular", https://services.nvd.nist.gov/rest/json/cves/2.0, queried 2026-12-07.
59. Package signatures (`.signature.p7s`) and assembly strings of `masstransit` 8.5.12 and 9.3.0, `nservicebus` 10.2.10 and `nservicebus.rabbitmq` 11.2.2, downloaded from https://api.nuget.org/v3-flatcontainer/ and read without executing, 2026-12-07.
60. [What LATTICE's runtime needs from a .NET messaging and dependency injection library](01-lattice-runtime-requirements.md), 2026-12-07.
