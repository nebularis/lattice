<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: DN-0k, dotNetRDF as a fourth conformance engine

**Builds on:** ADR-A157, with ADR-A125 and the Jena kit as the model.

## Invariant

The dotNetRDF kit speaks the Jena kit's protocol and nothing else, so a store that drives it answers a query, an update, a load and a drop as the Jena store does. An update that fails leaves the dataset as it was, and a load that fails to parse applies nothing. A conformance suite runs on dotNetRDF only where it has a per-engine way to record a divergence, and each divergence it records names a finding. A suite with no such way leaves dotNetRDF out of its task and says which cases failed. `check` does not build or run the kit, and `mise run bootstrap` does not build it.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| DN0k-01 | the kit's 13 unit tests / `check:sparql-testkit-dotnet` / all pass, with a locked restore | L3 | + |
| DN0k-02 | an update that fails after its first operation / the dataset is read / it is as it was before the update | L3 | + |
| DN0k-03 | a load whose text fails to parse part way / the dataset is read / it is empty | L3 | + |
| DN0k-04 | a SELECT with variables in a stated order / the JSON head / the variables are in query order | L3 | + |
| DN0k-05 | a CONSTRUCT with a plain literal / the N-Triples / the literal has no datatype suffix | L3 | + |
| DN0k-06 | the package's 15 tests / `check:testing-dotnetrdf` / all pass, and the kit is found by the catalogue reader | L5 | + |
| DN0k-07 | every probe of `sparql_probes` / run on four engines / each column holds, with a finding named for each dotNetRDF cell that differs | L5 | + |
| DN0k-08 | the MORK compilers suite / `check:mork-compilers-conformance:dotnetrdf` / it passes with no expectation changed | L5 | + |
| DN0k-09 | the reference-eligibility suite / `check:reference-eligibility-conformance:dotnetrdf` / it passes with no expectation changed | L5 | + |
| DN0k-10 | the persistence suite on dotNetRDF / the engine named in `PERSISTENCE_ENGINES` / about 118 cases fail, so the engine is not in the task's list | L5 | - |
| DN0k-11 | `check:persistence-conformance` with the changes to the harness / rdflib, Oxigraph and Jena / it passes as it did before | L5 | + |
| DN0k-12 | the persistence-store-probes benchmark / dotNetRDF added / it runs its four forms on four engines and fails on a wrong count only | L5 | + |

## One command

```bash
mise run check:sparql-testkit-dotnet
mise run check:testing-dotnetrdf
mise run check:sparql-probes-conformance
mise run check:mork-compilers-conformance:dotnetrdf
mise run check:reference-eligibility-conformance:dotnetrdf
mise run check:persistence-conformance
mise run check:persistence-store-probes
```

The first run of a task that starts the kit needs the .NET SDK, which mise installs per task, and the NuGet package restore. `mise run bootstrap:sparql-testkit-dotnet` builds the kit and is not part of `bootstrap`.

## Artefacts

`platform/sparql-testkit-dotnet/` (`Directory.Build.props`, `README.md`, `src/SparqlTestkit/` with `Kit.cs`, `Program.cs`, the project and its `packages.lock.json`, and `tests/SparqlTestkit.Tests/`), `tools/testing/dotnetrdf/` (`DotNetRdfStore`, `available()`, its README and tests), `tools/testing/sparql_probes` (the registry, `run_query`, a dotNetRDF column for every probe), `tools/mork_compilers/src/mork_compilers/engines.py`, `tools/persistence/tests/` (the engine list, `conftest.py` and the five cases that follow the existing per-engine mechanism), `benchmark/persistence-store-probes/check.py`, `mise.toml`, `.gitignore`, `REUSE.toml`, `repository-catalogue.md` and `docs/architecture/triple-store-discovery.md` (TSD-81 to TSD-87).

## Deliberate non-coverage

The persistence suite on dotNetRDF, which has no per-engine way to record the generic assertions and fails about 118 cases, by test family and not by case (the per-case classification plugin failed under xdist and was dropped). The `sparql-constraint-query-cost` benchmark, whose engines must agree or the check fails, so adding dotNetRDF would need the cases that diverge recorded per engine first, with the findings above as their reasons. The kit's update copies the dataset to roll back, a cost that grows with the dataset and that the benchmark's forms do not reach. Windows. Entries for TSD-81 to TSD-87 in the Вивід domain, which the maintainer records. The `identifiers` hook check does not know TSD-75 to TSD-79, so commits of this slice skip it and say so.

## Handoff

**Built and run up to 2026-12-03 in a cloud session** on `claude/dotnet-engine-kit`, Linux x86_64 with 4 logical cores, Python 3.14.10, .NET SDK 10.0.404 with runtime 10.0.15, dotNetRDF (`dotNetRdf.Core`) 3.5.2, pyoxigraph 0.5.13, rdflib 7.6.0 and Apache Jena 5.1.0. Autonomous mode. Nothing is committed.

