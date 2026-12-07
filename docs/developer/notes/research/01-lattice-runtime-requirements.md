<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# What LATTICE's runtime needs from a .NET messaging and dependency injection library

2026-12-07

We read LATTICE's decisions, plans, contracts, code and formal models on every active branch to state what the platform layer needs from a .NET dependency injection and messaging library, so that candidates such as Rebus, MassTransit, NServiceBus and Wolverine can be judged against it. LATTICE has no .NET service yet and no record names a messaging or dependency injection library. The runtime that exists is the Configuration Studio, a Java service, store writer and run worker and a Python worker on RabbitMQ, whose topology is a contract file read by both languages, whose message bodies are plain IRIs, N-Quads, TriG and CloudEvents in the AMQP binary binding, and whose safety comes from guards and receipts in the store and never from the broker. Writes go through a RabbitMQ super stream with a single active consumer group and offsets the writer stores itself. The .NET plan wants components of both languages mixed on one broker, the contract closed into files, and the declarative layer generated, and the multi-store work checks each crossing's guarantee with TLA+ models held to an Isabelle model by trace validation. A candidate therefore has to speak the existing wire without an envelope of its own, leave topology, offsets, outbox and idempotency to declarations and stores we control, and stay testable without a broker. Section 6 lists the requirements a reviewer can tick.

This is a research note. It decides nothing.

Every statement carries its source as `branch:path`. `main` is `origin/main`, read on 2026-12-07 after a fetch. Nothing was built or run. A statement marked **hypothesis** is our inference and not a record's.

## 1. The runtime components and how they talk today

### 1.1 What exists

| Component | Path (`main`) | Language | Talks by | Runs? |
|---|---|---|---|---|
| studio browser application | `apps/config-studio` | TypeScript, React | HTTP with RDF bodies to the service, and Web MQTT over the broker for events (`main:docs/architecture/configuration-studio.md`, "On the wire", `main:contracts/config-studio/README.md`, "Completion events") | yes |
| studio service | `platform/config-studio-service` | Java 25, Helidon webserver, Jena | HTTP in. AMQP 0-9-1 out to the job and run queues, and to the writes super stream with direct reply-to. Reads Fuseki over HTTP. Reads every event from the events exchange (`main:docs/architecture/configuration-studio.md`, component table) | yes |
| store writer | `platform/config-studio-writer` | Java | RabbitMQ stream protocol as a single active consumer, AMQP for replies and the sweep, SPARQL Update to Fuseki (`main:platform/config-studio-writer/README.md`) | yes |
| run worker, also the transforms worker | `platform/config-studio-transforms`, engines in `platform/mork-transforms` | Java, Saxon-HE, JOLT, Jena in memory | consumes `lattice.studio.runs.interactive` and `lattice.studio.runs`, publishes frames to `lattice.studio.events` (`main:contracts/config-studio/README.md`, "Which worker answers a run") | yes |
| shared studio core | `platform/config-studio-core` | Java | in process. Holds `Topology`, the command codec, `Writer` and `RabbitWrites` (`main:docs/developer/sketches/dotnet-services.md` §2.1) | in every studio process |
| studio worker | `workers/src/lattice_workers/config_studio_*.py` | Python 3.14, pika | consumes `lattice.studio.jobs`, `lattice.studio.jobs.long` and `lattice.studio.runs.rdf`, publishes job updates to the writes super stream over AMQP with confirms, reads Fuseki (`main:workers/README.md`, "Configuration Studio jobs", `main:workers/pyproject.toml`) | yes |
| Fuseki, TDB2 | `deployment/compose/config-studio` | JVM | SPARQL and the Graph Store Protocol over HTTP | yes |
| RabbitMQ 4.4 | `deployment/compose/config-studio/docker-compose.yml` | Erlang | plugins `rabbitmq_management`, `rabbitmq_prometheus`, `rabbitmq_stream`, `rabbitmq_web_mqtt`, `rabbitmq_auth_backend_http` (`main:deployment/compose/config-studio/enabled_plugins`) | yes |
| platform outbox | `platform/platform-outbox` | Java | `CloudEvent` and `RabbitMqEventPublisher` are used by every studio process. The `TransactionalOutbox` and `OutboxRelay` are in memory and used only by their test (`main:platform/platform-outbox/README.md`, `main:docs/developer/sketches/dotnet-services.md` §2.1) | half |
| store SPI types, policy, release integration, Surface workflow | `platform/semantic-dataset-spi`, `semantic-dataset-fuseki`, `semantic-policy`, `release-integration`, `surface-workflow` | Java | in process, JDBC classes for PostgreSQL that have never run (`main:docs/developer/sketches/dotnet-services.md` §2.1) | nothing runs them |
| Surface job consumer and MORK analysis worker | `workers/src/lattice_workers/rabbitmq_surface_worker.py`, `surface_consumer.py`, `postgres_surface_job_store.py`, `mork_analysis_worker.py` | Python | a RabbitMQ adapter and a PostgreSQL idempotency store (ADR-A36, ADR-A37). We found no entry point that runs them | library only |
| minting and persistence caller libraries | `packages/minting`, `packages/persistence` | Python and Java, held to shared vectors | in process (`main:docs/developer/sketches/dotnet-services.md` §2.2) | libraries |
| design-time compilers | `tools/persistence`, `tools/surface`, `tools/mork_compilers`, `tools/mork_rdf` | Python | command lines that emit SPARQL, SHACL and compiled mappings. DN-0p showed each runs from an installed tree outside a checkout with byte-equal output (`main:docs/developer/validation/DN-0p.md`) | design time |
| other applications | `apps/word-authoring-addin`, `apps/mork-review-workbench`, `apps/surface-contract-studio` | TypeScript | the add-in is a client of the studio over HTTP. The other two are fixture-backed and call no service (each `main:apps/<name>/README.md`) | add-in yes |
| test kits | `platform/sparql-testkit`, `platform/sparql-testkit-dotnet` | Java, C# on .NET 10 | standard input and output, one JSON request a line. Test only (ADR-A157) | in tests |

