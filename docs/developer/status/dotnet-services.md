<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# .NET versions of the Java services - Status

**Unit ID:** `dotnet-services`
**Status:** built 2026-12-04
**Last updated:** 2026-12-03
**Plan:** [dotnet-services.md](../plans/dotnet-services.md)
**Sketch:** [dotnet-services.md](../sketches/dotnet-services.md)

## Current position

The maintainer asked on 2026-12-02 for a sketch, a plan and a backlog entry on providing .NET versions of all the Java services, with a view on whether code generation, with formal methods or without, can reduce the cost of two codebases, and then asked that the plan rest on a careful reading of all the Java source. Nothing is built. Version 0.2 of the sketch and the revised plan rest on a reading of every Java file in scope, main and test, on this tree.

The sketch's main findings are that the contract leaves much of the wire to the Java source, that the studio is already written in three languages with several facts copied by hand, that the service's tests move to shared cases by seam and only partly, that about 5,000 lines are pure logic of which the caller libraries are 2,800, and that each engine the Java embeds has a .NET candidate none of which is proven on our fixtures. Every claim about a .NET library is unverified until DN-0 probes it.

**Next action:** the maintainer's answers to DN-Q1 to DN-Q16 in the sketch's section 7. DN-Q1 opens DN-0, whose spike informs DN-Q4 and DN-Q5. DN-3b, the vectors the caller libraries lack, waits on nothing.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| DN-0 | probes of each .NET equivalent, and the engine spike: SaxonCS-HE, Jolt.Net, and a simulation on Jena through a server against dotNetRDF in memory | planned | DN-Q1 |
| DN-0k | a decision record, Proposed, and then dotNetRDF in memory as a fourth engine of the conformance runs and of the benchmarks that take an engine list, behind a test-only kit | built 2026-12-04 |  |
| DN-0p | the design-time compilers installed from the tree at a tag and run over a configuration that is not LATTICE's | built 2026-12-04 |  |
| DN-1 | a decision record on layout, toolchain, the level of all, parity and the reference, with analyzers as checks and an empty solution that builds | planned | DN-0 |
| DN-2a | the write wire as files: a schema for commands and replies, the limits, rules and name schemes as tables | planned | `studio-visual-authoring` merged |
| DN-2b | the HTTP wire as files: an OpenAPI document, the kind and target tables, the MCP catalogue, a table of refusals | planned | DN-2a |
| DN-2c | stated forms for a skolem name, a timestamp, each number's datatype and the three string orders | planned | DN-Q3, DN-Q12 |
| DN-3a | the harness names an implementation for each component, and the test profile | planned | DN-Q14 |
| DN-3b | vectors for what the caller libraries' vectors do not reach, moved under `contracts/` | planned |  |
| DN-3c | write cases at the writer's seam | planned | DN-2a, DN-3a |
| DN-3d | HTTP cases, the 55 plain ones and the 130 that need the profile | planned | DN-2b, DN-3a |
| DN-3e | run cases, a message in and frames out | planned | DN-3a, DN-Q15 |
| DN-3f | the parity manifest, the pair rule and `check:parity` | planned | DN-Q10 |
| DN-4a | constants and tables generated for Java, Python and C# | planned | DN-2a, DN-2b, MSA-I12's emitter |
| DN-4b | the frame type and validator, the command codec and the settings generated | planned | DN-4a, ADR-A135 accepted |
| DN-5a | `Writer`'s handlers as functions of a state and a command, in Java | planned | DN-3c |
| DN-5b | the run registry as a named state machine, in Java | planned | DN-3e |
| DN-6 | the minting library for .NET | planned | DN-1, DN-3b, DN-Q13 |
| DN-7 | the persistence caller library for .NET | planned | DN-1, DN-3b, DN-Q16 |
| DN-8a | the core's store, model, commands, codec and binder in .NET | planned | DN-7, DN-4b |
| DN-8b | `Writer` in .NET | planned | DN-8a, DN-5a |
| DN-8c | the writer process, milestone M1 | planned | DN-8b, DN-3a, DN-2c |
| DN-9a | the HTTP adapter, static files, the authenticators and the broker's authorisation backend | planned | DN-8a, DN-3d |
| DN-9b | the API's routes | planned | DN-9a |
| DN-9c | the MCP endpoint | planned | DN-9b |
| DN-9d | the job bus, the notifier, the run registry and the relay | planned | DN-9b, DN-5b, DN-3e |
| DN-9e | documents: validation, report and conversion, milestone M2 | planned | DN-9b, DN-Q5 |
| DN-10a | `mork-transforms` in .NET on the engines DN-Q5 chooses | planned | DN-1, DN-Q5 |
| DN-10b | the run worker's shell and kernel in .NET | planned | DN-10a, DN-8a, DN-3e |
| DN-10c | the simulator steps on the engine DN-Q4 chooses, milestone M3 | planned | DN-10b, DN-7, DN-Q4 |
| DN-11 | a model of the write protocol that generates cases | planned | DN-3c |
| DN-12 | a model of the run protocol that generates cases | planned | DN-5b, DN-11 |
| DN-13 | an assessment of a generated kernel, the caller libraries first, for the evaluator plan | planned | EV-2 or EV-3 |
| DN-14 | Compose images, `studio:up`, the guides and the release note for the .NET components | planned | DN-10c |
| DN-15 | a platform library nothing runs today, ported when something first runs it | planned | a first user |

