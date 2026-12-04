<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Plan: .NET versions of the Java services, held to a closed contract and one kit of cases

**Unit ID:** `dotnet-services`
**Prefix:** DN
**Unit type:** multi-slice unit in phases, validation gate per slice, a milestone at the end of phases 6, 7 and 8
**Status:** proposed 2026-12-02, for the maintainer's review, revised the same day after every Java file in scope was read in full, and again on the maintainer's corrections about the engines. No slice is briefed, and DN-Q1 to DN-Q16 are open.
**Sketch:** [dotnet-services.md](../sketches/dotnet-services.md)
**Status record:** [dotnet-services.md](../status/dotnet-services.md)
**Builds on:** the [Configuration Studio](../../architecture/configuration-studio.md) ([ADR-A136](../../architecture/decisions/ADR-A136-configuration-studio.md), [ADR-A149](../../architecture/decisions/ADR-A149-publication-from-the-studio.md), [ADR-A154](../../architecture/decisions/ADR-A154-runs-in-the-configuration-studio.md)) and its [contract](../../../contracts/config-studio/README.md), the standalone minting libraries ([ADR-A84](../../architecture/decisions/ADR-A84-standalone-minting-libraries.md)), the persistence caller library ([ADR-A132](../../architecture/decisions/ADR-A132-persistence-caller-library.md)), contract-first wire types ([ADR-A135](../../architecture/decisions/ADR-A135-contract-first-wire-types.md), Proposed), the transform backends ([ADR-A148](../../architecture/decisions/ADR-A148-mork-transform-backends.md)), and the testing decision ([ADR-A150](../../architecture/decisions/ADR-A150-performance-integration-and-load-testing.md))
**Depends on:** `studio-visual-authoring` merged, for every slice that edits a studio module, which is phases 1, 3, 4, 6, 7 and 8. The [multi-store architecture](multi-store-architecture.md) unit's topology emitter (MSA-I12) for DN-4a. The [evaluator implementation plan](evaluator-implementation.md)'s EV-2 or EV-3 for DN-13 alone. Nothing for DN-0, DN-1, DN-3a and DN-3b.

## 1. Goal and acceptance

The studio's service, store writer and run worker, their libraries and the two caller libraries have .NET versions that pass the same cases as the Java ones and can be mixed with them in one deployment, and a change to a paired component cannot leave one side behind without a check saying so. As little as possible is written twice: the contract states what the wire is, the cases are written once, the declarative layer is generated for every language that holds a copy, and pure logic is made explicit before it is ported.

The run worker is in the goal on three conditions the first slice settles by a spike: Saxonica's .NET edition of Saxon-HE and a .NET port of JOLT give our fixtures' output, and a simulation runs on Jena through a server or on dotNetRDF's own engine, with the display naming which (DN-Q4, DN-Q5). Where a condition fails, the JVM run worker stays for that part and the plan says so.

Accepted when the kit passes on the Java topology, on a topology of .NET components, and on each mixed topology the harness declares, the caller libraries pass their vectors on .NET, and `mise run check:parity` reports no pair out of step.

Not in scope: the Python workers and tools, the browser applications, the test kits, the benchmarks and spikes, the evaluator's core, the writer's one-off migration, the deprecated reply route of the run worker, and the five platform libraries nothing runs until something does (DN-Q1).

## 2. What the plan rests on

The sketch holds the reading. Six of its findings shape the plan.

1. **The contract leaves much of the wire to the Java source**: the write command has no schema, and limits, rules, tables, refusals, name forms and sort orders are stated only in code. A port is not safe until they are in files.
2. **The studio is already written in three languages**, with the topology, the frame rules and the part rules each copied by hand, and the one pair held to vectors has drifted where the vectors do not reach.
3. **The tests move by seam, not as one suite.** Of the service's 262 tests, 55 are plain HTTP cases, 130 need a runner with hooks, 30 are writer cases and 47 stay per implementation.
4. **About 5,000 lines are pure logic**, of which the caller libraries are 2,800, and `Writer`'s handlers and the run registry's state machine are implicit today.
5. **Each engine has a .NET candidate and none is proven on our fixtures**: SaxonCS-HE for XSLT 3.0, Jolt.Net for JOLT, and Jena through a server or dotNetRDF's own engine for the simulators. Saxon runs inside the service as well as the run worker.
6. **Strictly declarative code is about a tenth**, so generation is for agreement on the wire and not for saving lines.

