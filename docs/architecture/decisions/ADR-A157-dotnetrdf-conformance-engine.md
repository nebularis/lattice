<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A157: dotNetRDF as a conformance engine, and a .NET SDK for tests alone

**Status:** Accepted, 2026-12-03
**Date:** 2026-12-03
**Related:** [ADR-A125](ADR-A125-test-support-tooling.md) (test-support tooling, and its addenda on conformance runs and the Jena kit), [ADR-A124](ADR-A124-benchmark-root.md) (benchmarks), [ADR-A83](ADR-A83-test-only-reasoning-engine-isolation.md) (a test-only engine behind a pipe), [ADR-A29](ADR-A29-repository-toolchain-and-environment-boundary.md) (`mise` is the one entry point), [ADR-A77](ADR-A77-repository-topology-and-documentation-governance.md) (a new kind of directory needs a decision)
**Unit:** [`dotnet-services`](../../developer/plans/dotnet-services.md), slice DN-0k

## Context

The conformance runs execute generated SPARQL and the engine probes on rdflib, Oxigraph and Apache Jena ARQ (ADR-A125, addenda of 2026-10-21 and 2026-10-27). Each engine added so far has found queries that rested on one engine's reading of the specification, and the addendum of 2026-10-21 foresaw more engines joining the run and none joining `check`.

Three of the engines are one Python library, one Rust library and one JVM library. None is a .NET library. A project built on LATTICE that runs on .NET and holds its graphs in memory has one maintained open-source choice for SPARQL, [dotNetRDF](https://github.com/dotnetrdf/dotnetrdf) (MIT), whose in-memory query engine is called Leviathan. Whether Leviathan evaluates LATTICE's generated SPARQL as the specification says, and at what cost, is not known to us. Our own experience of the library covers its graph interface, parsers and reasoners, and never its SPARQL engine. The `dotnet-services` sketch names the same engine as a candidate for a simulation in memory and plans a probe of it.

Running the conformance corpus on it answers the question with the evidence we already trust for the other three. It needs two things this repository does not have, a .NET SDK and a .NET project, and a decision is due for both (ADR-A29, ADR-A77).

The wider questions of the `dotnet-services` unit, where product .NET code lives, its language and naming, its analyzers and the level of parity, stay with that unit's own decision record. This record decides nothing about them and is written so that none of them is prejudged.

## Decision

1. **dotNetRDF joins the conformance runs as a fourth engine, in memory only.** The engine is Leviathan over dotNetRDF's in-memory triple store, at one pinned version. It joins every conformance task that takes an engine list and `check:conformance`, and adds nothing to `check`, as decision 2 of the 2026-10-21 addendum says of each later engine. Its persistent stores, its connectors to other stores, its reasoners and its experimental query engine are not used.
2. **A test-only kit, a sibling of the Jena kit.** `platform/sparql-testkit-dotnet` is a console program that serves datasets over standard input and output and speaks the protocol of `platform/sparql-testkit`, request for request. `tools/testing/dotnetrdf` drives it from Python with the methods of `tools/testing/jena`. The rules of ADR-A125 hold for both. No product code depends on either, neither is a store SPI, and neither carries a promise to adopters.
3. **The .NET SDK is a tool of the kit's tasks alone.** `mise` pins it on the tasks that build and run the kit, as it pins Ruby on the documentation tasks, and never in the tool list every contributor installs. `mise run bootstrap` does not build the kit. A suite that finds the kit absent skips its dotNetRDF cases, and a conformance task requires it and names the task that builds it.
4. **Packages are restored from a lock file.** The kit states its package versions exactly and commits a lock file, and a restore that would change it fails. A version moves in a change of its own, with the conformance run repeated.
5. **A divergence is a finding and an expectation, never a skip.** Where dotNetRDF returns something the other engines do not, the case records what dotNetRDF is expected to return, with the id of a finding in the [store-discovery record](../triple-store-discovery.md) that says which reading the specification supports. A case that cannot run at all on dotNetRDF, such as one that exhausts a time bound, is recorded the same way.
6. **Benchmarks that take an engine list gain it, on demand.** They fail on a wrong result and never on time (ADR-A124). A figure states the engine version and the runtime version it ran on.
7. **What this does not decide.** dotNetRDF is not made an engine of any service, worker or tool by this record. Where product .NET code lives, and whether any is written, is the `dotnet-services` unit's decision.

## Consequences

- A fourth independent reading of each generated query, from a codebase unrelated to the other three, which is the purpose of a conformance run.
- Evidence for whoever builds on LATTICE in .NET, as rows in the store-discovery record, before any .NET product code exists.
- A second language runtime that tests can start, with a second package ecosystem to pin and to keep reachable where a registry is filtered. A machine without the SDK loses nothing in `check` and cannot run the full conformance run until `mise` has installed it.
- The first .NET project in the repository. Its build output is ignored by git, the repository catalogue gains its row and its built artefact, and the isolation check that refuses a dependency on a test kit outside test scope covers it once .NET product code exists. Until then the rule is kept by review.
- The conformance run takes longer by one engine. Its time is measured when the kit is built and stated in the slice's Validation Pack.
- The kit's language is C#, chosen because the kit is a short imperative program around one library. It sets no precedent for product code.

## Alternatives considered

- **Probe dotNetRDF in a spike only**, as the unit's plan first had it. A spike answers once and is not rerun when a generated query changes, which is what a conformance run is for.
- **Reach dotNetRDF from Python in process**, through a .NET bridge. It ties the Python environment to a runtime and breaks the isolation the pipe gives (ADR-A83).
- **Pin the SDK for everyone.** Simpler to describe, and every contributor then downloads an SDK that only the conformance run uses.
- **Wait for the unit's own decision record.** The questions it answers are wider and open, and this evidence informs two of them.

## Addendum, 2026-12-04: expected failures in the persistence suite

Accepted by the maintainer, 2026-12-04.

Decision 5 asked that a divergence be a finding and an expectation. The engine probes state an engine's own result for each case, which meets it. The persistence suite asserts one result for every engine, and 117 of its cases fail on dotNetRDF from eight causes, recorded as TSD-81 to TSD-83 and TSD-88 to TSD-91. This addendum says how that suite meets decision 5.

1. **One table of expected failures.** `tools/persistence/tests/engine_expectations.py` holds a row for each test that fails on one engine, keyed by the engine and the test, and each row names the findings that explain the failure and, where it can be stated, the exception the failure raises.
2. **A row is a strict expected failure on its engine alone.** A test that starts to pass there fails the run, so a row is removed when its cause is gone. A test that fails with another exception fails the run as well.
3. **A row is refused** where it names no finding, a finding that does not head the store-discovery record, an engine we do not have, or a test that no longer exists.
4. **A test that checks several cases is split** before it gets a row, so that a case which passes on the engine stays checked.
5. **A test that asserts an engine's own correct result** keeps the mechanism it has, the choice of an expected value by the current engine, and takes no row. The table is for a departure from the specification.
6. **dotNetRDF joins `check:persistence-conformance`** with the table in place.
7. **The generator's forms are not changed by this slice.** Five of the eight causes have a form that all four engines read alike. Changing the generated updates to those forms is a slice of the `multi-store-architecture` unit, planned among its fixes to running code, where each form is measured on the other engines first, and each row it makes pass is removed there.

