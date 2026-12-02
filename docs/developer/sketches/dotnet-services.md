<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# .NET versions of the Java services, and what generation can save

Version 0.1, draft for the maintainer's review, 2026-12-02. **Plan:** [dotnet-services.md](../plans/dotnet-services.md). **Status record:** [dotnet-services.md](../status/dotnet-services.md).

**The position it argues.** A .NET version of every Java service is feasible, and most of its cost is not the first port but every change after it, made twice. Generating code from one source removes a small part of that cost, at most about a seventh of the studio's Java by our count. What removes most of the rest is writing the tests once, as cases any implementation runs, and holding both implementations to them. Formal methods earn their place for a few pure kernels and for generating those cases from a model, and nowhere else in a service. Three engines the Java services embed have no free .NET equal that we know of, which is the one place where "all" may not be reachable natively, and the sketch says what the options are.

Every statement here about the Java code was read from this branch on 2026-12-02. Every statement about a .NET library is from general knowledge and is unverified, since this session had no way to run .NET. Each is marked as a hypothesis and has a probe in the plan's first slice.

## 1. What was asked

The maintainer asked on 2026-12-02 for a sketch, a plan and a backlog entry on providing .NET versions of all the Java services LATTICE provides, and for the plan to consider whether code generation can reduce the cost of keeping two codebases, with formal methods or without. Nothing is built on this branch.

## 2. What exists

### 2.1 The Java we ship

There are 16 Maven modules under `platform/` and two Java libraries under `packages/`. Lines are of `src/main` and `src/test`, counted with `wc -l` on this branch.

| Group | Module | Main lines | Test lines | What it is | Runs as |
|---|---|---|---|---|---|
| A, processes | `platform/config-studio-service` | 5,068 | 6,881 | the studio's HTTP service, its MCP endpoint, its job bus and the relay of run frames | a process, Helidon SE WebServer |
| A | `platform/config-studio-writer` | 677 | 370 | the only writer of the studio's store, a consumer of the writes super stream | a process |
| A | `platform/config-studio-transforms` | 2,677 | 3,205 | the run worker: transforms, sample runs and the persistence and surface simulators' steps | a process |
| B, their libraries | `platform/config-studio-core` | 4,186 | 430 | the store, the model, the write commands and their codec, `Writer`, the AMQP topology | a library |
| B | `platform/config-studio-authoring` | 623 | 256 | document markup detection and conversion | a library |
| B | `platform/mork-transforms` | 141 | 60 | XSLT 3.0 on Saxon-HE and JOLT chains, with caches | a library and a command line |
| B | `platform/platform-outbox` | 167 | 32 | a transactional outbox and a RabbitMQ publisher | a library |
| C, platform skeleton | `platform/semantic-dataset-spi`, `semantic-dataset-fuseki`, `semantic-policy` | 124 | 39 | the store SPI's first types, a Fuseki adapter and a graph access policy | libraries |
| C | `platform/release-integration` | 652 | 148 | release assembly over OCI, signing by `cosign`, transport by `oras` | a library |
| C | `platform/surface-workflow` | 678 | 158 | surface revisions and graph families, in memory and over JDBC | a library |
| D, caller libraries | `packages/minting/java` | 1,455 | 571 | mints IRIs from a recipe, no runtime dependency | a library |
| D | `packages/persistence/java` | 1,774 | 1,346 | builds the payloads of the generated persistence operations | a library |
| E, test support | `platform/sparql-testkit`, `platform/reasoning-testkit` | 433 | 249 | Jena and HermiT behind a pipe, for Python tests | test tools |

Groups A to D are 18,222 lines of main code and 13,496 of tests. Group E, the benchmarks under `benchmark/` and the spikes are Java too, and are out of scope: a kit that exists to run Jena or HermiT has no .NET version to make, and a benchmark measures an engine.

