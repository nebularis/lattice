<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# .NET versions of the Java services, and what generation can save

Version 0.3, draft for the maintainer's review, 2026-12-02. Version 0.2 replaced a first draft written from file names and class comments, and version 0.3 corrects the section on engines on the maintainer's review. **Plan:** [dotnet-services.md](../plans/dotnet-services.md). **Status record:** [dotnet-services.md](../status/dotnet-services.md).

**The position it argues.** A .NET version of the studio's service, its store writer and the two caller libraries is feasible. The run worker looks feasible too, on three conditions a spike must settle: that Saxonica's .NET edition of Saxon-HE gives the same output for our stylesheets, that a .NET port of JOLT runs the three operations our compiler emits, and that a simulation can run on Jena through the store's server or on dotNetRDF's own engine with the display naming which. The cost of a second codebase is mostly the cost of every later change, and the Java shows what that cost looks like already: the studio is written in three languages today, several facts exist as two or three hand copies, and the one pair of libraries held to shared vectors has drifted in four places the vectors do not look. Generation of constants and types removes about a tenth of the code. What removes most of the risk is closing the contract, which today leaves much of the wire to the Java source, and writing the tests once as cases any implementation runs. Formal methods have a larger candidate than version 0.1 said, about 5,000 lines of pure logic, and the caller libraries are the first of it.

## 1. How this was read

Every Java file of the modules in scope was read in full on 2026-12-02, main and test, by six readers, one a module group, each reporting with file and line. The claims this sketch leans on most were then checked against the source a second time: where the HTTP adapter reads a body, how a write's partition is chosen, the scope of jing and trang, what the skolem hash is taken over, the persistence library's sort order and the simulator's engine name. Nothing was built or run, so a statement about what the Java does is a reading and not a test result. Every statement about a .NET library is from general knowledge and unverified, and the plan's first slice probes each.

Version 0.1 was wrong in these places, each corrected below.

| Version 0.1 said | The source says |
|---|---|
| the stream clients must route a key to the same partition | the application computes the partition, the first 8 hex digits of the workspace id modulo 8, and publishes over AMQP 0-9-1 (`Topology.routingKey`). The Python worker does the same. No client hash is involved |
| RELAX NG is an engine gap | jing and trang are test and build scope only. The service validates a document with the generated XSD |
| the gaps are in the run worker | Saxon also runs inside the service, in the authoring library, for document conversion |
| about 14% of the studio's Java is declarative | strictly declarative content is nearer 8% in the core module, and the share by file overstated it |
| steps on engines are 17% | no count gives 17%. It is 11% to 21% by what is counted |
| moving the service's tests to data costs about what the service costs | 21% of its tests move as plain cases, 50% move once a runner has hooks, and 29% never move over HTTP |
| a generated kernel would be a few hundred lines | the pure logic is about 5,000 lines, of which the two caller libraries are 2,800 |
| the platform libraries are skeletons whose design is still moving | five of them are skeletons that nothing in the repository runs, and their JDBC classes have never run |
| keeping the run worker on the JVM is only a deployment choice | it also keeps the Java core and caller library alive and in step with their .NET pairs for good |

Version 0.2 was wrong in turn about the engines, and the maintainer corrected it on review. It said the simulators could not be native because they are ARQ by decision. ADR-A154's decision 12 says that Jena is the engine the studio's own store runs and that each display says which engine evaluated a write, and the Python worker already answers a projection step on Oxigraph and names it. So a simulation may run on Jena through a server, or on another engine that is named. It also said no free XSLT 3.0 engine exists for .NET and no port of JOLT, and both exist.

## 2. What exists

### 2.1 The Java we ship, and what runs