No Java module uses a dependency injection framework. We found no Spring, Guice, Dagger or `jakarta.inject` import under `platform/` or `packages/` on `main`, and each process is wired by hand in a main class (`StudioMain`, `WriterMain`, `TransformsMain`). The .NET sketch counts process wiring with HTTP adaptation, authentication and the broker clients as the "shell" written once per platform (`main:docs/developer/sketches/dotnet-services.md` §2.5).

### 1.2 What is planned

- **.NET versions of the service, writer, run worker, their core and the two caller libraries**, mixable with the Java ones on one broker and store (`main:docs/developer/plans/dotnet-services.md` §1, §3, BL-28 in `main:docs/developer/backlog.md`). Not in scope are the Python workers, the browser applications and the five platform libraries nothing runs.
- **Role-profiled processes from one codebase**, `control`, `edge`, `projection` and `behaviour`, with "identity, policy, and outbox wiring" kept in "a single composition root shared by every role" (ADR-A50, Proposed, `main:docs/architecture/decisions/ADR-A50-role-profiled-deployment.md`).
- **A `PartitionedWorkQueue` SPI** with ordering classes `none`, `per-key` and `per-key, strict`, declared at wiring time, and two implementations, a RabbitMQ consistent-hash exchange and PostgreSQL `FOR UPDATE SKIP LOCKED`, switchable by configuration. Kafka or Redpanda deferred (ADR-A59, Proposed). The modules it names do not exist on any branch we read.
- **An SPI seam inventory** that includes `PartitionedWorkQueue`, `ChangeFeedSource`, `NotificationSink`, `SecretProvider` and `IdentityProvider`, each with a reference implementation under MPL-2.0 (ADR-A71, Proposed).
- **Completion notifications over a webhook and an AMQP queue** beside the browser's MQTT (BL-13, idea).
- **A platform-wide configuration layer** so every service reads settings one way through a named provider (BL-01, sketched in `main:docs/developer/sketches/platform-configuration.md`).
- **A store port with several realisations**, RDF, SQL and possibly a property graph, and crossings between stores declared with a named guarantee (section 5).

## 2. The studio's messaging topology

The topology is a contract, `main:contracts/config-studio/amqp-topology.json`, with a byte-identical copy in `main:workers/src/lattice_workers/config-studio-topology.json` and 19 constants in `Topology.java` (`main:docs/developer/sketches/dotnet-services.md` §2.2). On `spi/multi-store-architecture` each queue states `bindsTo` and `deadLettersTo` in place of the older `deadLetter` flag (MSA-F4, `spi/multi-store-architecture:contracts/config-studio/amqp-topology.json`). The events exchange is not in the JSON and is declared in `Relay.java` and `WriterMain.java` (`spi/multi-store-architecture:spikes/multi-store-emitted-topology/README.md`, "Exchanges"). We did not read `infra/broker` or any secret, and needed no setting.

### 2.1 Broker objects

| Object | Kind | Holds | Publisher | Consumer | Dead letters |
|---|---|---|---|---|---|
| `lattice.studio` | topic exchange, durable | routes jobs and runs by routing key | service | queues below | not applicable |
| `lattice.studio.dlx` | topic exchange, durable | dead letters | broker | `lattice.studio.dead`, bound `#` | not applicable |
| `lattice.studio.jobs` | durable queue | a job IRI | service | Python worker | to `lattice.studio.dlx` |
| `lattice.studio.jobs.long` | durable queue | a job IRI of a job lasting minutes, a model's proposal or a publication | service | Python worker | to `lattice.studio.dlx` |
| `lattice.studio.transforms` | durable queue | a sample and a compile job IRI, the deprecated waiting route | service | run worker | none |
| `lattice.studio.runs.interactive` | durable queue | a simulator step | service | Java run worker | none |
| `lattice.studio.runs` | durable queue | a sample over XML or JSON | service | Java run worker | none |
| `lattice.studio.runs.rdf` | durable queue | a sample over Turtle or N-Triples, and a projection step | service | Python worker | none |
| `lattice.studio.writes` | super stream, a direct exchange with `x-super-stream`, 8 partition streams `lattice.studio.writes-0` to `-7`, each `x-max-age` 7D and 1 GiB | write commands | service and Python worker | `config-studio-writer`, single active consumer group `lattice.studio.writers` | none, "a stream has no dead letters" |
| `lattice.studio.events` | topic exchange, durable | job-updated events and run frames, CloudEvents in the AMQP binary binding, type as routing key | writer and run worker | every service instance, each through a server-named queue that lives as long as its connection | not applicable |
| `amq.topic` with Web MQTT | built in | `studio/u/<name>/<tab>/watch` and `.../events` | service relay and the browser | browser and service relay | not applicable |

