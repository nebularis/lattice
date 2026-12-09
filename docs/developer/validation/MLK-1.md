<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: MLK-1, a lookup's queries join on one bound term

**Slice:** MLK-1
**Unit:** [mork-lookup-keys](../status/mork-lookup-keys.md)
**Decision:** none new. ADR-A23 with its addenda, and the answers to MLK-Q1 and MLK-Q2 in the [sketch](../sketches/mork-lookup-keys.md)

## Invariant

A query reshaped for cost returns the rows it returned (RDF-7). Every query `tools/mork_rdf` compiles for a lookup, under each comparison, as an inverse match, under a guard, beneath a contextual datum and into an earlier mapping's output, writes the triples and reports the findings its earlier text did, and stays SPARQL 1.1 that only reads (`tools/mork_rdf` README §1 and §13). No query of a lookup costs more than the sum of its records and its reference nodes on Oxigraph 0.5.13 (TD-278, STD-020).

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| MLK1-01 | Given a scheme of each of fourteen kinds of lookup and a source whose values resolve, do not, match several reference nodes, match a node of another class only, and are a blank node, an IRI and an ill-typed literal, when the scheme is run as compiled now and with each query's earlier text in its place, then the two runs write the same triples and report the same findings, and each reports the findings named for it | L4 | the rows are unchanged | `test_a_lookup_writes_and_reports_what_it_did_before_its_queries_were_reshaped`, 14 cases pass | positive |
| MLK1-02 | Given the same schemes, when each query that reads the reference nodes is inspected, then none compares a reference value in a `FILTER`, none holds the reference pattern in a `FILTER NOT EXISTS`, the unresolved check alone holds it in a `MINUS`, and every comparison but the term comparison binds through `COALESCE` | L1 | the shape the cost rests on | `test_no_query_of_a_lookup_pairs_every_record_with_every_reference_node`, 14 cases pass | negative |
| MLK1-03 | Given the eleven schemes rdflib can be compared on, when each query is run on rdflib over the same data, then it gives the triples and findings of the run on Oxigraph | L4 | the text is SPARQL 1.1 with nothing engine-specific | `test_a_lookup_means_the_same_on_rdflib`, 11 cases pass | positive |
| MLK1-04 | Given the catalogue fixture, whose lookups are a cast with no datatype and a lookup expression as an identity, when its constructs run on rdflib, then they give Oxigraph's triples | L4 | as MLK1-03, on an earlier slice's test | `test_the_queries_mean_the_same_on_rdflib` passes unchanged | positive |
| MLK1-05 | Given 60 records and 40 reference nodes, when the benchmark measures four cases, then every changed query's rows equal its earlier text's, and unequal rows give a failure where a missing earlier run gives none | L1 | the benchmark fails on a wrong result and never on time (ADR-A124) | `benchmark/mork-rdf-lookup-cost/test_check.py`, 2 pass | positive and negative |
| MLK1-06 | Given 500, 2,000 and 8,000 records and as many reference nodes, when each query of thirteen cases is run in both texts, then the rows are equal wherever both ran | L7 | the rows are unchanged at size | every printed line with two times ends `same`, exit 0 | positive |

## One command

```bash
mise run check:mork-rdf && MORK_LOOKUP_COST_QUICK=1 mise run check:mork-rdf-lookup-cost
```

Run from the repository root. About two minutes, one for each. A pass is `422`-odd tests passed with none failed, then two tests passed and thirty-eight lines that each end `same` or name an unchanged query, exit 0. The figures below at 2,000 and 8,000 come from the five runs the benchmark's [README](../../../benchmark/mork-rdf-lookup-cost/README.md) lists, each under two minutes.

## Results, run 2026-12-09

pyoxigraph 0.5.13 and rdflib 7.6.0 on Python 3.14.7, a laptop running macOS. The results of the last run before the handoff are in the Handoff section.

**The compiled check, before.** The lexical comparison's `LookupUnresolved`, its prologue and root frame left out.

```sparql
?f1 <http://example.org/src#code> ?key3 .
FILTER NOT EXISTS { GRAPH <urn:mork-rdf:reference> { ?found4 <http://example.org/tgt#number> ?code5 . ?found4 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/tgt#Code> . } FILTER (STR(?code5) = STR(?key3)) }
```

**After.**

```sparql
?f1 <http://example.org/src#code> ?key3 .
BIND (COALESCE(STR(?key3), false) AS ?text6)
MINUS { GRAPH <urn:mork-rdf:reference> { ?found4 <http://example.org/tgt#number> ?code5 . ?found4 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/tgt#Code> . } BIND (COALESCE(STR(?code5), true) AS ?text6) }
```

