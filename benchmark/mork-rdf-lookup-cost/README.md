<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# MORK lookup and join cost

A benchmark under [ADR-A124](../../docs/architecture/decisions/ADR-A124-benchmark-root.md). It measures what each query of a MORK lookup costs as [`tools/mork_rdf`](../../tools/mork_rdf/README.md) compiles it, beside the text the compiler wrote before it joined a lookup's two sides on one bound term (README §14.1), and the same for a join's conditions (MLK-3).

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

The join cases are in `tools/mork_rdf/tests/fixtures/join-before.json`, named `join, ` and the comparison, and run on a store of R orders and M customers in the default graph. An argument that starts with `join` selects them, and any other argument keeps the lookup cases only. The join cases take about eight minutes together at the three sizes, so run them in five parts, each under two minutes, as in the run below.

An argument keeps the cases whose name holds it. The sizes are 500, 2,000 and 8,000 of each side, and each of the five runs above takes one to two minutes, nearly all of it the earlier text at 8,000. With no argument every case runs, in about five minutes. `MORK_LOOKUP_COST_QUICK` runs 500 alone, and 200 for a join, in under a minute, most of it the earlier unresolved check. `MORK_LOOKUP_COST_SMALL` runs 8,000 records under 5 and under 50 members and 32,000 under 50, every text at every size. It is never a dependency of `check`.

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

## The other engines

`engines.py` runs each query of a lookup in three forms on Oxigraph as the control, on Jena ARQ and on dotNetRDF, and compares each form's rows with Oxigraph's compiled-now rows for the query, a `CONSTRUCT` as a set of triples and a `SELECT` as a set of rows. It imports `check.py` for the cases and the data and does not change it, and it imports `keyed` from `spikes/audit-derived-structures/compiled_lookup.py`. The forms are the earlier text from the fixture (before), the text the compiler writes now (after), and the earlier text with its comparison replaced by a join on key triples written by two `INSERT`s (keyed), which has no form for a term comparison. The engines are reached as `benchmark/eligibility-closure-among-members` reaches them, through the testkits of `tools/testing/jena` and `tools/testing/dotnetrdf`, and the script takes their versions from that check's classes. It fails on a difference in rows or a refused query and never on time. Each query is stopped at 60 s, and a form that passes it at one size is not run at a larger size of the same invocation. Oxigraph runs each query in a process of its own so that it can be stopped. Each time is one run, and the first on a new JVM or .NET process includes warm-up.

```bash
mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py oxigraph "lexical comparison" 500 2000 8000 8000x50
mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py jena "cast to xsd:string" 500 2000 8000 8000x50
mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py dotnetrdf all 500
mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py reduce
```

The first argument names the engine, the second a case (`all`, or a name `engines.py list` prints), and each further argument a size, N records and N members or `RxM`. The table is the six cases of `engines.py list` run one at a time on each engine at 500, 2000, 8000 and 8000x50, on the laptop of the table above, 2026-12-09 and 2026-12-10, with Oxigraph 0.5.13 through pyoxigraph, Jena ARQ 5.1.0, dotNetRDF 3.5.2 on the .NET runtime 10.0.15 and Python 3.14.7, one run each. Seconds. The columns 500, 2000 and 8000 are that many records and as many members, and 8000x50 is 8,000 records under 50 members. The keyed form's key writes are printed beside it and are not in its time. They took 0.0013 to 0.044 s on Oxigraph, 0.012 to 0.28 s on Jena and 0.054 to 1.13 s on dotNetRDF across the runs. An invocation took from 8 s to 4 minutes, so some ran longer than two minutes, nearly all of it a form that was stopped at 60 s or slow at 2,000. The cases inverse, guarded and contextual were not run on these engines.

#### Oxigraph, the control