The sources are `main:contracts/config-studio/amqp-topology.json`, `main:contracts/config-studio/README.md` sections "Jobs", "Completion events", "Runs" and "Writes", `main:platform/config-studio-service/src/main/java/org/nebularis/lattice/studio/events/Relay.java` lines 42 to 74.

### 2.2 Message kinds and their wire

| Message | Body | Properties and headers | Source |
|---|---|---|---|
| job | the job IRI as UTF-8, `text/plain`, persistent | routing key `lattice.studio.jobs` or `.long` | `main:contracts/config-studio/README.md`, "Jobs" |
| run request | the input as received, content type its media type, not persistent | headers `run`, `job`, `kind`, `target`, `deadline`, and `expiration` the milliseconds to the deadline. No reply queue | "The message to the run worker" |
| run frame | a CloudEvent, type `org.nebularis.lattice.studio.run.frame`, data a JSON frame with `seq` and `last` | AMQP binary mode, attributes as `cloudEvents:` headers | "A frame", `main:contracts/config-studio/run-frame.schema.json` |
| job updated | CloudEvent `org.nebularis.lattice.studio.job.updated`, data `{"status", "workspace"}`, never content | as above | "Completion events" |
| write command | the graphs as `application/n-quads`, persistent | about twelve AMQP headers, `command`, `id`, `sender`, `principal`, `admin`, `workspace`, `part`, `expect`, `at`, `label`, `job`, `sample`, with `reply_to` `amq.rabbitmq.reply-to` and `correlation_id` the command id. The routing key is the workspace id's first 8 hex digits modulo 8, computed by the sender | "Writes" |
| write reply | headers alone, `status`, `revision`, `message` | sent to the direct reply-to address, which the stream keeps as an AMQP 1.0 address the writer decodes | "Writes" |
| browser events | CloudEvents in JSON in the MQTT body, QoS 0, clean session | topic per principal and tab | "Completion events", "What a client must do" |

The write command has no schema. Its headers, their types and the fields a command overloads are stated only in Java and in prose (`main:docs/developer/sketches/dotnet-services.md` §2.3). The older Surface job contracts are JSON Schemas under `main:contracts/events/`.

### 2.3 Guarantees assumed

- **Publishing.** Every publisher uses confirms (`RabbitWrites.java` line 44, `RabbitJobBus.java` line 41, `AmqpFrameSink.java` line 40, `config_studio_main.py` line 80, `config_studio_run_consumer.py` line 218, all on `main`). A job is published after the writer has written the job graph (`main:docs/architecture/configuration-studio.md`, "A validation, end to end").
- **Consuming jobs.** Manual acknowledgement, prefetch 1 for jobs (`main:workers/src/lattice_workers/config_studio_main.py` line 77), a bounded number for runs. A malformed body is rejected without requeue and dead-lettered. A failure inside a job is written as `cst:Failed` and acknowledged. A worker that stops mid-job leaves the message unacknowledged, and the worker that receives it again and finds the job `Running` writes it `Failed` and does not run it again, since a proposal may have spent a model's tokens (`main:docs/architecture/configuration-studio.md`, after the sequence diagram). A long job runs on a thread of its own so the worker answers the broker's heartbeats.
- **Runs.** At most once by design. A run the broker marks as redelivered is failed with a frame and acknowledged, never run again. The message expires at the run's deadline. Frames are QoS 0 to the browser and may be lost, and the client assembles them by `seq` (ADR-A154 decisions 6 to 8).
- **Writes.** Ordered per workspace by the partition. Each partition is applied by one live writer at a time, in batches of up to 64 commands in one SPARQL Update request, since a commit on TDB2 costs more than its operations (TSD-44). The writer stores each partition's offset after a batch. A redelivered command is answered from its receipt, and a refused one is logged and passed over (`main:contracts/config-studio/README.md`, "Writes").
- **Events.** At most once to a service instance. An event published while no instance listens is lost, and a reader that missed one reads the job again ("Completion events").
- **Retries.** The writer retries a failed batch for ever at a fixed wait of one second, and plans a lost tombstone again three times. Finding F17 of the multi-store plan on that branch makes attempts, back-off and a circuit breaker deployment configuration (`spi/multi-store-architecture:docs/developer/plans/multi-store-architecture.md`, its finding F17).

### 2.4 What the broker does not give, as probed

The probes of MSA-I9 ran the studio's consumer settings against a three-node broker (`spi/multi-store-architecture:spikes/multi-store-stream-probes/README.md`).

- A single active consumer is not a fence. A consumer cut off from the network applied six messages up to 5.95 s after its successor began receiving, and after a heal both consumers had applies in flight on one partition. The sketch states that safety has to come from the guard in each store (`spi/multi-store-architecture:docs/developer/sketches/multi-store-architecture.md` §4.2).
- The studio uses no named producers, so the broker's deduplication does not apply, and a replayed publish duplicates. Idempotence comes from the store's guards.
- Storing the highest received offset, as the writer did before MSA-F1, loses commands after a crash. MSA-F1 stores only offsets the writer has applied (same plan, MSA-F1).
- Takeover after a lost connection took about 21 to 23 s with a 10 s heartbeat and about 151 s at the default.

