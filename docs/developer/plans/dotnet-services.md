<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Plan: .NET versions of the Java services, held to one kit of cases

**Unit ID:** `dotnet-services`
**Prefix:** DN
**Unit type:** multi-slice unit in phases, validation gate per slice, a milestone at the end of phases 4, 5 and 6
**Status:** proposed 2026-12-02, for the maintainer's review. No slice is briefed, and DN-Q1 to DN-Q11 are open.
**Sketch:** [dotnet-services.md](../sketches/dotnet-services.md)
**Status record:** [dotnet-services.md](../status/dotnet-services.md)
**Builds on:** the [Configuration Studio](../../architecture/configuration-studio.md) ([ADR-A136](../../architecture/decisions/ADR-A136-configuration-studio.md), [ADR-A149](../../architecture/decisions/ADR-A149-publication-from-the-studio.md)) and its [contract](../../../contracts/config-studio/README.md), the standalone minting libraries ([ADR-A84](../../architecture/decisions/ADR-A84-standalone-minting-libraries.md)), the persistence caller library ([ADR-A132](../../architecture/decisions/ADR-A132-persistence-caller-library.md)), contract-first wire types ([ADR-A135](../../architecture/decisions/ADR-A135-contract-first-wire-types.md), Proposed), the transform backends ([ADR-A148](../../architecture/decisions/ADR-A148-mork-transform-backends.md)), and the testing decision ([ADR-A150](../../architecture/decisions/ADR-A150-performance-integration-and-load-testing.md))
**Depends on:** `studio-visual-authoring` merged for phases 3 to 5, since it changes the modules they port. The [evaluator implementation plan](evaluator-implementation.md)'s EV-3 for DN-17 alone. Nothing for phases 0 to 2.

## 1. Goal and acceptance

Every Java component LATTICE ships as a service or a library has a .NET version that passes the same cases, the two can be mixed in one deployment, and a change to a paired component cannot leave one side behind without a check saying so. As little as possible is written twice: the cases once, the declarative layer generated, and what can be stated as data stated as data.

Accepted when the studio's kit passes on a topology of .NET components alone and on every mixed topology the harness declares, the two caller libraries pass their vectors on .NET, and `mise run check:parity` reports no pair out of step.

Not in scope: the Python workers and tools, the browser applications, the test kits (`sparql-testkit`, `reasoning-testkit`), the benchmarks and spikes, and the evaluator's core, which the evaluator implementation plan owns. Publishing packages waits on the release policy (DN-Q11).

## 2. What the plan rests on

The sketch holds the inventory, the measurements and the options. Three of its findings shape the plan.

1. **Generation of types and constants saves little by lines**, at most about 14% of the studio's Java, and it protects the lines where the two sides must agree on the wire. It is worth doing for the second reason.
2. **The tests are the larger half.** The service's tests are 6,881 lines against 5,068 of service. Written once as cases, they are the definition of parity and the largest saving in every later change.
3. **Three engines have no free .NET equal that we know of**: XSLT 3.0, JOLT and RELAX NG. Whether "all" is reachable natively is decided by probes before anything is ported.

Every claim about a .NET library in the sketch is unverified. Phase 0 exists to verify them, and its findings can reorder or remove later slices.

## 3. The shape of the result

```mermaid
flowchart TB
  subgraph SRC["One source each"]
    CON["contracts: schemas, vocabulary, topology, settings"]
    KIT["the kit: HTTP cases, write cases, run cases, vectors"]
    OPS["generated persistence operations"]
    MOD["protocol models"]
  end
  subgraph GEN["Derived, with a check that it regenerates unchanged"]
    JT["Java types and constants"]
    NT["C# types and constants"]
  end
  subgraph IMP["Written once a platform"]
    JS["Java shells and logic"]
    NS[".NET shells and logic"]
  end
  CON --> JT
  CON --> NT
  JT --> JS
  NT --> NS
  OPS --> JS
  OPS --> NS
  MOD --> KIT
  KIT --> GATE["the parity gate: every declared topology, Java, .NET and mixed"]
  JS --> GATE
  NS --> GATE
```

A topology of the harness names, for each component, which implementation runs it. The gate runs the kit on each.

| Topology | Service | Writer | Run worker | Proves |
|---|---|---|---|---|
| `java` | Java | Java | Java | the kit itself, on the reference |
| `writer-dotnet` | Java | .NET | Java | the write contract, the partition routing and the codec, both ways |
| `service-dotnet` | .NET | Java | Java | the HTTP contract, the relay and the publishing side of the writes |
| `mixed-writers` | Java | one of each | Java | two writers of different implementations sharing the partitions |
| `dotnet` | .NET | .NET | .NET, or Java if DN-Q4 falls back | the goal |

## 4. Phases and slices