| Lookup | Query | Form | 500 | 2000 | 8000 | 8000x50 |
|---|---|---|---|---|---|---|
| lexical comparison | `construct` | before | 0.0529 | 0.779 | 11.59 | 0.1107 |
| lexical comparison | `construct` | after | 0.0041 | 0.0124 | 0.0439 | 0.0328 |
| lexical comparison | `construct` | keyed | 0.0032 | 0.011 | 0.0378 | 0.0415 |
| lexical comparison | `LookupUnresolved` | before | 5.988 | over 60 s | not run | not run |
| lexical comparison | `LookupUnresolved` | after | 0.0057 | 0.0238 | 0.0762 | 0.0631 |
| lexical comparison | `LookupUnresolved` | keyed | 0.0054 | 0.0175 | 0.0666 | 0.0736 |
| lexical comparison | `LookupAmbiguous` | before | 0.0507 | 0.771 | 12.12 | 0.0977 |
| lexical comparison | `LookupAmbiguous` | after | 0.0033 | 0.0072 | 0.0296 | 0.0199 |
| lexical comparison | `LookupAmbiguous` | keyed | 0.0026 | 0.0062 | 0.0268 | 0.0271 |
| cast, no datatype | `construct` | before | 0.0538 | 0.7557 | 12.89 | 0.1186 |
| cast, no datatype | `construct` | after | 0.0037 | 0.0125 | 0.0452 | 0.0439 |
| cast, no datatype | `construct` | keyed | 0.0034 | 0.0102 | 0.0426 | 0.0546 |
| cast, no datatype | `LookupUnresolved` | before | 5.989 | over 60 s | not run | not run |
| cast, no datatype | `LookupUnresolved` | after | 0.0057 | 0.0229 | 0.0729 | 0.0739 |
| cast, no datatype | `LookupUnresolved` | keyed | 0.0053 | 0.0188 | 0.0735 | 0.098 |
| cast, no datatype | `LookupAmbiguous` | before | 0.0526 | 0.8337 | 13.05 | 0.1131 |
| cast, no datatype | `LookupAmbiguous` | after | 0.0028 | 0.008 | 0.0341 | 0.0236 |
| cast, no datatype | `LookupAmbiguous` | keyed | 0.0026 | 0.0072 | 0.0449 | 0.0375 |
| reference node's name | `construct` | before | 0.1011 | 1.249 | 19.06 | 0.1486 |
| reference node's name | `construct` | after | 0.0047 | 0.03 | 0.049 | 0.0346 |
| reference node's name | `construct` | keyed | 0.0063 | 0.0232 | 0.0402 | 0.0453 |
| reference node's name | `LookupUnresolved` | before | 0.0926 | 1.35 | 21.77 | 0.2058 |
| reference node's name | `LookupUnresolved` | after | 0.0062 | 0.021 | 0.0731 | 0.0748 |
| reference node's name | `LookupUnresolved` | keyed | 0.0059 | 0.0188 | 0.0758 | 0.0821 |
| reference node's name | `LookupAmbiguous` | before | 0.0944 | 1.117 | 18.44 | 0.1309 |
| reference node's name | `LookupAmbiguous` | after | 0.0028 | 0.0077 | 0.0322 | 0.023 |
| reference node's name | `LookupAmbiguous` | keyed | 0.0029 | 0.0067 | 0.0311 | 0.0294 |
| lookup expression | `IdentityAmbiguous` | before | 0.0506 | 0.7517 | 12.22 | 0.0855 |
| lookup expression | `IdentityAmbiguous` | after | 0.0023 | 0.0058 | 0.0211 | 0.0107 |
| lookup expression | `IdentityAmbiguous` | keyed | 0.0024 | 0.005 | 0.0161 | 0.0193 |
| lookup expression | `construct` | before | 0.0527 | 0.7918 | 11.98 | 0.1108 |
| lookup expression | `construct` | after | 0.0039 | 0.0121 | 0.0425 | 0.0362 |
| lookup expression | `construct` | keyed | 0.0047 | 0.0113 | 0.0428 | 0.0459 |
| cast to xsd:string | `construct` | before | 0.0132 | 0.1744 | 2.252 | 0.0392 |
| cast to xsd:string | `construct` | after | 0.0031 | 0.0083 | 0.0292 | 0.0242 |
| cast to xsd:string | `construct` | keyed | 0.003 | 0.0078 | 0.0262 | 0.0312 |
| cast to xsd:string | `LookupUnresolved` | before | 0.0113 | 0.1066 | 1.174 | 0.0986 |
| cast to xsd:string | `LookupUnresolved` | after | 0.0076 | 0.0254 | 0.097 | 0.0847 |
| cast to xsd:string | `LookupUnresolved` | keyed | 0.0119 | 0.0976 | 1.159 | 0.1 |
| cast to xsd:string | `LookupAmbiguous` | before | 0.0128 | 0.1803 | 2.845 | 0.0363 |
| cast to xsd:string | `LookupAmbiguous` | after | 0.0016 | 0.0066 | 0.0264 | 0.0199 |
| cast to xsd:string | `LookupAmbiguous` | keyed | 0.0014 | 0.0061 | 0.0221 | 0.0256 |
| term comparison | `construct` | before | 0.0026 | 0.0074 | 0.0286 | 0.0302 |
| term comparison | `construct` | after | 0.0026 | 0.0086 | 0.0263 | 0.0291 |
| term comparison | `construct` | keyed | no form | no form | no form | no form |
| term comparison | `LookupUnresolved` | before | 0.012 | 0.1159 | 1.522 | 0.1015 |
| term comparison | `LookupUnresolved` | after | 0.006 | 0.021 | 0.0823 | 0.0803 |
| term comparison | `LookupUnresolved` | keyed | no form | no form | no form | no form |
| term comparison | `LookupAmbiguous` | before | 0.0014 | 0.0058 | 0.0199 | 0.0232 |
| term comparison | `LookupAmbiguous` | after | 0.0012 | 0.0057 | 0.0199 | 0.0226 |
| term comparison | `LookupAmbiguous` | keyed | no form | no form | no form | no form |

