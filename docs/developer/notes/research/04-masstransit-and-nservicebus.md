<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# MassTransit and NServiceBus for LATTICE's .NET runtime

2026-12-07

We read the licence texts, vendor pages, documentation, NuGet metadata and source of MassTransit and NServiceBus, and queried OSV and NVD, to give the maintainer a research base for LATTICE's .NET runtime components. MassTransit 8.x is Apache-2.0 and targets .NET 10, but its vendor ends support for it on 2026-12-31 by the vendor's FAQ as we first read it, a date no source in reach restates (section 1.1), and 9.x, current since 2026-01-06, is a commercial product whose source we could not reach and whose licence forbids redistribution apart from the licensee's own application, with a 100% discount that organisations under USD 1 million revenue may apply for. NServiceBus is published under the Reciprocal Public License 1.5 or a commercial licence, priced per logical endpoint in production, and free in production only inside a three-endpoint, 10,000-messages-a-day Community tier or for organisations with financials under USD 1 million. Neither framework nor its transports has a recorded advisory in OSV or NVD. Both create broker topology by convention from .NET type names and keep their outbox in tables of their own. NServiceBus 10.2 offers source-generated registration, and its core is marked ahead-of-time compatible only from an unreleased 10.3 alpha. MassTransit 8.x delays on RabbitMQ through a plugin its maintainers no longer maintain, and MassTransit offers a declarative saga state machine whose graph can be exported. Measured against the companion note [60], neither speaks LATTICE's existing wire without adaptation.

This is a research note. It decides nothing.

Every fact carries a numbered source, read on 2026-12-07 unless the reference says otherwise. Nothing was built or run. We cloned the public repositories read-only and read source and package metadata, never executing either. A statement marked **hypothesis** is our inference.

## 1. Licence position today

### 1.1 MassTransit

**Versions and licences.**

| Line | Last or current release | Licence | Source |
|---|---|---|---|
| 8.x | 8.5.12, 2026-10-21 | Apache-2.0, SPDX expression in the package | [24], [3] |
| 9.x | 9.3.0, 2026-11-18, first release 9.0.0 on 2026-01-06 | "MassTransit Commercial Software License Agreement", package licence URL `https://massient.com/license` | [24], [6] |

The public repository `MassTransit/MassTransit` holds only the 8.x line. Its default branch `develop` and its `master` both stand at `d9f61f7`, the commit tagged `v8.5.12` on 2026-10-09, which reads "Ported RabbitMQ reconnect fixes from version 9". Of its 152 tags none is a 9.x tag, `LICENSE` is the Apache License 2.0, byte-identical at `v8.0.0`, `v8.5.12` and `develop`, and `NOTICE` and `README.md` still say "MassTransit is Apache 2.0 licensed". No licence or notice file for 9.x is in the repository. Its documentation folder was removed on 2026-04-07 in a commit titled "Removed old documentation", first absent at `v8.5.9` [3], [61]. The 9.3.0 nuspec names `https://github.com/Massient/MassTransit` at commit `ffb4d5b` as its repository [24]. An anonymous `git clone` of it asks for credentials, and the public repository refuses that commit as "not our ref" [61]. The licence agreement requires the licensee to "treat any source code, license keys, support materials, and related non-public information as confidential" [6]. 9.x source is therefore not available to the public, so the comparison article's "source-available" [1] does not hold in the sense of public source. Whether licensees are given read access is still open, since the agreement's confidentiality clause implies that some licensees see source but we read no grant of it.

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
- **Free tier.** As read in our first pass, before the vendor's site refused our session, the FAQ said "Organizations with less than $1 million USD in gross annual revenue may qualify for a 100% license discount. The discounted license includes the licensed software but does not include commercial support." Nonprofits with annual expenses under USD 1 million may qualify likewise [5]. The wording "may qualify" makes it a discount granted on application, not a licence anyone holds by default [5], [2]. No tier for open-source projects is offered [5]. No source we could read again on 2026-12-07 states the discount. The repository's announcement, as of its last version (2025-11-03), strikes through an earlier "We will consider a top-line revenue threshold so that small and pre-revenue startup companies can use MassTransit v9 at a significantly reduced cost" and defers non-profit terms to the vendor's FAQ, and the 9.3.0 package's README and nuspec name no discount [70], [69].
- **Expiry.** Subscriptions carry perpetual rights to versions released during the term. An expired subscription logs a warning and "does not disable running services". Validation is local, with no licence server [7], [6].
- **Key at run time.** The key "must be accessible at runtime on any machine or container that executes MassTransit code", including developer laptops and CI agents [7]. The 9.3.0 assembly carries the message "must be specified with SetLicense/SetLicenseLocation or by setting the MT_LICENSE/MT_LICENSE_PATH environment variables" [59]. Its user strings also hold "The license was not valid", "The license format was not recognized", "The license file was not found", and, next to the message above, the names `Xunit`, `NUnit`, `TUnit`, `Microsoft.Testing.Platform`, `Microsoft.VisualStudio.TestPlatform` and `Microsoft.AspNetCore.Mvc.Testing` [69]. The 9.3.0 package ships no licence file, only a `NuGet.README.md` that says "MassTransit is a commercial product that must be licensed" [69]. Without the 9.x source, whether 9.x refuses to start without a key is still open. **Hypothesis** from the strings: a missing key raises an error outside test hosts, and test hosts are detected and treated differently.
- **Contractors.** A contractor may deploy under its own licence while it maintains the application, and the client needs its own licence once it takes over [6].

