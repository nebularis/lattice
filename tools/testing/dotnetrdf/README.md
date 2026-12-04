<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# lattice-testing-dotnetrdf

An in-memory [dotNetRDF](https://github.com/dotnetrdf/dotnetrdf) quad store for LATTICE's tests, checks and benchmarks ([ADR-A157](../../../docs/architecture/decisions/ADR-A157-dotnetrdf-conformance-engine.md), [ADR-A125](../../../docs/architecture/decisions/ADR-A125-test-support-tooling.md)). It is the fourth engine of a conformance run, beside rdflib, [Oxigraph](../oxigraph/README.md) and [Apache Jena](../jena/README.md), so that a divergence between two engines can be told from a departure from the specification.

It is **not a store SPI** and **not a runtime backend**. Its methods carry no promise to adopters, and only tests, checks and benchmarks import it.

## What it does

`DotNetRdfStore` has the methods of `JenaStore` (`add`, `add_all`, `remove_graph`, `update`, `select`, `solutions`, `quads`, `count`, `load`, `ask`, `construct`, `reset`, `close`, and the same `$name` parameter substitution). Like `JenaStore` it speaks rdflib terms in and out, and `quads()` returns `Quad(subject, predicate, object, graph)` with `graph` None for the default graph.

The engine is [`platform/sparql-testkit-dotnet`](../../../platform/sparql-testkit-dotnet/README.md), a .NET program this package starts once per Python process (the pattern of the reasoning kit, [ADR-A83](../../../docs/architecture/decisions/ADR-A83-test-only-reasoning-engine-isolation.md)). Each `DotNetRdfStore` has a dataset of its own in that process. An error the engine reports, such as a query that does not parse, is a `DotNetRdfError`. A request that fails changes nothing.

The pipe client is a copy of the one in `lattice_testing_jena`, not an import of it, so that a change to either package cannot change the other's behaviour. A change to the protocol is made in both.

`available()` is false when the program is not built or there is no `dotnet` on the path, and a test skips. `LATTICE_SPARQL_TESTKIT_DOTNET` overrides the path of `SparqlTestkit.dll`, `LATTICE_SPARQL_TESTKIT_DOTNET_TIMEOUT` (seconds, default 300) bounds one call, and `LATTICE_SPARQL_TESTKIT_DOTNET_OPTIONS` sets the options given to `dotnet` before the program, none by default. The .NET SDK is a tool of the `mise` tasks that build and run the kit, so a task that runs a suite on this engine pins it too.

## Install and run

```bash
mise run bootstrap:testing-dotnetrdf   # builds the kit and installs this package
mise run check:testing-dotnetrdf       # this package's own tests
```