#### Jena ARQ

| Lookup | Query | Form | 500 | 2000 | 8000 | 8000x50 |
|---|---|---|---|---|---|---|
| lexical comparison | `construct` | before | 1.536 | 16.53 | over 60 s | not run |
| lexical comparison | `construct` | after | 0.0365 | 0.0508 | 0.4057 | 0.1904 |
| lexical comparison | `construct` | keyed | 0.0194 | 0.0744 | 0.2833 | 0.2458 |
| lexical comparison | `LookupUnresolved` | before | 0.7901 | 12.49 | over 60 s | not run |
| lexical comparison | `LookupUnresolved` | after | 0.0158 | 0.0565 | 0.3472 | 0.1862 |
| lexical comparison | `LookupUnresolved` | keyed | 0.0199 | 0.074 | 0.3193 | 0.2988 |
| lexical comparison | `LookupAmbiguous` | before | 1.024 | 15.67 | over 60 s | not run |
| lexical comparison | `LookupAmbiguous` | after | 0.0125 | 0.0374 | 0.2891 | 0.0928 |
| lexical comparison | `LookupAmbiguous` | keyed | 0.0152 | 0.0492 | 0.2231 | 0.1923 |
| cast, no datatype | `construct` | before | 1.096 | 15.55 | over 60 s | not run |
| cast, no datatype | `construct` | after | 0.0212 | 0.0482 | 0.3681 | 0.1839 |
| cast, no datatype | `construct` | keyed | 0.0162 | 0.0738 | 0.272 | 0.2369 |
| cast, no datatype | `LookupUnresolved` | before | 0.7763 | 12.1 | over 60 s | not run |
| cast, no datatype | `LookupUnresolved` | after | 0.0149 | 0.0529 | 0.3456 | 0.1778 |
| cast, no datatype | `LookupUnresolved` | keyed | 0.0188 | 0.0724 | 0.3081 | 0.3136 |
| cast, no datatype | `LookupAmbiguous` | before | 0.9736 | 15.51 | over 60 s | not run |
| cast, no datatype | `LookupAmbiguous` | after | 0.0107 | 0.0358 | 0.2887 | 0.0957 |
| cast, no datatype | `LookupAmbiguous` | keyed | 0.0131 | 0.0502 | 0.2193 | 0.1861 |
| reference node's name | `construct` | before | 0.5015 | 6.003 | over 60 s | not run |
| reference node's name | `construct` | after | 0.0197 | 0.0412 | 0.3077 | 0.1743 |
| reference node's name | `construct` | keyed | 0.0188 | 0.0623 | 0.2639 | 0.236 |
| reference node's name | `LookupUnresolved` | before | 0.315 | 4.681 | over 60 s | not run |
| reference node's name | `LookupUnresolved` | after | 0.0137 | 0.0495 | 0.3079 | 0.1765 |
| reference node's name | `LookupUnresolved` | keyed | 0.0207 | 0.0725 | 0.3168 | 0.2895 |
| reference node's name | `LookupAmbiguous` | before | 0.384 | 5.982 | over 60 s | not run |
| reference node's name | `LookupAmbiguous` | after | 0.0096 | 0.0287 | 0.2363 | 0.0996 |
| reference node's name | `LookupAmbiguous` | keyed | 0.0127 | 0.0489 | 0.2239 | 0.1983 |
| lookup expression | `IdentityAmbiguous` | before | 1.592 | 23.9 | over 60 s | not run |
| lookup expression | `IdentityAmbiguous` | after | 0.0128 | 0.023 | 0.2359 | 0.0737 |
| lookup expression | `IdentityAmbiguous` | keyed | 0.0139 | 0.0425 | 0.1669 | 0.1635 |
| lookup expression | `construct` | before | 1.616 | 24.37 | over 60 s | not run |
| lookup expression | `construct` | after | 0.012 | 0.0402 | 0.2734 | 0.1043 |
| lookup expression | `construct` | keyed | 0.0131 | 0.049 | 0.2135 | 0.1926 |
| cast to xsd:string | `construct` | before | 0.1258 | 0.056 | 0.1912 | 0.1861 |
| cast to xsd:string | `construct` | after | 0.0169 | 0.0483 | 0.1817 | 0.1792 |
| cast to xsd:string | `construct` | keyed | 0.0207 | 0.0605 | 0.2375 | 0.2341 |
| cast to xsd:string | `LookupUnresolved` | before | 0.0293 | 0.0774 | 0.3243 | 0.3183 |
| cast to xsd:string | `LookupUnresolved` | after | 0.0164 | 0.0603 | 0.2505 | 0.2286 |
| cast to xsd:string | `LookupUnresolved` | keyed | 0.0236 | 0.0872 | 0.361 | 0.3645 |
| cast to xsd:string | `LookupAmbiguous` | before | 0.0155 | 0.0436 | 0.1737 | 0.2862 |
| cast to xsd:string | `LookupAmbiguous` | after | 0.0125 | 0.0417 | 0.1653 | 0.1904 |
| cast to xsd:string | `LookupAmbiguous` | keyed | 0.0157 | 0.0522 | 0.209 | 0.2107 |
| term comparison | `construct` | before | 0.1238 | 0.0522 | 0.1929 | 0.1963 |
| term comparison | `construct` | after | 0.0162 | 0.0449 | 0.1825 | 0.1892 |
| term comparison | `construct` | keyed | no form | no form | no form | no form |
| term comparison | `LookupUnresolved` | before | 0.0283 | 0.0713 | 0.3012 | 0.3228 |
| term comparison | `LookupUnresolved` | after | 0.0179 | 0.0536 | 0.2438 | 0.2128 |
| term comparison | `LookupUnresolved` | keyed | no form | no form | no form | no form |
| term comparison | `LookupAmbiguous` | before | 0.015 | 0.0423 | 0.1656 | 0.1624 |
| term comparison | `LookupAmbiguous` | after | 0.0112 | 0.0403 | 0.1589 | 0.1625 |
| term comparison | `LookupAmbiguous` | keyed | no form | no form | no form | no form |

