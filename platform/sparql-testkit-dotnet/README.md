<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# SPARQL Testkit for dotNetRDF

**Test-only.** No product module may depend on this program, and no runtime code may reach dotNetRDF through it. It is the engine behind `tools/testing/dotnetrdf`, the fourth engine of the conformance runs ([ADR-A157](../../docs/architecture/decisions/ADR-A157-dotnetrdf-conformance-engine.md), [ADR-A125](../../docs/architecture/decisions/ADR-A125-test-support-tooling.md)), and the sibling of the Jena kit in [`platform/sparql-testkit`](../sparql-testkit/README.md), whose protocol it speaks request for request. It is not a store SPI and carries no promise to adopters.

The program is C# on .NET 10. It wraps [dotNetRDF](https://github.com/dotnetrdf/dotnetrdf) 3.5.2, the package `dotNetRdf.Core` alone, which holds the Leviathan query and update engine over the in-memory triple store, and the N-Quads and TriG parsers. It does not use dotNetRDF's reasoners, persistent stores, storage connectors or the experimental Pull engine, and does not reference their packages.

```bash
dotnet src/SparqlTestkit/bin/Release/net10.0/SparqlTestkit.dll serve
```

keeps one process for many requests. Each line on standard input is one JSON request and each is answered by one line on standard output. A request that fails is answered `{"error": "..."}` and does not end the server, which ends when standard input does. Anything a library prints goes to standard error.

| Request | Answer |
|---|---|
| `{"op": "load", "format": "nquads" or "trig", "data": "..."}` | `{"result": "ok"}`. A blank node label is the same node in every load |
| `{"op": "query", "text": "..."}` | `{"form": "select" or "ask", "result": {...}}` in SPARQL 1.1 JSON results, or `{"form": "graph", "result": "..."}` in N-Triples for CONSTRUCT and DESCRIBE |
| `{"op": "update", "text": "..."}` | `{"result": "ok"}` |
| `{"op": "reset"}` | `{"result": "ok"}`, every graph emptied |
| `{"op": "drop"}` | `{"result": "ok"}`, the dataset forgotten |

A request may add `"dataset": "name"` for a dataset of its own, created empty on first use. Without it the request is for the dataset `default`.

## Where dotNetRDF gives less than the protocol needs

- **A failed update.** dotNetRDF's update processor applies each operation as it goes and has no rollback, so an update whose later operation fails would leave the earlier ones in the dataset. The kit runs every update on a copy of the dataset, graph by graph, and replaces the dataset with the copy only when every operation has succeeded. The cost is one copy of the dataset per update, which suits tests and not a benchmark of update cost.
- **A failed load.** The kit parses the whole text into a list of quads first and changes the dataset only when the parse has succeeded.
- **The same blank node in every load.** The parsers keep the label of a blank node as the node's identity, so the same label in two loads is the same node. The kit relies on that and the tests check it. A blank node that an update's `INSERT DATA` or a template creates is a new node each time, as the specification says.
- **The default graph.** The dataset is dotNetRDF's in-memory dataset without the union default graph option, so a query's default graph is the graph with no name and never the union of the named graphs.
- **Order of the variables.** dotNetRDF's result set does not keep the order in which a SELECT names its variables, so the kit writes the JSON results itself, with `head.vars` in the query's order and a variable a solution does not bind left out of it.
- **A stack overflow cannot be caught in .NET.** The server runs on a thread with a large stack, so a deeply nested query is more likely to fail with an error than to end the process. A process that does end is reported by the Python driver as a server that ended.

dotNetRDF's query parser is given the SPARQL 1.1 syntax mode, so its own extensions to the language are refused as syntax errors.

## Packages

Package versions are exact, each in the bracket form of NuGet's version range, and each project has a committed `packages.lock.json`. The tasks restore with `--locked-mode`, so a restore that would change a lock file fails. A version moves in a change of its own, with the conformance run repeated ([ADR-A157](../../docs/architecture/decisions/ADR-A157-dotnetrdf-conformance-engine.md), decision 4). To move one, change the version, run `dotnet restore --force-evaluate` in the project's folder through `mise exec dotnet@10.0 --`, and commit the lock file with it.

`dotNetRdf.Core` brings AngleSharp for the HTML parsing of RDFa, which the kit never calls. NuGet reports an advisory against the pinned AngleSharp release as a warning, which the build keeps visible and does not turn into an error.

## Build and test

The .NET SDK is a tool of these tasks alone, which `mise` pins on them, and `mise run bootstrap` does not build the kit.

```bash
mise run bootstrap:sparql-testkit-dotnet   # restore from the lock file and build the program in Release
mise run check:sparql-testkit-dotnet       # restore, build and run the xUnit tests in tests/SparqlTestkit.Tests
```

The built program is `src/SparqlTestkit/bin/Release/net10.0/SparqlTestkit.dll`. `bin/` and `obj/` are ignored by git.