The construct and the ambiguity check hold, in place of the `MINUS`, `{ SELECT DISTINCT ?found4 ?text6 WHERE { GRAPH ... BIND (COALESCE(STR(?code5), true) AS ?text6) } }`. A cast binds `COALESCE(IF(isIRI(?key3), ?key3, STRDT(STR(?key3), <D>)), ?key3)` and keeps its reference pattern, and its check and the term comparison's are a `MINUS` of that pattern.

**The figures.** Seconds for a lookup's three queries together, N records and N reference nodes, one run each. The whole table, by query, is in the benchmark's README.

| Lookup | Before, 500 | 2,000 | 8,000 | After, 500 | 2,000 | 8,000 |
|---|---|---|---|---|---|---|
| lexical comparison | 7.01 | 1.81 without its unresolved check | 27.5 without it | 0.0053 | 0.0249 | 0.105 |
| reference node's name | 0.215 | 4.08 | 19.1 for the construct, the checks not run | 0.0050 | 0.0285 | 0.094 |
| lookup expression, two queries | 0.098 | 1.51 | 28.6 | 0.0025 | 0.0097 | 0.063 |
| cast to `xsd:string` | 0.031 | 0.465 | 7.78 | 0.0063 | 0.0172 | 0.105 |
| cast to `xsd:integer` | 0.029 | 0.495 | 7.13 | 0.0042 | 0.0204 | 0.094 |
| term comparison | 0.010 | 0.120 | 2.10 | 0.0040 | 0.0153 | 0.083 |

With 8,000 records under 5 reference nodes the lexical lookup took 0.159 s before and 0.082 s after, and under 50, 1.55 s and 0.054 s.

**The shapes weighed for the unresolved check**, on the compiled text, by a scratch script that is not kept. Seconds.

| Shape | Lexical, 2,000 | Lexical, 8,000 | Term, 8,000 | Cast, 8,000 | Rows |
|---|---|---|---|---|---|
| `MINUS` of the reference side, compiled | 0.0073 | 0.033 | 0.050 | 0.030 | equal |
| `FILTER NOT EXISTS` with one pattern and the type in an `EXISTS` of its own | 1.50 | not run | 0.031 | 0.026 | equal |
| `FILTER NOT EXISTS` over the reference side as a group | 1.28 | not run | 2.14 | 1.24 | none for the lexical comparison, which is wrong |

The `MINUS` is the one shape that costs the sum for every comparison. RDF-4 prefers `FILTER NOT EXISTS` to `OPTIONAL` with `!BOUND` and to a count, at a small gain, and does not weigh a `MINUS`.

**What was found for the cast and the comparisons of text with no key.** A form exists for each, and it is built. The record's side and the reference side each bind the term through `COALESCE`, and Oxigraph 0.5.13 joins on it. Tried and not row-equal or not at the sum: a plain `BIND` on both sides, two sub-selects, a `FILTER (BOUND(?s))` after each `BIND`, a projection expression, a `GROUP BY` expression, the member's side first, and a `VALUES` between the `BIND` and a rename, each at the product. The cause is read from Oxigraph's source at tag `v0.5.13`, `lib/sparopt/src/type_inference.rs` for the types and `join_key_variables` in `lib/sparopt/src/optimizer.rs` for the keys.

**Candidate findings for the triple-stores domain**, which this branch does not write to. Each probe is over a default graph of `?r ex:code ?k` records and a graph `ex:ref` of `?f ex:number ?c . ?f a ex:Code` members.

1. On Oxigraph 0.5.13 a join through a variable `BIND` gave the value of `STR`, `IF`, `STRDT` or `REPLACE` has no keys and costs the product of its sides, and with the expression in `COALESCE(<expression>, <a constant or a bound variable>)` it is a hash join. `SELECT ?r ?f WHERE { ?r ex:code ?k . BIND (STR(?k) AS ?s) { GRAPH ex:ref { ?f ex:number ?c . ?f a ex:Code } BIND (STR(?c) AS ?s) } }` took 0.66 s at 4,000 by 4,000, and with `COALESCE(STR(?k), ex:none)` and `COALESCE(STR(?c), ex:none)` 0.006 s, the same rows. Source read.
2. On Oxigraph 0.5.13 a `FILTER NOT EXISTS` holding two triple patterns and a `FILTER` on an outer variable costs the outer rows times the square of the inner matches, since a join inside `EXISTS` keeps no keys. The lexical check above, 6.9 s at 500 by 500.
3. On Oxigraph 0.5.13 a `FILTER NOT EXISTS { GRAPH ex:ref { ?f ex:number ?c } BIND (COALESCE(STR(?c), true) AS ?s) }` after an outer `BIND (COALESCE(STR(?k), false) AS ?s)` removes every row, where a `MINUS` of the same group removes the matched ones. 0 rows against 271 at 500 by 500. Observed, the source not read for it.
4. On rdflib 7.6.0 a group joined to an outer row that already holds `?s` and that binds `?s` itself with `BIND` returns the group's value in place of the outer one, so every member joins. `evalLazyJoin` passes the row in and `evalExtend` merges the new value over it (`rdflib/plugins/sparql/evaluate.py`). The same group as a `SELECT DISTINCT` sub-select is joined as SPARQL says. The neighbour is TSD-79.