#### dotNetRDF

| Lookup | Query | Form | 500 | 2000 | 8000 | 8000x50 |
|---|---|---|---|---|---|---|
| lexical comparison | `construct` | before | 1.613 | 9.877 | over 60 s | not run |
| lexical comparison | `construct` | after | 0.0235 | 0.0543 | 0.4411 | 0.3935 |
| lexical comparison | `construct` | keyed | 0.014 | 0.0439 | 0.2191 | 0.193 |
| lexical comparison | `LookupUnresolved` | before | 0.0381 DIFFERENT | 0.1152 DIFFERENT | 0.3003 DIFFERENT | 0.2131 DIFFERENT |
| lexical comparison | `LookupUnresolved` | after | 0.0146 | 0.0522 | 0.2902 | 0.1564 |
| lexical comparison | `LookupUnresolved` | keyed | 0.166 | 0.742 | 33.11 | 4.357 |
| lexical comparison | `LookupAmbiguous` | before | 0.6542 | 9.876 | over 60 s | not run |
| lexical comparison | `LookupAmbiguous` | after | 0.0124 | 0.041 | 0.4768 | 0.1016 |
| lexical comparison | `LookupAmbiguous` | keyed | 0.0078 | 0.0339 | 0.1731 | 0.1135 |
| cast, no datatype | `construct` | before | 1.554 | 10.14 | over 60 s | not run |
| cast, no datatype | `construct` | after | 0.021 | 0.0546 | 0.4364 | 0.396 |
| cast, no datatype | `construct` | keyed | 0.0121 | 0.0538 | 0.2058 | 0.1627 |
| cast, no datatype | `LookupUnresolved` | before | 0.0309 DIFFERENT | 0.0683 DIFFERENT | 0.2766 DIFFERENT | 0.2291 DIFFERENT |
| cast, no datatype | `LookupUnresolved` | after | 0.029 | 0.0563 | 0.2226 | 0.14 |
| cast, no datatype | `LookupUnresolved` | keyed | 0.1719 | 0.8006 | 32.01 | 4.215 |
| cast, no datatype | `LookupAmbiguous` | before | 0.668 | 10.21 | over 60 s | not run |
| cast, no datatype | `LookupAmbiguous` | after | 0.0139 | 0.0383 | 0.4181 | 0.0902 |
| cast, no datatype | `LookupAmbiguous` | keyed | 0.0092 | 0.0515 | 0.1622 | 0.3138 |
| reference node's name | `construct` | before | 1.655 | 8.851 | over 60 s | not run |
| reference node's name | `construct` | after | 0.0231 | 0.0418 | 0.4133 | 0.1944 |
| reference node's name | `construct` | keyed | 0.0139 | 0.0461 | 0.2008 | 0.15 |
| reference node's name | `LookupUnresolved` | before | 0.0302 DIFFERENT | 0.0578 DIFFERENT | 0.2854 DIFFERENT | 0.1743 DIFFERENT |
| reference node's name | `LookupUnresolved` | after | 0.0139 | 0.0381 | 0.2104 | 0.1398 |
| reference node's name | `LookupUnresolved` | keyed | 0.1936 | 0.7695 | 32.24 | 4.331 |
| reference node's name | `LookupAmbiguous` | before | 0.6341 | 9.345 | over 60 s | not run |
| reference node's name | `LookupAmbiguous` | after | 0.0124 | 0.0318 | 0.4383 | 0.1081 |
| reference node's name | `LookupAmbiguous` | keyed | 0.0077 | 0.0234 | 0.163 | 0.0998 |
| lookup expression | `IdentityAmbiguous` | before | 1.942 | 25.37 | over 60 s | not run |
| lookup expression | `IdentityAmbiguous` | after | 0.009 | 0.0334 | 0.333 | 0.1291 |
| lookup expression | `IdentityAmbiguous` | keyed | 0.0043 | 0.0235 | 0.1321 | 0.084 |
| lookup expression | `construct` | before | 1.747 | 37.55 | over 60 s | not run |
| lookup expression | `construct` | after | 0.0106 | 0.3611 | 0.4956 | 0.1117 |
| lookup expression | `construct` | keyed | 0.0075 | 0.0855 | 0.2011 | 0.119 |
| cast to xsd:string | `construct` | before | 0.0861 | 0.0739 | 0.1561 | 0.1817 |
| cast to xsd:string | `construct` | after | 0.0275 | 0.0821 | 0.2186 | 0.1086 |
| cast to xsd:string | `construct` | keyed | 0.0202 | 0.0565 | 0.2476 | 0.1858 |
| cast to xsd:string | `LookupUnresolved` | before | 0.1028 | 0.8781 | 9.188 | 1.551 |
| cast to xsd:string | `LookupUnresolved` | after | 0.0311 | 0.0912 | 0.296 | 0.1518 |
| cast to xsd:string | `LookupUnresolved` | keyed | 0.0707 | 0.5906 | 9.748 | 1.48 |
| cast to xsd:string | `LookupAmbiguous` | before | 0.0335 | 0.0335 | 0.1037 | 0.0879 |
| cast to xsd:string | `LookupAmbiguous` | after | 0.0248 | 0.0414 | 0.2064 | 0.0762 |
| cast to xsd:string | `LookupAmbiguous` | keyed | 0.0189 | 0.0389 | 0.099 | 0.0826 |
| term comparison | `construct` | before | 0.0758 | 0.0774 | 0.1371 | 0.0992 |
| term comparison | `construct` | after | 0.0185 | 0.0442 | 0.1719 | 0.0867 |
| term comparison | `construct` | keyed | no form | no form | no form | no form |
| term comparison | `LookupUnresolved` | before | 0.1255 | 1.026 | 12.22 | 2.651 |
| term comparison | `LookupUnresolved` | after | 0.0217 | 0.0658 | 0.194 | 0.1225 |
| term comparison | `LookupUnresolved` | keyed | no form | no form | no form | no form |
| term comparison | `LookupAmbiguous` | before | 0.0224 | 0.0432 | 0.0903 | 0.0716 |
| term comparison | `LookupAmbiguous` | after | 0.0221 | 0.0378 | 0.0901 | 0.0628 |
| term comparison | `LookupAmbiguous` | keyed | no form | no form | no form | no form |