| Module | Main lines | Test lines | What it is | Live? |
|---|---|---|---|---|
| `platform/config-studio-service` | 5,068 | 6,881 | the HTTP service, MCP, the job bus, the run registry and the relay | a process |
| `platform/config-studio-core` | 4,186 | 430 | the store, the model, commands and codec, `Writer`, the topology | in every process |
| `platform/config-studio-transforms` | 2,677 | 3,205 | the run worker: transforms, sample runs, the two simulators | a process |
| `platform/config-studio-writer` | 677 | 370 | the store writer, of which 340 lines are a one-off migration | a process |
| `platform/config-studio-authoring` | 623 | 256 | document validation, conversion and report | in the service's process |
| `platform/mork-transforms` | 141 | 60 | Saxon and JOLT behind two calls, and a command line | in the run worker |
| `platform/platform-outbox` | 167 | 32 | `CloudEvent` and the AMQP publisher are used by every process. The outbox and its relay are used only by their test | half |
| `packages/minting/java` | 1,455 | 571 | mints IRIs from a recipe, no runtime dependency | a library |
| `packages/persistence/java` | 1,774 | 1,346 | the caller library, used by core and the run worker | a library |
| `platform/semantic-dataset-spi`, `semantic-dataset-fuseki`, `semantic-policy` | 124 | 39 | first types of the store SPI | nothing imports them but each other |
| `platform/release-integration` | 652 | 148 | release records, an OCI layout writer, argument builders for `cosign` and `oras` with no runner | used by `surface-workflow` only |
| `platform/surface-workflow` | 678 | 158 | a revision state machine, in memory and over JDBC | nothing runs it |

The live code is 16,768 lines of main Java. The five modules nothing runs are 1,454 lines, tested in memory, and their JDBC classes are untested. `sparql-testkit`, `reasoning-testkit`, the benchmarks and the spikes are JVM tools that exist to run Jena or HermiT, and are out of scope.

Three things need no .NET version at all: the writer's migration (`Migration`, `MigrateMain`), which is one-off and can be run from the Java jar on any old store, the run worker's deprecated reply route (`LegacyTransforms`), and the unused half of the outbox.

### 2.2 The studio is already written in three languages

The browser is TypeScript, the service, writer and run worker are Java, and the worker for assembly, compilation and proposals is Python. The same facts are therefore already written more than once, by hand.

| Fact | Copies today | How they are held together |
|---|---|---|
| the broker topology | `amqp-topology.json`, a byte-identical copy in the Python package, 19 Java constants in `Topology` | one Java test reads the JSON. A spike, `spikes/multi-store-emitted-topology` (MSA-I12), emits all three from one declaration and found one disagreement among the hand copies |
| the rules of a run frame | `RunFrames.java`, `config_studio_run_frames.py`, the hand-written validator in `RunRegistry`, and `run-frame.schema.json` | each is tested against the schema separately |
| which part a subject belongs to | `Parts.java` and the browser's `split.ts` | a comment in `Parts` |
| the partition of a write | `Topology.routingKey` and the Python worker | a comment, and the contract's prose |
| the `cst:` vocabulary | `studio-vocabulary.ttl` and 124 Java constants in `Cst` | nothing |
| minting, and the persistence caller | Python and Java, by hand | vectors |

The last row is the only pair with a shared, executable definition, and it is the precedent version 0.1 leaned on. The Java libraries were ported from the Python ones, and the reading found them already apart where no vector looks.

- JSON members are sorted by UTF-16 code unit in Java and by code point in Python, which no test sees while keys are ASCII.
- The Python recipe reader accepts floats and duplicate members, and the Java one refuses them.
- A statement's prologue is detected with a word boundary in Java and a prefix test in Python.
- A lone surrogate becomes `?` in Java and raises in Python.

The vectors drive about 14% of the minting tests by lines and about 30% of the persistence caller's. Recipe refusals, the JSON restrictions, slot escaping, the state digest and graph naming with non-ASCII have no vector. So the precedent shows the method works where the vectors reach and drifts where they do not.

### 2.3 What the contract leaves to the source

A second implementation is held to the contract, so what the contract does not state it cannot be held to. The reading found these stated only in Java, or in prose with no file a tool reads.