Estimates are in tokens, for agent work, excluding review. A slice that names two modules follows the lifecycle's sizing rule, and one that grows past it is split when it is briefed.

### Phase 0. Decide and probe

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-0 | probes of each .NET equivalent of the sketch's section 4, each a small program under `spikes/dotnet-probes` with its result recorded: dotNetRDF parsing and writing Turtle, N-Quads and RDF/XML with a DTD refused, a parameterised update equal in effect to one `Writer` builds, the generated persistence operations run on it, the stream client's super stream, single active consumer and partition for a routing key against the Java client's, Saxon-HE and JOLT under IKVM on `mork-transforms`' fixtures, a RELAX NG validator, SHACL with SPARQL constraints. A finding for each in the triple-store record or the status record, and the sketch's table rewritten from what was run | `spikes` | every probe runs from one task and prints a verdict. No verdict comes from documentation alone | DN-Q1 answered | 400k |
| DN-1 | a decision record, Proposed: where .NET code lives and how it is named (DN-Q6), the SDK pinned in `mise.toml`, what parity means and which implementation is the reference (DN-Q2, DN-Q3), how the engine gaps are closed in the light of DN-0 (DN-Q4, DN-Q5). The repository catalogue's rows, the tasks `bootstrap:dotnet` and `check:dotnet`, and an empty solution that builds | `platform`, the catalogue | L0 build smoke through mise on Linux, macOS and Windows. The decision passes `check:published-decisions` | DN-0, DN-Q2 to DN-Q6 | 150k |

### Phase 1. The kit of cases, on Java alone

Nothing in this phase needs .NET. It is worth having if .NET is never built.

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-2a | the harness names an implementation for each component of a topology, with Java the default, and starts it by a command the implementation declares | `tools/testing/studio_harness`, `test/studio-integration` | every existing topology passes unchanged. A topology that names an implementation with no command is refused | DN-Q2 | 200k |
| DN-2b | the service's API cases as data: a case format (a request, the response and the store state it must give, as files under `contracts/config-studio/cases`), a runner over a base URL, and the service's JUnit cases moved to it, a test file at a time, each JUnit file kept until its cases pass in both forms | `contracts/config-studio`, `platform/config-studio-service` | the runner passes on the Java service. A seeded fault in the service fails a named case. Coverage of the service by the kit is measured and reported against the JUnit suite's | DN-2a, DN-Q7 | 800k |
| DN-2c | write cases (a command as AMQP headers and N-Quads, its reply, its receipt and the graphs after it) and run cases (a run message, its frames in order), with runners over the broker | `contracts/config-studio`, the harness | the runners pass on the Java writer and run worker. A seeded fault in `Writer` and one in `RunFrames` each fail a named case | DN-2a | 400k |
| DN-3 | the parity manifest, one row a pair with the kit version each side passes, the rule of DN-Q10 as a standard, and `mise run check:parity`, which fails when a paired module changes on one side with no change or lag row on the other | `tools`, the registers | the check fails on a seeded one-sided change and passes with a lag row. It reports nothing while no pair exists | DN-Q10 | 150k |

### Phase 2. The caller libraries

The smallest pairs, with vectors already in `contracts/`. They prove the toolchain, the layout and the gate before a service is touched. DN-4 is the consumer distribution plan's CD-9 for .NET.

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-4 | `packages/minting/dotnet`, no runtime dependency, with the Unicode tables written by the existing generator as a third output | `packages/minting` | every vector file under `packages/minting/testdata` and `contracts/identity` passes. The generator's `--check` covers the C# tables | DN-1 | 150k |
| DN-5 | `packages/persistence/dotnet`, on dotNetRDF or on terms of its own as DN-0 finds | `packages/persistence` | every vector under `contracts/persistence` passes. A payload with a blank node is refused, as the Java library refuses it | DN-1, DN-0 | 250k |

### Phase 3. Generate the declarative layer

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-6a | a generator with a Java and a C# back end for the studio's vocabulary terms and graph IRIs (from `studio-vocabulary.ttl`) and its AMQP topology (from `amqp-topology.json`), and the generated Java in place of the hand-written `Cst`, `Graphs` and `Topology` constants where DN-Q8 says so | `tools`, `platform/config-studio-core` | a check that both outputs regenerate unchanged. The Java suites pass on the generated constants | DN-1, DN-Q8, `studio-visual-authoring` merged | 250k |
| DN-6b | wire types and their codecs generated from the schemas for the messages the studio exchanges, as ADR-A135's answered questions say, and each component's settings from one declared table that also writes the README's table | `tools`, `contracts/config-studio` | the generated types round-trip every example the schemas carry. A hand-written duplicate of a generated type fails a check (PRI-53) | DN-6a, ADR-A135 accepted | 350k |

### Phase 4. The store writer, first of the processes