**Support window of the open line.** In our first pass the vendor's FAQ read "Support for v8 ends December 31, 2026" [5]. That sentence could not be read again on 2026-12-07, since the vendor's sites returned 403 to the earlier verification pass and this pass did not request them again, and the Internet Archive did not answer our session (a reset connection, then HTTP 429) [71]. The ordinary sources we could read hold no end date. The repository's announcement, as of its last version (header "UPDATED November 3, 2025", commit `83b8a77d4`, still unchanged at `e8ecd6de9` of 2026-03-12, the last commit before the documentation was removed), says "Patches and updates to v8 through at least the end of 2026" and gives "**After 2026** End of official maintenance for MassTransit v8" in its timeline [70]. No other page of that documentation snapshot states a date or the words "end of support" [70]. The 8.5.12 package's README says only "The following NuGet packages are the currently supported", and the 9.3.0 README says "Earlier version of MassTransit are still available under a permissive open source license" with no date [69]. So the date 2026-12-31 rests on a single reading of the FAQ, and the announcement gives at least the end of 2026, which the date matches. The RabbitMQ tutorial says the vendor "publishes no end date" [2], which neither the FAQ as first read nor the announcement's timeline bears out. The repository's SECURITY.md still lists "8.x" as supported and asks for vulnerabilities to be reported "by submitting an issue" [3]. No 8.x release follows 8.5.12 on NuGet as of 2026-12-07, and 8.5.12 was published on 2026-10-21, twelve days after its tag [24], [61].

**.NET 10.** 8.5.12 ships `lib/net10.0` and its build targets `netstandard2.0;net8.0;net9.0;net10.0` [24], [3]. 9.3.0 targets `netstandard2.0`, `net10.0`, `net11.0` and `net472`, and dropped the dedicated `net8.0` and `net9.0` builds [8].

**Forks.**

| Fork | State on 2026-12-07 | Source |
|---|---|---|
| OpenTransit (`OpenTransitLab/OpenTransit`) | announced 2025-12-05 as "a fully open-source, community-led fork of MassTransit v8", targeting .NET 10. Its `develop` branch, at `c3414b4` of 2026-10-29, contains all of upstream's `develop` through `d9f61f7` by merge and is 51 commits ahead. Its 18 commits of its own touch only `documentation/` and `.github/workflows/`, the last on 2026-01-10, and leave `src/`, `README.md` and `LICENSE` identical to upstream. Its `master` stops at 2025-10-18, and it has no tag of its own. No NuGet package under `OpenTransit` exists. The announcement promises a first production release when v8 support ends | [26], [62], [25] |
| PublicTransit (`PublicTransitTeam/PublicTransit`) | NuGet package "A public, non-commercial fork of the excellent MassTransit framework", Apache-2.0, last version 8.5.2 on 2025-07-31, 8,388 downloads, two owner accounts, ID prefix not reserved. Its `develop`, at `c35246a` of 2025-07-31, adds two commits to upstream that rename the package IDs and metadata, and is 72 commits behind upstream's `develop` from a merge base of 2025-07-29 | [27], [25], [63] |

Neither fork has released a build of its own since upstream's 8.5.2, and neither has changed code. OpenTransit tracks upstream, and PublicTransit stopped in July 2025. Our hypothesis is that neither yet provides maintenance beyond what upstream 8.x gives until its end date.

**What "a non-commercial licence available" means for MassTransit today.** MassTransit 8.5.12 and earlier are available under Apache-2.0 permanently, and that licence permits LATTICE to depend on, modify and redistribute them [3]. That line receives no vendor fixes after 2026-12-31 by the FAQ as first read, and after 2026 by the announcement [5], [70], so it would become LATTICE's to maintain, or a fork's. MassTransit 9 has no non-commercial licence. It has a commercial licence with a discount, granted to small organisations and nonprofits that apply, which does not let LATTICE redistribute it and binds each adopter to its own licence and key [5], [6], [7].

### 1.2 NServiceBus

**The licence of the source.** `LICENSE.md` in `Particular/NServiceBus` reads:

> "Your license to Particular Software source code and/or binaries is governed by the Reciprocal Public License 1.5 (RPL1.5) license ... If you do not wish to release the source of software you build using Particular Software source code and/or binaries under the terms above, you may use Particular Software source code and/or binaries under the License Agreement described here: https://particular.net/LicenseAgreement" [28]

It also says "By accessing code under the Particular Software GitHub Organization ... you are agreeing to the following licensing terms" [28]. Every NServiceBus package we read carries `LICENSE.md` as a file licence, not an SPDX expression [56].

**What RPL-1.5 requires.** RPL-1.5 is OSI-approved, approved 2009-09-01 [29]. It defines "Deploy" to include "any and all internal use or distribution of Licensed Software within Your business or organization other than for Research and/or Personal Use" (1.2), and requires that "Any Extensions that You create or to which You contribute must be Deployed under the terms of this License" (6.0) and that "You must make available ... the Source Code of any Extensions that You Deploy, via an Electronic Distribution Mechanism ... within one (1) month of when you Deploy and must remain available for no less than twelve (12) months" (6.1) [29]. "Derivative Works" is defined under U.S. copyright law (1.3) [29]. The vendor reads this as applying to "software you build using" NServiceBus [28].

**The commercial licence.** `https://particular.net/LicenseAgreement` now serves a "Non-Production License Agreement", last updated 2025-01-09. It grants a 14-day "Initial Evaluation Period" and a 90-day "Development Period", extendable on written request and approval, for use "solely to develop, analyse and test in non-production environments", and states "The Software is licensed for Licensee’s internal and non-commercial use, and neither the Software nor any derivative of the Software may be used by, sub-licensed, re-sold, transferred, rented or distributed to any other party" [34]. The URL now redirects to `https://particular.net/eula/non-production`, and `/eula/production`, `/eula/community` and `/eula/commercial` return 404 [34]. The production licence agreement itself is not published at a URL we found, so it is still open. The repository's `LICENSE.md` is identical in meaning at `master` and links only this URL [28], [64].

**Prices and free tiers.** The pricing page states "Free for development, only pay for production" [30]. Prices are per logical endpoint in production, from the plan data the page loads [30]:

| Tier | USD per logical endpoint per year | Max logical endpoints | Max messages a day | Development support |
|---|---|---|---|---|
| Community | free | 3 | 10,000 | forum only |
| Basic | 273.75 (0.75 a day) | 10 | 100,000 | 1 request a month |
| Professional | 456.25 (1.25 a day) | 25 | 1,000,000 | 3 a month |
| Premium | 730 (2 a day) | 100 | 10,000,000 | 5 a month |
| Ultimate | 1,095 (3 a day) | unlimited | unlimited | 10 a month |