- **The write command.** Its twelve AMQP headers, their types, the fields overloaded by command (a publication puts its lineage in `part` and its version in `label`), and the three reply headers have no schema. The contract folder's three schemas cover analysis, proposal candidates and run frames.
- **Limits.** 500, 200, 200 and 64 in the writer and its batch, 5 MiB of body, 4 pending runs a tab, 200 subjects a tab and 20 tabs a principal.
- **Rules.** The access matrix, the ordered rules of `Parts`, the 18 predicates a worker may change on a job, the two namespace allow-lists, which job kinds are long, the table of job kinds and targets, and the table of run kinds.
- **Names.** The IRI schemes of principals, senders, samples and slots, the parse base, and the event source.
- **Refusals.** Every refusal is free English text with a status code. There is no table of which status a route gives for which fault, the order of checks differs between sibling routes, and some texts embed Java's `List.toString()` or the iteration order of an unordered map.
- **Forms.** A blank node's stored name is the first 32 hex digits of a SHA-256 over text formatted by ARQ's `FmtUtils`, which is not canonical N-Triples. Timestamps are `Instant.toString()`, with 0, 3, 6 or 9 fraction digits. A sequence is `xsd:long` and a receipt's revision is `xsd:integer`.
- **Order.** Three different string orders are in use and each feeds a digest, a hash or a golden file: UTF-16 code units (Java's natural order, in the skolem hash and minting's JSON), code points (the persistence library's canonical lines), and unsigned UTF-8 bytes (the simulator's delta).

None of this is a defect in a single implementation. Each is a place where a second one, written from the contract, would differ.

### 2.4 What the tests are

| Suite | Tests | How they drive the code | What could run against any implementation |
|---|---|---|---|
| the service | 262 in 29 classes | 256 call `StudioApi.handle` in process on an in-memory Jena dataset, a recording bus, a fixed clock and counted ids | 55 as request and response cases. 130 more once a runner can read the store, stand in for a worker, inspect or fail the bus, and move the clock. 30 are writer cases on the command seam. 47 are units of helpers |
| the run worker and `mork-transforms` | 87 | in process, with a faked sink and channel | 55 to 60 as "message in, frames out". Three golden tests compare whole frames, which hold engine text |
| core | 5 classes | in process | the operations test is a sequence of operations and a store state |
| the writer process | 10 | in process, no broker | none exercises the stream consumer, the batch loop or offsets |
| the caller libraries | vectors and hand-written tests | files | the vectors, as far as they reach |

Fixtures are mostly shared files already, under `contracts/config-studio/samples`, `tools/mork_transforms/tests/examples` and the browser suite's fixtures.

A wire-level case finds what an in-process test cannot. Reading the HTTP adapter, `StudioHttpServer.api` reads a request body only for POST and PUT, while `StudioApi` routes PATCH on a graph and the browser sends a TriG body with it. The in-process tests hand the body to `StudioApi` directly. We did not run it, so this is a probable defect to confirm, reported to the maintainer and not changed here.

### 2.5 What kind of code it is

Version 0.1's shares by file are withdrawn. The readers' counts, by reading:

- **Strictly declarative**, constants and names a file under `contracts/` already holds: about 330 of core's 4,186 lines, and about 250 lines of dispatch and 300 of tables in the service's API. Across the studio it is of the order of a tenth.
- **Pure logic**, with no input or output: about 1,190 of minting's 1,455 lines, about 1,630 of the persistence caller's 1,774, and in the studio about 550 lines in the API (the pin closure, the import check, Accept ranking, the job description, clause rendering for MCP), about 400 in core (`Skolem`, `Parts`, `Workspace`, the codec, `encodeForUri`), about 500 in the run worker (`RunFrames`, landing places, delta assembly, attribution), and the 15 command handlers of `Writer`, about 800 lines that each validate and then plan and could be functions of a state and a command.
- **Bound to a Java engine**: `NowPinning`, parameter binding, the printed request, the engine names, `Transforms`, the JSON-LD parse, 1,500 to 2,000 lines.
- **Shell**, written once a platform under any option: HTTP adaptation, authentication, the broker's clients, the registry's concurrency, process wiring. In the API package alone 1,800 to 2,000 lines are of this kind.

## 3. What a .NET version must be