The writer is the smallest process, 677 lines, and it carries the hardest requirement, the same writes from two implementations.

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-7a | the core's store, model, commands and codec in .NET, on the generated layer | `platform/dotnet` core | the write cases' codec half passes. A command encoded by Java decodes in .NET to the same command, and the reverse | DN-5, DN-6b | 350k |
| DN-7b | `Writer` in .NET: the check of a batch, one request a batch, receipts, a command answered from its receipt | `platform/dotnet` core | every write case of DN-2c passes on a .NET `Writer` in process | DN-7a, DN-2c | 500k |
| DN-8 | the writer process: the super stream consumer, the batch loop, the replies, the offsets, the sweeper and the migration command | `platform/dotnet` writer | **Milestone M1.** The kit passes on `writer-dotnet` and `mixed-writers` | DN-7b, DN-2a | 250k |

### Phase 5. The service

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-9a | the HTTP server, content negotiation, the limits and refusals of STD-298, and both authenticators | `platform/dotnet` service | the API cases for refusals and authentication pass | DN-7a, DN-2b | 250k |
| DN-9b | the API's routes over the store and the writes | `platform/dotnet` service | every API case of DN-2b passes | DN-9a | 700k |
| DN-9c | the MCP endpoint | `platform/dotnet` service | the MCP cases pass, and the MCP tools list equals the Java service's | DN-9b | 300k |
| DN-9d | the job bus, the notifier, the run registry and the relay of frames to a tab | `platform/dotnet` service | **Milestone M2.** The kit, with the run protocol's failure cases, passes on `service-dotnet` | DN-9b, DN-2c | 400k |

### Phase 6. The run worker, the transforms and authoring

Shaped by DN-Q4 and DN-Q5. If the engines fall back to the JVM, DN-10 and DN-11 shrink to the parts that have an engine, and the plan says so in its status record.

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-10 | `mork-transforms` in .NET, a library and a command line on the engines DN-1 chose, with the same caches | `platform/dotnet` transforms | `check:mork-transforms`' fixtures give byte-equal output from both command lines | DN-1 | 200k |
| DN-11 | the run worker: its three queues, transforms, sample runs, and the persistence and surface steps on the engine DN-Q5 chose | `platform/dotnet` run worker | **Milestone M3.** The kit passes on `dotnet` | DN-10, DN-9d | 550k |
| DN-12 | the authoring library: detection, markup and conversion | `platform/dotnet` authoring | the Java module's fixtures give the same documents | DN-10 | 200k |

### Phase 7. The platform skeleton libraries

Last, since they are small and their design is still Proposed (ADR-A81).

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-13 | the outbox, the dataset SPI with its Fuseki adapter, and the graph access policy | `platform/dotnet` | each Java test's case passes as a case both run | DN-1, DN-Q1 | 150k |
| DN-14 | release integration and the surface workflow, over the same commands and the same migration files | `platform/dotnet` | the same | DN-13 | 250k |

### Phase 8. Models, a kernel assessment and the closing documents

| Slice | Delivers | Modules | Validation | Depends on | Estimate |
|---|---|---|---|---|---|
| DN-15 | a model of the write protocol (commands, guards, receipts, a retry, two writers on one partition after a rebalance) that generates write cases into the kit | `tools`, `contracts/config-studio` | the generated cases pass on Java. A seeded fault that no hand-written case catches is caught by a generated one, or the slice reports that none was found | DN-2c, DN-Q9 | 400k |
| DN-16 | the same for the run protocol: frames, deadlines, a relay that stops, a worker that dies | `tools`, `contracts/config-studio` | the same, against `test_runs.py`'s failure cases | DN-15 | 400k |
| DN-17 | an assessment, no code: the write kernel (the codec, the batch check, `Parts`, skolemisation) as a candidate for a generated core, scored on the measures EV-2 agrees, and handed to the evaluator plan | none | the maintainer reads it with EV-3's decision | EV-3, DN-Q9 | 150k |
| DN-18 | Compose images and `studio:up` for the .NET components, the READMEs, the developer guide, getting started, the architecture document's section on two implementations, and the release note | `deployment`, the documents | a new developer starts the `dotnet` topology from the guide alone | DN-11 | 250k |

The total is about 8.4 million tokens: 0.55 for phase 0, 1.55 for the kit, 0.4 for the caller libraries, 0.6 for generation, 3.7 for the three processes and their libraries, 0.4 for the skeleton, and 1.2 for the models, the assessment and the documents.