```mermaid
flowchart TB
  subgraph A["A. Processes"]
    SVC["config-studio-service"]
    WRT["config-studio-writer"]
    RUN["config-studio-transforms"]
  end
  subgraph B["B. Their libraries"]
    CORE["config-studio-core"]
    AUTH["config-studio-authoring"]
    MT["mork-transforms"]
    OUT["platform-outbox"]
  end
  subgraph D["D. Caller libraries"]
    PER["lattice-persistence"]
    MIN["lattice-minting"]
  end
  subgraph X["Embedded engines"]
    JENA["Jena ARQ, RDFConnection, SHACL"]
    SAXON["Saxon-HE"]
    JOLT["JOLT"]
    RNG["jing and trang"]
  end
  SVC --> CORE
  SVC --> AUTH
  WRT --> CORE
  RUN --> CORE
  RUN --> MT
  CORE --> PER
  CORE --> OUT
  CORE --> JENA
  AUTH --> SAXON
  AUTH --> RNG
  AUTH --> JENA
  MT --> SAXON
  MT --> JOLT
  PER --> JENA
```

### 2.2 How two languages are held together today

Two libraries already exist in two languages, and both pairs are written by hand.

- **Minting** (ADR-A84). The specification, the recipe schema and the vectors under `contracts/identity/` are the contract. The Python and the Java library must each pass every vector file. One thing is generated into both: the pinned Unicode tables, by `packages/minting/tools/generate_ucd_tables.py`, whose `--check` fails when a committed table differs.
- **The persistence caller** (ADR-A132). The compiled profile and the vectors under `contracts/persistence/` are the contract, and the README says an adopter can write their own library from them and prove it conformant.

So the precedent is a specification, vectors that are data, an implementation in each language, and a generator only for a table. Neither pair shares a line of logic. The consumer distribution plan's CD-9 already expects "minting libraries for further languages as consumers need them, each held to the vectors".

### 2.3 What the studio's contract and tests are

- The studio's contract is `contracts/config-studio/README.md`, 581 lines of prose with the routes, the graphs, the messages and the write rules, beside `amqp-topology.json`, three JSON Schemas, `studio-vocabulary.ttl` and the compiled persistence profile. There is no OpenAPI document for the studio. `contracts/openapi/` holds two, for the authoring service and the surface workflow.
- The service's 31 JUnit files, 6,881 lines, drive the API in process. They are the bulk of what says how the service behaves, and no other implementation can run them.
- `test/studio-integration` runs declared topologies on the studio harness, as local processes or in Compose, through the HTTP API and Web MQTT alone. The harness starts each Java component with `java -jar` (`processes.py`). A topology declares counts of writers, workers and run workers, and has no way to say which implementation a component is.
- The store's writes are already data. `StudioOperations` loads the operations the persistence compiler generated for the studio's profiles, and `Writer` runs one for each aggregate through the Java caller library. `Writer` also builds SPARQL Update with Jena's syntax objects (`UpdateModify`, `ElementGroup`), which is how it keeps PRI-55.

### 2.4 What kind of code it is

We sorted the 13,231 main lines of the five studio modules by file, from each file's name and its class comment, without reading every method. The shares are therefore a rough guide.

| Kind | Examples | Lines | Share |
|---|---|---|---|
| declarative: vocabulary constants, wire types and their parsing, codecs, the topology, settings | `Cst`, `Graphs`, `Command`, `Codec`, `Topology`, `StepRequest`, `RunFrames`, the config classes | 1,828 | 14% |
| store and write logic over RDF | `Writer` (1,402), `StudioOperations`, `StudioStore`, `Workspace`, `Parts`, `Skolem`, `Migration` | 3,529 | 27% |
| HTTP, API, MCP and authentication | `StudioApi` (1,873), `StudioMcp` (798), the authenticators | 3,505 | 26% |
| messaging and the run protocol | `RunRegistry` (507), `Relay`, `Notifier`, `StreamWriter`, `RunWorker`, the mains | 2,111 | 16% |
| steps run on embedded engines | `PersistenceStep` (579), `SurfaceStep`, `TransformRun`, the authoring module | 2,258 | 17% |

A second count looked for what a generator could take as it stands. Java text blocks and string literals holding SPARQL keywords are 64 lines, and `static final` constants of a string or RDF type are 258 lines, together 2% of the 13,231. The SPARQL the studio runs is mostly generated already or built from syntax objects, so there is little query text left to share.

**The finding.** The part of the studio's Java that is declarative, and so a candidate for generation from a schema or a vocabulary, is at most about 14%, and the part that is literal data today is 2%. Eighty-six percent is logic. Any plan that expects generation of types and constants to carry the cost of a second codebase is wrong by that measure.

## 3. What a .NET version must be

A .NET version of a component is a second implementation of its contract, not a translation of its source. Three requirements follow.