1. **The contract is the product.** A .NET component is right when it does what the contract says and passes its cases. Section 2.3 is the list of what must enter the contract first.
2. **Components mix.** A .NET writer serves a Java service on one broker and store. This is easier than version 0.1 feared in one way, since partitions are arithmetic, and harder in another, since a writer of each kind on one part must give a blank node the same name or churn the patch log.
3. **One reference, and a ledger of accidents.** While both exist, Java decides what the contract leaves open. The reading found behaviour that looks accidental and should not be copied: a refusal text that varies between runs with a map's order, the first five strangers chosen in hash order before sorting, `committedAt` taken when a command is planned and not when it commits, a status document that escapes only two characters, a frame's sequence not deduplicated towards a tab. Each difference a port meets is classed as contract or accident, and an accident is fixed in Java.

Not goals: .NET versions of the Python workers, the browser applications, the test kits and benchmarks, and the evaluator's core, which the [evaluator implementation plan](../plans/evaluator-implementation.md) owns.

## 4. The engines, and what a spike must settle

What we could read on 2026-12-02 is each package's page on NuGet and its repository. Saxonica's own download page, dotNetRDF's documentation site and the site of a second library named Jolt were not read, so what they add is still to check.

| What the Java embeds | Where | The .NET candidate, and what is known |
|---|---|---|
| Saxon-HE 12.5, XSLT 3.0 with XPath 3.1 | `mork-transforms`, and the authoring library inside the service | **SaxonCS-HE**, Saxonica's own Home Edition for .NET, on NuGet at 13.1.0 (2026-10-15). Its page says it conforms to XSLT 3.0, XQuery 3.1 and XPath 3.1, that it is converted from the Java source by Saxonica's transpiler and single-sourced with it, and that it aims at parity with Saxon-HE "subject to constraints such as limitations in the Microsoft XML parser". To settle: its licence, which the page read does not state, its target frameworks, which the page gives as .NET 10 in one place and .NET 8 in another, and byte-equal output on our fixtures, since the Java side is 12.5 and this is 13.1 |
| JOLT 0.1.8, stock operations | `mork-transforms` | **Jolt.Net**, a C# port of the Bazaarvoice library by its own description, Apache-2.0, on Newtonsoft.Json, with `Chainr`, `Shiftr`, `Removr` and a modifier that has `concat`. Its last release and last commit are of October 2019, eight commits in all. To settle: that it reads `modify-overwrite-beta` by that name, and that it reproduces the quirks our tests pin, an escaped `@id` key, a `null` output and the order of keys. Our compiler emits only `shift`, `modify-overwrite-beta` with `=concat`, and `remove`, so a fork we keep, or those three operations written here, are both small. A second library named Jolt, with packages for System.Text.Json and Newtonsoft, was suggested and its site not read. If it is a language of its own and not a port, it cannot run the chains the compiler emits |
| Apache Jena ARQ, in memory, as the simulators' engine | the run worker's `PersistenceStep` and `SurfaceStep` | two candidates to spike against each other. **Jena through a server**: dotNetRDF's `FusekiConnector` gives query, update and graph operations on an existing dataset, so a step runs on the engine the store runs, as decision 12 intends. **dotNetRDF's own in-memory engine**, Leviathan, which is another engine and would be named as such, as the Python worker names Oxigraph |
| a JSON-LD 1.1 to RDF processor | the run worker reads JOLT's output with Jena | dotNetRDF lists JSON-LD. Version and coverage to settle |
| `jena-shacl` | authoring's report | `dotNetRdf.Shacl`. SHACL-SPARQL coverage to settle |
| XSD 1.0 validation | authoring | in the framework |
| Jena as a client library | core, the service | **dotNetRDF** 3.5.2 (2026-06-27), MIT, .NET Standard 2.0. Its parameterised string takes `@name`, where the generated operations bind `$name`, so a binder is needed that passes the injection test the Java suite has. Whether a parsed update can be changed and written back as text is to settle, since `Writer` builds updates from syntax objects and the simulator rewrites `NOW()` in a parsed tree |
| RabbitMQ `amqp-client` and `stream-client` | every process, the writer | `RabbitMQ.Client` and `RabbitMQ.Stream.Client`. To settle: resuming from a stored offset when a partition becomes active, the single active consumer group, and credit returned as messages are processed |
| Helidon, used as one catch-all route with no feature of its own | the service | ASP.NET Core, as one terminal middleware. The API is already insulated behind `ApiRequest` and `ApiResponse` |
| `nimbus-jose-jwt` | OIDC | `Microsoft.IdentityModel`, with the same eight algorithms and no others |