"ISV’s require the Ultimate tier" [30], [32]. Send-only endpoints "require a valid license but [are] free on all tiers", throughput counts only successfully processed user messages across "the entire organization", and a logical endpoint scaled over containers or tenants with the same code counts once [31], [32]. The Small Business Program gives 100% off below USD 1 million of "financials", defined as "The larger of the organization's income, expenses, or assets", falling to 20% off at USD 4 to 5 million, with forum support only [33]. Both free routes are applied for through a contact form [30], [33]. No tier for open-source projects is offered [30], [33]. The Community tier's licence terms are not published at a URL we found. Not verified.

**Without a licence at run time.** "No technical limitations are enforced at runtime when either no license is found, invalid or corrupt license data is provided, or a license has expired." The endpoint logs that the licence is expired, and reads the licence once at startup [35]. The vendor's FAQ adds "Your production environment will never stop processing messages even if you exceed your license limits" [32]. The source agrees. This is our reading of the public source at tag 10.2.10 (commit `7df39b7`), not an observed run [64]. `EndpointConfiguration.cs` line 58 enables the `LicenseReminder` feature on every endpoint. At start, `LicenseManager.InitializeLicense` reads the licence once and logs by status, a warning for an expiring licence and one error for an expired one, for example "License expired. Contact us to renew your license" for an expired subscription (`LicenseManager.cs` lines 64 to 66). It opens a browser only for an expired trial licence, and only when a debugger is attached in an interactive session, and otherwise logs the trial page's address as a warning (lines 28 to 31 and 102 to 107). The feature then distinguishes two cases on an expired licence.

- **Always, with or without a debugger.** It registers `AuditInvalidLicenseBehavior` in the audit pipeline, which sets the header `$.diagnostics.license.expired` (`Headers.HasLicenseExpired`, `Headers.cs` line 198) to `true` on every message the endpoint audits. Nothing is logged per message.
- **Only when a debugger is attached.** It also registers `LogErrorOnInvalidLicenseBehavior`, which logs the error "Your license has expired" on every incoming message, and `AuditInvalidLicenseBehavior` logs the same error after each audit.

A failure anywhere in the check is caught, logged as fatal and does not stop startup, with the comment `//we only log here to prevent licensing issue to abort startup and cause production outages`. So without a debugger an expired licence produces one error at start and an audit header, and no error per message.

`src/NServiceBus.Core/Licensing/LicenseReminder.cs`, tag 10.2.10, lines 26 to 41:

```csharp
            if (!result.HasLicenseExpired())
            {
                return;
            }

            context.Pipeline.Register("LicenseReminder", new AuditInvalidLicenseBehavior(), "Audits that the message was processed by an endpoint with an expired license");

            if (Debugger.IsAttached)
            {
                context.Pipeline.Register("LogErrorOnInvalidLicense", new LogErrorOnInvalidLicenseBehavior(), "Logs an error when running in debug mode with an expired license");
            }
        }
        catch (Exception ex)
        {
            //we only log here to prevent licensing issue to abort startup and cause production outages
            Logger.Fatal("Failed to initialize the license", ex);
```

`src/NServiceBus.Core/Licensing/AuditInvalidLicenseBehavior.cs`, tag 10.2.10, lines 13 to 23:

```csharp
    public async Task Invoke(IAuditContext context, Func<IAuditContext, Task> next)
    {
        context.AuditMetadata[Headers.HasLicenseExpired] = "true";

        await next(context).ConfigureAwait(false);

        if (Debugger.IsAttached)
        {
            Log.Error("Your license has expired");
        }
    }
```

`src/NServiceBus.Core/Licensing/LogErrorOnInvalidLicenseBehavior.cs`, tag 10.2.10, lines 12 to 17:

```csharp
    public Task Invoke(IIncomingPhysicalMessageContext context, Func<IIncomingPhysicalMessageContext, Task> next)
    {
        Log.Error("Your license has expired");

        return next(context);
    }
```

ServicePulse, by contrast, disables all features except licence renewal when its licence is expired or missing [54].

**May an open-source project build on it and ship?** Under RPL-1.5, yes, if the project's own code that is an Extension is itself Deployed under RPL-1.5 and its source kept available [29]. LATTICE's code is MPL-2.0 [60]. **Hypothesis**: a LATTICE .NET component that is a Derivative Work of NServiceBus would have to be offered under RPL-1.5, at least in addition to MPL-2.0, and every adopter that runs it inside its business, which RPL counts as Deploying, would take on RPL's source-publication duty for its own Extensions or need a commercial licence. Whether code that only calls NServiceBus's API is a Derivative Work is a legal question we cannot settle.

**Does NServiceBus meet "a non-commercial licence available"?** An OSI-approved licence, RPL-1.5, is available, and it is reciprocal and reaches internal use [28], [29]. Free commercial-licence routes exist only inside the Community limits or under USD 1 million financials, on application [30], [33]. The non-production agreement is time-limited [34]. Whether RPL-1.5 counts as acceptable is for the maintainer.

## 2. MassTransit capabilities

The vendor's documentation site now describes 9.x. Where a fact may differ for 8.x we say so.

### 2.1 Transports and topology