## History

- 2026-12-02: the sketch and the plan written at the maintainer's request and proposed for review, with BL-28 in the backlog until the plan is accepted. DN-Q1 to DN-Q11 raised, all open. No .NET tool was run in the session that wrote them, so the sketch marks each claim about a .NET library as a hypothesis for DN-0.
- 2026-12-02: the commit that adds these documents skipped the hook's `identifiers` check alone, with `LATTICE_HOOKS_SKIP=identifiers`. The check failed on TSD-75 to TSD-79, which the triple-store record moves to the `triple-stores` domain and which the copy of that domain on the machine that wrote this did not define. The same five errors are reported on the tree without these documents, and no identifier these documents cite is among them. Every other hook check passed. `mise run check:identifiers` is to be run again on a machine whose domain is current.
- 2026-12-02: at the maintainer's request every Java file in scope was read in full, main and test, by six readers, one a module group, and the claims the sketch leans on most were checked against the source again. The sketch is version 0.2 and lists nine places where version 0.1 was wrong. The plan is revised to 31 slices: the contract is closed and the kit built on Java first, the kernels are made explicit in Java, and the run worker stays a JVM process by the leaning of DN-Q4. DN-Q12 to DN-Q16 raised. The reading found a probable defect, a PATCH body the HTTP adapter does not read, reported to the maintainer and not changed. The knowledge index's store was corrupted while several readers asked it at once, and was rebuilt. The commit of this revision skipped the hook's `identifiers` check alone, for the reason the entry above gives, the same five errors and no other.
- 2026-12-02: the maintainer corrected the sketch's section on engines. A simulation may run on Jena through a server, or on dotNetRDF's own engine if it is named, which ADR-A154's decision 12 allows and version 0.2 misread. Saxonica publishes a Home Edition for .NET, SaxonCS-HE 13.1.0, and a C# port of JOLT exists, Jolt.Net, unmaintained since 2019. The sketch is version 0.3, the run worker is in the goal again as DN-10a to DN-10c, and DN-0 gains the engine spike the maintainer asked for. The package pages and repositories were read. Saxonica's download page, dotNetRDF's documentation site and the second Jolt library's site were not, and are still to check. The commit skipped the hook's `identifiers` check alone, as before.
- 2026-12-03: slice DN-0k opened for dotNetRDF in memory as a fourth engine of the conformance runs. ADR-A157 was proposed and the maintainer accepted it the same day. The commits of the slice skipped the hook's `identifiers` check alone, for the reason the entry of 2026-12-02 gives.
- 2026-12-03: DN-0k built. dotNetRDF 3.5.2 runs the engine probes, the MORK compilers' tests and Eligibility's differential tests, and the store-probes benchmark. Seven divergences are TSD-81 to TSD-87. It is not in the persistence conformance task, where about 118 cases fail with no per-engine way to record them, which ADR-A157's decision 5 did not foresee. The [Validation Pack](../validation/DN-0k.md) has the runs.
- 2026-12-03: DN-0k marked building again. The 117 persistence cases that fail on dotNetRDF were classified into eight causes, four of them new. The maintainer agreed to record the new findings with probes, and to give the persistence suite a table of expected failures keyed by engine and test, each row naming its findings.
- 2026-12-04: DN-0k built again. dotNetRDF is in the persistence conformance task with a table of expected failures, 129 rows, each naming its findings. TSD-88 to TSD-91 are new and TSD-81 is wider. The four-engine run passed with 120 expected failures and none unexpected. An addendum to ADR-A157 is proposed. The generator's forms are a slice of `multi-store-architecture`, planned on that unit's branch among its fixes to running code.
- 2026-12-04: the maintainer accepted the addendum of 2026-12-04 to ADR-A157. The domain holds TSD-81 to TSD-91 at its tag `v0.1.1`, and the identifier check passes with no hook skipped.
- 2026-12-04: slice DN-0p planned at the maintainer's decision, for the first item of section 7 of the architecture description sketch. A first reading found the persistence compiler already a package whose command takes its configuration as paths, with the repository catalogue used by its build wrapper alone. It was not run from an install outside a checkout, and no other compiler was read.
- 2026-12-04: DN-0p built. Persistence, Vocabulary, Surface, the MORK compilers and `mork_rdf` were installed from the exported tree of a commit into clean environments and run in a folder with no checkout above it, and their outputs are byte-equal to the checkout's. Four expected failures name their assumptions. The persistence command needs `pyshacl`, which only its test extra declares (A1), `witness` counts the parents of `__file__` (A2), `--vectors` imports the minting library (A3), and `mork_rdf` needs a `MorkLayer` outside a checkout (A7). The Validation Pack lists each compiler and eight assumptions. No source changed.
- 2026-12-05: on `spi/multi-store-architecture`, after `main` was merged into it, DN-0p's expected failure for assumption A1 is removed. That branch imports the persistence witness module only in the `witness` subcommand, so the command starts without `pyshacl`, and the check gives 8 passed and 3 expected failures there. On `main` the expectation stays until that branch merges.