### The simulator spike

The two candidates differ in what an author sees and in what a step costs, and only a run tells which matters.

| | Jena through a server | dotNetRDF in memory |
|---|---|---|
| the engine an author is shown | Jena, the store's own, at the server's version | dotNetRDF, which the store does not run |
| isolation of a step | a dataset a step, made and dropped, or a scratch server. The connector read offers no call to make a dataset, so that is Fuseki's administration protocol over HTTP, and the run worker reads the store today and writes nothing | free, a dataset in the process |
| requests a persistence step | about six: load, read, one update, read, one confirmation, drop | none |
| requests a surface step | two datasets, a reach query a source, and an update and a partition read for each clear and fill | none |
| the budget | 15 seconds a step, with a round trip a request | no round trip |
| pinning `NOW()` | the worker must still parse, rewrite and print the update itself | the same |
| the union a surface read needs | built by the query, since no stock server setting gives it | built in the process |
| risk | latency and the server's administration surface | the engine's corners on paths, `NOT EXISTS` and multi-operation updates, which no finding of ours covers |

The spike runs the simulators' existing fixtures both ways and reports, for each, whether the parts equal the Java worker's where the contract defines them, the time a step takes, and what differs. Three things are the same on either route and are the real work: the request text is printed by whichever library prints it and no longer by ARQ, an exception's message is the library's, and the golden frames the browser suite shares hold both, which DN-Q15 settles.

So a .NET run worker is on the table again, and the levels of version 0.2 reduce to one question, which engine a .NET simulation runs on. A JVM is in every deployment in any case, since the store is Fuseki.

## 5. Reducing the cost of two codebases

```mermaid
flowchart LR
  subgraph G2["Close the contract"]
    C2["schemas, tables, forms and limits in contract files"]
  end
  subgraph G0["One kit of cases"]
    K0["vectors, write cases, HTTP cases, run cases"]
  end
  subgraph G1["Generate the declarative layer"]
    S1["Java, Python and C# constants, types and validators"]
  end
  subgraph G4["Generate from a model"]
    M4["generated cases, and a generated kernel where one earns it"]
  end
  subgraph SH["Written once a platform"]
    J["Java shell"]
    N[".NET shell"]
  end
  C2 --> K0
  C2 --> S1
  C2 --> M4
  S1 --> J
  S1 --> N
  M4 --> K0
  K0 --> J
  K0 --> N
```

### 5.1 Close the contract

Put what section 2.3 lists into files a tool reads: a schema for the write command and its reply, tables for the limits, the access matrix, the part rules, the job and run kinds and the worker's predicates, a table of refusals by route and fault with their status, and stated forms for a skolem name, a timestamp and each sort order.

- *Design.* It is the architecture's own rule, layers state and code executes, applied to the studio's own wire. Each item is small, and each needs the Java held to it by a test, or it is a third copy.
- *Runtime.* None, where a table replaces a constant. Changing the skolem form to a canonical one would rename every stored blank node once, which is a migration to weigh.
- *Cost.* It needs no .NET and pays without it: the Python worker and the browser read the same tables, and the topology already shows the saving is real.

### 5.2 One kit of cases

Cases are data, and a runner drives any implementation at its own seam.