| Transport | Package, dependency on 8.5.12 | Topology and conventions | Ordering, sessions, delivery | Errors and delay |
|---|---|---|---|---|
| RabbitMQ | `MassTransit.RabbitMQ` → `RabbitMQ.Client` 7.2.2 [24] | durable fanout exchanges by default. A receive endpoint gets a queue and an exchange of the same name bound to it. Publishing goes to an exchange per message type named `Namespace:TypeName`, bound to the endpoint's exchange, with exchanges for every implemented interface and base type [14], [13]. Direct and topic exchanges with routing keys are opt-in [14] | publisher confirms on by default (`PublisherConfirmation = true` in `ConfigurationHostSettings`). Quorum queues per endpoint. Request client can use the connection's reply-to address [14], [61]. In 8.5.12 a receive endpoint's `Stream()` declares a queue with `x-queue-type` `stream` and consumes it over AMQP 0-9-1 with `x-stream-offset` and `x-stream-filter` consume arguments, and `SingleActiveConsumer` sets the `x-single-active-consumer` queue argument [61]. Consumption through RabbitMQ's stream protocol is only in 9.x, in `MassTransit.RabbitMQ.Stream`, which targets .NET 10, is described as "new", and is published only as prerelease `9.3.1-develop` builds [14], [24]. Super streams are not mentioned [14] and not in 8.5.12 [61] | `_error` and `_skipped` queues per endpoint. In 8.5.12 every transport-level delay sends to an exchange `{name}_delay` of type `x-delayed-message` with an `x-delay` header, so it needs the delayed-message-exchange plugin [61]. 9.3.0 adds `UseQueueBasedDelayedRedelivery`, a TTL queue scheme limited to interval retry policies [69], [14] |
| Azure Service Bus | `MassTransit.Azure.ServiceBus.Core` → `Azure.Messaging.ServiceBus` 7.21.0 and `Azure.Identity` 1.21.0 [24] | topic per message type, subscriptions that forward with `ForwardTo` to the endpoint queue [15] | sessions for ordered delivery, partition keys and session ids set by convention, lock renewal [15], [13] | `_error` and `_skipped` queues by default, or the built-in dead-letter queue by option. Native scheduled delivery [15] |
| Amazon SQS and SNS | `MassTransit.AmazonSQS` → `AWSSDK.SQS`, `AWSSDK.SimpleNotificationService` 4.0.100.x [24] | SNS topic per published type subscribed to SQS queues, a `Scope` prefix per service. "Amazon SNS does not support polymorphic message dispatch" [16] | standard or FIFO queues, group and deduplication ids [16], [8] | `_error` queue, optional SQS redrive policy, delays capped by SQS at 15 minutes [16], [8] |
| SQL (PostgreSQL, SQL Server) | `MassTransit.SqlTransport.*` | tables and stored functions in the database [12], [9] | delivery count, expiration, dead letter [9] | built-in |
| Kafka, Event Hubs | riders beside a bus [12] | topic consumers and producers | partition order | 9.2 adds delayed redelivery and an `_error` topic for Kafka [8] |
| ActiveMQ, in-memory | [12] | | | |

**How explicit.** Topology is conventional and derived from .NET types at bus start. Names can be overridden per type (`SetEntityName`, `[EntityName]`, `IEntityNameFormatter`), consume topology can be switched off per type (`[ConfigureConsumeTopology(false)]`) and the whole topology can be deployed without consuming (`DeployTopologyOnly`) [13]. Endpoint names come from consumer type names through an endpoint name formatter when `ConfigureEndpoints` is called [23].

**Retries and redelivery.** In-process retry (`UseMessageRetry`) and broker redelivery (`UseDelayedRedelivery`) are separate, and fault events `Fault<T>` are published on final failure [18], [1].

**Delay on RabbitMQ.** The delayed-message-exchange plugin's README, updated 2026-09-24, opens with "This Project is No Longer Maintained" and "Team RabbitMQ no longer maintains this project", because the plugin is based on Mnesia, which RabbitMQ removed in its 4.3.0 development cycle. It names as alternatives the delivery delay that quorum queues support natively from RabbitMQ 4.4, and dead lettering with TTL [68]. MassTransit 8.5.12's RabbitMQ delays and delayed redelivery therefore rest on an unmaintained plugin, and 9.3.0's queue-based redelivery is the only alternative we found in either line [61], [69]. NServiceBus does not use the plugin (section 3.1).

### 2.2 Sagas, routing slips, outbox, request and job consumers

- **Saga state machines** derive from `MassTransitStateMachine<TInstance>` and declare `State`, `Event<T>`, `Initially`, `During`, `TransitionTo` and `Finalize`. Correlation is by `CorrelationId` or by a query expression, and a query may match several instances [19]. Consumer sagas exist for migration [19]. Repositories include Entity Framework Core, MongoDB, Marten, NHibernate, Dapper, Redis, Cosmos DB, Azure Table, DynamoDB and Azure Service Bus sessions, with identity-only and query kinds [19], site navigation. `MassTransit.StateMachineVisualizer` exports a machine as Graphviz or Mermaid [3].
- **Routing slips** (Courier) carry an itinerary of activities with compensation [12], [8].
- **Outbox.** An in-memory outbox buffers sends until the consumer succeeds. The transactional outbox has a Bus Outbox for sends outside a consumer and a Consumer Outbox that is "a combination of an inbox and an outbox" for exactly-once consumer behaviour, stored in three tables, `InboxState`, `OutboxMessage` and `OutboxState`, for Entity Framework Core (PostgreSQL, SQL Server, MySQL, SQLite, Oracle) or MongoDB [18]. The 8.5.12 source defines the three entities in both integrations [61]. The 9.x documentation says isolation defaults to Serializable [18], but 8.5.12's `EntityFrameworkOutboxConfigurator` sets `_isolationLevel = IsolationLevel.RepeatableRead` in its constructor [61], so the default differs by line or the documentation is wrong for 8.x.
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
- **Native AOT and trimming.** The 8.5.12 source carries no `IsAotCompatible`, `IsTrimmable`, `RequiresDynamicCode` or `RequiresUnreferencedCode` and uses `System.Reflection.Emit` in `DynamicImplementationBuilder`, `ExpressionCompiler` and `BusInstanceBuilder` [3], [61]. The 9.3.0 `net10.0` assembly's metadata still names `System.Reflection.Emit`, `DefineDynamicAssembly` and `TypeBuilder`, and adds `RequiresUnreferencedCodeAttribute` and `DynamicallyAccessedMembersAttribute`, which 8.5.12's lacks [69]. That is a reading of metadata names, not an AOT publish, but it suggests 9.3.0 has begun trimming annotations and still emits types at run time.
- **F#.** The serialiser detects F# types by `CompilationMappingAttribute` [3]. The documentation has no F# guidance.

### 2.6 Maintainers, governance, cadence, downloads, telemetry