## 3. The shape of the result

```mermaid
flowchart TB
  subgraph SRC["One source each"]
    CON["the closed contract: schemas, tables, forms, limits"]
    KIT["the kit: vectors, write cases, HTTP cases, run cases"]
    OPS["generated persistence operations"]
    MOD["protocol models"]
  end
  subgraph GEN["Derived, with a check that it regenerates unchanged"]
    JT["Java"]
    PT["Python"]
    NT["C#"]
  end
  subgraph IMP["Written once a platform"]
    JS["Java service, writer, run worker"]
    NS[".NET service, writer"]
  end
  CON --> JT
  CON --> PT
  CON --> NT
  JT --> JS
  NT --> NS
  OPS --> JS
  OPS --> NS
  MOD --> KIT
  CON --> KIT
  KIT --> GATE["the parity gate: Java, .NET and mixed topologies"]
  JS --> GATE
  NS --> GATE
```

| Topology | Service | Writer | Run worker | Proves |
|---|---|---|---|---|
| `java` | Java | Java | Java | the kit itself, on the reference |
| `writer-dotnet` | Java | .NET | Java | the write contract and the consumer's offsets |
| `service-dotnet` | .NET | Java | Java | the HTTP contract, the relay and the publishing side of the writes |
| `mixed-writers` | Java | one of each | Java | two writers of different implementations on one super stream, and one name for a blank node |
| `run-worker-dotnet` | Java | Java | .NET | the run contract, and the same frames from both run workers |
| `dotnet` | .NET | .NET | .NET | the goal |

## 4. Phases and slices

Estimates are in tokens, for agent work, excluding review. They are judgements from the size and kind of the code read, not measurements, and each is revised when its slice is briefed. Phases 0 to 4 need no .NET service and are worth having if none is ever built.

### Phase 0. Probe and decide

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-0 | probes, each a small program under `spikes/dotnet-probes` that prints a verdict, of what the sketch's section 4 and 5.7 leave unverified. dotNetRDF: strict parsing of Turtle, TriG, N-Quads, N-Triples and RDF/XML against a corpus Jena accepts and refuses, a `$name` binder that passes the Java suite's injection case, the generated operations run as emitted text, JSON-LD 1.1 to RDF, SHACL with SPARQL constraints. The stream client: resuming from a stored offset when a partition becomes active, the single active consumer group shared with a Java consumer, credit returned as messages are processed. The AMQP client: publisher confirms and direct reply-to. `string.Normalize` against the pinned Unicode 16.0.0 tables on Linux, macOS and Windows. **The engine spike**: SaxonCS-HE and Jolt.Net on the fixtures of `mork-transforms` and of the policies example, for byte-equal output against Saxon-HE 12.5 and JOLT 0.1.8, with their licences and target frameworks recorded, and the simulators' fixtures run on Jena through `FusekiConnector` and on dotNetRDF's in-memory engine, reporting for each the parts that equal the Java worker's, the time a step takes and what differs, with `NOW()` rewritten in a parsed update and printed back. The eight JWT algorithms. A raw request target and our own 413 on Kestrel | every verdict comes from a run. The sketch's section 4 is rewritten from them, and DN-Q4 and DN-Q5 are put to the maintainer with the figures | DN-Q1 | 600k |
| DN-0k | a decision record, Proposed, for a .NET SDK used by tests alone and a test-only engine kit. Once accepted, the kit beside `platform/sparql-testkit` speaking its protocol, `tools/testing/dotnetrdf` with the methods of `tools/testing/jena`, dotNetRDF added to each conformance task and to the benchmarks that take an engine list, and each divergence recorded as a store finding with the engine's expected result | the kit's own tests, and `mise run check:conformance` with dotNetRDF in every engine list, each divergence an expectation with a finding and never a skip | the decision accepted | 250k |
| DN-0p | the design-time compilers usable by a project that is not LATTICE, as section 7 of the [architecture description sketch](../sketches/architecture-description-on-the-substrate.md) asks. A list of the compilers such a project needs, the persistence compiler first, each with what it assumes of a LATTICE checkout. A test that installs each from the tree at a tag into a clean environment, with the packages it depends on, and compiles a small configuration held outside the repository's roots. Each assumption the test meets is removed or recorded as a finding. No compiler's generated output changes | the test passes for the persistence compiler from a folder with no LATTICE checkout above it, and the slice reports each other compiler as passing or as blocked by a named assumption | `spi/multi-store-architecture` merged, where a fix touches the persistence compiler's source | 150k |
| DN-1 | a decision record, Proposed: where .NET code lives and its naming (DN-Q6), the SDK pinned in `mise.toml`, the level of "all" (DN-Q4), the reference and the ledger of accidents (DN-Q3), mixing (DN-Q2). The repository catalogue's rows, `bootstrap:dotnet` and `check:dotnet`, an empty solution that builds, and analyzers as checks for the traps of the sketch's section 5.7: a comparison with no stated comparer, a culture-sensitive call, an unanchored match where a whole-string one is meant | L0 build smoke through mise on Linux, macOS and Windows. A seeded trap of each kind fails `check:dotnet` | DN-0, DN-Q2 to DN-Q6 | 200k |

