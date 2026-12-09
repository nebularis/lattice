<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# MORK lookup cost

A benchmark under [ADR-A124](../../docs/architecture/decisions/ADR-A124-benchmark-root.md). It measures what each query of a MORK lookup costs as [`tools/mork_rdf`](../../tools/mork_rdf/README.md) compiles it, beside the text the compiler wrote before it joined a lookup's two sides on one bound term (README §14.1).

Each case is a mapping scheme held in `tools/mork_rdf/tests/fixtures/lookup-before.json`, with every query the compiler wrote for it at the commit the file names. The check compiles the scheme with the compiler in the checkout and runs each query that reads the reference on a store loaded as the runner loads it, with R records and M reference members, in its earlier text too where the text changed. The cases are a lookup under each comparison, on a reference node's name, as a lookup expression, as an inverse match, under a guard and beneath a contextual datum.

## Pass criterion

The two texts of a query give the same rows at every size both ran at, and a scheme compiles to as many queries as it did. **Unequal rows fail the check. Time never does.** An earlier text is not run at a size where its last times say it would take longer than `MORK_LOOKUP_COST_LIMIT` seconds, 20 by default, and its line says `not run`. The figures go to `report.md` and `report.json` here, which are generated and git-ignored. A figure quoted elsewhere states its run (ADR-A124 decision 5).

## Run it

```bash
mise run check:mork-rdf-lookup-cost -- "lexical comparison" "cast, no datatype"
mise run check:mork-rdf-lookup-cost -- name expression
mise run check:mork-rdf-lookup-cost -- "cast to" term "guarded, cast" "contextual frame, cast"
mise run check:mork-rdf-lookup-cost -- inverse "guarded, lexical"
mise run check:mork-rdf-lookup-cost -- "contextual frame, lexical"
```

```bash
MORK_LOOKUP_COST_QUICK=1 mise run check:mork-rdf-lookup-cost
```

```bash
MORK_LOOKUP_COST_SMALL=1 mise run check:mork-rdf-lookup-cost -- "lexical comparison" name "cast to xsd:string" "term comparison"
```

An argument keeps the cases whose name holds it. The sizes are 500, 2,000 and 8,000 of each side, and each of the five runs above takes one to two minutes, nearly all of it the earlier text at 8,000. With no argument every case runs, in about five minutes. `MORK_LOOKUP_COST_QUICK` runs 500 alone, in about a minute, most of it the earlier unresolved check. `MORK_LOOKUP_COST_SMALL` runs 8,000 records under 5 and under 50 members and 32,000 under 50, every text at every size. It is never a dependency of `check`.

## Measured results

Oxigraph 0.5.13 in memory through pyoxigraph, Python 3.14.7, a laptop running macOS, 2026-12-09, one run each. Seconds. Every pair of rows compared was equal.