- **Maintainer.** The NuGet owner of every MassTransit package is one account, `phatboyg`, and the packages name Chris Patterson as author [25], [24]. On the public 8.x branch he wrote 229 of 267 commits since 2024-12-01 [3]. In the 12 months to 2026-12-07 the branch had 25 commits from 3 authors, 23 of them his (92%), and in the 36 months 632 commits from 94 authors, 486 of them his (77%) [61]. The last commit and the last tag, `v8.5.12`, are both of 2026-10-09 [61]. 9.x development is not visible.
- **Governance.** A single company owns the product [6]. Support is by email for subscribers, with 72-hour and 48-hour response times by tier, and community help on Discord and GitHub Discussions [5], [11].
- **Cadence.** Thirteen 9.x releases from 2026-01-06 to 2026-11-18, and five 8.x releases in 2026 [24].
- **Downloads.** `MassTransit` 271.7 million, `MassTransit.RabbitMQ` 160.1 million, `MassTransit.Azure.ServiceBus.Core` 61.0 million, `MassTransit.EntityFrameworkCore` 33.1 million, `MassTransit.AmazonSQS` 26.9 million, all versions [25].
- **Usage telemetry.** Since 8.4.0 MassTransit reports bus, endpoint and host data once, five minutes after start, to `usage-tracking.masstransit.io`, including time zone, cloud provider and region read from environment variables or the GCP metadata service, and a customer id taken from the licence key when present [10]. `UsageTelemetryOptions.Enabled` defaults to `true`, and the switch-offs are `DisableUsageTelemetry()` or `MASSTRANSIT_USAGE_TELEMETRY=false` [10]. In 8.x source the host name is assembled at run time with `string.Join(".", "usage-tracking", "masstransit", "io")` [10]. The 8.5.12 source confirms this. `UsageTelemetryOptions.cs` line 11 declares the auto-property `Enabled` with the initialiser `= true`, and the `UsageTracker` constructor reads the variable, accepting `true`, `false`, `1` or `0`, and also switches telemetry off when a debugger is attached [61]:

```csharp
var variable = Environment.GetEnvironmentVariable("MASSTRANSIT_USAGE_TELEMETRY");
...
if (Debugger.IsAttached)
    _options.Enabled = false;
```

`UsageTracker.cs` was added on 2025-03-11 and first tagged in `v8.4.0`, and the report waits `ReportDelay`, five minutes by default and at most thirty [61]. This is a reading of the code, not an observation of traffic.

## 3. NServiceBus capabilities

Current major version 10, 10.2.x current, 9.2.x in mainstream support to 2028-01-29 and extended to 2030-01-29 [36]. NServiceBus 10 requires .NET 10 [53].

### 3.1 Transports and topology

Supported transports are Azure Service Bus, Azure Queue Storage, Amazon SQS, RabbitMQ, SQL Server, PostgreSQL, IBM MQ, MSMQ, Learning and Non-Durable [37].

| Transport | Topology | Transactions supported [42] |
|---|---|---|
| RabbitMQ | conventional topology, recommended. A fanout exchange and queue per endpoint, and a fanout exchange per event type named `Namespace:TypeName` with bindings that model the type hierarchy and interfaces. Direct topology through `amq.topic` for existing systems. Classic or quorum queues, durable by default [38], [37]. In 11.2.2 the conventional topology declares fanout exchanges named by `type.Namespace + ":" + type.Name`, and the direct topology publishes through `amq.topic` [65]. Delays use no plugin. `DelayInfrastructure` declares 28 levels of topic exchanges and quorum queues `nsb.v2.delay-level-NN`, each with `x-message-ttl` of 2^level seconds, `x-dead-letter-strategy` `at-least-once` and `x-overflow` `reject-publish`, dead-lettering down to `nsb.v2.delay-delivery`, for a maximum delay of 2^28 − 1 seconds [65]. `BrokerVerifier` reads the broker's feature flags through the management API and throws "An unsupported broker configuration was detected. The 'stream_queue' feature flag needs to be enabled." when `stream_queue` is off, unless that check is disabled. It checks no `quorum_queue` flag, which corrects our earlier reading [65] | Receive Only |
| Azure Service Bus | topic per concrete event type since 6.x, subscriptions with a match-all rule. Publishers create missing topics from 6.5 unless told not to, and "Azure Service Bus discards events published before a subscription exists" [39]. Sessions for ordered delivery [37]. 6.6.2 implements this as `TopicPerEventTopology`, beside a `MigrationTopologySubscriptionManager`, on `Azure.Messaging.ServiceBus` 7.21.0 [66] | Sends atomic with Receive, Receive Only, None |
| Amazon SQS | SQS standard queues, SNS topics named from the full type name, created by subscribers. Inheritance at the subscriber needs an explicit `MapEvent`. Bodies above the SQS or SNS limits go to S3. "The SQS Transport never deletes any resource" [40]. 9.1.1 references `AWSSDK.SQS` and `AWSSDK.SimpleNotificationService` 4.0.3.3, `AWSSDK.S3` 4.0.24.3 and `AWSSDK.SecurityToken` 4.0.7.3, and delays beyond SQS's 15 minutes through a `-delay.fifo` queue per endpoint that a pump re-sends from [67] | Receive Only, None |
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
- **Generators in the release.** The incremental generators `AddHandlerAndSagasRegistrationGenerator`, `AddHandlerGenerator` and `AddSagaGenerator` are in `src/NServiceBus.Core.Analyzer` at tags 10.2.0 and 10.2.10 and absent at 10.1.0, and the core package packs that analyzer [64].
- **AOT.** On `master` (2026-12-04) `NServiceBus.Core.csproj` sets `IsAotCompatible`, and a `TrimmedEndpoint` project publishes trimmed and, in a validation run, native AOT [28]. No released version carries this. `IsAotCompatible` is absent from `NServiceBus.Core.csproj` at 9.2.13, 10.0.0, 10.1.0, 10.2.0 and 10.2.10, and first present at the tag `10.3.0-alpha.3` of 2026-09-11, which also first has `src/TrimmedEndpoint`. No 10.3 version is on NuGet, whose newest is 10.2.10 [64], [24]. The serialiser is AOT-friendly with a source-generated `JsonSerializerContext` [47].
- **Testing.** `NServiceBus.Testing` invokes a handler with a `TestableMessageHandlerContext` and records sent, published and replied messages and timeouts. `TestableSaga` runs scenarios and advances time, and depends on `Microsoft.Extensions.TimeProvider.Testing` [50], [56].
- **OpenTelemetry.** Traces, metrics and logs, on by default since version 10 [51].
- **F#.** No guidance found. Not verified.