### Phase 1. Close the contract, on Java alone

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-2a | the write wire as files: a schema for a command's headers by command type, with the overloaded fields named, and for a reply's. The limits, the access matrix, the ordered part rules, the predicates a worker may change, the namespace allow-lists, the long job kinds, and the IRI schemes that have no source today, as tables under `contracts/config-studio`. The Java held to each by a test that reads the file | a seeded change to a table fails a Java test, and a seeded change to the Java fails the same test | DN-Q7, `studio-visual-authoring` merged | 350k |
| DN-2b | the HTTP wire as files: an OpenAPI document for the studio's 46 routes, as a contract and a source of cases and not as a server stub, the table of job kinds and targets and of run kinds, the MCP tool catalogue as one document, and a table of refusals, each a route, a fault and a status, with the text left free. The routes and session keys the contract's table lacks today are added to it | the document validates. A test lists the routes `StudioApi` serves and fails on one the document lacks | DN-2a | 400k |
| DN-2c | stated forms: a skolem name (DN-Q12), a timestamp's lexical form, the datatype of each number the store records, and the three string orders, each named where it is used. The accidents the reading found are classed with the maintainer and the agreed ones fixed in Java | each form has vectors. A blank node named by the Java equals the vector | DN-Q3, DN-Q12 | 250k |

### Phase 2. The kit, seam by seam

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-3a | the harness names an implementation for each component of a topology and starts it by a command the implementation declares, with Java the default. The test profile of DN-Q14 as a stated part of the contract: a fixed clock, a counted id source and a recording bus, refused unless a setting names it | every existing topology passes unchanged. A component started without the setting refuses the profile's calls | DN-Q2, DN-Q14 | 300k |
| DN-3b | vectors for what the caller libraries' vectors do not reach: recipe refusals, the JSON reader's restrictions, slot escaping, the state digest, `compose`, graph naming with non-ASCII, profile reading. Minting's bulk vectors and the persistence profiles the Java tests read from the Python test folder move under `contracts/`. The four differences between Python and Java are settled | Python and Java pass the new vectors, or a difference is recorded as an accident and fixed | none | 300k |
| DN-3c | write cases at the writer's seam: a command as headers and N-Quads, its reply, its receipt and the graphs after it, from the service's 30 writer tests, core's operations test, and new cases for the batch of 64, a redelivery answered from its receipt, and offsets after a restart | the runner passes on the Java writer. A seeded fault in `Writer` fails a named case | DN-2a, DN-3a | 350k |
| DN-3d | HTTP cases: the 55 that need no hook, on a service started on a store with no broker, then the 130 that need the profile, a worker stand-in or a read of the store. Each JUnit test is kept until its case passes in both forms, and the 47 helper units stay | the runner passes on the Java service over a socket. The PATCH finding of the sketch's section 8 is confirmed or refuted by a case. Coverage by the kit is reported against the JUnit suite's | DN-2b, DN-3a | 700k |
| DN-3e | run cases: a run message and its frames in order, from 55 to 60 of the run worker's tests, with the policy of DN-Q15 for text that is an engine's | the runner passes on the Java run worker and on the Python worker for the kinds it takes | DN-3a, DN-Q15 | 400k |
| DN-3f | the parity manifest, one row a pair with the kit version each side passes, the rule of DN-Q10 as a standard, and `mise run check:parity` | the check fails on a seeded one-sided change and passes with a lag row | DN-Q10 | 150k |