**Sentences of `ontology/mork/README.md` the measurements contradict**, left as they are under MLK-Q6's leaning (b).

- Line 718, of the cast comparison, "which an index can serve". As `mork_rdf` first compiled it, Oxigraph 0.5.13 did not serve it from an index. It does in the form compiled now.
- Line 719, of the lexical comparison, "which compares every source value with every reference value". As compiled now each side is read once and the two are joined, so no value is compared with every other.
- Line 5207, the cast comparison's definition, "which an index can serve", as line 718.
- Line 5208, the lexical comparison's definition, "No index can serve it, so each value read is compared with each reference value". A hash join on each side's lexical form serves it, 0.105 s for a lookup at 8,000 by 8,000.

## Artefacts to inspect

- `tools/mork_rdf/src/mork_rdf/compile.py`, `_always`, the `LookupExpression` branch of `expression`, and `lookup`
- `tools/mork_rdf/tests/test_lookup_rows.py` and `tests/fixtures/lookup-before.json`, the earlier text, compiled at the commit the file names
- `benchmark/mork-rdf-lookup-cost/`, and its `report.md` after a run
- `tools/mork_rdf/README.md` §7.3's cost column, §14 and §14.1
- `docs/developer/technical-debt.md`, TD-278

## Deliberate non-coverage

| Not covered | Covered by |
|---|---|
| a join's conditions, which keep a bare `BIND` and a `FILTER` | MLK-3 |
| any Oxigraph version but 0.5.13, and the cost on any other engine | nothing yet, TD-278 |
| the cost on rdflib, and rdflib above the tests' dozen records | nothing. The runner uses Oxigraph alone |
| the cast to `xsd:string` on rdflib, which parses a plain literal and an `xsd:string` one apart | `test_mork_rdf.py`'s `evaluate`, which says the same |
| a record value that has no text or no cast, a blank node, outside a run | the runner names every blank node (README §12.2), so no run reads one. By hand on a store with a blank value the earlier cast left its variable unbound and joined every member, and the cast compiled now joins none |
| a lookup expression inside a concatenation, and memory | nothing yet |
| MORK's four sentences above | MLK-Q6 |

## Handoff

Built 2026-12-09, in autonomous mode. Run that day on pyoxigraph 0.5.13, rdflib 7.6.0 and Python 3.14.7.

| Check | Result |
|---|---|
| `mise run check:mork-rdf` | 433 passed, none failed or skipped, 61 s. The 39 of `test_lookup_rows.py` are new and no earlier test changed |
| `MORK_LOOKUP_COST_QUICK=1 mise run check:mork-rdf-lookup-cost` | its 2 tests passed, 34 lines `same` and 4 unchanged, exit 0 |
| `mise run check:mork-rdf-lookup-cost`, the five runs of the benchmark's README and the small sizes | each exit 0, every compared pair of rows equal. One run of three cases took over two minutes, so the README splits it in two |
| `mise run check:catalogue`, `check:licences`, `check:portability`, `check:identifiers` | each passed |
| `mise run check:knowledge` | 29 passed, 1 failed, `test_the_build_reports_nothing_but_the_known_notes`, on VR-Q1, VR-Q3, VR-Q6 and WPG-Q1, answers of 2026-11-07 and 2026-11-08 in two documents this slice does not touch, unpromoted for thirty days |

**The probe.** With the member's type test taken out of the lexical comparison's reference pattern, `test_lookup_rows.py` failed four cases and passed with it restored.

**Not run.** `mise run check`, the conformance tasks, `check:compilers-outside-checkout`, which installs from the commit, `check:mork-rdf-run-cost`, and anything on Jena or dotNetRDF. The spike `compiled_lookup.py` was not run on the new compiler, and its README says what it now measures.

**To check first.** `_always` in `compile.py` and README §14.1, since the cost rests on one rule of Oxigraph 0.5.13's optimiser, then the fixture's `compiled-at-commit`, which names the mark's commit, whose compiler is the one before this slice.

**Deviations.** The slice changed the construct and the ambiguity check of every comparison of text and of the cast, and the lookup expression, beyond the unresolved check, because a join with no key was found for each. The brief of MLK-2 and the row for MLK-3 ride in this slice's commit.