| Command | Result |
|---|---|
| `mise run check:sparql-testkit-dotnet` | 13 passed, 0 failed, 3 s |
| `mise run check:testing-dotnetrdf` | 15 passed, 1.6 s |
| `mise run check:sparql-probes-conformance` | 81 passed, 19.3 s |
| `mise run check:mork-compilers-conformance:dotnetrdf` | 195 passed, 31.3 s, where the Jena subtask took 31.5 s |
| `mise run check:reference-eligibility-conformance:dotnetrdf` | passed, 74.8 s, where Jena took 77.9 s and rdflib 83.5 s |
| `mise run check:persistence-conformance` (rdflib, Oxigraph and Jena) | 5821 passed, 16 skipped, 246.8 s. The 16 skips are the existing rows-replace and absent-engine skips, none of them dotNetRDF |
| `mise run check:persistence-store-probes` | 9 passed in 6.5 s, then the benchmark in 465 s |

The time dotNetRDF adds to a conformance task is about 2 s in the probes, about 0 s in the MORK compilers suite and 75 s in the eligibility suite, which runs as its own subtask beside the others. It adds nothing to `check` or to `bootstrap`.

The persistence-store-probes figures, as the ratio of the time over many graphs to the time over one graph. dotNetRDF gave 63.5 for bind-optional and 149.7 for values-optional against 1.0 and 0.8 on Jena, 49.1 and 46.8 on Oxigraph and 1.6 and 1.5 on rdflib. The join and constant forms were 0.9 and 1.0 on dotNetRDF. A graph variable bound outside an OPTIONAL therefore costs as much on dotNetRDF as on Oxigraph, with the absolute time of the many-graph read at about 1 s.

**Divergences recorded**, each with its finding. TSD-81, a group of only a filter joined with a pattern that matches nothing returns the one empty solution. TSD-82, `ENCODE_FOR_URI` returns a language-tagged literal with no text. TSD-83, an aggregate inside an expression is evaluated once for each solution, and `COUNT(DISTINCT)` over no rows has no row. TSD-84, an error is skipped in `SUM` and `GROUP_CONCAT`, corrected on 2026-12-04 from a first text that also named `Max` and `COUNT(expr)`, which are no departure (TSD-43). TSD-85, a BIND does not see the variable of a VALUES block before it. TSD-86, a BIND after a triple pattern with no full stop is refused. TSD-87, the quotient of two integers is an integer when it is exact. The expected result of each is the dotNetRDF result, in the probes' per-engine columns and the persistence suite's `_pick` and `engines.CURRENT` cases.

**The persistence suite on dotNetRDF** has no per-engine way for its generic assertions, so `dotnetrdf` is not in `PERSISTENCE_ENGINES` for `check:persistence-conformance`, and a comment above the task says why. The failing cases are in the families that read an aggregate inside an expression (TSD-83), join a filter-only group (TSD-81), bind after VALUES (TSD-85) or write a BIND with no full stop (TSD-86). The attribution is by family and was not confirmed case by case.

**The persistence suite on dotNetRDF, 2026-12-04.** The 117 failing cases were classified into eight causes, each reduced to a minimal query run on four engines. TSD-81 was widened, TSD-88 to TSD-91 were added with a probe each, and TSD-82 states its cause from the engine's source. `tools/persistence/tests/engine_expectations.py` holds 129 rows, each a strict expected failure on dotNetRDF naming its findings, and two tests of `test_rows_replace.py` that checked several cases are parametrised, which is why the rows outnumber the first run's failures. Commands run on 2026-12-04 and read in full. `mise run check:sparql-probes-conformance`, 87 passed with 1785 subtests. `mise run check:persistence-conformance` on rdflib, Oxigraph, Jena and dotNetRDF, 6206 passed, 40 skipped, 120 xfailed, no failure and no unexpected pass, 237 s. The suite on dotNetRDF alone, 4884 passed, 129 xfailed, none skipped, 159 s. The 40 skips are one existing skip, the rows replace not selected for rdflib (TSD-01), and were 16 before the two tests were split. The four-engine run has fewer expected failures than the table has rows because a test with no engine parameter runs on the first engine of the list, which is rdflib there. The section above that says dotNetRDF is not in `PERSISTENCE_ENGINES` describes the first build and no longer holds. The maintainer accepted the addendum of 2026-12-04 to ADR-A157 the same day. Changing the generated forms is a slice of the `multi-store-architecture` unit, planned on that unit's branch.

**Notes on the work.** NU1902 (an advisory on AngleSharp, which dotNetRDF pulls in) is an error under warnings as errors, so `Directory.Build.props` leaves that one warning a warning and the kit's README says so. The SDK is pinned in each task that starts the kit, since mise has no repository-wide pin for it. The ADR-A157 assumption that the SDK host is reachable did not hold at first and the maintainer allowed it. A shared compiler or MSBuild server left alive by a task stops the shell, so the tasks set `UseSharedCompilation=false` and `MSBUILDDISABLENODEREUSE=1`.

**Hook.** Commits of this slice up to 2026-12-04 skipped the `identifiers` hook check, since the findings of this slice were not yet in the domain. The domain holds them at its tag `v0.1.1`, the store-discovery record links each there, and the check passes with no skip from then on. They were first numbered from TSD-80, which the domain already holds for another finding, and were renumbered TSD-81 to TSD-87 in a commit of their own.

Not run: `check:sparql-constraint-query-cost` on dotNetRDF, the Windows quick tasks, and the knowledge, work, roadmap and normalise tasks, which another session shares the index of.

## Results

Not yet verified by the maintainer.