## 3. Decisions already taken that constrain a choice

| Record | Status | What it requires of a library |
|---|---|---|
| ADR-A30, `main:docs/architecture/decisions/ADR-A30-shared-semantic-platform-cross-runtime-boundary.md` | Accepted | RabbitMQ is the cross-runtime transport. A message carries scoped graph references, never RDF payloads, credentials, browser tokens or commands. Scope is checked before a graph is resolved |
| ADR-A35, ADR-A36, ADR-A37 | Accepted | the worker runs one fixed operation per job kind and takes no path or command from a message. Idempotency by job id and a canonical SHA-256 request digest. A result is published before the job is recorded. Acknowledge only after execution, publication and durable recording. Malformed input is nacked without requeue, other failures with requeue so retry and dead-letter topology handle them |
| ADR-A48, `main:docs/architecture/decisions/ADR-A48-transaction-boundary-catalogue.md` | Proposed | every multi-store operation is a single-store transaction, an outbox, or a named saga with a compensation and a detector. Content addressing makes a saga safe. Every saga has a named reaper with its own alarm. An operation not in the catalogue is not approved |
| ADR-A59 | Proposed | ordering is a declared class per job family, with a partition key named at wiring, and the implementation is a configuration choice tested by one ordering suite |
| ADR-A74, PRI-52 | Proposed, principle Accepted | one declared authority per kind of state. An idempotency key with a time to live, a lease or a queue position is coordination and never authoritative. An ordered event log with replay is the stream realm |
| ADR-A75, PRI-51 | Proposed | the store SPI is the only door to the RDF store, and a write unit is one SPARQL Update request |
| PRI-53, ADR-A135 | principle Accepted, decision Proposed | wire types are generated from the schemas under `contracts/`. The generator per language and where generated types live are open (CF-1 to CF-6, TD-86) |
| PRI-54 | Accepted | every write carries its cause, principal, profile, transaction time and provenance. The write command carries `id`, `sender`, `principal` and `at` for this |
| PRI-55, PRI-56, PRI-57, PRI-58 | Accepted | no string concatenation into SPARQL. No `now()` in a guard, an effect, an ordering key, a canonicalisation or an identity. A result-returning store method returns a cursor. A function that claims determinism is tested with a permutation and a repeat (`main:AGENTS.md`, "Platform guardrails") |
| PRI-75, STD-298 | Accepted | each component validates what it receives, whatever its sender checked |
| ADR-A154 | Accepted | runs are deterministic functions of the compile job, the input and a time the request states. A run is never run twice by the broker's choice. The accepting instance keeps who submitted a run in memory as coordination state |
| ADR-A81 | Proposed | Java on virtual threads with "a library, not a framework" for HTTP. Blocking synchronous domain logic, reactive style rejected. A deadline propagated into every call. Control and data plane in one process separated by role profile |
| ADR-A50, ADR-A71 | Proposed | role profiles from one composition root. Platform code under MPL-2.0 with SPI modules as the extension seam |
| ADR-A157 | Accepted | the .NET SDK is pinned by `mise` on the tasks that need it. Packages are stated exactly, a lock file is committed, and a restore that would change it fails. dotNetRDF is a test engine only, and where product .NET code lives is the `dotnet-services` unit's decision |
| ADR-A29 | Accepted | `mise` is the only task entry point. Each subproject documents its manifest, lock file, bootstrap and validation commands |
| ADR-A155, STD-235, `main:REUSE.toml` | Accepted | MPL-2.0 for code and contracts, CC BY-SA 4.0 for Markdown. `LICENSES/` holds the text of each licence a tracked file names, MPL-2.0, MIT, CC BY-SA 4.0 and an OASIS notice today, and `check:licences` enforces it |
| MEC-87 | Proposed | `studio:up` downloads Fuseki and RabbitMQ against pinned SHA-256 digests |

We found no decision on a supply-chain or vulnerability policy beyond pinning, lock files and digests, no decision on tracing or metrics beyond the broker's Prometheus plugin and `correlation_id`, no decision on ahead-of-time compilation or trimming, and nothing on Azure or AWS messaging. AWS appears only in a benchmark environment note (`main:docs/developer/notes/rdf-engine/workload-modelling.md`) and Azure nowhere.

## 4. The .NET work