1. **The contract is the product.** A .NET component is right when it does what the contract says, and the contract's cases are the proof. Where the Java code does something the contract does not state, that is a gap in the contract, found by the port and closed in the contract.
2. **Components mix.** A .NET writer serves a Java service, and a Java run worker serves a .NET service, on one broker and one store. That is how a deployment moves over one component at a time, and it is the strongest test that the contract is complete. It requires the same partition of the writes super stream for a workspace from both stream clients, the same AMQP headers and N-Quads from both codecs, and the same frames from both run workers.
3. **One reference.** While both exist, the Java implementation is the reference, and a difference the cases do not decide is settled by what Java does and then written into the contract. The evaluator plan's condition of at most one hand-written semantic core at a time (its note's SC conditions) is about the evaluator's semantics. A service's shell holds no semantics of the model, so two hand-written shells do not break that condition, but they do carry its cost, which is the subject of section 5.

Not goals: .NET versions of the Python workers and tools, of the browser applications, of the test kits and benchmarks, or of the evaluator's core, which the [evaluator implementation plan](../plans/evaluator-implementation.md) owns and already names .NET among its first-class hosts (EV-Q2).

## 4. The .NET equivalents, all unverified

| Java dependency | Used by | .NET candidate | Confidence, and what could go wrong |
|---|---|---|---|
| Helidon SE WebServer, a virtual thread a request | the service | ASP.NET Core on Kestrel, minimal APIs | high. Streaming responses and body limits differ in detail |
| `nimbus-jose-jwt` | the service's OIDC authenticator | `Microsoft.IdentityModel.JsonWebTokens` | high |
| RabbitMQ `amqp-client` | every process, the outbox | `RabbitMQ.Client` | high. Direct reply-to and publisher confirms to be checked |
| RabbitMQ `stream-client`, super streams and single active consumer | the writer, `RabbitWrites` | `RabbitMQ.Stream.Client` | medium. It must route a key to the same partition as the Java client, or requirement 2 fails |
| Jena as a client: RDF parsing and writing, `RDFConnection` to Fuseki, SPARQL Update built from syntax objects | core, the service | dotNetRDF | medium. Its Turtle and RDF/XML handling differ at corners, the refusal of a DTD must be rebuilt, and a parameterised string must stand in where Java builds syntax objects |
| Jena as an engine: an in-memory dataset that runs generated SPARQL | the run worker's simulators, the in-memory store of tests | dotNetRDF's in-memory engine | low. It is another SPARQL engine with its own corners, so a simulation could differ from the one the Java worker shows. The triple-store record has no finding on it |
| `jena-shacl` | authoring | dotNetRDF's SHACL | medium. SHACL-SPARQL coverage to be checked |
| Saxon-HE, XSLT 3.0 | `mork-transforms`, authoring | none free that we know of. .NET's own XSLT is 1.0. SaxonCS is commercial. Saxon-HE compiled for .NET with IKVM is a community build | low. This is the first engine gap |
| Bazaarvoice JOLT | `mork-transforms` | no maintained port that we know of. IKVM, or a port of the operations MORK's compiler emits | low. The second gap |
| jing and trang, RELAX NG | authoring | to be found | low. The third gap |
| JDBC and SQL migrations | `surface-workflow` | Npgsql, with the same migration files | high |
| `cosign` and `oras` as commands | `release-integration` | the same commands | high |

.NET 10 is taken as the target, as the long-term support release current in 2026, to be confirmed with the pin.

## 5. Reducing the cost of two codebases

The cost has two parts. The first port is paid once. The cost of change is paid for as long as both live: every behaviour changed twice, every bug possible twice, and a risk that the two drift where no test looks. The options differ in which part they reduce.

```mermaid
flowchart LR
  subgraph G0["G0. Two by hand"]
    J0["Java logic"] --- K0["one case kit"] --- N0[".NET logic"]
  end
  subgraph G1["G1. Generate the declarative layer"]
    S1["schemas, vocabulary, topology"] --> J1["Java types"]
    S1 --> N1[".NET types"]
  end
  subgraph G2["G2. Behaviour as shared data"]
    D2["generated SPARQL, shapes, profiles"] --> J2["thin Java host"]
    D2 --> N2["thin .NET host"]
  end
  subgraph G3["G3. One implementation, two runtimes"]
    C3["one source"] --> R3["JVM"]
    C3 --> T3[".NET by IKVM or WebAssembly"]
  end
  subgraph G4["G4. Generate from a model"]
    M4["a model with laws"] --> J4["generated JVM kernel"]
    M4 --> N4["generated .NET kernel"]
    M4 --> T4["generated cases"]
  end
```