```mermaid
flowchart LR
  Q["DN-Q1 to DN-Q11"] --> D0["DN-0 probes"]
  D0 --> D1["DN-1 decision, toolchain"]
  Q --> D2a["DN-2a harness"]
  D2a --> D2b["DN-2b API cases"]
  D2a --> D2c["DN-2c write and run cases"]
  Q --> D3["DN-3 parity check"]
  D1 --> D4["DN-4 minting"]
  D1 --> D5["DN-5 persistence caller"]
  SVA["studio-visual-authoring merged"] --> D6a["DN-6a constants"]
  D1 --> D6a
  D6a --> D6b["DN-6b wire types"]
  A135["ADR-A135 accepted"] --> D6b
  D5 --> D7a["DN-7a core"]
  D6b --> D7a
  D7a --> D7b["DN-7b Writer"]
  D2c --> D7b
  D7b --> D8["DN-8 writer process, M1"]
  D7a --> D9a["DN-9a HTTP and auth"]
  D2b --> D9a
  D9a --> D9b["DN-9b API"]
  D9b --> D9c["DN-9c MCP"]
  D9b --> D9d["DN-9d runs and relay, M2"]
  D1 --> D10["DN-10 transforms"]
  D10 --> D11["DN-11 run worker, M3"]
  D9d --> D11
  D10 --> D12["DN-12 authoring"]
  D1 --> D13["DN-13 outbox, SPI, policy"]
  D13 --> D14["DN-14 release, surface workflow"]
  D2c --> D15["DN-15 write model"]
  D15 --> D16["DN-16 run model"]
  EV3["EV-3 decided"] --> D17["DN-17 kernel assessment"]
  D11 --> D18["DN-18 documents and Compose"]
```

## 5. How the unit runs

- **Phase 1 first, on its own merits.** The harness's implementation switch and the cases are useful to the Java studio alone, and they can run beside `studio-visual-authoring` if its maintainer agrees to DN-2b touching the service's tests. If not, DN-2b waits for its merge with phases 3 to 5.
- **A module is ported from a merged state**, never from a branch in flight, and the slice names the commit it read.
- **Cases before code.** A slice that ports a component begins by running the kit against the Java component and recording what passes, then writes .NET until the same cases pass. A behaviour found in Java with no case gets a case first, in the same slice.
- **The rule after a pair exists** (DN-Q10). A slice that changes a paired module changes both sides, or adds a lag row to the parity manifest with its reason, and `check:parity` holds it.
- **One developer at a time on a pair.** The port of a module is mechanical once its cases exist, and suits a delegated developer with the design overseen, as `studio-visual-authoring` runs.
- **Platforms.** Every slice's command runs through mise on Linux, macOS and Windows. The Windows skill's lessons on paths and quoting apply to the .NET tasks as to the others.

## 6. Decisions this unit will propose

| Decision | Slice | Why a decision |
|---|---|---|
| where .NET code lives, its naming and its SDK | DN-1 | it adds a kind of directory and a toolchain (ADR-A29, ADR-A77) |
| what parity is, the reference implementation, and mixing | DN-1 | a rule every later slice obeys |
| how the engine gaps are closed, and the simulators' engine | DN-1 | a dependency or a deployment constraint, and a licence question for an IKVM build |
| the case formats as part of the studio's contract | DN-2b, DN-2c | a contract artefact adopters can run |
| generated wire types, answering ADR-A135's open questions for two languages | DN-6b | ADR-A135 is Proposed and TD-86 is open |
| the pair rule as a standard with its check | DN-3 | a standard needs a check (the design skill's standards for structure) |

None is drafted here. Each waits on the questions of the sketch's section 7.

## 7. Risks, and what would change the plan

| Risk | Sign | What the plan does |
|---|---|---|
| an engine gap stays open | DN-0's IKVM probes fail `mork-transforms`' fixtures | DN-Q4's fallback: the run worker and the authoring conversion stay JVM processes in a .NET deployment, phase 6 shrinks, and acceptance is restated with the maintainer |
| the stream clients route a key to different partitions | DN-0's routing probe differs | mixed writers are impossible as they stand. The contract states the partition function and both sides implement it, or DN-Q2 is answered (b) |
| dotNetRDF differs from Jena where the service relies on Jena | DN-0's parsing and update probes differ | the difference becomes a finding and a case. Where it cannot be worked around, the operation moves to a generated operation run by the store (the sketch's G2) |
| the kit is trusted and thin | DN-2b's measured coverage is well below the JUnit suite's | no .NET service slice starts until the coverage is agreed |
| the target moves under the port | a ported module changes on `main` during its slice | the slice rebases its cases first, and the parity check names what changed |
| the cost of change does not fall | after M1, a change to the writer takes more than about 1.5 times what it took in Java alone | the maintainer reviews the unit at M1 before phase 5 starts |

## 8. Questions

DN-Q1 to DN-Q11 are in the [sketch](../sketches/dotnet-services.md), section 7, each with its options and a leaning. All are open. DN-Q1, DN-Q2, DN-Q7 and DN-Q10 are needed before phase 1, and DN-Q3 to DN-Q6 before DN-1.