| Item | Where | What it says |
|---|---|---|
| target framework | `main:platform/sparql-testkit-dotnet/Directory.Build.props` | `net10.0`, C# 14, nullable, `InvariantGlobalization`, `Deterministic`, `TreatWarningsAsErrors`, `RestorePackagesWithLockFile`, no shared compilation server |
| the one package chosen | `main:platform/sparql-testkit-dotnet/src/SparqlTestkit/SparqlTestkit.csproj` | `dotNetRdf.Core` at exactly `[3.5.2]`, for tests alone. A known advisory in a transitive HTML parser stays a visible warning (`NU1902`) |
| SDK | `main:mise.toml`, `check:testing-dotnetrdf` and the conformance tasks | `tools = { dotnet = "10.0" }` on those tasks alone |
| language | `main:docs/developer/sketches/dotnet-services.md` DN-Q6 | C#, leaning. The evaluator plan's EV-2 compares Isabelle to Scala, a prototype F# target and Dafny to C#, Java, JavaScript and Python (§5.6) |
| layout | DN-Q6 | `packages/<library>/dotnet` for libraries, and one solution under `platform/dotnet/` leaning for platform modules. Open, by a decision record in DN-1 |
| broker clients | §4 of the sketch | `RabbitMQ.Client` and `RabbitMQ.Stream.Client` as the counterparts of `amqp-client` 5.37.0 and `stream-client`. To settle by probe: resuming from a stored offset, the single active consumer group, and credit returned as messages are processed. A plan risk row says the writer may have to handle the consumer update itself (`main:docs/developer/plans/dotnet-services.md` §7) |
| HTTP host | §4 | ASP.NET Core as one terminal middleware, since Helidon is used as one catch-all route |
| concurrency | §5.4, §5.7 | the run registry holds locks while it publishes, which an asynchronous .NET client does not allow, so a .NET registry is one mailbox per run. A lock cannot span an `await` |
| hosting and dependency injection | none | no record mentions a .NET host, `Microsoft.Extensions.DependencyInjection` or a messaging library on any branch we read |
| mixing | DN-Q2, plan §3 | topologies `writer-dotnet`, `service-dotnet`, `mixed-writers` and `run-worker-dotnet`, so a .NET writer joins the Java writers' group on one super stream |
| test profile | DN-Q14 | a fixed clock, a counted id source and a recording bus are part of conformance, refused unless a setting names it |
| generation | DN-4a, DN-4b | constants, tables, topology, frame type and validator, command codec and settings generated for Java, Python and C# from contract files, the topology through the multi-store unit's emitter |
| state machines | DN-5a, DN-5b | `Writer`'s 15 handlers as functions of a state and a command returning a plan or a refusal, and the run registry as a named state machine with eleven invariants, both in Java first |
| models | DN-11, DN-12 | models of the write and run protocols that generate cases into the kit |
| compilers outside a checkout | DN-0p, built 2026-12-04 | the Python design-time compilers run from an installed tree with byte-equal output, so a .NET project can call them at design time (`main:docs/developer/validation/DN-0p.md`) |

All DN questions are open and only DN-0k and DN-0p are built (`main:docs/developer/status/dotnet-services.md`).

## 5. The multi-store work and the TLA+ approach

### 5.1 What is modelled

- **Where.** `tools/models/multi-store-protocols/` on `spi/multi-store-architecture` (and on `spi/worktree-s`, `spi/worktree-s2` and `docs/placement-vehicles-structure`), not on `main`. Seventeen TLA+ modules with many `.cfg` instances, a `manifest.toml` of expected verdicts, a runner `tools/models/check_tlc.py` and a trace validator `tools/models/trace_validation.py` with `TraceReplay.scala` (`spi/multi-store-architecture:tools/models/multi-store-protocols/README.md`).
- **Tools.** TLA+ checked with TLC, chosen by the maintainer on 2026-11-17 because the models are small protocols and eventual application is a liveness property (`spi/multi-store-architecture:docs/developer/plans/multi-store-architecture.md`, "Decided by the maintainer, 2026-11-17"). No PlusCal, Apalache or Quint file exists. ADR-A-FM4 names TLA+ and Quint as candidates and chooses neither (`spi/multi-store-architecture:docs/architecture/decisions/ADR-A-FM4-persistence-formal-methods-home-and-scope.md` decision 6).
- **The models.** A to D are the four store operations under isolation levels (guarded compare-and-set, append, create race, key claim). X1 is one serialised writer per key applying a stream partition to two stores, with crashes, zombies and offsets stored as applied or as received. X2 is evidence read across stores at a watermark or best known. X3 is a relay publishing receipts as the outbox. X4 is a change of authority while live, naive and fenced. X5, X7, X8 and X9 are the studio's writers, whole commands, batches, parts and the job update rule. PA and X6 are a ledger pass in one ledger and over two ledgers, the second being the saga row.
- **Trace validation.** Every behaviour TLC finds for models A to D is replayed through the interpreter that Isabelle exports to Scala from the neutral IR in `spikes/multi-store-model/`, and each step's outcome and state must agree ("Trace validation" in the README).

### 5.2 What "modelled for consistency" means here

Each crossing between stores names one mechanism and the least guarantee it accepts, from a catalogue of six rows, and the compiler checks the declaration against the capability record of each store and of the transport (`spi/multi-store-architecture:docs/developer/sketches/multi-store-architecture.md` §4.2).

| Mechanism | Guarantee claimed |
|---|---|
| single-store transaction | atomic, isolated to the store's level |
| outbox | the change and its message commit together, applied at least once downstream |
| named saga | each step durable, with a compensation, a detector and a reaper |
| one serialised writer per key | every write of a key applied in one order, each at most once in effect |
| read as of a stated position, gated on the source's watermark | the evidence is what the source held at that position |
| read of the best known, with the read set recorded | the decision is defensible as of what was read, and an audit finds a superseded read |

