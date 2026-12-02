<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# .NET versions of the Java services - Status

**Unit ID:** `dotnet-services`
**Status:** planned
**Last updated:** 2026-12-02
**Plan:** [dotnet-services.md](../plans/dotnet-services.md)
**Sketch:** [dotnet-services.md](../sketches/dotnet-services.md)

## Current position

The maintainer asked on 2026-12-02 for a sketch, a plan and a backlog entry on providing .NET versions of all the Java services, with a view on whether code generation, with formal methods or without, can reduce the cost of two codebases. Nothing is built. The sketch and the plan were written the same day from a reading of the Java modules, the contracts and the studio harness on this tree, and they are proposed for review.

The sketch's main findings are that at most about 14% of the studio's Java is of a declarative kind a generator could take, that the service's tests are larger than the service and are the part most worth writing once, and that XSLT 3.0, JOLT and RELAX NG have no free .NET equal that we know of. Every claim about a .NET library is unverified until DN-0 probes it.

**Next action:** the maintainer's answers to DN-Q1 to DN-Q11 in the sketch's section 7. DN-Q1, DN-Q2, DN-Q7 and DN-Q10 open phase 1, which needs no .NET and can start on the Java studio alone.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| DN-0 | probes of each .NET equivalent, each run and recorded | planned | DN-Q1 |
| DN-1 | a decision record on layout, toolchain, parity and the engine gaps, with an empty solution that builds | planned | DN-0 |
| DN-2a | the harness names an implementation for each component of a topology | planned |  |
| DN-2b | the service's API cases as data, with a runner over a base URL | planned | DN-2a |
| DN-2c | write cases and run cases, with runners over the broker | planned | DN-2a |
| DN-3 | the parity manifest, the pair rule and `check:parity` | planned |  |
| DN-4 | the minting library for .NET, held to the vectors | planned | DN-1 |
| DN-5 | the persistence caller library for .NET, held to the vectors | planned | DN-0, DN-1 |
| DN-6a | vocabulary terms, graph IRIs and the AMQP topology generated for Java and C# | planned | DN-1, `studio-visual-authoring` merged |
| DN-6b | wire types, codecs and settings generated from the contracts | planned | DN-6a, ADR-A135 accepted |
| DN-7a | the core's store, model, commands and codec in .NET | planned | DN-5, DN-6b |
| DN-7b | `Writer` in .NET | planned | DN-7a, DN-2c |
| DN-8 | the writer process, milestone M1 | planned | DN-7b, DN-2a |
| DN-9a | the HTTP server, the refusals and the authenticators | planned | DN-7a, DN-2b |
| DN-9b | the API's routes | planned | DN-9a |
| DN-9c | the MCP endpoint | planned | DN-9b |
| DN-9d | the job bus, the run registry and the relay, milestone M2 | planned | DN-9b, DN-2c |
| DN-10 | `mork-transforms` in .NET | planned | DN-1 |
| DN-11 | the run worker, milestone M3 | planned | DN-10, DN-9d |
| DN-12 | the authoring library | planned | DN-10 |
| DN-13 | the outbox, the dataset SPI with its Fuseki adapter, and the graph access policy | planned | DN-1 |
| DN-14 | release integration and the surface workflow | planned | DN-13 |
| DN-15 | a model of the write protocol that generates cases | planned | DN-2c |
| DN-16 | a model of the run protocol that generates cases | planned | DN-15 |
| DN-17 | an assessment of the write kernel as a generated core, for the evaluator plan | planned | EV-3 |
| DN-18 | Compose images, `studio:up`, the guides and the release note for the .NET components | planned | DN-11 |

## History

- 2026-12-02: the sketch and the plan written at the maintainer's request and proposed for review, with BL-28 in the backlog until the plan is accepted. DN-Q1 to DN-Q11 raised, all open. No .NET tool was run in the session that wrote them, so the sketch marks each claim about a .NET library as a hypothesis for DN-0.
- 2026-12-02: the commit that adds these documents skipped the hook's `identifiers` check alone, with `LATTICE_HOOKS_SKIP=identifiers`. The check failed on TSD-75 to TSD-79, which the triple-store record moves to the `triple-stores` domain and which the copy of that domain on the machine that wrote this did not define. The same five errors are reported on the tree without these documents, and no identifier these documents cite is among them. Every other hook check passed. `mise run check:identifiers` is to be run again on a machine whose domain is current.