### 3.5 The Particular Service Platform

ServiceControl collects audit, error and monitoring data and runs in containers. ServicePulse shows endpoint health, failed messages and message flows. ServiceInsight "has been sunset and will be deprecated on February 10, 2027" [54]. All are under the same licence. The platform license is read by ServiceControl at start and every 8 hours, and ServicePulse disables its features without one [54].

### 3.6 Vendor, support, cadence, downloads

NServiceBus Ltd, doing business as Particular Software [34]. Support is tied to the tier, with paid support plans beside it [30]. A published support policy gives each minor version mainstream and extended dates [36]. Core had 31 releases in 2026 across its 9.x and 10.x lines [24]. The core repository had 324 commits from 28 authors in the year to 2026-12-07 [28]. Of these, 103 are from dependency bots, leaving 221 commits from 25 people, the most active with 108 (49%). Over 36 months `master` had 650 commits, 413 from 41 people, the most active with 172 (42%) [64]. The last commit on `master` is of 2026-12-04, and the last release tags are 10.2.10 and 9.2.13 of 2026-11-19 [64]. The release workflow signs packages with `Particular/sign-nuget-packages-action` using a certificate in Azure Key Vault before publishing [64]. Downloads are `NServiceBus` 92.9 million, `NServiceBus.Persistence.Sql` 16.9 million, `NServiceBus.Extensions.Hosting` 13.4 million, `NServiceBus.RabbitMQ` 13.1 million, `NServiceBus.Transport.AzureServiceBus` 12.3 million and `NServiceBus.AmazonSQS` 3.5 million [25]. All packages are owned by the `ParticularSoftware` account [25]. Performance figures were not found. Not verified.

## 4. Advisories

We queried OSV with `{"package":{"name":<id>,"ecosystem":"NuGet"}}` and NVD's keyword search [57], [58]. GitHub's advisory API was not reachable from our session, and OSV includes the reviewed GitHub advisories for NuGet.

**The frameworks.** No advisory in OSV for `MassTransit`, `MassTransit.Abstractions`, `.RabbitMQ`, `.Azure.ServiceBus.Core`, `.AmazonSQS`, `.EntityFrameworkCore`, `.MongoDb`, `.Newtonsoft`, `.SqlTransport.PostgreSQL`, `.Kafka`, `NewId`, `NServiceBus`, `NServiceBus.RabbitMQ`, `.Transport.AzureServiceBus`, `.AmazonSQS`, `.SqlServer`, `.Transport.SqlServer`, `.Transport.PostgreSql`, `.Persistence.Sql`, `.TransactionalSession`, `.Extensions.Hosting`, `.Newtonsoft.Json` or `.MessageInterfaces` [57]. NVD returns no CVE for "MassTransit" or "NServiceBus" [58]. Particular publishes its own advisories [55]:

| Date | Product | Issue | Affected | Fixed |
|---|---|---|---|---|
| 2026-10-09 | ServiceControl | two issues in one advisory. GHSA-gqfq-8749-hgcf, the API accepts requests without a valid token when authentication is on and role-based authorisation off (the default). GHSA-vw2m-7w4j-7jj6, the email notification settings API returns the stored SMTP password | 6.18.0 to 6.21.1 for the first, any instance with a stored SMTP password for the second | 6.21.2. OSV returns "Vulnerability not found" for both identifiers, and the vendor's page states no severity score, so severity is still open [55], [57] |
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
| Package signature | repository signature by NuGet.org only on 8.5.12 and 9.3.0 [59]. The 8.x workflows `build.yml` and `nightly-transports.yml` have no signing step [61] | author signature by NServiceBus Ltd and repository signature on 10.2.10 and `NServiceBus.RabbitMQ` 11.2.2 [59], applied by a signing step in `release.yml` [64] |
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
| 2 super stream, single active consumer, own offsets | 8.5.12 consumes a stream queue over AMQP 0-9-1 from an offset given at consume [61]. Stream protocol with SAC and an external offset store in 9.x prerelease only. No super stream in either [14], [24], [61] | — |
| 3 direct reply-to | request client option [14] | — |
| 6, 7 Azure, AWS | Service Bus, Event Hubs, SQS and SNS [12] | Service Bus, Queue Storage, SQS and SNS [37] |
| 14 outbox in the authoritative store | library tables [18] | persister tables [43] |
| 20, 21 raw bodies, CloudEvents binary | raw JSON and XML, custom serialiser **hypothesis** [17] | JSON and XML, `message-id` and type header needed [46], [47] |
| 23 Python on one broker | envelope or raw JSON [17] | headers set by the sender [46] |
| 26 explicit registration | `AddConsumer<T>` explicit, endpoints by convention [23] | source-generated or manual since 10.2 [48] |
| 27 tests without a broker | in-memory harness [22] | testing package, Non-Durable transport [50], [52] |
| 31 AOT | 8.x uses `Reflection.Emit`, and 9.3.0's metadata still names it [3], [69] | core marked AOT compatible on `master` and from `10.3.0-alpha.3`, in no release [28], [64] |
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
- Risk. Usage telemetry is on by default and calls an outside host [10], [61].
- Risk. Delays on RabbitMQ in 8.x need the delayed-message-exchange plugin, which RabbitMQ's team no longer maintains [61], [68].
- Risk. One maintainer account owns every package [25].

**NServiceBus**

- Strength. Explicit command routing, source-generated registration, an AOT-compatible core in progress, deterministic handler and saga test tools with virtual time [41], [48], [28], [50].
- Strength. RabbitMQ delays use the transport's own TTL and dead-letter quorum queues, with no plugin [65].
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