Each row's guarantee is a property a model checks with a crash, a partition and a reader (MSA-I6). The results that bear on messaging (README, "What the results say") are listed below.

- The guard in each store with the offset stored as applied gives order, at most once in effect and eventual application, including a zombie consumer. Without the guard, at-most-once breaks as soon as a second writer acts.
- One writer applying to two stores gives no atomic visibility. A reader sees a torn state until replay.
- A relay that publishes receipts by one global commit position skips receipts and breaks order. A relay that tracks the next sequence of each stream keeps order and publishes some receipts twice after a restart, so the consumer has to be idempotent.
- Copying and then flipping authority loses writes. Fencing the old store first loses none.
- A rule decided from a read, as `jobUpdate` does, holds only as far as delivery keeps order. Putting the condition in the request's guard holds under any delivery.
- Over two ledgers, the saga keeps each claim in both or neither only when a refusal returns the revision it found and the start is recorded.

### 5.3 Implemented and planned

- **Implemented.** The models and their checks on the branch, the studio writer's fixes on running code, the multi-store plan's findings F1 to F19 of which the last are on that branch alone, the PostgreSQL test fixture, its item I13, the topology emitter spike MSA-I12 (`spi/multi-store-architecture:spikes/multi-store-emitted-topology/README.md`), the R2RML mapping spike, and the Isabelle model of the neutral IR (`spi/multi-store-architecture:spikes/multi-store-model/`).
- **Planned.** The unit's build, items U1 to U8 of the multi-store plan on that branch, a unit of several writes with its receipt first and a writer token raised when a writer starts (a mechanism proposed on that branch), sent by the studio's writer. Building the port, the IR or a relational realisation is the next plan's (`spi/multi-store-architecture:docs/developer/plans/multi-store-architecture.md`, "Outcome", "The unit's build").

### 5.4 What the planned generation would generate

| Generated | From | Record |
|---|---|---|
| SPARQL, SQL and possibly GQL for each logical operation | a neutral IR of guarded commands with one `exec`, defined in Isabelle | sketch §4.6. GQL kept open with no stated need |
| an in-memory realisation and oracle | the interpreter exported from Isabelle, used as generated with no hand edit | sketch §4.15, decision D8 |
| declarations a provisioner applies, never applied by the compiler | the configuration | decision D1. MSA-Q9 leans to the relational schema, the broker topology in the broker's own import format, and one neutral deployment descriptor naming units, stores and crossings (§4.10) |
| the studio's broker topology for Java, Python and C# | one declaration in logical terms, a hub, competing lanes, a failure sink, an ordered write stream, broadcasts and the units that publish and consume | MSA-I12. The emitted JSON is byte-identical to the hand copies |
| Isabelle records and the model checker's type declarations | the closed datatypes declared once in the literate source | sketch §4.6. Transitions stay hand-written in each, held together by trace validation |
| test cases | the write and run protocol models | DN-11, DN-12 |
| constants, types, codecs, validators and settings | the closed contract | DN-4a, DN-4b |

Nothing we read plans to generate message handlers, saga definitions or consumer code from the TLA+ models. The models are design-time evidence and the code that runs is hand-written around generated operations (`spi/multi-store-architecture:tools/models/multi-store-protocols/README.md`, first paragraph).

### 5.5 What a library would offer to be a good target for this approach

Each point is a **hypothesis** derived from 5.1 to 5.4, for a reviewer to test.

1. **Topology as data.** Exchanges, queues, streams, bindings, dead-letter targets and partition keys accepted from a declaration the emitter writes, with any declaration by convention switchable off, so the emitted descriptor stays the one source (D1, MSA-I12).
2. **Handlers as plain functions or classes registered explicitly.** A handler that is a function of a state and a command returning a plan or a refusal (DN-5a) maps to a TLA+ action and to a generated case. Discovery by reflection or assembly scanning hides the registration a generator would emit.
3. **A saga or process manager as an explicit state machine.** Named states, transitions and timeouts that can be written from or compared with a TLA+ spec (DN-5b, X6), whose persistence we place, and whose timeouts take time as an input (PRI-56).
4. **Consumption semantics a model can name.** Manual acknowledgement after the effect, an offset stored only after apply and by the application, redelivery visible to the handler, no hidden retries, so each model constant (`OffsetMode`, `Zombie`, `Retries`) has one switch in the library.
5. **Outbox and inbox that match the modelled atomicity.** The outbox row committed in the same store request as the state change, and a relay that publishes per stream in order. Inbox idempotency keyed by the command id and digest and recorded in the same request as the effect, as the studio's receipts are. A library outbox in a store of its own adds a dual write the catalogue forbids.
6. **A deterministic harness.** An in-memory transport, an injectable clock and id source, and control of interleavings, so a model's trace can drive the library in a test (DN-Q14, the trace validation of 5.1).
7. **Source-generator friendliness.** Registration, serialisers and routing expressible as code a Roslyn source generator or our emitter writes, without runtime code emission, which also serves trimming and ahead-of-time compilation if those are wanted.

## 6. Requirements a candidate must meet

Each line can be ticked. "Must" comes from a record, "should" from the maintainer's commission or from a hypothesis, marked as such.

**Transports**

