<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: MLK-5, a join's conditions and the remaining lookups on Jena ARQ and dotNetRDF

**Slice:** MLK-5
**Unit:** [mork-lookup-keys](../status/mork-lookup-keys.md)
**Decision:** none. A measurement for the answer to MLK-2 (PRI-87)

## Invariant

A lookup's or a join's earlier text, its compiled text and, where `keyed` gives one, its keyed form return the same rows on every supported engine (RDF-7), and the cost of each is stated for the engine it was measured on.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| MLK5-01 | Given 500 records and 500 members, when each query of `join, at most one link, cast` is run in its forms on Oxigraph and Jena ARQ, then each form that exists gives Oxigraph's compiled-now rows | L7 | the forms mean the same on each engine | each line ends `same`, exit 0 | positive |
| MLK5-02 | Given the seven lookup cases MLK-4 left out and the 15 join cases, when each is run on each engine at the sizes the README names with a 60 s limit, then every form that ran gives Oxigraph's compiled-now rows | L7 | as MLK5-01 | the README's tables. Oxigraph and Jena exit 0 for every invocation | positive |
| MLK5-03 | Given the same runs on dotNetRDF, when a form's rows are compared, then the differences are the earlier unresolved check of a comparison of text and one keyed `JoinUnmatched`, and no other | L7 | as MLK5-01 | 12 forms marked `(rows differ)` in the README, all `LookupUnresolved` or `JoinUnmatched` | negative |
| MLK5-04 | Given a join with a cast comparison that holds a sub-select, when it is run on dotNetRDF, then the engine refuses it | L7 | as MLK5-01 | `refused` in the README for the construct and `JoinAmbiguous` of the cast joins, in the earlier and the compiled text | negative |

## One command

```bash
for e in oxigraph jena; do mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py $e "join, at most one link, cast" 500; done
```

Run from the repository root. Under a minute. A pass is twelve lines on each engine, two of them `no keyed form`, the rest ending `same`. On dotNetRDF the same command exits 1 by design, with the construct, `JoinAmbiguous` and `JoinManyMatches` refused. The full tables took 87 invocations, one at a time, about three hours, nearly all of it forms stopped at 60 s.

## Results

MLK5-01 to MLK5-04 ran on 2026-12-10 and the figures are in the README, one run each. Oxigraph 0.5.13 and Jena ARQ 5.1.0 gave Oxigraph's compiled-now rows for every form that ran. dotNetRDF 3.5.2 gave other rows for 12 forms and refused the cast joins that hold a sub-select. On Jena the compiled-now construct and `JoinAmbiguous` of a join under a comparison of text were over 60 s at 8,000 by 8,000, and no keyed form exists for them. No keyed form was faster than the compiled-now text by more than 0.4 s at 8,000 by 8,000 on any engine, and some were slower. `keyed` was used as it is, so a join has a keyed form only where it returned one, `JoinUnmatched` of the cast joins and `JoinManyMatches` of `at most one link, cast`.

## Candidate findings for the triple-stores domain

- dotNetRDF 3.5.2 refuses a query that binds a variable in a sub-select that the outer pattern binds too, with "Cannot use a BIND assigment to BIND to a variable that has previously been used in the Query". It has not been reduced to a smallest query.
- The earlier unresolved check's wrong rows of MLK-4 recur for the inverse, guarded, contextual and join cases and for one keyed form, with the same cause.

The maintainer decides whether either is recorded.