Every row compared was equal to Oxigraph's compiled-now rows except one kind. **dotNetRDF returns wrong rows for the earlier text of `LookupUnresolved`** in the three cases that hold a `FILTER NOT EXISTS` with a filter on the record's value (lexical comparison, cast with no datatype, reference node's name), at every size, 229 rows too many at 500 by 500 and 3,658 too many at 8,000 by 8,000. `engines.py reduce` holds the smallest case, a record "a", a record "b" and one member "a", where only the record "b" is unresolved. dotNetRDF 3.5.2 returns both for a `FILTER NOT EXISTS` whose inner `FILTER` compares a variable bound outside it, with or without `STR` and with or without a graph, and returns the right row where the pattern itself shares the variable or the check is a `MINUS`. Oxigraph and Jena return the right row in all five. No engine refused a query. The times of those three rows are left out of what follows.

What the figures say, for each engine and no further. Three sizes do not settle an exponent.

Oxigraph. The earlier text of a comparison of text grew about fifteen times from 500 to 2,000 and again to 8,000 in a `CONSTRUCT` and an ambiguity check (0.053, 0.78, 11.6 s), which is the product, and its unresolved check was over 60 s at 2,000. The compiled-now text and the keyed form grew about as the sum (0.004, 0.012, 0.044 s), apart from the keyed unresolved check of the cast to `xsd:string`, which grew with the product (0.012, 0.098, 1.16 s) where the compiled-now text did not.

Jena ARQ. The earlier text of a comparison of text grew about ten times to 2,000 (1.5 to 16.5 s for the `CONSTRUCT` of a lexical comparison) and was over 60 s at 8,000, which fits the product with two sizes and a limit behind it. The earlier text of the cast to `xsd:string` and of the term comparison did not grow with the product (0.03, 0.08, 0.32 s for the unresolved check), so on Jena the compiled-now text changed little for those two. The compiled-now text and the keyed form both grew about as the sum (0.016, 0.057, 0.35 s and 0.020, 0.074, 0.32 s for the unresolved check of a lexical comparison), and the data cannot tell them apart. The earlier text was not run under 50 members where it was over 60 s at 8,000.

dotNetRDF. The earlier text of a comparison of text grew about six times to 2,000 and was over 60 s at 8,000 (1.6, 9.9 s for the `CONSTRUCT` of a lexical comparison), faster than the sum, and with one step measured not yet the product. The earlier unresolved check of the cast to `xsd:string` and of the term comparison grew about ten times a step (0.10, 0.88, 9.2 s and 0.13, 1.03, 12.2 s). The compiled-now text grew about as the sum (0.015, 0.052, 0.29 s for the unresolved check of a lexical comparison). The keyed unresolved check, which keeps a `FILTER NOT EXISTS`, grew faster than the sum (0.17, 0.74, 33 s, and 4.4 s under 50 members), where the keyed construct and ambiguity check did not (0.014, 0.044, 0.22 s). So on dotNetRDF the keyed form is not faster than the compiled-now text, and is slower for the unresolved check.

## What it does not cover

Any Oxigraph version but 0.5.13, any engine but Oxigraph, Jena ARQ and dotNetRDF and any other version of them, the other engines on the inverse, guarded and contextual cases and on a join's conditions, and memory. The case that reads an earlier mapping's output needs a run's kept graphs, so `tools/mork_rdf`'s own tests compare its rows and this check leaves it out.

## Measured results for a join

Oxigraph 0.5.13 in memory through pyoxigraph, Python 3.14.7, a laptop running macOS, 2026-12-09, one run each, `PYTHONPATH=tools python benchmark/mork-rdf-lookup-cost/check.py <the join cases of a part>`, five parts of one to two minutes each, exit 0 for each and every pair of rows compared equal. Seconds. R orders and M customers, both 500, 2,000 or 8,000. A text is not run where the last two times predict more than 20 s. A term comparison's construct and ambiguity check are unchanged.

| Join | Query | Before, 500 | 2,000 | 8,000 | After, 500 | 2,000 | 8,000 |
|---|---|---|---|---|---|---|---|
| term comparison | construct | unchanged | unchanged | unchanged | 0.013 | 0.0082 | 0.0379 |
|  | `JoinUnmatched` | 0.0654 | 1.068 | 17.39 | 0.0014 | 0.0087 | 0.0285 |
|  | `JoinAmbiguous` | unchanged | unchanged | unchanged | 0.0015 | 0.0116 | 0.0268 |
| cast to xsd:integer | construct | 0.0288 | 0.417 | 6.844 | 0.002 | 0.008 | 0.0349 |
|  | `JoinUnmatched` | 0.0516 | 0.7912 | 13.42 | 0.0013 | 0.006 | 0.0245 |
|  | `JoinAmbiguous` | 0.0275 | 0.4133 | 6.519 | 0.0018 | 0.0096 | 0.0312 |
| cast to xsd:string | construct | 0.0281 | 0.4198 | 6.65 | 0.0019 | 0.0084 | 0.0326 |
|  | `JoinUnmatched` | 0.058 | 0.8991 | 15.07 | 0.0013 | 0.0056 | 0.0233 |
|  | `JoinAmbiguous` | 0.0276 | 0.4191 | 6.575 | 0.0018 | 0.0073 | 0.0304 |
| two conditions, term and cast | construct | 0.0039 | 0.0147 | 0.0648 | 0.0035 | 0.0138 | 0.0658 |
|  | `JoinUnmatched` | 0.0846 | 1.304 | not run | 0.002 | 0.0084 | 0.0546 |
|  | `JoinAmbiguous` | 0.0033 | 0.0134 | 0.0629 | 0.0033 | 0.0132 | 0.0609 |
| at most one link, cast | construct | 0.0407 | 0.5389 | 8.635 | 0.007 | 0.0164 | 0.0861 |
|  | `JoinUnmatched` | 0.0771 | 0.9367 | 15.79 | 0.0011 | 0.0039 | 0.0243 |
|  | `JoinAmbiguous` | 0.0186 | 0.2613 | 4.266 | 0.0022 | 0.0081 | 0.0405 |
|  | `JoinManyMatches` | 0.023 | 0.2796 | 4.617 | 0.0041 | 0.0082 | 0.0537 |
| candidate, no guard, cast | construct | 0.0294 | 0.4119 | 6.583 | 0.0019 | 0.0072 | 0.0308 |
|  | `JoinUnmatched` | 0.0516 | 0.7617 | 12.67 | 0.0013 | 0.0047 | 0.0201 |
|  | `JoinAmbiguous` | 0.0275 | 0.4225 | 6.632 | 0.0018 | 0.0071 | 0.0292 |
| beneath a contextual frame, cast | construct | 0.0281 | 0.4027 | 6.677 | 0.0031 | 0.0122 | 0.0544 |
|  | `JoinUnmatched` | 0.0567 | 0.8614 | 15.16 | 0.0025 | 0.0101 | 0.0481 |
|  | `JoinAmbiguous` | 0.0281 | 0.4218 | 6.582 | 0.003 | 0.0127 | 0.0517 |
| cast, no datatype | construct | 0.1591 | 2.468 | not run | 0.0029 | 0.0115 | 0.053 |
|  | `JoinUnmatched` | 16.72 | not run | not run | 0.0015 | 0.0053 | 0.0224 |
|  | `JoinAmbiguous` | 0.4529 | not run | not run | 0.0026 | 0.0095 | 0.0415 |
| lexical comparison | construct | 0.1608 | 2.474 | not run | 0.0029 | 0.012 | 0.0539 |
|  | `JoinUnmatched` | 16.68 | not run | not run | 0.0015 | 0.0053 | 0.0228 |
|  | `JoinAmbiguous` | 0.4527 | not run | not run | 0.0026 | 0.0096 | 0.0453 |
| two conditions, lexical and term | construct | 0.1395 | 2.244 | not run | 0.0042 | 0.0165 | 0.0727 |
|  | `JoinUnmatched` | 24.6 | not run | not run | 0.0023 | 0.0079 | 0.0337 |
|  | `JoinAmbiguous` | 0.1133 | 1.746 | not run | 0.0034 | 0.0137 | 0.0582 |
| two conditions, cast and lexical | construct | 0.0264 | 0.3484 | 5.318 | 0.005 | 0.0181 | 0.0788 |
|  | `JoinUnmatched` | 27.9 | not run | not run | 0.0023 | 0.0086 | 0.0372 |
|  | `JoinAmbiguous` | 0.0249 | 0.3401 | 5.335 | 0.0041 | 0.0161 | 0.0724 |
| any number of matches, lexical | construct | 0.0487 | 0.7607 | 12.12 | 0.0012 | 0.0049 | 0.0204 |
|  | `JoinUnmatched` | 16.75 | not run | not run | 0.0017 | 0.0053 | 0.0223 |
| at most one link, lexical | construct | 0.2995 | 4.699 | not run | 0.0045 | 0.0183 | 0.0855 |
|  | `JoinUnmatched` | 16.66 | not run | not run | 0.0015 | 0.0052 | 0.0235 |
|  | `JoinAmbiguous` | 0.4535 | not run | not run | 0.0026 | 0.0096 | 0.0438 |
|  | `JoinManyMatches` | 0.1409 | 2.226 | not run | 0.0025 | 0.0101 | 0.0409 |
| candidate, no guard, lexical | construct | 0.1572 | 2.494 | not run | 0.0023 | 0.0092 | 0.043 |
|  | `JoinUnmatched` | 16.62 | not run | not run | 0.0014 | 0.0044 | 0.0191 |
|  | `JoinAmbiguous` | 0.135 | 2.154 | not run | 0.0022 | 0.0085 | 0.0356 |
| beneath a contextual frame, lexical | construct | 0.5107 | not run | not run | 0.0042 | 0.0223 | 0.0778 |
|  | `JoinUnmatched` | 21.01 | not run | not run | 0.0031 | 0.0119 | 0.0453 |
|  | `JoinAmbiguous` | 0.1417 | 2.384 | not run | 0.0039 | 0.0161 | 0.0654 |

The earlier text of a join under a comparison of text grew with the orders times the customers, and its unmatched check with the orders times the square of the customers, 16.7 s at 500 by 500. A cast cost the product for each query, 6.8 s at 8,000 by 8,000. The unmatched check of a term comparison was a `FILTER NOT EXISTS` over two patterns and took 17.4 s at 8,000 by 8,000, though the construct beside it was linear. The compiled queries take 0.02 to 0.09 s for each query at 8,000 by 8,000 under every comparison. A two-condition key of a text and a term, the second held by five regions, took 1.6 times the earlier text's time while the text sub-select held no class pattern of its own and the two grew with the square of the records. The class pattern is read inside the sub-select now, and the same query takes 0.07 s at 8,000.