1. Must speak RabbitMQ AMQP 0-9-1 with topic and direct exchanges, durable named queues, per-queue dead-letter exchanges, persistent and non-persistent messages, per-message `expiration`, arbitrary application headers, publisher confirms, manual ack and nack with a requeue choice, and per-channel prefetch (section 2).
2. Must consume a RabbitMQ super stream as a member of a single active consumer group with a given name, starting from an offset the application stores itself after a batch, with flow credit returned as messages are processed, and must publish to it over AMQP with a routing key the sender computes (`main:contracts/config-studio/README.md`, "Writes", `main:docs/developer/plans/dotnet-services.md` §7).
3. Must support request and reply through `amq.rabbitmq.reply-to` with `correlation_id`, including a reply to a command that travelled through a stream (same section).
4. Must declare server-named, exclusive, auto-deleted queues bound to a topic exchange, one per service instance, for broadcast events (`Relay.java`).
5. Must coexist with the broker's Web MQTT and HTTP authorisation backend on the same broker, without owning users, virtual hosts or `amq.topic` (section 2.1).
6. Should support Azure Service Bus, from the commission. No record states which Azure service or which of 2 to 4 must carry over (question 3).
7. Should support AWS messaging, from the commission, with the same caveat.

**Delivery and ordering**

8. Must allow at-least-once delivery with idempotence enforced by the store's guards and receipts, and must not claim a safety property from the transport, since a single active consumer is not a fence (MSA-I9, sketch §4.2).
9. Must give per-key order through a partition the application chooses, and should express ADR-A59's ordering classes `none`, `per-key` and `per-key, strict` as a declaration.
10. Must let redelivery be handled per message kind, including no retry at all, as runs require (ADR-A154 decision 7), a redelivered job marked failed and not rerun, and a malformed message rejected to the dead-letter exchange (ADR-A37).
11. Must let retry count, back-off and circuit breaking be deployment configuration (finding F17 of the multi-store plan, on its branch).
12. Should allow batched consumption, up to 64 commands applied in one store request, with one acknowledgement or offset per batch (TSD-44, "Writes").
13. Must let a long handler run while the connection keeps its heartbeat, and route long work to a queue of its own (`main:docs/architecture/configuration-studio.md`).

**Outbox, inbox, idempotency**

14. Must allow the outbox to be the authoritative store's own record written in the same request as the change, receipts and patch log in RDF or a table in SQL, with no outbox store of the library's own (sketch §4.9, ADR-A48 T2, PRI-52).
15. Must allow a relay that publishes per stream in sequence order and tolerates republication after a restart (model X3).
16. Must allow idempotency keyed by the sender's command id and a digest of the body, RDFC-1.0 canonical N-Quads for studio commands, recorded with the effect (ADR-A36, MSA-F3, and finding F16 of the multi-store plan on its branch). Any library inbox store must be declarable as coordination state that can be rebuilt (PRI-52).

**Sagas**

17. Must allow a named saga with an explicit compensation, a detector and a registered reaper, whose steps are content-addressed (ADR-A48 rules 1 to 3).
18. Must allow saga state to live in the authoritative store or be declared coordination, and a refusal to return the revision it found so the saga can go on (model X6).
19. Must take time as an input in any saga timeout or scheduled message, never reading a clock in a guard or an identity (PRI-56).

**Serialisation and contracts**

20. Must send and receive raw bodies of any media type, `text/plain`, `application/n-quads`, `application/trig`, JSON, with the content type set per message, and must not require a library envelope, a type-name header or a library-specific message id format (section 2.2).
21. Must allow the CloudEvents AMQP binding in binary mode with `cloudEvents:` headers (`main:platform/platform-outbox/README.md`).
22. Must allow wire types generated from `contracts/` to be used as they are, with validation at the boundary (PRI-53, ADR-A135, PRI-75).

**Interop**

23. Must interoperate on one broker with Java (`amqp-client`, `stream-client`) and Python (pika) components, and with Java components of the same role in one consumer group (DN-Q2, plan §3).

**Hosting and dependency injection**