| Lookup | Query | Before, 500 | 2,000 | 8,000 | After, 500 | 2,000 | 8,000 |
|---|---|---|---|---|---|---|---|
| lexical comparison | construct | 0.060 | 0.895 | 14.49 | 0.0017 | 0.0119 | 0.0344 |
| | `LookupUnresolved` | 6.88 | not run | not run | 0.0021 | 0.0064 | 0.0273 |
| | `LookupAmbiguous` | 0.062 | 0.913 | 13.03 | 0.0015 | 0.0066 | 0.0436 |
| cast, no datatype | construct | 0.070 | 0.778 | 13.30 | 0.0022 | 0.0071 | 0.0452 |
| | `LookupUnresolved` | 6.81 | not run | not run | 0.0021 | 0.0064 | 0.0322 |
| | `LookupAmbiguous` | 0.051 | 0.872 | 13.57 | 0.0017 | 0.0083 | 0.0318 |
| reference node's name | construct | 0.068 | 1.115 | 19.10 | 0.0020 | 0.0092 | 0.0393 |
| | `LookupUnresolved` | 0.080 | 1.623 | not run | 0.0015 | 0.0069 | 0.0260 |
| | `LookupAmbiguous` | 0.067 | 1.339 | not run | 0.0015 | 0.0124 | 0.0285 |
| lookup expression | `IdentityAmbiguous` | 0.050 | 0.753 | 14.46 | 0.0012 | 0.0043 | 0.0331 |
| | construct | 0.048 | 0.757 | 14.10 | 0.0013 | 0.0054 | 0.0298 |
| cast to `xsd:string` | construct | 0.0118 | 0.173 | 2.83 | 0.0033 | 0.0055 | 0.0334 |
| | `LookupUnresolved` | 0.0066 | 0.086 | 1.49 | 0.0016 | 0.0064 | 0.0391 |
| | `LookupAmbiguous` | 0.0123 | 0.206 | 3.46 | 0.0014 | 0.0053 | 0.0323 |
| cast to `xsd:integer` | construct | 0.0107 | 0.185 | 2.99 | 0.0013 | 0.0059 | 0.0246 |
| | `LookupUnresolved` | 0.0057 | 0.095 | 1.25 | 0.0016 | 0.0072 | 0.0272 |
| | `LookupAmbiguous` | 0.0122 | 0.215 | 2.88 | 0.0013 | 0.0073 | 0.0417 |
| term comparison | construct | unchanged | unchanged | unchanged | 0.0013 | 0.0047 | 0.0262 |
| | `LookupUnresolved` | 0.0076 | 0.111 | 2.06 | 0.0016 | 0.0062 | 0.0374 |
| | `LookupAmbiguous` | unchanged | unchanged | unchanged | 0.0011 | 0.0044 | 0.0195 |
| inverse, lexical | construct | 0.059 | 0.972 | 13.94 | 0.0019 | 0.0085 | 0.0398 |
| | `LookupUnresolved` | 7.40 | not run | not run | 0.0019 | 0.0063 | 0.0311 |
| | `LookupAmbiguous` | 0.067 | 0.968 | 14.31 | 0.0021 | 0.0139 | 0.0324 |
| guarded, lexical | construct | 0.052 | 0.868 | 12.98 | 0.0019 | 0.0090 | 0.0339 |
| | `LookupUnresolved` | 6.82 | not run | not run | 0.0021 | 0.0081 | 0.0325 |
| | `LookupAmbiguous` | 0.062 | 1.088 | 17.25 | 0.0017 | 0.0091 | 0.0435 |
| guarded, term | `LookupUnresolved` | 0.0095 | 0.110 | 1.48 | 0.0017 | 0.0068 | 0.0365 |
| guarded, cast | construct | 0.0107 | 0.196 | 2.65 | 0.0014 | 0.0054 | 0.0311 |
| | `LookupUnresolved` | 0.0075 | 0.054 | 0.76 | 0.0042 | 0.0130 | 0.0368 |
| | `LookupAmbiguous` | 0.0126 | 0.222 | 3.49 | 0.0014 | 0.0078 | 0.0290 |
| beneath a contextual frame, lexical | construct | 0.051 | 0.751 | 13.11 | 0.0024 | 0.0098 | 0.0630 |
| | `LookupUnresolved` | 7.56 | not run | not run | 0.0025 | 0.0090 | 0.0476 |
| | `LookupAmbiguous` | 0.052 | 0.798 | 14.57 | 0.0024 | 0.0088 | 0.0418 |
| beneath a contextual frame, cast | construct | 0.0198 | 0.208 | 3.40 | 0.0021 | 0.0084 | 0.0528 |
| | `LookupUnresolved` | 0.0070 | 0.121 | 1.63 | 0.0023 | 0.0095 | 0.0495 |
| | `LookupAmbiguous` | 0.0184 | 0.261 | 4.00 | 0.0020 | 0.0085 | 0.0466 |

The run of the three cases from `inverse` to `guarded, lexical` shared the machine with another run of this check, so its earlier-text figures at 8,000 are a little high. The contextual lexical case was run again alone, and those are its figures.

Many records under a small reference, the three queries of each lookup summed.

| Lookup | R 8,000, M 5, before | after | R 8,000, M 50, before | after | R 32,000, M 50, before | after |
|---|---|---|---|---|---|---|
| lexical comparison | 0.159 | 0.082 | 1.546 | 0.054 | 6.058 | 0.273 |
| reference node's name | 0.093 | 0.061 | 0.419 | 0.061 | 1.657 | 0.232 |
| cast to `xsd:string` | 0.065 | 0.055 | 0.133 | 0.069 | 0.424 | 0.232 |
| term comparison, its unresolved check alone | 0.025 | 0.020 | 0.037 | 0.019 | 0.148 | 0.085 |

The earlier text of a lexical comparison's unresolved check grew with the records times the square of the members, 6.9 s at 500 by 500 and 1.3 s at 8,000 by 50, so it was not run at 2,000 or 8,000 of each, where it would have taken minutes and hours. Its rows are compared at 500 by 500, at the three small sizes, and on the tests' data.

## What it does not cover

Any Oxigraph version but 0.5.13, any other engine, memory, and a join's conditions (`tools/mork_rdf` README §7.10). The case that reads an earlier mapping's output needs a run's kept graphs, so `tools/mork_rdf`'s own tests compare its rows and this check leaves it out.