| Seam | Cases | What a runner needs from an implementation |
|---|---|---|
| a library call | vectors, extended to the gaps of section 2.2 | nothing |
| a write command on the stream, a reply and a store state | about 30 from the service's suite, the core's operations test, and new ones for the batch and offsets | a store it can read |
| an HTTP request and its response | 55 at once, 130 with hooks | a service started on a store with no broker, which the Java service already supports and which writes the store itself. Then a worker stand-in, a way to see or fail what was published, and a clock |
| a run message and its frames | 55 to 60 | a policy for engine text in expected frames |

- *Design.* The hooks are the design. A fixed clock and counted ids are in every existing test, so a test profile an implementation offers (a clock, an id source, a recording bus) becomes part of what conformance means, and it must not be reachable in production.
- *Runtime.* None.
- *Cost.* Version 0.1's figure is withdrawn. The cost sits in the hooks and not in transcription, and 77 of the service's 262 tests stay per implementation. It pays before any .NET exists, as the PATCH finding shows.

### 5.3 Generate the declarative layer

From the contract files of 5.1, for Java, for Python where it holds a copy, and for C#: the vocabulary's terms, the graph prefixes the persistence profile already names, the topology, the limits and tables, the frame type with its validator, the command codec, the MCP tool catalogue, and each component's settings, which are about 30 variables read in five classes with no declared list.

- *Design.* The topology emitter exists as a spike of the multi-store architecture unit, so this unit uses that work and does not write a second emitter. ADR-A135 is Proposed with its questions open (TD-86).
- *Cost.* About a tenth of the code. Its worth is that three hand copies of a frame's rules, and of the topology, become none.

### 5.4 Make the kernels explicit, in Java first

`Writer`'s handlers are each a validation and a plan, mixed with lazy reads through a batch cache. The run registry's state machine is implicit, a boolean and map membership under two nested locks, with eleven invariants a reader has to find. Written as a function of a state and a command, and as a named machine with its transitions, both are easier to port, to test from cases and to model. It is a refactoring of live Java, guarded by the kit.

The registry has a second reason. Its locks are held while it publishes to the broker, which blocking Java on virtual threads allows and an asynchronous .NET client does not, so a .NET registry is one mailbox a run in any case. Making the Java one explicit first means the two are the same design.

### 5.5 One implementation on two runtimes

IKVM, which compiles Java bytecode for .NET, is no longer needed for the engines, since section 4 has a .NET candidate for each. WebAssembly would add a runtime to each host that is heavier than the code it would carry, for the libraries at least. Translating Java source to C# gives a draft once and nothing for the second change, so it is not a mechanism.

### 5.6 Generate from a model, with formal methods

- **Generated cases.** A model of the write protocol and one of the run protocol, each generating sequences into the kit. The registry's invariants and the writer's rule that a receipt present means a command applied are exactly what a model states. This serves Java today.
- **A generated kernel.** The candidate is larger than version 0.1 said, about 5,000 lines, and its best part is the caller libraries: small, pure, specified, and already written twice with drift. The evaluator plan's EV-2 compares Isabelle exporting to Scala, a prototype F# target, and Dafny compiling to Java, C#, JavaScript and Python. A route that reaches Java, C# and Python would replace three hand-written libraries with one source, where a .NET port adds a third. Against it: the minting library's rule of no runtime dependency, which a generated runtime library breaks, and the fact that the risky parts are externs in any case, SHA-256, Unicode normalisation, regular expressions and RDF terms, written by hand a platform.

- *Design.* One generation stack in the repository, chosen by the evaluator plan. This unit offers candidates to it and builds none of its own.
- *Cost.* Unknown until EV-2 scores a stack. The honest position is that the libraries are the first place a generated kernel could beat a hand port, and the studio's write path the second.

### 5.7 Traps a C# port must be held to by a check

The reading collected the places where C# differs silently from the Java it would be ported from. A porting guide is not enough, since a standard nothing checks is forgotten.