- MassTransit 9.x source and whether licensees may read it (the repository is not public, see section 14), and how 9.x behaves at start without a key
- MassTransit's current prices, and a second reading of the vendor's end date and discount terms. The vendor's site refused our session on 2026-12-07, the Internet Archive did not answer, and the repository's documentation history and the 8.5.12 and 9.3.0 packages hold neither fact (section 14)
- the 8.x documentation as distinct from the 9.x site, beyond the copy in the repository up to `v8.5.8`
- GitHub Security Advisories for both repositories through GitHub's API, and the GitHub Discussions of MassTransit, unreachable from our session
- the NServiceBus production licence agreement and the Community tier's licence terms
- the severity of GHSA-gqfq-8749-hgcf and GHSA-vw2m-7w4j-7jj6, which neither OSV nor the vendor states
- whether NServiceBus sends any telemetry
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

## 14. Verification from source, 2026-12-07

We cloned the repositories read-only, checked out the tags named in [61] to [68], read files and history, and read package metadata and assembly strings without executing anything. A code reading says what the code does, not what a run did. The vendor sites `masstransit.io`, `massient.com` and `masstransit.massient.com` returned 403, so no claim resting only on them was read again.

| Claim | Verdict | Evidence |
|---|---|---|
| MassTransit 8.x is Apache-2.0 | confirmed | `LICENSE` identical at `v8.0.0`, `v8.5.12` and `develop`, `<license type="expression">Apache-2.0</license>` in the 8.5.12 nuspec [61], [24] |
| 9.x licence | confirmed | 9.3.0 nuspec has only `<licenseUrl>https://massient.com/license</licenseUrl>`, no licence file in the package, README says "a commercial product that must be licensed" [24], [69] |
| 9.x source public or source-available | refuted for the public, open for licensees | no 9.x branch, tag or licence file in `MassTransit/MassTransit`, `Massient/MassTransit` not clonable anonymously, its 9.3.0 commit absent from the public repository [61] |
| 8.x support ends 2026-12-31, 100% discount under USD 1 million | settled for this pass as not verifiable from our environment, both stated as read in the first pass only | vendor sites 403 and not retried, Internet Archive reset and HTTP 429 [71]. The announcement at `e8ecd6de9` (last changed `83b8a77d4`, 2025-11-03) gives "at least the end of 2026" and "After 2026", and defers discounts to the FAQ, and no other documentation page in that snapshot names a date or a discount [70]. The 8.5.12 and 9.3.0 READMEs and nuspecs name neither [69] |
| no 8.x release after 8.5.12 | confirmed | NuGet versions to 2026-12-07 [24] |
| top author's share and bus factor | confirmed and extended | 92% of 12-month and 77% of 36-month commits on 8.x by one maintainer, one NuGet owner [61], [25] |
| forks provide no own maintenance | confirmed | OpenTransit adds documentation only and merges upstream, PublicTransit renames packages and stopped 2025-07-31, neither has its own tag [62], [63] |
| usage telemetry on by default since 8.4.0, `MASSTRANSIT_USAGE_TELEMETRY` | confirmed, and switched off under a debugger | `UsageTelemetryOptions.cs`, `UsageTracker.cs` at `v8.5.12`, first tag `v8.4.0` [61] |
| `Reflection.Emit` in 8.x, no AOT annotations | confirmed | three source files at `v8.5.12` [61] |
| 9.x AOT | open, metadata suggests not ready | 9.3.0 metadata names `DefineDynamicAssembly` and `TypeBuilder` [69] |
| RabbitMQ streams only in 9.x prerelease | corrected | 8.5.12 consumes stream queues over AMQP 0-9-1. Stream-protocol package is 9.x prerelease only [61], [24] |
| MassTransit RabbitMQ delays use the plugin | confirmed, plugin unmaintained | `x-delayed-message` exchange in 8.5.12, plugin README [61], [68] |
| outbox tables, Serializable default | tables confirmed, default corrected for 8.5.12 | `RepeatableRead` in `EntityFrameworkOutboxConfigurator` [61] |
| transport client versions in 8.5.12 | confirmed | `Directory.Packages.props` and nuspecs [61], [24] |
| topology `Namespace:TypeName`, fanout default | confirmed | `RabbitMqMessageNameFormatter`, `FanoutExchangeTypeSelector` [61] |
| 8.5.12 targets .NET 10 | confirmed | `netstandard2.0;net8.0;net9.0;net10.0` plus `net472` in `MassTransit.csproj`, nuspec groups [61], [24] |
| NServiceBus `LICENSE.md` | confirmed | text at `master` [64] |
| NServiceBus enforces nothing at run time without a licence | confirmed in code | `LicenseReminder.cs`, `LicenseManager.cs` at 10.2.10 and `master` [64] |
| NServiceBus logs an error per message on an expired licence | settled, only with a debugger attached | without a debugger, one error at start and the audit header `$.diagnostics.license.expired`. With a debugger, also an error per incoming message and after each audit. `LicenseReminder.cs` lines 26 to 36, `AuditInvalidLicenseBehavior.cs` lines 15 to 22, `LogErrorOnInvalidLicenseBehavior.cs` line 14, `EndpointConfiguration.cs` line 58, `Headers.cs` line 198 at tag 10.2.10, a reading of public source, re-read 2026-12-07 (section 1.2) [64] |
| production and Community licence terms | still open | `/LicenseAgreement` redirects to the non-production agreement, other paths 404 [34] |
| NServiceBus authors | confirmed and extended | 25 people in 12 months, 41 in 36, top person 49% and 42% [64] |
| package signing | confirmed | signing step in `release.yml` [64] |
| released AOT-compatible NServiceBus | refuted | `IsAotCompatible` first at `10.3.0-alpha.3`, not on NuGet [64] |
| source-generated registration in 10.2 | confirmed | generators present at 10.2.0, absent at 10.1.0 [64] |
| RabbitMQ needs `stream_queue` and `quorum_queue` flags | corrected | only `stream_queue` is checked [65] |
| NServiceBus RabbitMQ, Azure Service Bus and SQS client versions and topology | confirmed | [65], [66], [67] |
| GHSA-gqfq-8749-hgcf severity | still open, and corrected | not in OSV, a second advisory GHSA-vw2m-7w4j-7jj6 covers the SMTP password [55], [57] |
| ServiceInsight deprecated 2027-02-10 | confirmed | vendor documentation [54] |

