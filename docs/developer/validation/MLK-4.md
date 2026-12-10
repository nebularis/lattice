<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: MLK-4, a lookup's three forms on Jena ARQ and dotNetRDF

**Slice:** MLK-4
**Unit:** [mork-lookup-keys](../status/mork-lookup-keys.md)
**Decision:** none. A measurement for the answer to MLK-2

## Invariant

A lookup's earlier text, its compiled text and its keyed form return the same rows on every supported engine (RDF-7), and the cost of each is stated for the engine it was measured on.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| MLK4-01 | Given 500 records and 500 members, when each query of the cast to `xsd:string` is run in its three forms on Oxigraph, Jena ARQ and dotNetRDF, then the rows equal Oxigraph's compiled-now rows | L7 | the forms mean the same on each engine | each line ends `same`, exit 0 on each engine | positive |
| MLK4-02 | Given the six cases at 500, 2,000, 8,000 and 8,000 records under 50 members, when each is run on each engine with a 60 s limit, then every form that ran gives Oxigraph's rows except the earlier unresolved check on dotNetRDF | L7 | as MLK4-01 | the README's table, three cases of dotNetRDF marked `DIFFERENT`, no other | positive |
| MLK4-03 | Given a record "a", a record "b" and one member "a", when five spellings of the unresolved check are run, then only the record "b" is returned | L7 | a `FILTER NOT EXISTS` sees the variables bound outside it | `engines.py reduce` returns `urn:r2` on Oxigraph and Jena, and on dotNetRDF fails for the three spellings with a filter inside the `NOT EXISTS` | negative |

## One command

```bash
for e in oxigraph jena dotnetrdf; do mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py $e "cast to xsd:string" 500; done && mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py reduce
```

Run from the repository root. Under a minute. A pass is nine lines on each engine that end `same`, then the reduction printing `WRONG` for three dotNetRDF spellings and none for Oxigraph and Jena, so the last command exits 1 by design. The full table in the benchmark's [README](../../../benchmark/mork-rdf-lookup-cost/README.md) took about 35 minutes of runs, one at a time.

## Results

MLK4-01, MLK4-02 and MLK4-03 ran on 2026-12-09 and 2026-12-10, and the figures are in the README. The earlier text of a comparison of text was over 60 s at 8,000 on Jena and dotNetRDF and at 2,000 on Oxigraph for its unresolved check. The keyed unresolved check on dotNetRDF grew faster than the compiled-now text.

## Candidate finding for the triple-stores domain

dotNetRDF 3.5.2 returns a record that has a match for a `FILTER NOT EXISTS` whose inner `FILTER` compares a variable bound outside it. The reduction is in `engines.py reduce`. The maintainer decides whether it is recorded.