### Phase 3. Generate the declarative layer

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-4a | constants and tables generated for Java, for Python where it holds a copy, and for C#: the vocabulary's terms in place of `Cst`'s 124 constants, the graph prefixes from the persistence profile, the limits and tables of DN-2a and DN-2b, and the topology through the multi-store unit's emitter, in place of the three hand copies | a check that every output regenerates unchanged. The Java and Python suites pass on the generated code | DN-2a, DN-2b, DN-Q8, MSA-I12's emitter | 300k |
| DN-4b | the frame type and its validator generated from `run-frame.schema.json`, in place of the hand-written rules in `RunFrames`, `RunRegistry` and the Python worker. The command codec from DN-2a's schema. Each component's settings from one declared table that also writes its README's table. ADR-A135's open questions answered for three languages | the generated types round-trip the schemas' examples. A hand-written duplicate of a generated type fails a check (PRI-53) | DN-4a, ADR-A135 accepted | 350k |

### Phase 4. Make the kernels explicit, in Java

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-5a | `Writer`'s 15 handlers as functions of a state and a command that return a plan or a refusal, with the reads they need stated, and the shell that fetches, sends and re-reads receipts kept apart | every write case of DN-3c passes unchanged. The handlers are tested with no store | DN-3c | 500k |
| DN-5b | the run registry as a named state machine with its transitions and its eleven invariants written down, one mailbox a run in place of nested locks held across a publish | the run cases and the registry's race tests pass unchanged | DN-3e | 250k |

### Phase 5. The caller libraries in .NET

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-6 | `packages/minting/dotnet`, with no runtime dependency, the Unicode tables as a third target of the existing generator, the JSON reader's restrictions rebuilt, and normalisation as DN-Q13 decides | every vector, the old and DN-3b's, passes on Linux, macOS and Windows | DN-1, DN-3b, DN-Q13 | 300k |
| DN-7 | `packages/persistence/dotnet`, its 37 public types, with or without an RDF library as DN-Q16 decides | every vector passes. The round trips the Java tests make on ARQ run on a store | DN-1, DN-3b, DN-Q16 | 500k |

### Phase 6. The core and the store writer in .NET

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-8a | the store over a SPARQL endpoint, the model, the commands and the generated codec, the CloudEvent publisher, the typed binder for generated operations | a command encoded by Java decodes in .NET to the same command, and the reverse. The operations cases pass | DN-7, DN-4b | 400k |
| DN-8b | `Writer` on DN-5a's shape: the handlers, the plan as emitted update text, receipts, promotions' fan-out from the loaded manifest | every write case passes on a .NET `Writer` | DN-8a, DN-5a | 600k |
| DN-8c | the writer process: the super stream consumer, the batch loop, replies, offsets and the sweeper | **Milestone M1.** The kit passes on `writer-dotnet` and `mixed-writers` | DN-8b, DN-3a, DN-2c | 300k |

### Phase 7. The service in .NET

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-9a | the HTTP adapter as one terminal middleware, the static files, both authenticators, and the broker's authorisation backend | the cases for refusals, sign-in and the broker checks pass | DN-8a, DN-3d | 350k |
| DN-9b | the API's routes | every HTTP case of DN-3d passes | DN-9a | 700k |
| DN-9c | the MCP endpoint, from the generated catalogue | the MCP cases pass | DN-9b | 300k |
| DN-9d | the job bus, the notifier, the run registry on DN-5b's shape, and the relay | the run protocol's failure cases pass with a .NET service | DN-9b, DN-5b, DN-3e | 450k |
| DN-9e | documents: validation by XSD, the report's SHACL, and conversion on the XSLT engine DN-Q5 chooses | **Milestone M2.** The kit passes on `service-dotnet` | DN-9b, DN-Q5 | 200k |

### Phase 8. The run worker in .NET

Shaped by DN-0's spike. Where an engine fails its fixtures, the slice that needs it shrinks and the JVM run worker keeps that kind of run, since the queue already says which worker answers.

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-10a | `mork-transforms` in .NET, a library and a command line with the same arguments, exit codes and messages, on the engines DN-Q5 chooses, with the same caches | the fixtures give byte-equal output from both command lines | DN-1, DN-Q5 | 250k |
| DN-10b | the run worker's shell and kernel: the three queues, settlement in the order the Java gives, deadlines, the generated frames, sample runs with attribution and the report | the run cases for transforms and samples pass on a .NET run worker | DN-10a, DN-8a, DN-3e | 350k |
| DN-10c | the persistence and surface steps on the engine DN-Q4 chooses: step parsing, binding with the .NET caller library, `NOW()` pinned, landing places, the delta and the outcome with its engine named | **Milestone M3.** The kit passes on `run-worker-dotnet` and `dotnet` | DN-10b, DN-7, DN-Q4, DN-Q15 | 500k |