24. Should be usable from one explicit composition root per process, with role profiles selecting what a process mounts (ADR-A50, Proposed), and should not require a particular application framework beyond what a terminal middleware host needs (ADR-A81's "a library, not a framework" for Java, by analogy, **hypothesis**).
25. Should read settings and secrets through a provider we supply, environment and files today, a `SecretProvider` seam planned (BL-01, BL-02, ADR-A71).
26. Should allow handlers registered explicitly, without assembly scanning or reflection, and concurrency per entity without locks held across an `await` (sketch §5.4, §5.7, **hypothesis** for the registration).

**Testing**

27. Must run without a broker in tests, with a recording or in-memory transport, an injectable clock and id source, and must refuse that profile in a deployment unless a setting names it (DN-Q14).
28. Should allow a model's trace or a generated case to drive the handlers deterministically, for permutation and repeat tests (PRI-58, DN-11, DN-12, **hypothesis** for trace driving).

**Observability**

29. Should propagate `correlation_id` and message ids and expose metrics. No record chooses a tracing standard (question 9).

**Build, licence and supply chain**

30. Should build under `net10.0` with `InvariantGlobalization`, `Deterministic`, warnings as errors and a committed lock file whose change fails a restore (ADR-A157 decision 4, `Directory.Build.props`).
31. Ahead-of-time compilation and trimming are not required by any record (question 10).
32. Must have a licence that permits use from MPL-2.0 code that LATTICE publishes, and should have a non-commercial licence available, from the commission. A licence that binds adopters who run LATTICE's .NET services commercially needs the maintainer's view (question 8).
33. Should have few transitive dependencies and a record of advisories, from the commission. LATTICE records pinning, lock files and digests and no vulnerability policy (section 3).

## 7. Open questions for the maintainer

1. Is the library for the studio's existing wire, mixed with Java and Python (DN-Q2), or only for new .NET-only services? Requirements 2, 3, 20 and 23 hold only in the first case.
2. Must the super stream, its single active consumer group and the application-computed partition stay, or may a .NET component use ADR-A59's PostgreSQL alternative or a library's own partitioning?
3. Which Azure service is meant, Service Bus or Event Hubs, and which AWS services? Which of the studio's RabbitMQ-specific features, super streams, single active consumer, direct reply-to and Web MQTT, must have an equivalent there?
4. May a library keep outbox, inbox or saga state in a store of its own, declared as coordination under PRI-52, or must all of it live in the authoritative store with the change?
5. Should ADR-A48, ADR-A59, ADR-A74 and ADR-A75, all Proposed, be settled before a library is chosen, since requirements 9, 14 and 17 rest on them?
6. Is the .NET host and dependency injection container part of DN-1's decision record, and is the platform's own container acceptable as the default?
7. Should the topology emitter of MSA-I12 emit C# registration and routing for the chosen library, beside the JSON and Java it emits?
8. What does "a non-commercial licence available" mean for adopters who run LATTICE's .NET services commercially, given LATTICE's code is MPL-2.0?
9. Is a tracing standard wanted across Java, Python and .NET components on the broker?
10. Is ahead-of-time compilation or trimming a goal for any .NET component?
11. Should LATTICE record a vulnerability and supply-chain policy for packages, since none exists?
12. C# or F#? DN-Q6 leans C#, and EV-2 includes an F# prototype target.

## 8. Branches read

| Branch | Ahead of `main` | What it adds that bears on the question |
|---|---|---|
| `main` | 0 | the studio topology and contracts, ADR-A30 to ADR-A157, the .NET sketch and plan, the .NET test kit, DN-0k and DN-0p |
| `spi/multi-store-architecture` | 175 | the TLA+ models and trace validation, the writer fixes through finding F19 of the multi-store plan, `bindsTo` and `deadLettersTo` in the topology, the MSA-I9 broker probes and the MSA-I12 emitter, the Isabelle IR model |
| `spi/worktree-s`, `spi/worktree-s2` | 69, 125 | earlier states of the same models and writer fixes, merged into `spi/multi-store-architecture` |
| `spi/sql-backend` | 3 | the first multi-store sketch and the property graph options note, superseded by the later branch |
| `claude/dotnet-engine-kit` | 0 | merged into `main`. dotNetRDF as a fourth conformance engine (ADR-A157) |
| `claude/dotnet-services-plan` | 218 | the .NET sketch and plan as merged into `main`, where the plan has since gained two lines. Its other commits are studio work |
| `claude/dn-0p-compilers-outside-checkout` | 0 | merged into `main`. The compilers run outside a checkout |
| `claude/literate-tools-for-projects` | 41 | documentation and the catalogue reader as a package. Nothing on messaging |
| `eligibility/conformance-corpus` | 16 | a Proposed decision record on Eligibility's conformance and its cases for Eligibility, and how the store SPI would send long exception lists. Nothing on messaging |
| `tutorial/studio-guide` | 2 | two technical debt rows. Nothing on messaging |
| `realign/config-authoring-studio` | 167, 399 behind | an older state of the studio's events over Web MQTT that `main` now holds |
| `config_studio_GD` | 0 | merged |
| `persistence-mbt` | 1, 897 behind | a sketch of a model-based testing library for persistence configurations, test time only. Nothing on messaging |
| `fm/ledger-proofs-on-the-target-kernel` | 11 | ledger proofs. Nothing on messaging |
| `fm/ledger-proofs-second-widening`, `ledger/lg-22-cloud-run`, `ledger/lg-19-cloud-run` | 0 | merged |
| `docs/placement-vehicles-structure` | 155 | carries the multi-store models and MSA-F4's topology form through merges. Nothing further on messaging |
| `claude/modest-ramanujan-cgvs0p` | 224 | studio visual authoring work, a run worker in the browser topology, with the older topology form |

The other remote branches change no file under `platform/`, `workers/`, `contracts/`, `deployment/` or `tools/models/` relative to `main`, apart from two files under `contracts/v-rig/` on `claude/adoring-torvalds-ce7ffe`, which bear on nothing here.

## 9. Where the knowledge index answered weakly

We asked the index first. It answered weakly, below a score of 0.74, for messaging between components, outbox, saga and idempotent consumer, dependency injection and composition root, supply-chain and dependency policy, licence compatibility of a third-party package, CloudEvents envelopes, and the studio's topology. ADR-A48's catalogue and ADR-A59's ordering classes answer the outbox, saga and ordering questions and did not appear in the top answers, the write command's headers have no register entry, and no entry holds a dependency or vulnerability policy.