- **Ordering.** .NET's default string comparison is culture-sensitive, and the code needs three explicit orders. An analyzer can refuse a comparison with no stated comparer.
- **Normalisation.** `string.Normalize` follows the host's ICU, where minting pins Unicode 16.0.0. NFC and NFKC may need pinned tables, which is a decision that touches Java and Python too.
- **Text.** `Trim` is Unicode where Java's `trim` is not. `\d`, `\s` and `\b` are Unicode in .NET and ASCII in Java. A .NET match is unanchored where Java's `matches` is whole-string. Java's URL decoder throws on a bad escape and .NET's does not, and several 400s depend on it.
- **Time and numbers.** A round-trip timestamp prints seven fraction digits in .NET. `Long.parseLong` accepts a leading plus sign.
- **Concurrency.** A lock cannot span an `await`. `ConcurrentDictionary` has no atomic compute.
- **Equality.** A C# record holding a collection compares it by reference, where the Java records rely on structural equality for map keys and trace comparison.

### 5.8 The order of worth

1. Close the contract (5.1). Nothing else is safe without it, and it helps the three languages we have.
2. The kit (5.2), seam by seam, the libraries' vectors first.
3. Generation of the declarative layer (5.3).
4. Explicit kernels in Java (5.4).
5. The ports, smallest and most specified first.
6. Generated cases (5.6), then the kernel assessment to the evaluator plan.

Half of this needs no .NET and stands if .NET is never built.

## 6. Risks

- **The engines.** Each .NET candidate is unproven on our fixtures. The JOLT port has had no commit for seven years, the Saxon editions differ by a major version between the two sides, and a simulation through a server may not fit a step's budget.
- **Skolem names.** Two writers that name a blank node differently churn every blank node of a part each time they alternate. The form must be specified before a second writer exists.
- **The target moves.** `studio-visual-authoring` changes these modules daily.
- **A kit believed and thin.** The libraries' vectors already show it.
- **Hooks that leak.** A test profile reachable in production is a hole.
- **Porting what nothing runs.** A .NET copy of a library with an untested JDBC class doubles code that has never worked.

## 7. Questions for the maintainer

DN-Q1 to DN-Q11 are version 0.1's, with leanings revised where the reading changed them. DN-Q12 to DN-Q16 are new.

**DN-Q1. What does "all the Java services" cover?** (a) Everything in section 2.1's table. (b) The live code: the three processes, core, authoring, `mork-transforms`, the used half of the outbox and the two caller libraries, with the five unrun libraries ported when something first runs them, and the migration, the deprecated reply route and the unused outbox never. (c) The caller libraries and clients only. Leaning (b), revised from (a), since a port of code nothing runs has nothing to be held to. **Open.**

**DN-Q2. Must components of the two implementations mix in one deployment?** (a) Yes. (b) No. Leaning (a). The partition is arithmetic, so the cost is DN-Q12's and the consumer probes. **Open.**

**DN-Q3. Is Java the reference while both exist?** (a) Yes, with a ledger: each difference a port meets is classed as contract or accident, and an accident is fixed in Java and never copied. (b) Neither is. Leaning (a). **Open.**

**DN-Q4. Which engine does a .NET simulation run on?** (a) Jena through the store's server or a scratch one, so an author sees the store's engine whichever worker answers. (b) dotNetRDF's in-memory engine, named in the display as the Python worker names Oxigraph. (c) The JVM run worker keeps the simulators and a .NET run worker takes the transforms and the samples. Leaning: decided by the spike of section 4, with (a) preferred if a step fits its budget, since it is what decision 12 gives as its reason. **Open.**

**DN-Q5. Which XSLT and JOLT engines does .NET use, and do the two sides run the same version?** (a) SaxonCS-HE and Jolt.Net as they are, if the spike's fixtures pass. (b) SaxonCS-HE, and the three JOLT operations our compiler emits kept here, as a fork of the port or written anew, since the port is unmaintained. (c) Either, with the Java side moved to Saxon 13 so the two run one version. Leaning (b) with (c), to be confirmed by the spike. A .NET service then converts a document in process as the Java one does. **Open.**

**DN-Q6. Where does .NET code live, and on what toolchain?** `packages/<library>/dotnet` for the libraries, following ADR-A84 and ADR-A132. For platform modules, (a) one solution under `platform/dotnet/`, (b) a folder in each Maven module, (c) a new root. Leaning (a), by an accepted decision. C#, the SDK pinned in `mise.toml`, and analyzers for section 5.7 as checks. **Open.**