### G0. Two implementations by hand, held by one kit of cases

The minting precedent, applied to services. Cases are data: an HTTP request and the response and store state it must give, a write command and its reply and receipt, a run message and its frames. One runner drives any implementation over the wire.

- *Design.* Easy to reason about. The kit is the whole definition of parity, so a behaviour with no case is unprotected, and the kit's coverage has to be measured, not assumed.
- *Runtime.* None. Each implementation is native.
- *Cost.* The logic is written twice, about 18,000 lines again. The tests are written once, which matters more than it looks: the service's tests are larger than the service (6,881 lines against 5,068), and tests are what a change costs most in. Moving the service's JUnit cases to data is a one-time cost of the order of the port of the service itself.

### G1. Generate the declarative layer from the contracts

Wire types from `contracts/**/*.schema.json` (PRI-53, ADR-A135), the `cst:` terms and graph IRIs from `studio-vocabulary.ttl`, the exchanges and queues from `amqp-topology.json`, and each component's settings from one declared table, each generated into Java and C# with a check that it regenerates unchanged.

- *Design.* Fits rules we already have: a derived artefact is derived and never edited, and a wire type is never written twice. ADR-A135 is Proposed with its questions open, and TD-86 records that. A second language makes its question CF-1, whether validation at runtime is enough, harder to answer yes, since a hand-written type now has two chances to omit a field.
- *Runtime.* None.
- *Cost.* It removes at most 14% of the studio's lines from each side (section 2.4) and takes one generator with two back ends to keep. Its worth is less the lines than the place: these are the lines where the two must agree byte for byte, so they are where drift breaks requirement 2.

### G2. Move behaviour into data both hosts run

LATTICE's own way: layers state, code executes. The persistence compiler already turns a profile into SPARQL operations that any host runs through a caller library, which is why `Writer` is 1,402 lines and not several times that. The same move is open elsewhere: a request validated by shapes that both hosts load in place of checks written in each, the rule in `Parts` for which part a subject belongs to as data in the contract, an operation the service builds from syntax objects today as a generated operation of a profile.

- *Design.* The strongest fit with the architecture, and it helps Java alone even if .NET is never built. Each move is a design of its own with its own questions, and a check that moves from code to a shape changes its failure messages and its cost.
- *Runtime.* A shape or a generated operation can cost more than the check it replaces. Each move states its cost in the query rules' terms and measures it, as ADR-A128 asks.
- *Cost.* Unknown until each candidate is read. It applies to part of the 27% that is store and write logic, and to little of the rest.

### G3. One implementation on two runtimes

- **IKVM**, which compiles Java bytecode to .NET assemblies. To our knowledge it supports the Java 8 class library, and our services need Java 25 and virtual threads, so it cannot carry a service. It may carry the two engines, since Saxon-HE and JOLT are older Java. That would close the first two gaps of section 4 with the same engine on both sides and no second transform codebase, at the cost of a build we depend on and a community's maintenance of it.
- **WebAssembly.** A pure function compiled once and hosted from the JVM and from .NET. It suits a kernel with no input or output, such as the write codec, and it is the evaluator plan's route for some hosts. It adds a runtime to both sides and a boundary every value crosses as bytes.
- **Source translation, Java to C#.** Tools of this kind give a draft that a person repairs, so they speed the first port and do nothing for the second change. We set it aside as a mechanism. A developer, human or model, reading the Java beside the contract does the first port as well.

### G4. Generate from a model, with formal methods

Two different things go by this name, and they have different reach.