### Phase 9. Models, the kernel assessment, and what is left

| Slice | Delivers | Validation | Depends on | Estimate |
|---|---|---|---|---|
| DN-11 | a model of the write protocol (commands, guards, receipts, a retry, two writers after a rebalance) that generates write cases | the generated cases pass on Java. A seeded fault no hand-written case catches is caught, or the slice reports none was found | DN-3c, DN-Q9 | 400k |
| DN-12 | the same for the run protocol, from DN-5b's machine | the same, against the registry's race tests | DN-5b, DN-11 | 400k |
| DN-13 | an assessment, no code: a generated kernel for the caller libraries first and the write path second, scored on the measures EV-2 agrees, with the cost of externs and of minting's rule of no runtime dependency, handed to the evaluator plan | the maintainer reads it with EV-3's decision | EV-2 or EV-3, DN-Q9 | 150k |
| DN-14 | Compose images and `studio:up` for the .NET components, the READMEs, the developer guide, the architecture document's section on two implementations, and the release note | a new developer starts the `dotnet` topology from the guide | DN-10c | 250k |
| DN-15 | a platform library of the five nothing runs, ported when something first runs it, each with cases written first | its cases pass on both | DN-Q1, a first user | 200k |

The total is about 12 million tokens: 0.8 for phase 0, 1.0 for the contract, 2.2 for the kit, 0.65 for generation, 0.75 for the kernels, 0.8 for the libraries, 1.3 for the core and writer, 2.0 for the service, 1.1 for the run worker and 1.4 for the last phase. Phases 1 to 4, 4.6 million, change no .NET file.

```mermaid
flowchart LR
  Q["DN-Q1 to DN-Q16"] --> D0["DN-0 probes"]
  D0 --> D1["DN-1 decision, toolchain, analyzers"]
  SVA["studio-visual-authoring merged"] --> D2a["DN-2a write wire"]
  D2a --> D2b["DN-2b HTTP wire"]
  Q --> D2c["DN-2c stated forms"]
  Q --> D3a["DN-3a harness and test profile"]
  Q --> D3b["DN-3b vector gaps"]
  D2a --> D3c["DN-3c write cases"]
  D3a --> D3c
  D2b --> D3d["DN-3d HTTP cases"]
  D3a --> D3d
  D3a --> D3e["DN-3e run cases"]
  Q --> D3f["DN-3f parity check"]
  D2b --> D4a["DN-4a constants and tables"]
  MSA["MSA-I12 emitter"] --> D4a
  D4a --> D4b["DN-4b types, codec, settings"]
  D3c --> D5a["DN-5a Writer handlers"]
  D3e --> D5b["DN-5b run registry machine"]
  D1 --> D6["DN-6 minting"]
  D3b --> D6
  D1 --> D7["DN-7 persistence caller"]
  D3b --> D7
  D7 --> D8a["DN-8a core"]
  D4b --> D8a
  D8a --> D8b["DN-8b Writer"]
  D5a --> D8b
  D8b --> D8c["DN-8c writer process, M1"]
  D2c --> D8c
  D8a --> D9a["DN-9a HTTP, auth"]
  D3d --> D9a
  D9a --> D9b["DN-9b API"]
  D9b --> D9c["DN-9c MCP"]
  D9b --> D9d["DN-9d runs and relay"]
  D5b --> D9d
  D9b --> D9e["DN-9e documents, M2"]
  D1 --> D10a["DN-10a transforms"]
  D10a --> D10b["DN-10b run worker shell"]
  D8a --> D10b
  D10b --> D10["DN-10c simulator steps, M3"]
  D7 --> D10
  D3c --> D11["DN-11 write model"]
  D5b --> D12["DN-12 run model"]
  D11 --> D12
  EV["EV-2 or EV-3"] --> D13["DN-13 kernel assessment"]
  D10 --> D14["DN-14 documents and Compose"]
  USER["a first user"] --> D15["DN-15 a platform library"]
```

