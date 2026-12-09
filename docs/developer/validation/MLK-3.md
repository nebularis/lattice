<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: MLK-3, a join's conditions join on one bound term

**Slice:** MLK-3
**Unit:** [mork-lookup-keys](../status/mork-lookup-keys.md)
**Decision:** none new. The maintainer accepted the slice on 2026-12-09, on ADR-A23 with its addenda and MLK-1's forms

## Invariant

A query reshaped for cost returns the rows it returned (RDF-7). Every query `tools/mork_rdf` compiles for a join, under each comparison a condition can state, with several conditions, under a guard, on candidate evidence, under a limit on links and beneath a contextual datum, writes the triples and reports the findings its earlier text did, and stays SPARQL 1.1 that only reads. No query of a join costs more than the sum of its orders and its customers on Oxigraph 0.5.13 (TD-278, STD-020).

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| MLK3-01 | Given a scheme of each of fifteen kinds of join and a source with matched, unmatched and doubly matched orders, an order with two values, a blank node, an IRI, an ill-typed literal and a language-tagged one, when it is run as compiled now and with each query's earlier text, then the runs write the same triples and report the same findings | L4 | the rows are unchanged | `test_a_join_writes_and_reports_what_it_did_before_its_conditions_were_reshaped`, 15 cases pass | positive |
| MLK3-02 | Given the same schemes, when each query is inspected, then none compares text in a `FILTER` or binds with a bare `IF` or `STR`, and the unmatched check subtracts with a `MINUS` and holds no `FILTER NOT EXISTS` over the second class | L1 | the shape the cost rests on | `test_no_query_of_a_join_compares_in_a_filter_or_subtracts_with_a_not_exists`, 15 cases pass | negative |
| MLK3-03 | Given fourteen of the schemes, when each query is run on rdflib over the same data, then it gives the triples and the join checks of the run on Oxigraph | L4 | the text is SPARQL 1.1 with nothing engine-specific | `test_a_join_means_the_same_on_rdflib`, 14 cases pass | positive |
| MLK3-04 | Given the join and catalogue tests of earlier slices, when they run, then they pass with only the three assertions that name the filter form changed to name the new one | L4 | nothing earlier is loosened | `test_join.py` and `test_the_queries_mean_the_same_on_rdflib` pass | positive |
| MLK3-05 | Given 60 orders and 40 customers, when the benchmark measures three join cases, then every changed query's rows equal its earlier text's | L1 | the benchmark fails on a wrong result and never on time (ADR-A124) | `benchmark/mork-rdf-lookup-cost/test_check.py`, 3 pass | positive and negative |
| MLK3-06 | Given 500, 2,000 and 8,000 orders and as many customers, when each query of fifteen cases is run in both texts, then the rows are equal wherever both ran | L7 | the rows are unchanged at size | every printed line with two times ends `same`, exit 0 | positive |

## One command

```bash
mise run check:mork-rdf && MORK_LOOKUP_COST_QUICK=1 mise run check:mork-rdf-lookup-cost
```

Run from the repository root. About one minute for each. A pass is every test of `tools/mork_rdf` passed with none failed, then the benchmark's three tests passed and every line with two times ending `same` or naming an unchanged query, exit 0. The figures at 2,000 and 8,000 are in the benchmark's [README](../../../benchmark/mork-rdf-lookup-cost/README.md), from five parts of the join cases, each under two minutes.

## Results, run 2026-12-09

pyoxigraph 0.5.13 on Python 3.14.7, a laptop running macOS. The table of seconds by query, before and after, is in the benchmark's README. At 8,000 orders and 8,000 customers the earlier text of a cast took 4 to 17 s for each query, of a comparison of text more than 20 s for the unmatched check, which was not run past 500, and of a term comparison's unmatched check 17.4 s. Each compiled query takes 0.02 to 0.09 s.

**The compiled text of a lexical condition, after.** The first query's WHERE clause is the construct, and its earlier text compared `FILTER (STR(?v3) = STR(?v4))` over the two patterns.