- **A generated kernel.** A pure part is modelled in a prover, its laws are proved, and code is exported for each host. The evaluator plan is doing exactly this for the evaluator's core and has not yet chosen its stack: its EV-2 compares Isabelle to Scala, Isabelle to Scala with a prototype F# target, and Dafny to Java, C#, JavaScript and Python, and EV-3 records the choice. Isabelle is our prover (ADR-A-FM1) and exports to Scala for the JVM, and has no .NET target until EV-5 builds one, if EV-3 chooses it. Dafny is the one route we know that exports to both Java and C# today. In a service the candidates are small: the write codec, the check and ordering of a batch in `Writer`, `Parts`, and skolemisation, a few hundred lines with laws worth stating, such as a batch applied twice being answered from its receipts. Generated code needs glue for strings, integers and RDF terms on each host, and the glue is hand-written twice.
- **Generated cases.** A small model of a protocol, its states, its messages and what must hold, from which a tool derives sequences of calls and the answers they must give. Both implementations run the sequences. The studio has two protocols where this pays: the writes, with guards, receipts and a retried command, and the runs, with frames relayed by the instance that accepted them, deadlines and a worker that dies. The run protocol is where the studio's concurrent failures live, and `test/studio-integration/test_runs.py` already tests them by stopping and killing processes. A model that generates those cases serves Java today and .NET later, and proves nothing about either implementation's code.

- *Design.* A generated kernel is hard to reason about for anyone who does not read the prover, and it couples this unit to the evaluator plan's choice. Generated cases are light: the model is a few pages, and its output is cases in the kit's own format.
- *Runtime.* A generated kernel can be slower than hand-written code, which PDD-19's decision already makes a condition. Cases have no runtime cost.
- *Cost.* A kernel removes a few hundred lines from each side and adds a theory and two sets of glue, so by lines alone it loses. Its case is correctness of the write path, not saving. Cases cost a model for each protocol and repay in every change to it.

### The options compared on one change