**The delay question from the synthesis.** On RabbitMQ, NServiceBus 11.2.2 uses its own TTL and dead-letter cascade on quorum queues and depends on no plugin [65]. MassTransit 8.5.12 uses the delayed-message-exchange plugin for every delay [61], and that plugin is no longer maintained by RabbitMQ's team, which points to quorum-queue delivery delay from RabbitMQ 4.4 or dead lettering instead [68]. MassTransit 9.3.0 adds a queue-based alternative for redelivery only [69]. So NServiceBus has a maintained delay mechanism as it uses it, and MassTransit 8.x does not.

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
34. Particular Software, "Non-Production License Agreement", last updated 2025-01-09, https://particular.net/LicenseAgreement, which redirects to https://particular.net/eula/non-production, and probes of `/eula/production`, `/eula/community` and `/eula/commercial`, accessed 2026-12-07.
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
57. OSV, `POST https://api.osv.dev/v1/query` with `{"package":{"name":<id>,"ecosystem":"NuGet"}}` for every package named in section 4, and `GET https://api.osv.dev/v1/vulns/<id>` for GHSA-gqfq-8749-hgcf and GHSA-vw2m-7w4j-7jj6, queried 2026-12-07.
58. NVD CVE API 2.0, keyword searches "MassTransit", "NServiceBus" and "ServiceControl Particular", https://services.nvd.nist.gov/rest/json/cves/2.0, queried 2026-12-07.
59. Package signatures (`.signature.p7s`) and assembly strings of `masstransit` 8.5.12 and 9.3.0, `nservicebus` 10.2.10 and `nservicebus.rabbitmq` 11.2.2, downloaded from https://api.nuget.org/v3-flatcontainer/ and read without executing, 2026-12-07.
60. [What LATTICE's runtime needs from a .NET messaging and dependency injection library](01-lattice-runtime-requirements.md), 2026-12-07.
61. MassTransit repository, clone of https://github.com/MassTransit/MassTransit at tag `v8.5.12`, commit `d9f61f7` (2026-10-09), also the head of `develop` and `master`, with `LICENSE` at `v8.0.0`, the tree at `v8.5.7` to `v8.5.12`, `.github/workflows/`, `src/MassTransit/UsageTracking/UsageTracker.cs`, `src/MassTransit.Abstractions/Configuration/UsageTelemetryOptions.cs`, `src/Transports/MassTransit.RabbitMqTransport/`, `src/Persistence/MassTransit.EntityFrameworkCoreIntegration/Configuration/Configuration/EntityFrameworkOutboxConfigurator.cs` and history to 2026-12-07, and an attempted clone of https://github.com/Massient/MassTransit, read 2026-12-07.
62. OpenTransit repository, clone of https://github.com/OpenTransitLab/OpenTransit at `develop`, commit `c3414b4` (2026-10-29), compared with [61], read 2026-12-07.
63. PublicTransit repository, clone of https://github.com/PublicTransitTeam/PublicTransit at `develop`, commit `c35246a` (2025-07-31), compared with upstream `develop`, read 2026-12-07.
64. NServiceBus repository, clone of https://github.com/Particular/NServiceBus at `master` commit `341274c` (2026-12-04), tag 10.2.10 commit `7df39b7`, tag `10.3.0-alpha.3` commit `65ebb29`, and tags 9.2.13, 10.0.0, 10.1.0 and 10.2.0, files `LICENSE.md`, `src/NServiceBus.Core/Licensing/`, `src/NServiceBus.Core/NServiceBus.Core.csproj`, `src/NServiceBus.Core.Analyzer/`, `.github/workflows/release.yml` and history to 2026-12-07, read 2026-12-07.
65. NServiceBus.RabbitMQ repository, clone of https://github.com/Particular/NServiceBus.RabbitMQ at tag 11.2.2, commit `477750e`, files `src/NServiceBus.Transport.RabbitMQ/DelayedDelivery/DelayInfrastructure.cs`, `Administration/BrokerVerifier.cs`, `Routing/ConventionalRoutingTopology.cs`, `Routing/DirectRoutingTopology.cs` and the project file, read 2026-12-07.
66. NServiceBus.Transport.AzureServiceBus repository, clone of https://github.com/Particular/NServiceBus.Transport.AzureServiceBus at tag 6.6.2, commit `e105cc4`, `src/Transport/`, read 2026-12-07.
67. NServiceBus.AmazonSQS repository, clone of https://github.com/Particular/NServiceBus.AmazonSQS at tag 9.1.1, commit `088892f`, `src/NServiceBus.Transport.SQS/`, read 2026-12-07.
68. RabbitMQ Delayed Message Plugin repository, clone of https://github.com/rabbitmq/rabbitmq-delayed-message-exchange at `068b3fa` (2026-09-24), `README.md`, read 2026-12-07.
69. Contents of the NuGet packages `masstransit` 8.5.12 and 9.3.0, `masstransit.rabbitmq` 8.5.12 and 9.3.0 and `masstransit.entityframeworkcore` 9.3.0, their `NuGet.README.md`, file listings, metadata names and user strings of the `net10.0` assemblies, downloaded from https://api.nuget.org/v3-flatcontainer/ and read without executing, 2026-12-07.
70. MassTransit documentation in the history of https://github.com/MassTransit/MassTransit, `doc/content` at commit `e8ecd6de956a1ee47d00eaa4024ee3b5512c10ae` (2026-03-12), the parent of `87b5dc0c0` ("Removed old documentation", 2026-04-07), all 106 Markdown files searched for an end date, end of support, discount, revenue and non-profit terms, and `doc/content/1.introduction/v9-announcement.md`, last changed by `83b8a77d4` (2025-11-03), read 2026-12-07.
71. Internet Archive, CDX index `https://web.archive.org/cdx/search/cdx` and availability API `https://archive.org/wayback/available` for the vendor's site, requested 2026-12-07. The first connection was reset and the second returned HTTP 429, so no capture was read.
