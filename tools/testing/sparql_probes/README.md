<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# lattice-testing-sparql-probes

Probes of how SPARQL engines behave, for questions that are not about one tool ([ADR-A125](../../../docs/architecture/decisions/ADR-A125-test-support-tooling.md)). Each probe runs on rdflib, Oxigraph, Apache Jena ARQ and dotNetRDF, and records what each engine is expected to return, so a divergence between engines shows, and an engine that changes shows too. The findings are in [the store-discovery record](../../../docs/architecture/triple-store-discovery.md).

| Module | Holds |
|---|---|
| `sparql_probes.engines` | the registry of engines (`REGISTRY`), `run_query(graph, text, engine)` with rows that read the same on each, and `available()` |
| `sparql_probes.aggregate_error_cases` | the aggregate-over-an-error matrix ([TSD-43](../../../docs/architecture/triple-store-discovery.md)): data states, 13 aggregates, four remedies and a three-group probe |
| `sparql_probes.aggregate_error_expected` | what each engine returned for every case |
| `tests/test_aggregate_errors.py` | AE-01 to AE-27 |
| `tests/test_store_questions.py` | sub-selects and ordering of IRIs ([TSD-56](../../../docs/architecture/triple-store-discovery.md)), `FILTER NOT EXISTS` in a `GRAPH` block, blank node labels (TSD-54), rdflib's `n3()` (TSD-55) and `Max` over an unbound row, and the departures of dotNetRDF ([TSD-81](../../../docs/architecture/triple-store-discovery.md) to TSD-91), MSC5-01 to MSC5-30 |
| `tests/test_decision_read_set.py` | the profile read set's dependence on `?decision` and an ordering of a string against a number ([TSD-60](../../../docs/architecture/triple-store-discovery.md), TSD-61), MSC3-11 to MSC3-17 |

A probe takes the expected result per engine, so a test that cannot pass on one engine is an expectation for that engine with the finding's id, never a skip. To add an engine, add its name to `engines.REGISTRY` and a branch to `run_query`, then record its column.

```bash
mise run bootstrap:testing-sparql-probes   # this package, the Oxigraph, Jena and dotNetRDF engines, the Jena testkit jar and the dotNetRDF testkit
mise run check:sparql-probes-conformance   # every probe on all four engines (on demand and before a merge)
```