Take a change that adds a field to a write command, read by the writer and returned in the reply. Files are counted from the classes that hold a command today (`Command`, `Codec`, `Writer`, `Reply`, the service's caller and their tests).

| Option | Edited by hand | Generated | What catches drift between Java and .NET |
|---|---|---|---|
| Java alone, today | 5 Java files and their JUnit tests | nothing | not applicable |
| G0 | 5 Java files, 5 C# files, the cases once | nothing | the kit, if a case reads the field |
| G0 with G1 | the schema, 2 Java files, 2 C# files, the cases once | the type and the codec, twice | the schema for the wire, the kit for the logic |
| with a generated write kernel | the model and its proof, the cases once | the kernel twice | the proof for the kernel, the kit for the glue |

G1 turns ten files into four and a schema. Nothing but the kit protects the logic that remains, under any option, which is why the kit comes first.

### What we take from this

No single option carries the cost. The leaning is a stack, in this order of worth.

1. **The kit of cases (G0's half that is written once).** It defines parity, it is needed by every other option, and it improves the Java service alone.
2. **Generation of the declarative layer (G1)**, because it is where the wire must agree, and it settles ADR-A135.
3. **Behaviour as data (G2)**, one candidate at a time, each a design of its own.
4. **IKVM for the two engines (G3)**, if the probe passes, since it is the only option that avoids a second transform engine.
5. **Generated cases for the two protocols (G4's second kind).**
6. **A generated write kernel (G4's first kind)** only after EV-3 has chosen a stack, as a candidate offered to that work, never as a second generation stack of this unit's own.

What stays written twice, under every option, is the shell: HTTP handling, authentication, the broker's clients, process wiring, and the calls into each platform's RDF library, about two thirds of the studio by section 2.4.

## 6. Risks

- **The target moves.** `studio-visual-authoring` changes these modules daily on this branch's parent. A port begun now chases it. The plan starts with what is stable, the caller libraries and the kit, and ports a studio module only from a merged state.
- **An engine gap stays open.** If Saxon-HE under IKVM fails its suite, a .NET deployment needs a licence for a commercial engine or keeps one JVM process. The run worker is already a process of its own behind queues, so the fallback is a deployment choice and not a redesign, but it would not be "all".
- **Another SPARQL engine in the product.** If the .NET run worker simulates a write on dotNetRDF's engine, an author sees what that engine does, which is neither Jena nor their store. BL-26 already asks the same question of Oxigraph.
- **A kit that is believed and incomplete.** Parity is only as good as the cases. The plan measures the kit's coverage on the Java service before any .NET service is written.
- **Two of everything in a slice.** Once a pair exists, every slice that touches it grows. Without a rule and a check, the .NET side lags silently.

## 7. Questions for the maintainer

**DN-Q1. What does "all the Java services" cover?** (a) Groups A to D of section 2.1: the three processes, their libraries, the platform skeleton libraries and the two caller libraries, with the test kits and benchmarks left as JVM tools. (b) Groups A, B and D only, leaving the skeleton libraries of group C until ADR-A81's runtime is decided, since porting a design that is still moving doubles its churn. (c) Group D and clients only, with the processes shipped as containers a .NET estate runs unchanged. Leaning (a) in scope, built in the order D, then A with B, then C last, so (b)'s caution is kept as sequence. **Open.**

**DN-Q2. Must components of the two implementations mix in one deployment?** (a) Yes, and the kit runs mixed topologies. (b) No, a deployment is all Java or all .NET. Leaning (a), since it is what lets a deployment move one component at a time and what proves the contract complete. It costs the probes of routing and codecs in section 4 and a matrix of topologies in the harness. **Open.**

**DN-Q3. Is the Java implementation the reference while both exist?** (a) Yes. A difference the cases do not decide is settled by Java and written into the contract. (b) Neither. Every difference is a contract question. Leaning (a), as the simpler rule while .NET is the newcomer, to be revisited if .NET becomes the more used. **Open.**

**DN-Q4. How are the engine gaps closed: XSLT 3.0, JOLT and RELAX NG?** (a) IKVM builds of the Java engines, if the probes pass their suites. (b) A commercial .NET XSLT engine, which an adopter licenses. (c) The run worker and the authoring conversion stay JVM processes in a .NET deployment until an engine exists. (d) A transform target .NET runs natively, as a further MORK backend. Leaning (a), falling back to (c), with (b) left as an adopter's option behind the same interface and (d) not taken, since it is a compiler backend built for one platform. **Open.**

**DN-Q5. Which SPARQL engine runs the simulators in a .NET run worker?** (a) dotNetRDF's in-memory engine, recorded in the triple-store record as an engine with its findings. (b) A store over HTTP, such as a scratch dataset on Fuseki, so both run workers simulate on the same engine. (c) The Java run worker keeps the simulators and the .NET worker takes the rest. Leaning (b), since an author should not see a different simulation by the platform their service runs on, at the cost of a round trip a step. It touches SVA's design, so it is asked of that unit too. **Open.**

**DN-Q6. Where does .NET code live, and on what toolchain?** For libraries, `packages/<library>/dotnet` follows ADR-A84 and ADR-A132. For platform modules: (a) one solution under `platform/dotnet/`, a project for each Maven module, and no Java file moved. (b) a `dotnet` folder inside each Maven module. (c) a new root. Leaning (a). All three need an accepted decision, since each adds a kind of directory. The SDK is pinned in `mise.toml`, the language is C#, and F# appears only if a generated kernel does. **Open.**

**DN-Q7. Is the kit of cases built before any .NET service?** (a) Yes, with the service's JUnit cases moved to data that both implementations run, and its coverage measured on Java first. (b) The .NET service gets tests of its own, as Java has. Leaning (a). It is the largest single slice and the one that most reduces the cost of every later change. **Open.**

**DN-Q8. Is the declarative layer generated for Java too, replacing what is hand-written today?** (a) Yes, for both, which answers ADR-A135's CF-1 as generated. (b) For .NET only, leaving Java as it is. Leaning (a), after `studio-visual-authoring` merges, since (b) leaves the two sides with different sources of the same fact. **Open.**

**DN-Q9. Do formal methods enter this unit, and how far?** (a) Generated cases from a model of the writes and of the runs, and no generated code. (b) Also a generated write kernel, offered as a candidate to the evaluator plan's EV-2 or taken after EV-3. (c) Neither. Leaning (a) now and (b) only as an assessment handed to the evaluator plan, so that there is one generation stack in the repository and not two. **Open.**

**DN-Q10. What is the rule once a pair exists?** (a) A slice that changes a paired module changes both, or records the lag in a manifest that a check reads, and the cases come first. (b) .NET follows in its own slices at its own pace. Leaning (a). **Open.**

**DN-Q11. Are the .NET libraries published, and as what?** NuGet packages under the release policy that ADR-A136 says is still to define how software is released. Leaning: out of this unit, recorded as waiting on that policy, with the packages built and versioned so that publishing is one step. **Open.**

## 8. What this sketch does not cover

How LATTICE supports more than one natural language, which is PDD-10 and unrelated. A client SDK for the generated persistence operations with generated code a language, which is BL-06 and its sketch, and which a .NET caller library does not replace. The evaluator's core on .NET, which is the evaluator implementation plan's.