```sparql
?f1 <http://example.org/src#code> ?v3 .
BIND (COALESCE(STR(?v3), false) AS ?text4)
{ SELECT DISTINCT ?f2 ?text4 WHERE { ?f2 a <http://example.org/src#Customer> . ?f2 <http://example.org/src#code> ?v5 . BIND (COALESCE(STR(?v5), true) AS ?text4) } }
```

Its unmatched check, before then after.

```sparql
FILTER NOT EXISTS { ?f9 a <http://example.org/src#Customer> . ?f9 <http://example.org/src#code> ?v10 . FILTER (STR(?v3) = STR(?v10)) }
MINUS { { SELECT DISTINCT ?f10 ?text4 WHERE { ?f10 a <http://example.org/src#Customer> . ?f10 <http://example.org/src#code> ?v11 . BIND (COALESCE(STR(?v11), true) AS ?text4) } } }
```

A cast, before then after.

```sparql
BIND (IF(isIRI(?v3), ?v3, STRDT(STR(?v3), <http://www.w3.org/2001/XMLSchema#integer>)) AS ?key4)
BIND (COALESCE(IF(isIRI(?v3), ?v3, STRDT(STR(?v3), <http://www.w3.org/2001/XMLSchema#integer>)), ?v3) AS ?key4)
```

**One shape tried first, and changed.** With the class pattern beside the sub-select, a key of a text and a term held by five regions took 3.7 s at 2,000 against the earlier text's 2.3 s, both with the square of the orders, since the optimiser joined the class pattern and the region before the text. With the class pattern inside the sub-select, 0.018 s at 2,000, with equal rows. That is the form built.

## Artefacts to inspect

- `tools/mork_rdf/src/mork_rdf/compile.py`, `_join_sides`, `join_frame`, `_by_count` and `joined`
- `tools/mork_rdf/tests/test_join_rows.py` and `tests/fixtures/join-before.json`, the earlier text, compiled at the commit the file names
- `benchmark/mork-rdf-lookup-cost/`, the join cases of `check.py` and its README
- `tools/mork_rdf/README.md` §7.10, §14 and §14.1
- `docs/developer/technical-debt.md`, TD-278

## Deliberate non-coverage

| Not covered | Covered by |
|---|---|
| any Oxigraph version but 0.5.13, and the cost on any other engine | nothing yet, TD-278 |
| the cost on rdflib | nothing. The runner uses Oxigraph alone |
| the cast to `xsd:string` on rdflib, which parses a plain literal and an `xsd:string` one apart | `test_join_rows.py` leaves it out, as `test_lookup_rows.py` does |
| the ill-typed literal on rdflib, which logs a traceback for each read of one | the Oxigraph run of MLK3-01 |
| a key whose two conditions are both low in distinct values | nothing. The cost then is the matches themselves |
| a cast of a value with no text, a blank node, outside a run | the runner names every blank node (README §12.2), so no run reads one |

## Handoff

Built 2026-12-09, in autonomous mode, on pyoxigraph 0.5.13, rdflib 7.6.0 and Python 3.14.7.

| Check | Result |
|---|---|
| `mise run check:mork-rdf` | 477 passed, none failed, 59 s. The 44 of `test_join_rows.py` are new, and three assertions of `test_join.py` that named the filter form now name the new one |
| `MORK_LOOKUP_COST_QUICK=1 mise run check:mork-rdf-lookup-cost` | its 3 tests passed, 78 lines `same` and 6 unchanged, exit 0, 51 s |
| the join cases at 500, 2,000 and 8,000, five parts | each exit 0, every compared pair of rows equal |
| `mise run work:normalise -- --apply`, `build:work`, `check:identifiers` | each ran, identifiers passed |

**Not run.** `mise run check`, the lookup cases at 2,000 and 8,000 again, the small sizes, `check:knowledge`, and anything on Jena or dotNetRDF.

**To check first.** `_join_sides` in `compile.py`, which now returns the class pattern with the node's side, and the three assertions of `test_join.py` that changed.