**DN-Q7. Is the contract closed and the kit built before any .NET service?** (a) Yes. (b) The .NET service gets tests of its own. Leaning (a). **Open.**

**DN-Q8. Is the declarative layer generated for Java and Python too?** (a) Yes, replacing the hand copies. (b) For .NET only. Leaning (a), after `studio-visual-authoring` merges, with the topology through the multi-store unit's emitter. **Open.**

**DN-Q9. Do formal methods enter this unit, and how far?** (a) Models that generate cases, and an assessment of a generated kernel handed to the evaluator plan, the caller libraries first. (b) Also a generated kernel built here. (c) Neither. Leaning (a). **Open.**

**DN-Q10. What is the rule once a pair exists?** (a) A slice that changes a paired module changes both, or records the lag in a manifest a check reads, and the case comes first. (b) .NET follows at its own pace. Leaning (a). **Open.**

**DN-Q11. Are the .NET libraries published?** Leaning: built and versioned so that publishing is one step, and published when the release policy ADR-A136 waits on exists. **Open.**

**DN-Q12. What is a skolem name, as a stated form?** (a) Specify the form the Java gives today, ARQ's formatting included, and have .NET reproduce it. (b) Change the form to canonical N-Triples in the contract and in Java, with a one-time rename of stored blank nodes. (c) Leave it to each implementation and accept churn in the patch log when writers alternate. Leaning (b), since (a) binds the contract to one library's printer for good. It is needed before a second writer and can be decided without one. **Open.**

**DN-Q13. Does minting pin Unicode normalisation?** (a) Yes, NFC and NFKC from pinned tables in every language, as the other steps already are. (b) No, the host's normaliser, with a guard on its Unicode version. Leaning (a) if the probe shows the hosts differ, since a minted IRI must not depend on a machine's ICU. **Open.**

**DN-Q14. Is a test profile part of conformance?** A fixed clock, a counted id source and a recording bus are what 130 of the service's tests need. (a) Yes, stated in the contract, refused unless a setting names it, and never on in a deployment. (b) No, and those tests stay per implementation. Leaning (a). **Open.**

**DN-Q15. What does an expected frame say where the text is an engine's?** A step's printed request, the engine name and an exception's message are in golden frames today. (a) A case compares the fields the contract defines and treats engine text as opaque. (b) Expected text is kept an engine. Leaning (a), which also settles what the browser suite's fixtures may assert. **Open.**

**DN-Q16. Does the .NET persistence caller depend on an RDF library?** The Java one uses Jena only to read a compiled profile, to unescape one literal and to adapt Jena terms. (a) No dependency, with the compiler emitting the contract in a form read without one. (b) dotNetRDF. Leaning (a), which would also free the Java and Python libraries of theirs. **Open.**

## 8. Findings about the Java as it stands

For the maintainer, from the reading, none changed on this branch.

- **A PATCH body is probably never read by the HTTP adapter** (`StudioHttpServer.api` reads a body for POST and PUT). Read, not run.
- **The parent pom pins Jena 5.1.0 where the studio uses 6.2.0**, so `semantic-dataset-fuseki` builds against another Jena.
- **`RequestDigest` upper-cases with the default locale**, which is wrong under a Turkish locale.
- **A batch that always fails blocks every partition its writer holds**, since the writer retries without end.
- **`JdbcReleaseLedger` differs from the in-memory ledger** and has never run.
- **Three JSON writers are in use in the service**, and two hand-built ones escape only a backslash and a quote.
- **`describeTerm` answers 500 on malformed staged JSON**, and the MCP session map is capped and never evicted.
- **The knowledge index's store was corrupted during this session**, when several readers asked it at once and each began a rebuild. It was rebuilt afterwards.

## 9. What this sketch does not cover

How LATTICE supports more than one natural language (PDD-10). A client SDK for the generated persistence operations (BL-06). The evaluator's core on .NET, which is the evaluator implementation plan's.