## 5. How the unit runs

- **The contract and the kit first, on Java.** Phases 1 to 4 are changes to the studio as it is, so each needs the agreement of whoever is building the studio then, and none starts on a module `studio-visual-authoring` has in flight. DN-0, DN-1, DN-3a and DN-3b touch no studio module and can start at once.
- **A module is ported from a merged state**, and the slice names the commit it read.
- **Cases before code.** A slice that ports a component runs the kit against the Java component first. A behaviour found in Java with no case gets a case, or an entry in the ledger of accidents, before any .NET is written for it.
- **The pair rule** (DN-Q10). A slice that changes a paired module changes both sides, or adds a lag row to the parity manifest with its reason, and `check:parity` holds it.
- **Generated files are never edited**, and each has a check that it regenerates unchanged, for every language.
- **Review at M1.** If a change to the writer after M1 costs much more than it did in Java alone, the maintainer reviews the unit before phase 7.

## 6. Decisions this unit will propose

| Decision | Slice | Why a decision |
|---|---|---|
| where .NET code lives, its naming, its SDK and its analyzers | DN-1 | it adds a kind of directory and a toolchain (ADR-A29, ADR-A77) |
| parity, the reference and mixing, and the engine a .NET simulation runs on | DN-1 | a rule every later slice obeys, and an engine an author is shown |
| the XSLT and JOLT engines for .NET, their licences, and whether the Java side moves to the same Saxon version | DN-1 | dependencies, one of them unmaintained |
| the write wire's schema, the tables and the refusal table as contract | DN-2a, DN-2b | contract artefacts adopters and three languages read |
| the stated form of a skolem name, and its migration | DN-2c | it changes what the store holds (ADR-A149) |
| the test profile as part of conformance | DN-3a | a surface that must never be on in a deployment |
| generated wire types for three languages | DN-4b | ADR-A135 is Proposed and TD-86 is open |
| the pair rule as a standard with its check | DN-3f | a standard needs a check |
| pinned Unicode normalisation in minting, if the probe requires it | DN-6 | it changes the minting specification for every language (ADR-A84) |

None is drafted here. Each waits on the questions of the sketch's section 7.

## 7. Risks, and what would change the plan

| Risk | Sign | What the plan does |
|---|---|---|
| an engine fails its fixtures | DN-0's spike finds SaxonCS-HE or the JOLT port differs from the Java engines, or a simulation through a server does not fit a step's budget | the difference is put to the maintainer with the figures. For JOLT the three operations are kept here. For the simulators the other candidate is taken, or the JVM run worker keeps the steps, and then the Java core and caller library stay as pairs |
| the JOLT port is unmaintained | its last commit is of 2019 | the plan assumes a fork or our own three operations, never a dependency on its future |
| dotNetRDF differs from Jena where the service relies on Jena | DN-0's parsing corpus or its binder differs | each difference becomes a case. Strict parsing decides every 400, so a difference that cannot be closed is a contract question and not a port's choice |
| two writers name a blank node differently | DN-2c undecided when DN-8c starts | `mixed-writers` is not offered, and DN-Q2 is in effect answered (b) for writers |
| the .NET stream client does not resume from a stored offset as the Java one does | DN-0's consumer probe differs | the writer handles the consumer update itself, with a write case for a restart, and MSA-I9's finding on offset storing is settled first |
| minting depends on the host's Unicode | DN-0's normalisation probe differs by platform | DN-Q13 is answered (a), and Java and Python change too |
| the kit is trusted and thin | DN-3d's coverage is well below the JUnit suite's | no .NET service slice starts until the coverage is agreed |
| the test profile leaks | a component accepts the profile with no setting | DN-3a's refusal is itself a case in the kit |
| the target moves under the port | a ported module changes on `main` during its slice | the slice rebases its cases first, and the parity check names what changed |

## 8. Questions

DN-Q1 to DN-Q16 are in the [sketch](../sketches/dotnet-services.md), section 7, each with its options and a leaning. All are open. DN-Q1 is needed before DN-0, whose spike informs DN-Q4 and DN-Q5, DN-Q2, DN-Q7, DN-Q10 and DN-Q14 before phase 2, DN-Q3 and DN-Q12 before DN-2c, DN-Q13 and DN-Q16 before phase 5, and DN-Q4 and DN-Q5 before DN-1 closes.
