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

The first argument names the engine, the second a case (`all`, or a name `engines.py list` prints), and each further argument a size, N records and N members or `RxM`. The table is the six cases of `engines.py list` run one at a time on each engine at 500, 2000, 8000 and 8000x50, on the laptop of the table above, 2026-12-09 and 2026-12-10, with Oxigraph 0.5.13 through pyoxigraph, Jena ARQ 5.1.0, dotNetRDF 3.5.2 on the .NET runtime 10.0.15 and Python 3.14.7, one run each. Seconds. The columns 500, 2000 and 8000 are that many records and as many members, and 8000x50 is 8,000 records under 50 members. The keyed form's key writes are printed beside it and are not in its time. They took 0.0013 to 0.044 s on Oxigraph, 0.012 to 0.28 s on Jena and 0.054 to 1.13 s on dotNetRDF across the runs. An invocation took from 8 s to 4 minutes, so some ran longer than two minutes, nearly all of it a form that was stopped at 60 s or slow at 2,000. MLK-5 ran the cases it left out and the joins, in the section after this one.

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

### MLK-5, the cases MLK-4 left out and every join

PRI-87 asks that MLK-2 is decided only once every supported engine has run every kind of query it affects. `engines.py` now also runs the lookup cases MLK-4 left out, which are `cast to xsd:integer`, `inverse, lexical`, `guarded, lexical`, `guarded, term`, `guarded, cast`, `beneath a contextual frame, lexical` and `beneath a contextual frame, cast`, and each join case of `check.py`, named `join, ` and the case. A join's data is `check.join_store_of`, all in the default graph, and a join's queries are each of the case that read the customers, its construct, `JoinUnmatched`, `JoinAmbiguous` and `JoinManyMatches` where it has them. `Uncovered` and `InstanceExcluded` read no customers and are not run. The case `an earlier mapping's output, by name` needs a run's kept graphs and is not run, as before. `check.py` and everything under `tools/` are unchanged.

The three forms are those above. A keyed form is `keyed` as it is, with no change. For a join it gives a keyed form for `JoinUnmatched` of each case with a cast comparison and for `JoinManyMatches` of `at most one link, cast`, and for no other join query. Those are the same function applied unchanged, with the key writes it returns, and their rows were compared like any other form. The other join queries have no keyed form and the tables say `no keyed form` for them, for one of two reasons. A comparison of text in a join reads the customers in the default graph where all three of `keyed`'s shapes for a comparison of text expect a `GRAPH` pattern on the reference, and a term comparison joins the record's own term, which `keyed` has no form for. A cast join's construct and `JoinAmbiguous` hold the record's value in a sub-select as well as in the outer pattern, and `keyed` fails on that with a `ValueError` where it expects the pattern once. A keyed form for any of them would be a new rewrite and a design, so none was written. A lookup's `guarded, term` has no keyed form for the same reason as the term comparison.

Each of the 87 invocations was one case on one engine, run alone and one after another on the laptop of the table above on 2026-12-10, with the versions the script printed, `pyoxigraph 0.5.13`, `Jena ARQ 5.1.0` and `dotNetRDF 3.5.2, .NET runtime 10.0.15`, all with Python 3.14.7 and a 60 s limit. Each time is one run. A lookup case ran at 500, 2000 and 8000 in one invocation and at 8000x50 in another, so that a form over the limit at 8000 was still run at 8000x50, and a join case ran at 500, 2000 and 8000.

```bash
mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py <oxigraph|jena|dotnetrdf> "inverse, lexical" 500 2000 8000
mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py <oxigraph|jena|dotnetrdf> "inverse, lexical" 8000x50
mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py <oxigraph|jena|dotnetrdf> "join, at most one link, cast" 500 2000 8000
```

The first two were run for each of the seven lookup cases above and the third for each of the 15 cases of `engines.py list` that start with `join, `. Seconds, each cell one run. A cell says `over 60 s` where the form was stopped at the limit, `not run` where it was not run because the form passed the limit at a smaller size of the invocation, `no keyed form` as above, and `refused` where the engine refused the query. `(rows differ)` marks a time whose rows were not Oxigraph's compiled-now rows. The keyed form's key writes are not in its time. They took up to 0.035 s on Oxigraph, 0.0086 to 0.35 s on Jena and 0.025 to 1.14 s on dotNetRDF.

**Row differences.** Oxigraph and Jena gave Oxigraph's compiled-now rows for every form that ran. dotNetRDF did not for 12 forms, and refused others.
- The earlier unresolved check of a lexical comparison returned rows that Oxigraph's compiled-now text does not, the finding above, for `inverse, lexical` (500, 2000, 8000 and 8000x50), `beneath a contextual frame, lexical` (the same), `guarded, lexical` (500, 2000 and 8000x50) and for `JoinUnmatched` of eight join cases at 500, 2000 and 8000. They are `any number of matches, lexical`, `at most one link, lexical`, `beneath a contextual frame, lexical`, `candidate, no guard, lexical`, `cast, no datatype`, `lexical comparison`, `two conditions, cast and lexical` and `two conditions, lexical and term`. Each holds the record's value in a `FILTER NOT EXISTS` with a filter on it.
- The keyed `JoinUnmatched` of `two conditions, cast and lexical` returned extra rows on dotNetRDF at 500, 2000 and 8000. It is the one keyed form that kept a `FILTER NOT EXISTS` with a text filter, and it is the same fault.
- dotNetRDF **refused** queries of the joins with a cast comparison that hold a sub-select, with `RdfQueryException ... Cannot use a BIND assigment to BIND to a variable that has previously been used in the Query`, in the earlier text and in the text the compiler writes now. It did so for the construct and `JoinAmbiguous` of `cast to xsd:integer`, `cast to xsd:string`, `candidate, no guard, cast`, `beneath a contextual frame, cast` and `at most one link, cast`, for the `JoinManyMatches` of the last, and for the construct and `JoinAmbiguous` of `two conditions, term and cast` at every size, and of the earlier text of `two conditions, cast and lexical`. Where a cell says `over 60 s` for one of these at 8,000 the engine had not reached the refusal in 60 s, so no time of a working query is meant. The error is raised in the sub-select, which binds the cast's variable that the outer pattern binds too. The smallest query that refuses has not been reduced. This is a finding for the maintainer, since a join the compiler writes today cannot be run on dotNetRDF for any of these cases.
- No other form on any engine was refused or differed.

**What the figures say, from the tables below, one run each, and only for the sizes run.**

Oxigraph. Every compiled-now text of a lookup and of a join takes under 0.11 s at 8,000 by 8,000. The earlier text of a comparison of text was over 60 s or not run for each unresolved check and unmatched check, and 11.5 s to over 60 s for the constructs, and a cast took 0.6 to 15 s. Where a keyed form exists it equals the compiled-now text for a comparison of text (0.03 to 0.08 s). For a cast it equals or exceeds the earlier text, not the compiled one, for the unresolved check of a lookup (1.0 to 1.2 s) and for every keyed `JoinUnmatched` of a cast join (11.5 to 18.8 s, the `FILTER NOT EXISTS` form), so it gains nothing there. For `beneath a contextual frame, cast` the keyed construct and ambiguity check took 23.6 s at 8,000 and 22 s at 8000x50, where the earlier text took 2.6 s and 0.05 s and the compiled-now text 0.04 s, so the keyed form is the slowest of the three.

Jena ARQ. The compiled-now text of a lookup took 0.17 to 0.37 s at 8,000 by 8,000 for every case, beside an earlier text over 60 s for a comparison of text and the same time as the compiled-now text for the cast and term comparisons. Keyed forms took the same time as the compiled-now text. For joins the compiled-now `JoinUnmatched` is a `MINUS` and took 0.07 to 0.51 s. The compiled-now construct, `JoinAmbiguous` and `JoinManyMatches` of a join under a comparison of text were **over 60 s at 8,000 by 8,000** for `at most one link, lexical`, `beneath a contextual frame, lexical`, `candidate, no guard, lexical`, `cast, no datatype`, `lexical comparison` and `two conditions, lexical and term`, and for the construct and `JoinAmbiguous` of `two conditions, cast and lexical`, where the earlier text took 0.3 s. So on Jena the change of MLK-3 does not remove the product from those join queries, and none has a keyed form.

dotNetRDF. The compiled-now text of a lookup that reads the reference took under 0.7 s at 8,000 by 8,000 for the comparison and cast cases, apart from the **guarded** cases. There the unresolved checks took 16.6 s (lexical), 31 s (term) and 41.8 s (cast), and the construct and ambiguity check of `guarded, lexical` 9.4 and 10.3 s. The keyed unresolved check of a guarded case was over 60 s at 8,000 and 55 to 60 s at 8000x50, and the keyed unresolved check of `inverse, lexical` and `beneath a contextual frame, lexical` took 26 and 31 s against 0.42 s compiled-now, as MLK-4 found. A join under a comparison of text took under 1.4 s compiled-now for each query. A cast join's `JoinUnmatched` took 0.20 to 0.34 s compiled-now against 39 to 44 s for the earlier text and 42 to 45 s keyed, in the four cases where those ran, and over 60 s in both in the other two. The compiled-now construct and `JoinAmbiguous` of a cast join could not be run, as above.

Taken together, and only for the 8,000 by 8,000 column, no keyed form beat the compiled-now text by more than 0.4 s on any engine (the largest gain was dotNetRDF's `LookupAmbiguous` of `inverse, lexical` and `beneath a contextual frame, lexical`, about 0.3 s). The keyed form was slower than the compiled-now text on Oxigraph for `beneath a contextual frame, cast`, and on dotNetRDF for every unresolved check and every cast join's `JoinUnmatched`. The joins that are over 60 s on Jena under a comparison of text have no keyed form, so this slice leaves them unanswered by a key.

**Not run.**
- The case `an earlier mapping's output, by name`, which needs a run's kept graphs.
- A keyed form for the join queries listed above as having none, for the lookup `guarded, term` and for term comparisons.
- A join at 8000x50 and any size above 8,000.
- Any form after one of its smaller sizes passed 60 s in the same invocation, as the cells say.
- The six lookup cases of MLK-4, which are not run again here.
- Any engine version but the three printed, and memory.

#### A keyed join written by hand

`keyed` returns no form for a join under a comparison of text, so the tables below cannot say whether a key would answer the queries of such a join that Jena ARQ does not finish. `keyed_join.py` holds the three queries of `join, lexical comparison` written by hand over key triples, each order's and each customer's code as text in a graph of keys, and runs them on the same data. Run it as `mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/keyed_join.py <oxigraph|jena|dotnetrdf> <size>...`. Every form gave Oxigraph's compiled-now rows on each engine at 500, 2,000 and 8,000 of each. Seconds at 8,000 by 8,000, one run on 2026-12-10, the key writes apart.

| Engine | `construct` | `JoinUnmatched` | `JoinAmbiguous` | Key writes |
|---|---|---|---|---|
| Oxigraph 0.5.13 | 0.032 | 0.068 | 0.021 | 0.027 |
| Jena ARQ 5.1.0 | 0.28 | 0.22 | 0.19 | 0.18 |
| dotNetRDF 3.5.2 | 0.28 | 25.1 | 0.087 | 0.92 |

On Jena the compiled-now `construct` and `JoinAmbiguous` of this case are over 60 s, so a key does answer them there. On dotNetRDF the keyed `JoinUnmatched` is a `FILTER NOT EXISTS` and took 25.1 s where the compiled-now `MINUS` took 0.25 s. One text with no key, the orders in a sub-select of their own beside the customers' sub-select, was also tried once and not kept. It was over 60 s on Jena at 8,000 by 8,000 and took 0.44 s and 0.30 s on dotNetRDF. No other text without a key was tried, and the other five joins under a comparison of text were not written by hand.

#### Oxigraph 0.5.13, the control, the lookups MLK-5 added

| Lookup | Query | Form | 500 | 2000 | 8000 | 8000x50 |
|---|---|---|---|---|---|---|
| beneath a contextual frame, cast | `construct` | before | 0.0133 | 0.1775 | 2.616 | 0.0487 |
| beneath a contextual frame, cast | `construct` | after | 0.0033 | 0.0098 | 0.0397 | 0.0324 |
| beneath a contextual frame, cast | `construct` | keyed | 0.0891 | 1.468 | 23.63 | 22.03 |
| beneath a contextual frame, cast | `LookupUnresolved` | before | 0.0111 | 0.0938 | 1.214 | 0.102 |
| beneath a contextual frame, cast | `LookupUnresolved` | after | 0.0068 | 0.0244 | 0.0965 | 0.0898 |
| beneath a contextual frame, cast | `LookupUnresolved` | keyed | 0.0111 | 0.0933 | 1.191 | 0.1059 |
| beneath a contextual frame, cast | `LookupAmbiguous` | before | 0.0139 | 0.2081 | 2.977 | 0.0467 |
| beneath a contextual frame, cast | `LookupAmbiguous` | after | 0.0021 | 0.0092 | 0.0357 | 0.0278 |
| beneath a contextual frame, cast | `LookupAmbiguous` | keyed | 0.0925 | 1.478 | 23.65 | 22.16 |
| beneath a contextual frame, lexical | `construct` | before | 0.0508 | 0.7746 | 11.71 | 0.1185 |
| beneath a contextual frame, lexical | `construct` | after | 0.004 | 0.0132 | 0.0583 | 0.0431 |
| beneath a contextual frame, lexical | `construct` | keyed | 0.0036 | 0.0117 | 0.0465 | 0.0498 |
| beneath a contextual frame, lexical | `LookupUnresolved` | before | 6.65 | over 60 s | not run | 1.288 |
| beneath a contextual frame, lexical | `LookupUnresolved` | after | 0.0057 | 0.0212 | 0.0793 | 0.0708 |
| beneath a contextual frame, lexical | `LookupUnresolved` | keyed | 0.0055 | 0.0201 | 0.0749 | 0.0802 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | before | 0.0518 | 0.7923 | 12.25 | 0.118 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | after | 0.0032 | 0.0096 | 0.0385 | 0.0295 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | keyed | 0.0028 | 0.0088 | 0.034 | 0.0357 |
| cast to xsd:integer | `construct` | before | 0.0106 | 0.1464 | 2.194 | 0.0341 |
| cast to xsd:integer | `construct` | after | 0.0024 | 0.0072 | 0.0258 | 0.0207 |
| cast to xsd:integer | `construct` | keyed | 0.0023 | 0.0069 | 0.0239 | 0.0261 |
| cast to xsd:integer | `LookupUnresolved` | before | 0.0098 | 0.0962 | 1.056 | 0.0881 |
| cast to xsd:integer | `LookupUnresolved` | after | 0.0059 | 0.0212 | 0.083 | 0.0782 |
| cast to xsd:integer | `LookupUnresolved` | keyed | 0.0099 | 0.0837 | 1.05 | 0.0902 |
| cast to xsd:integer | `LookupAmbiguous` | before | 0.0114 | 0.1838 | 2.777 | 0.0314 |
| cast to xsd:integer | `LookupAmbiguous` | after | 0.0014 | 0.0068 | 0.0243 | 0.0158 |
| cast to xsd:integer | `LookupAmbiguous` | keyed | 0.0012 | 0.0055 | 0.02 | 0.0212 |
| guarded, cast | `construct` | before | 0.0109 | 0.1481 | 2.234 | 0.0351 |
| guarded, cast | `construct` | after | 0.0024 | 0.0066 | 0.0261 | 0.0199 |
| guarded, cast | `construct` | keyed | 0.0022 | 0.0062 | 0.0227 | 0.026 |
| guarded, cast | `LookupUnresolved` | before | 0.0064 | 0.0488 | 0.5816 | 0.0589 |
| guarded, cast | `LookupUnresolved` | after | 0.0046 | 0.0152 | 0.0601 | 0.0538 |
| guarded, cast | `LookupUnresolved` | keyed | 0.0084 | 0.0786 | 1.038 | 0.0677 |
| guarded, cast | `LookupAmbiguous` | before | 0.0117 | 0.1813 | 2.781 | 0.0353 |
| guarded, cast | `LookupAmbiguous` | after | 0.0015 | 0.0055 | 0.0235 | 0.0206 |
| guarded, cast | `LookupAmbiguous` | keyed | 0.0014 | 0.0047 | 0.0199 | 0.0241 |
| guarded, lexical | `construct` | before | 0.0482 | 0.7428 | 11.78 | 0.1021 |
| guarded, lexical | `construct` | after | 0.003 | 0.0091 | 0.0371 | 0.0276 |
| guarded, lexical | `construct` | keyed | 0.0027 | 0.0079 | 0.0293 | 0.0334 |
| guarded, lexical | `LookupUnresolved` | before | 5.604 | over 60 s | not run | 1.144 |
| guarded, lexical | `LookupUnresolved` | after | 0.0039 | 0.0131 | 0.0504 | 0.0416 |
| guarded, lexical | `LookupUnresolved` | keyed | 0.0037 | 0.0119 | 0.0465 | 0.0465 |
| guarded, lexical | `LookupAmbiguous` | before | 0.0485 | 0.7701 | 12.02 | 0.0946 |
| guarded, lexical | `LookupAmbiguous` | after | 0.0017 | 0.0071 | 0.0286 | 0.0203 |
| guarded, lexical | `LookupAmbiguous` | keyed | 0.0014 | 0.0052 | 0.0228 | 0.0278 |
| guarded, term | `construct` | before | 0.0024 | 0.0066 | 0.025 | 0.0266 |
| guarded, term | `construct` | after | 0.0023 | 0.0066 | 0.0243 | 0.0279 |
| guarded, term | `construct` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| guarded, term | `LookupUnresolved` | before | 0.0079 | 0.0841 | 1.046 | 0.0574 |
| guarded, term | `LookupUnresolved` | after | 0.0041 | 0.0137 | 0.0525 | 0.046 |
| guarded, term | `LookupUnresolved` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| guarded, term | `LookupAmbiguous` | before | 0.0013 | 0.0045 | 0.0194 | 0.0252 |
| guarded, term | `LookupAmbiguous` | after | 0.0012 | 0.0047 | 0.0189 | 0.024 |
| guarded, term | `LookupAmbiguous` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| inverse, lexical | `construct` | before | 0.0475 | 0.7263 | 11.5 | 0.1053 |
| inverse, lexical | `construct` | after | 0.0033 | 0.0101 | 0.0406 | 0.0305 |
| inverse, lexical | `construct` | keyed | 0.0029 | 0.0097 | 0.0362 | 0.0391 |
| inverse, lexical | `LookupUnresolved` | before | 5.624 | over 60 s | not run | 1.169 |
| inverse, lexical | `LookupUnresolved` | after | 0.0053 | 0.0176 | 0.0674 | 0.0588 |
| inverse, lexical | `LookupUnresolved` | keyed | 0.0049 | 0.0167 | 0.0637 | 0.0662 |
| inverse, lexical | `LookupAmbiguous` | before | 0.05 | 0.7676 | 11.82 | 0.0911 |
| inverse, lexical | `LookupAmbiguous` | after | 0.0024 | 0.0069 | 0.0278 | 0.0174 |
| inverse, lexical | `LookupAmbiguous` | keyed | 0.0022 | 0.0062 | 0.0229 | 0.0262 |

#### Oxigraph 0.5.13, the control, the joins

| Join | Query | Form | 500 | 2000 | 8000 |
|---|---|---|---|---|---|
| any number of matches, lexical | `construct` | before | 0.0494 | 0.7498 | 11.78 |
| any number of matches, lexical | `construct` | after | 0.0029 | 0.0095 | 0.0358 |
| any number of matches, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| any number of matches, lexical | `JoinUnmatched` | before | 15.79 | over 60 s | not run |
| any number of matches, lexical | `JoinUnmatched` | after | 0.006 | 0.0218 | 0.0663 |
| any number of matches, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `construct` | before | 0.0387 | 0.5685 | 8.588 |
| at most one link, cast | `construct` | after | 0.0064 | 0.0228 | 0.0999 |
| at most one link, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `JoinUnmatched` | before | 0.0611 | 0.9449 | 14.59 |
| at most one link, cast | `JoinUnmatched` | after | 0.0025 | 0.0066 | 0.0273 |
| at most one link, cast | `JoinUnmatched` | keyed | 0.0609 | 0.9347 | 14.22 |
| at most one link, cast | `JoinAmbiguous` | before | 0.0185 | 0.2612 | 4.164 |
| at most one link, cast | `JoinAmbiguous` | after | 0.0033 | 0.0101 | 0.0421 |
| at most one link, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `JoinManyMatches` | before | 0.0196 | 0.2893 | 4.445 |
| at most one link, cast | `JoinManyMatches` | after | 0.0033 | 0.01 | 0.0424 |
| at most one link, cast | `JoinManyMatches` | keyed | 0.0203 | 0.2768 | 4.394 |
| at most one link, lexical | `construct` | before | 0.2933 | 4.716 | over 60 s |
| at most one link, lexical | `construct` | after | 0.0061 | 0.0211 | 0.0895 |
| at most one link, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinUnmatched` | before | 15.78 | over 60 s | not run |
| at most one link, lexical | `JoinUnmatched` | after | 0.0052 | 0.0186 | 0.065 |
| at most one link, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinAmbiguous` | before | 0.414 | 6.53 | over 60 s |
| at most one link, lexical | `JoinAmbiguous` | after | 0.0035 | 0.011 | 0.0497 |
| at most one link, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinManyMatches` | before | 0.1346 | 2.127 | 34.6 |
| at most one link, lexical | `JoinManyMatches` | after | 0.0035 | 0.0107 | 0.0456 |
| at most one link, lexical | `JoinManyMatches` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, cast | `construct` | before | 0.0285 | 0.4173 | 6.427 |
| beneath a contextual frame, cast | `construct` | after | 0.0045 | 0.0144 | 0.0601 |
| beneath a contextual frame, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, cast | `JoinUnmatched` | before | 0.0628 | 0.8838 | 13.92 |
| beneath a contextual frame, cast | `JoinUnmatched` | after | 0.0073 | 0.0255 | 0.102 |
| beneath a contextual frame, cast | `JoinUnmatched` | keyed | 0.0606 | 0.8823 | 13.36 |
| beneath a contextual frame, cast | `JoinAmbiguous` | before | 0.0278 | 0.4242 | 6.349 |
| beneath a contextual frame, cast | `JoinAmbiguous` | after | 0.0034 | 0.0136 | 0.0562 |
| beneath a contextual frame, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `construct` | before | 0.5078 | 7.925 | over 60 s |
| beneath a contextual frame, lexical | `construct` | after | 0.0057 | 0.0198 | 0.0857 |
| beneath a contextual frame, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `JoinUnmatched` | before | 20.24 | over 60 s | not run |
| beneath a contextual frame, lexical | `JoinUnmatched` | after | 0.0067 | 0.0222 | 0.0862 |
| beneath a contextual frame, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `JoinAmbiguous` | before | 0.1362 | 2.168 | 33.88 |
| beneath a contextual frame, lexical | `JoinAmbiguous` | after | 0.0047 | 0.0157 | 0.0668 |
| beneath a contextual frame, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, cast | `construct` | before | 0.0276 | 0.4233 | 6.347 |
| candidate, no guard, cast | `construct` | after | 0.003 | 0.0088 | 0.0374 |
| candidate, no guard, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, cast | `JoinUnmatched` | before | 0.0549 | 0.76 | 11.56 |
| candidate, no guard, cast | `JoinUnmatched` | after | 0.0057 | 0.0195 | 0.0774 |
| candidate, no guard, cast | `JoinUnmatched` | keyed | 0.0538 | 0.7679 | 11.48 |
| candidate, no guard, cast | `JoinAmbiguous` | before | 0.0256 | 0.4124 | 6.338 |
| candidate, no guard, cast | `JoinAmbiguous` | after | 0.0018 | 0.0078 | 0.0321 |
| candidate, no guard, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `construct` | before | 0.1533 | 2.434 | 38.06 |
| candidate, no guard, lexical | `construct` | after | 0.004 | 0.013 | 0.0541 |
| candidate, no guard, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `JoinUnmatched` | before | 15.77 | over 60 s | not run |
| candidate, no guard, lexical | `JoinUnmatched` | after | 0.0049 | 0.0167 | 0.0606 |
| candidate, no guard, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `JoinAmbiguous` | before | 0.1332 | 2.08 | 32.18 |
| candidate, no guard, lexical | `JoinAmbiguous` | after | 0.0031 | 0.0093 | 0.0395 |
| candidate, no guard, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `construct` | before | 0.1525 | 2.422 | 37.62 |
| cast, no datatype | `construct` | after | 0.0045 | 0.0149 | 0.0597 |
| cast, no datatype | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `JoinUnmatched` | before | 15.73 | over 60 s | not run |
| cast, no datatype | `JoinUnmatched` | after | 0.0048 | 0.0175 | 0.0635 |
| cast, no datatype | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `JoinAmbiguous` | before | 0.4358 | 6.764 | over 60 s |
| cast, no datatype | `JoinAmbiguous` | after | 0.0035 | 0.0108 | 0.0464 |
| cast, no datatype | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:integer | `construct` | before | 0.0271 | 0.4346 | 6.369 |
| cast to xsd:integer | `construct` | after | 0.0032 | 0.01 | 0.0387 |
| cast to xsd:integer | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:integer | `JoinUnmatched` | before | 0.0557 | 0.7983 | 12.17 |
| cast to xsd:integer | `JoinUnmatched` | after | 0.0058 | 0.0217 | 0.0838 |
| cast to xsd:integer | `JoinUnmatched` | keyed | 0.0529 | 0.7918 | 11.83 |
| cast to xsd:integer | `JoinAmbiguous` | before | 0.0262 | 0.4118 | 6.354 |
| cast to xsd:integer | `JoinAmbiguous` | after | 0.002 | 0.0086 | 0.0345 |
| cast to xsd:integer | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:string | `construct` | before | 0.0279 | 0.4075 | 6.408 |
| cast to xsd:string | `construct` | after | 0.0032 | 0.0094 | 0.038 |
| cast to xsd:string | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:string | `JoinUnmatched` | before | 0.061 | 0.9092 | 13.62 |
| cast to xsd:string | `JoinUnmatched` | after | 0.006 | 0.0214 | 0.084 |
| cast to xsd:string | `JoinUnmatched` | keyed | 0.0601 | 0.8779 | 13.53 |
| cast to xsd:string | `JoinAmbiguous` | before | 0.0262 | 0.4218 | 6.589 |
| cast to xsd:string | `JoinAmbiguous` | after | 0.0019 | 0.0082 | 0.0335 |
| cast to xsd:string | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `construct` | before | 0.1557 | 2.511 | 38.51 |
| lexical comparison | `construct` | after | 0.0045 | 0.0147 | 0.0654 |
| lexical comparison | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `JoinUnmatched` | before | 15.75 | over 60 s | not run |
| lexical comparison | `JoinUnmatched` | after | 0.0052 | 0.0196 | 0.067 |
| lexical comparison | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `JoinAmbiguous` | before | 0.4128 | 6.697 | over 60 s |
| lexical comparison | `JoinAmbiguous` | after | 0.0035 | 0.011 | 0.0468 |
| lexical comparison | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `construct` | before | 0.0032 | 0.0097 | 0.0389 |
| term comparison | `construct` | after | 0.003 | 0.0095 | 0.0383 |
| term comparison | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `JoinUnmatched` | before | 0.0707 | 0.9785 | 14.89 |
| term comparison | `JoinUnmatched` | after | 0.0055 | 0.0195 | 0.0759 |
| term comparison | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `JoinAmbiguous` | before | 0.0015 | 0.0067 | 0.027 |
| term comparison | `JoinAmbiguous` | after | 0.0014 | 0.0067 | 0.0268 |
| term comparison | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, cast and lexical | `construct` | before | 0.0256 | 0.3565 | 5.228 |
| two conditions, cast and lexical | `construct` | after | 0.0062 | 0.0212 | 0.089 |
| two conditions, cast and lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, cast and lexical | `JoinUnmatched` | before | 26.41 | over 60 s | not run |
| two conditions, cast and lexical | `JoinUnmatched` | after | 0.0055 | 0.0183 | 0.0688 |
| two conditions, cast and lexical | `JoinUnmatched` | keyed | 24.59 | over 60 s | not run |
| two conditions, cast and lexical | `JoinAmbiguous` | before | 0.0245 | 0.3556 | 5.171 |
| two conditions, cast and lexical | `JoinAmbiguous` | after | 0.0051 | 0.0181 | 0.0748 |
| two conditions, cast and lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `construct` | before | 0.1428 | 2.215 | 36.97 |
| two conditions, lexical and term | `construct` | after | 0.0062 | 0.0209 | 0.079 |
| two conditions, lexical and term | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `JoinUnmatched` | before | 23.72 | over 60 s | not run |
| two conditions, lexical and term | `JoinUnmatched` | after | 0.0055 | 0.0192 | 0.0659 |
| two conditions, lexical and term | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `JoinAmbiguous` | before | 0.1135 | 1.695 | 27.72 |
| two conditions, lexical and term | `JoinAmbiguous` | after | 0.0045 | 0.015 | 0.0583 |
| two conditions, lexical and term | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, term and cast | `construct` | before | 0.005 | 0.0175 | 0.069 |
| two conditions, term and cast | `construct` | after | 0.0056 | 0.0161 | 0.0679 |
| two conditions, term and cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, term and cast | `JoinUnmatched` | before | 0.0884 | 1.28 | 20.85 |
| two conditions, term and cast | `JoinUnmatched` | after | 0.0058 | 0.0205 | 0.0814 |
| two conditions, term and cast | `JoinUnmatched` | keyed | 0.079 | 1.171 | 18.75 |
| two conditions, term and cast | `JoinAmbiguous` | before | 0.0035 | 0.0146 | 0.0564 |
| two conditions, term and cast | `JoinAmbiguous` | after | 0.0034 | 0.0141 | 0.0581 |
| two conditions, term and cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |

#### Jena ARQ 5.1.0, the lookups MLK-5 added

| Lookup | Query | Form | 500 | 2000 | 8000 | 8000x50 |
|---|---|---|---|---|---|---|
| beneath a contextual frame, cast | `construct` | before | 0.0976 | 0.0849 | 0.3095 | 0.379 |
| beneath a contextual frame, cast | `construct` | after | 0.0243 | 0.0832 | 0.3015 | 0.3002 |
| beneath a contextual frame, cast | `construct` | keyed | 0.0204 | 0.093 | 0.314 | 0.3094 |
| beneath a contextual frame, cast | `LookupUnresolved` | before | 0.0354 | 0.1057 | 0.4496 | 0.4633 |
| beneath a contextual frame, cast | `LookupUnresolved` | after | 0.0227 | 0.087 | 0.3665 | 0.337 |
| beneath a contextual frame, cast | `LookupUnresolved` | keyed | 0.028 | 0.1088 | 0.4417 | 0.4446 |
| beneath a contextual frame, cast | `LookupAmbiguous` | before | 0.0207 | 0.0718 | 0.2862 | 0.2874 |
| beneath a contextual frame, cast | `LookupAmbiguous` | after | 0.0197 | 0.0713 | 0.2864 | 0.2844 |
| beneath a contextual frame, cast | `LookupAmbiguous` | keyed | 0.0182 | 0.0695 | 0.2802 | 0.2763 |
| beneath a contextual frame, lexical | `construct` | before | 1.003 | 14.9 | over 60 s | 1.846 |
| beneath a contextual frame, lexical | `construct` | after | 0.0227 | 0.061 | 0.3194 | 0.205 |
| beneath a contextual frame, lexical | `construct` | keyed | 0.0193 | 0.0864 | 0.318 | 0.3487 |
| beneath a contextual frame, lexical | `LookupUnresolved` | before | 0.7537 | 11.65 | over 60 s | 1.5 |
| beneath a contextual frame, lexical | `LookupUnresolved` | after | 0.0175 | 0.0657 | 0.342 | 0.2441 |
| beneath a contextual frame, lexical | `LookupUnresolved` | keyed | 0.0223 | 0.0862 | 0.3835 | 0.3603 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | before | 0.9454 | 14.96 | over 60 s | 1.739 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | after | 0.014 | 0.0489 | 0.288 | 0.1601 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | keyed | 0.0168 | 0.0649 | 0.2776 | 0.2589 |
| cast to xsd:integer | `construct` | before | 0.0952 | 0.063 | 0.2429 | 0.3073 |
| cast to xsd:integer | `construct` | after | 0.0328 | 0.0571 | 0.2292 | 0.2329 |
| cast to xsd:integer | `construct` | keyed | 0.0211 | 0.0621 | 0.2395 | 0.2284 |
| cast to xsd:integer | `LookupUnresolved` | before | 0.029 | 0.0906 | 0.3605 | 0.3856 |
| cast to xsd:integer | `LookupUnresolved` | after | 0.0183 | 0.0695 | 0.3007 | 0.2746 |
| cast to xsd:integer | `LookupUnresolved` | keyed | 0.023 | 0.0861 | 0.3687 | 0.354 |
| cast to xsd:integer | `LookupAmbiguous` | before | 0.0166 | 0.0556 | 0.2394 | 0.2203 |
| cast to xsd:integer | `LookupAmbiguous` | after | 0.0167 | 0.0547 | 0.2216 | 0.2152 |
| cast to xsd:integer | `LookupAmbiguous` | keyed | 0.0141 | 0.0523 | 0.2106 | 0.2057 |
| guarded, cast | `construct` | before | 0.0712 | 0.0535 | 0.1896 | 0.2496 |
| guarded, cast | `construct` | after | 0.0229 | 0.0463 | 0.1785 | 0.1767 |
| guarded, cast | `construct` | keyed | 0.0159 | 0.0673 | 0.2384 | 0.2279 |
| guarded, cast | `LookupUnresolved` | before | 0.0253 | 0.0565 | 0.2304 | 0.2584 |
| guarded, cast | `LookupUnresolved` | after | 0.0147 | 0.0501 | 0.2069 | 0.18 |
| guarded, cast | `LookupUnresolved` | keyed | 0.0197 | 0.0702 | 0.2829 | 0.2975 |
| guarded, cast | `LookupAmbiguous` | before | 0.0154 | 0.0438 | 0.1738 | 0.1714 |
| guarded, cast | `LookupAmbiguous` | after | 0.0118 | 0.0426 | 0.1734 | 0.1681 |
| guarded, cast | `LookupAmbiguous` | keyed | 0.0145 | 0.0535 | 0.2124 | 0.2108 |
| guarded, lexical | `construct` | before | 1.936 | 29.71 | over 60 s | 3.268 |
| guarded, lexical | `construct` | after | 0.0195 | 0.0417 | 0.259 | 0.1283 |
| guarded, lexical | `construct` | keyed | 0.0159 | 0.0617 | 0.2362 | 0.2163 |
| guarded, lexical | `LookupUnresolved` | before | 0.3781 | 5.872 | over 60 s | 0.7779 |
| guarded, lexical | `LookupUnresolved` | after | 0.0125 | 0.0424 | 0.2464 | 0.1363 |
| guarded, lexical | `LookupUnresolved` | keyed | 0.0159 | 0.0588 | 0.262 | 0.262 |
| guarded, lexical | `LookupAmbiguous` | before | 1.856 | 29.94 | over 60 s | 3.176 |
| guarded, lexical | `LookupAmbiguous` | after | 0.0108 | 0.0384 | 0.242 | 0.1005 |
| guarded, lexical | `LookupAmbiguous` | keyed | 0.0134 | 0.0486 | 0.22 | 0.1914 |
| guarded, term | `construct` | before | 0.0744 | 0.0607 | 0.1896 | 0.2511 |
| guarded, term | `construct` | after | 0.0231 | 0.0449 | 0.1828 | 0.188 |
| guarded, term | `construct` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| guarded, term | `LookupUnresolved` | before | 0.0201 | 0.0504 | 0.2078 | 0.2195 |
| guarded, term | `LookupUnresolved` | after | 0.0127 | 0.0426 | 0.1746 | 0.1482 |
| guarded, term | `LookupUnresolved` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| guarded, term | `LookupAmbiguous` | before | 0.0165 | 0.0424 | 0.166 | 0.1679 |
| guarded, term | `LookupAmbiguous` | after | 0.0118 | 0.0411 | 0.1646 | 0.1629 |
| guarded, term | `LookupAmbiguous` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| inverse, lexical | `construct` | before | 0.9813 | 14.53 | over 60 s | 1.726 |
| inverse, lexical | `construct` | after | 0.0203 | 0.0451 | 0.2567 | 0.1325 |
| inverse, lexical | `construct` | keyed | 0.0181 | 0.0649 | 0.2457 | 0.2604 |
| inverse, lexical | `LookupUnresolved` | before | 0.7488 | 11.35 | over 60 s | 1.425 |
| inverse, lexical | `LookupUnresolved` | after | 0.0136 | 0.0498 | 0.2684 | 0.1622 |
| inverse, lexical | `LookupUnresolved` | keyed | 0.018 | 0.0679 | 0.2987 | 0.2761 |
| inverse, lexical | `LookupAmbiguous` | before | 0.915 | 14.51 | over 60 s | 1.628 |
| inverse, lexical | `LookupAmbiguous` | after | 0.01 | 0.0316 | 0.2176 | 0.0875 |
| inverse, lexical | `LookupAmbiguous` | keyed | 0.0124 | 0.0454 | 0.2147 | 0.1816 |

#### Jena ARQ 5.1.0, the joins

| Join | Query | Form | 500 | 2000 | 8000 |
|---|---|---|---|---|---|
| any number of matches, lexical | `construct` | before | 0.8069 | 12.15 | over 60 s |
| any number of matches, lexical | `construct` | after | 0.0181 | 0.0335 | 0.2024 |
| any number of matches, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| any number of matches, lexical | `JoinUnmatched` | before | 0.6088 | 9.287 | over 60 s |
| any number of matches, lexical | `JoinUnmatched` | after | 0.0118 | 0.0393 | 0.2831 |
| any number of matches, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `construct` | before | 0.1006 | 0.1256 | 0.5033 |
| at most one link, cast | `construct` | after | 0.0323 | 0.1152 | 0.4664 |
| at most one link, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `JoinUnmatched` | before | 0.0117 | 0.0309 | 0.1276 |
| at most one link, cast | `JoinUnmatched` | after | 0.0087 | 0.0177 | 0.0708 |
| at most one link, cast | `JoinUnmatched` | keyed | 0.0179 | 0.0469 | 0.1829 |
| at most one link, cast | `JoinAmbiguous` | before | 0.0147 | 0.0541 | 0.2181 |
| at most one link, cast | `JoinAmbiguous` | after | 0.017 | 0.0537 | 0.2176 |
| at most one link, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `JoinManyMatches` | before | 0.0141 | 0.0519 | 0.2136 |
| at most one link, cast | `JoinManyMatches` | after | 0.014 | 0.0531 | 0.2122 |
| at most one link, cast | `JoinManyMatches` | keyed | 0.0182 | 0.0645 | 0.2615 |
| at most one link, lexical | `construct` | before | 1.548 | 23.3 | over 60 s |
| at most one link, lexical | `construct` | after | 0.8805 | 13.68 | over 60 s |
| at most one link, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinUnmatched` | before | 0.5993 | 9.268 | over 60 s |
| at most one link, lexical | `JoinUnmatched` | after | 0.0116 | 0.042 | 0.234 |
| at most one link, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinAmbiguous` | before | 1.113 | 17.87 | over 60 s |
| at most one link, lexical | `JoinAmbiguous` | after | 0.4387 | 7.048 | over 60 s |
| at most one link, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinManyMatches` | before | 1.11 | 17.78 | over 60 s |
| at most one link, lexical | `JoinManyMatches` | after | 0.4516 | 6.939 | over 60 s |
| at most one link, lexical | `JoinManyMatches` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, cast | `construct` | before | 0.0947 | 0.0818 | 0.2769 |
| beneath a contextual frame, cast | `construct` | after | 0.0261 | 0.0669 | 0.2775 |
| beneath a contextual frame, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, cast | `JoinUnmatched` | before | 0.0365 | 0.1011 | 0.4931 |
| beneath a contextual frame, cast | `JoinUnmatched` | after | 0.0239 | 0.0938 | 0.3971 |
| beneath a contextual frame, cast | `JoinUnmatched` | keyed | 0.0313 | 0.1155 | 0.4397 |
| beneath a contextual frame, cast | `JoinAmbiguous` | before | 0.0207 | 0.0636 | 0.2473 |
| beneath a contextual frame, cast | `JoinAmbiguous` | after | 0.0169 | 0.0624 | 0.2511 |
| beneath a contextual frame, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `construct` | before | 1.228 | 18.6 | over 60 s |
| beneath a contextual frame, lexical | `construct` | after | 0.4653 | 7.045 | over 60 s |
| beneath a contextual frame, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `JoinUnmatched` | before | 0.6276 | 9.615 | over 60 s |
| beneath a contextual frame, lexical | `JoinUnmatched` | after | 0.0188 | 0.0693 | 0.3711 |
| beneath a contextual frame, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `JoinAmbiguous` | before | 1.179 | 18.57 | over 60 s |
| beneath a contextual frame, lexical | `JoinAmbiguous` | after | 0.4496 | 7.028 | over 60 s |
| beneath a contextual frame, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, cast | `construct` | before | 0.0664 | 0.0382 | 0.1489 |
| candidate, no guard, cast | `construct` | after | 0.0237 | 0.0402 | 0.1402 |
| candidate, no guard, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, cast | `JoinUnmatched` | before | 0.0258 | 0.0631 | 0.3112 |
| candidate, no guard, cast | `JoinUnmatched` | after | 0.0148 | 0.0561 | 0.2504 |
| candidate, no guard, cast | `JoinUnmatched` | keyed | 0.0226 | 0.069 | 0.267 |
| candidate, no guard, cast | `JoinAmbiguous` | before | 0.0098 | 0.0342 | 0.129 |
| candidate, no guard, cast | `JoinAmbiguous` | after | 0.0095 | 0.0316 | 0.1266 |
| candidate, no guard, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `construct` | before | 1.171 | 17.82 | over 60 s |
| candidate, no guard, lexical | `construct` | after | 0.476 | 7.128 | over 60 s |
| candidate, no guard, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `JoinUnmatched` | before | 0.6048 | 9.264 | over 60 s |
| candidate, no guard, lexical | `JoinUnmatched` | after | 0.0102 | 0.0373 | 0.2247 |
| candidate, no guard, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `JoinAmbiguous` | before | 1.104 | 17.81 | over 60 s |
| candidate, no guard, lexical | `JoinAmbiguous` | after | 0.4361 | 7.027 | over 60 s |
| candidate, no guard, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `construct` | before | 1.18 | 17.59 | over 60 s |
| cast, no datatype | `construct` | after | 0.4538 | 6.963 | over 60 s |
| cast, no datatype | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `JoinUnmatched` | before | 0.5949 | 9.089 | over 60 s |
| cast, no datatype | `JoinUnmatched` | after | 0.0112 | 0.039 | 0.2324 |
| cast, no datatype | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `JoinAmbiguous` | before | 1.095 | 17.66 | over 60 s |
| cast, no datatype | `JoinAmbiguous` | after | 0.4596 | 6.95 | over 60 s |
| cast, no datatype | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:integer | `construct` | before | 0.0644 | 0.0453 | 0.1614 |
| cast to xsd:integer | `construct` | after | 0.0251 | 0.0378 | 0.1483 |
| cast to xsd:integer | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:integer | `JoinUnmatched` | before | 0.0249 | 0.0725 | 0.3162 |
| cast to xsd:integer | `JoinUnmatched` | after | 0.0163 | 0.0638 | 0.262 |
| cast to xsd:integer | `JoinUnmatched` | keyed | 0.0235 | 0.0811 | 0.2929 |
| cast to xsd:integer | `JoinAmbiguous` | before | 0.0102 | 0.0333 | 0.1329 |
| cast to xsd:integer | `JoinAmbiguous` | after | 0.0138 | 0.0334 | 0.1319 |
| cast to xsd:integer | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:string | `construct` | before | 0.0531 | 0.038 | 0.118 |
| cast to xsd:string | `construct` | after | 0.0137 | 0.0281 | 0.1085 |
| cast to xsd:string | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:string | `JoinUnmatched` | before | 0.0289 | 0.0609 | 0.2837 |
| cast to xsd:string | `JoinUnmatched` | after | 0.0138 | 0.0501 | 0.2191 |
| cast to xsd:string | `JoinUnmatched` | keyed | 0.0299 | 0.0777 | 0.3078 |
| cast to xsd:string | `JoinAmbiguous` | before | 0.0079 | 0.0256 | 0.0919 |
| cast to xsd:string | `JoinAmbiguous` | after | 0.0074 | 0.0233 | 0.0877 |
| cast to xsd:string | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `construct` | before | 1.161 | 17.63 | over 60 s |
| lexical comparison | `construct` | after | 0.4554 | 6.974 | over 60 s |
| lexical comparison | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `JoinUnmatched` | before | 0.5935 | 9.159 | over 60 s |
| lexical comparison | `JoinUnmatched` | after | 0.0113 | 0.0387 | 0.2292 |
| lexical comparison | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `JoinAmbiguous` | before | 1.125 | 17.66 | over 60 s |
| lexical comparison | `JoinAmbiguous` | after | 0.4409 | 6.989 | over 60 s |
| lexical comparison | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `construct` | before | 0.0547 | 0.0361 | 0.165 |
| term comparison | `construct` | after | 0.0147 | 0.0385 | 0.1485 |
| term comparison | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `JoinUnmatched` | before | 0.0282 | 0.0652 | 0.2789 |
| term comparison | `JoinUnmatched` | after | 0.0122 | 0.0506 | 0.1803 |
| term comparison | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `JoinAmbiguous` | before | 0.0082 | 0.0301 | 0.1071 |
| term comparison | `JoinAmbiguous` | after | 0.008 | 0.0265 | 0.1018 |
| term comparison | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, cast and lexical | `construct` | before | 0.0769 | 0.0869 | 0.3156 |
| two conditions, cast and lexical | `construct` | after | 0.4781 | 7.248 | over 60 s |
| two conditions, cast and lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, cast and lexical | `JoinUnmatched` | before | 0.0239 | 0.0661 | 0.3919 |
| two conditions, cast and lexical | `JoinUnmatched` | after | 0.0158 | 0.0546 | 0.2471 |
| two conditions, cast and lexical | `JoinUnmatched` | keyed | 0.0282 | 0.0886 | 0.3487 |
| two conditions, cast and lexical | `JoinAmbiguous` | before | 0.0158 | 0.062 | 0.254 |
| two conditions, cast and lexical | `JoinAmbiguous` | after | 0.4711 | 7.214 | over 60 s |
| two conditions, cast and lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `construct` | before | 1.233 | 18.42 | over 60 s |
| two conditions, lexical and term | `construct` | after | 0.4729 | 7.2 | over 60 s |
| two conditions, lexical and term | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `JoinUnmatched` | before | 0.2733 | 4.051 | over 60 s |
| two conditions, lexical and term | `JoinUnmatched` | after | 0.0145 | 0.0494 | 0.2815 |
| two conditions, lexical and term | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `JoinAmbiguous` | before | 1.141 | 18.48 | over 60 s |
| two conditions, lexical and term | `JoinAmbiguous` | after | 0.4553 | 7.289 | over 60 s |
| two conditions, lexical and term | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, term and cast | `construct` | before | 0.0657 | 0.065 | 0.2123 |
| two conditions, term and cast | `construct` | after | 0.025 | 0.0578 | 0.2015 |
| two conditions, term and cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, term and cast | `JoinUnmatched` | before | 0.0252 | 0.0774 | 0.3019 |
| two conditions, term and cast | `JoinUnmatched` | after | 0.0179 | 0.0781 | 0.5122 |
| two conditions, term and cast | `JoinUnmatched` | keyed | 0.0274 | 0.0957 | 0.3495 |
| two conditions, term and cast | `JoinAmbiguous` | before | 0.0122 | 0.0423 | 0.1703 |
| two conditions, term and cast | `JoinAmbiguous` | after | 0.014 | 0.0416 | 0.1675 |
| two conditions, term and cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |

#### dotNetRDF 3.5.2, the lookups MLK-5 added

| Lookup | Query | Form | 500 | 2000 | 8000 | 8000x50 |
|---|---|---|---|---|---|---|
| beneath a contextual frame, cast | `construct` | before | 0.1065 | 0.1375 | 0.3656 | 0.4168 |
| beneath a contextual frame, cast | `construct` | after | 0.0526 | 0.083 | 0.1766 | 0.1922 |
| beneath a contextual frame, cast | `construct` | keyed | 0.0494 | 0.0714 | 0.3091 | 0.3122 |
| beneath a contextual frame, cast | `LookupUnresolved` | before | 0.106 | 0.6836 | 8.478 | 2.098 |
| beneath a contextual frame, cast | `LookupUnresolved` | after | 0.047 | 0.0941 | 0.3702 | 0.2731 |
| beneath a contextual frame, cast | `LookupUnresolved` | keyed | 0.0854 | 0.5306 | 8.702 | 1.47 |
| beneath a contextual frame, cast | `LookupAmbiguous` | before | 0.0472 | 0.0535 | 0.2575 | 0.145 |
| beneath a contextual frame, cast | `LookupAmbiguous` | after | 0.0384 | 0.0395 | 0.17 | 0.1559 |
| beneath a contextual frame, cast | `LookupAmbiguous` | keyed | 0.0346 | 0.0702 | 0.2348 | 0.2219 |
| beneath a contextual frame, lexical | `construct` | before | 1.528 | 9.006 | over 60 s | 1.662 |
| beneath a contextual frame, lexical | `construct` | after | 0.0253 | 0.0631 | 0.6229 | 0.2164 |
| beneath a contextual frame, lexical | `construct` | keyed | 0.0248 | 0.0538 | 0.2554 | 0.2101 |
| beneath a contextual frame, lexical | `LookupUnresolved` | before | 0.0334 (rows differ) | 0.0807 (rows differ) | 0.413 (rows differ) | 0.2668 (rows differ) |
| beneath a contextual frame, lexical | `LookupUnresolved` | after | 0.0163 | 0.06 | 0.4178 | 0.2463 |
| beneath a contextual frame, lexical | `LookupUnresolved` | keyed | 0.1655 | 0.8101 | 30.6 | 4.924 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | before | 0.609 | 8.844 | over 60 s | 1.191 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | after | 0.0173 | 0.0463 | 0.5408 | 0.1399 |
| beneath a contextual frame, lexical | `LookupAmbiguous` | keyed | 0.0251 | 0.0371 | 0.2359 | 0.228 |
| cast to xsd:integer | `construct` | before | 0.1101 | 0.0898 | 0.1897 | 0.2917 |
| cast to xsd:integer | `construct` | after | 0.026 | 0.0645 | 0.1631 | 0.1275 |
| cast to xsd:integer | `construct` | keyed | 0.0189 | 0.0564 | 0.2527 | 0.1477 |
| cast to xsd:integer | `LookupUnresolved` | before | 0.1015 | 0.8621 | 9.017 | 1.982 |
| cast to xsd:integer | `LookupUnresolved` | after | 0.0291 | 0.0874 | 0.2848 | 0.2189 |
| cast to xsd:integer | `LookupUnresolved` | keyed | 0.0693 | 0.8521 | 9.729 | 1.63 |
| cast to xsd:integer | `LookupAmbiguous` | before | 0.0324 | 0.0418 | 0.1564 | 0.0916 |
| cast to xsd:integer | `LookupAmbiguous` | after | 0.0233 | 0.0513 | 0.1522 | 0.1827 |
| cast to xsd:integer | `LookupAmbiguous` | keyed | 0.0174 | 0.0359 | 0.1147 | 0.0916 |
| guarded, cast | `construct` | before | 0.1117 | 0.3311 | 0.928 | 1.603 |
| guarded, cast | `construct` | after | 0.0493 | 0.2445 | 0.7939 | 0.8594 |
| guarded, cast | `construct` | keyed | 0.0423 | 0.1985 | 0.9288 | 0.8978 |
| guarded, cast | `LookupUnresolved` | before | 0.4875 | 2.036 | over 60 s | over 60 s |
| guarded, cast | `LookupUnresolved` | after | 0.2873 | 1.286 | 41.82 | 41.67 |
| guarded, cast | `LookupUnresolved` | keyed | 0.392 | 1.975 | over 60 s | 59.83 |
| guarded, cast | `LookupAmbiguous` | before | 0.0328 | 0.0786 | 1.836 | 0.9186 |
| guarded, cast | `LookupAmbiguous` | after | 0.0246 | 0.1 | 0.8503 | 0.8481 |
| guarded, cast | `LookupAmbiguous` | keyed | 0.0223 | 0.0702 | 0.8533 | 0.8318 |
| guarded, lexical | `construct` | before | over 60 s | not run | not run | over 60 s |
| guarded, lexical | `construct` | after | 0.1828 | 1.345 | 9.447 | 10.94 |
| guarded, lexical | `construct` | keyed | 0.0946 | 0.5772 | 10.93 | 9.49 |
| guarded, lexical | `LookupUnresolved` | before | 0.4534 (rows differ) | 1.895 (rows differ) | over 60 s | 52.74 (rows differ) |
| guarded, lexical | `LookupUnresolved` | after | 0.1556 | 0.5471 | 16.6 | 15.12 |
| guarded, lexical | `LookupUnresolved` | keyed | 0.5329 | 2.033 | over 60 s | 54.97 |
| guarded, lexical | `LookupAmbiguous` | before | over 60 s | not run | not run | over 60 s |
| guarded, lexical | `LookupAmbiguous` | after | 0.1779 | 0.4905 | 10.31 | 11.14 |
| guarded, lexical | `LookupAmbiguous` | keyed | 0.0889 | 0.4094 | 9.444 | 9.505 |
| guarded, term | `construct` | before | 0.1201 | 0.488 | 1.735 | 2.455 |
| guarded, term | `construct` | after | 0.0611 | 0.4447 | 1.624 | 1.644 |
| guarded, term | `construct` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| guarded, term | `LookupUnresolved` | before | 0.4695 | 2.297 | 57.77 | 59.17 |
| guarded, term | `LookupUnresolved` | after | 0.2227 | 1.056 | 31.25 | 33 |
| guarded, term | `LookupUnresolved` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| guarded, term | `LookupAmbiguous` | before | 0.0397 | 0.1506 | 1.728 | 1.721 |
| guarded, term | `LookupAmbiguous` | after | 0.0366 | 0.1194 | 1.773 | 1.651 |
| guarded, term | `LookupAmbiguous` | keyed | no keyed form | no keyed form | no keyed form | no keyed form |
| inverse, lexical | `construct` | before | 1.621 | 9.124 | over 60 s | 1.449 |
| inverse, lexical | `construct` | after | 0.0211 | 0.0505 | 0.4281 | 0.1568 |
| inverse, lexical | `construct` | keyed | 0.0136 | 0.0463 | 0.2033 | 0.1441 |
| inverse, lexical | `LookupUnresolved` | before | 0.0355 (rows differ) | 0.1147 (rows differ) | 0.2633 (rows differ) | 0.2256 (rows differ) |
| inverse, lexical | `LookupUnresolved` | after | 0.0126 | 0.0493 | 0.418 | 0.1589 |
| inverse, lexical | `LookupUnresolved` | keyed | 0.1613 | 0.7231 | 26.11 | 4.625 |
| inverse, lexical | `LookupAmbiguous` | before | 0.6129 | 9.026 | over 60 s | 1.107 |
| inverse, lexical | `LookupAmbiguous` | after | 0.0109 | 0.0311 | 0.4037 | 0.0944 |
| inverse, lexical | `LookupAmbiguous` | keyed | 0.0084 | 0.0245 | 0.1597 | 0.12 |

#### dotNetRDF 3.5.2, the joins

| Join | Query | Form | 500 | 2000 | 8000 |
|---|---|---|---|---|---|
| any number of matches, lexical | `construct` | before | 1.622 | 9.257 | over 60 s |
| any number of matches, lexical | `construct` | after | 0.0193 | 0.0436 | 0.3452 |
| any number of matches, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| any number of matches, lexical | `JoinUnmatched` | before | 0.0158 (rows differ) | 0.0597 (rows differ) | 0.2968 (rows differ) |
| any number of matches, lexical | `JoinUnmatched` | after | 0.0127 | 0.0476 | 0.2207 |
| any number of matches, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `construct` | before | refused | refused | over 60 s |
| at most one link, cast | `construct` | after | refused | refused | over 60 s |
| at most one link, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `JoinUnmatched` | before | 0.7681 | 28.54 | over 60 s |
| at most one link, cast | `JoinUnmatched` | after | 0.0045 | 0.1391 | 0.202 |
| at most one link, cast | `JoinUnmatched` | keyed | 0.3582 | 14.45 | over 60 s |
| at most one link, cast | `JoinAmbiguous` | before | refused | refused | over 60 s |
| at most one link, cast | `JoinAmbiguous` | after | refused | refused | over 60 s |
| at most one link, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, cast | `JoinManyMatches` | before | refused | refused | over 60 s |
| at most one link, cast | `JoinManyMatches` | after | refused | refused | over 60 s |
| at most one link, cast | `JoinManyMatches` | keyed | refused | over 60 s | not run |
| at most one link, lexical | `construct` | before | 5.593 | over 60 s | not run |
| at most one link, lexical | `construct` | after | 0.0506 | 0.4003 | 0.7326 |
| at most one link, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinUnmatched` | before | 0.012 (rows differ) | 0.0677 (rows differ) | 0.2228 (rows differ) |
| at most one link, lexical | `JoinUnmatched` | after | 0.0087 | 0.0619 | 0.2338 |
| at most one link, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinAmbiguous` | before | 2.529 | 40.01 | over 60 s |
| at most one link, lexical | `JoinAmbiguous` | after | 0.0281 | 0.0876 | 0.6311 |
| at most one link, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| at most one link, lexical | `JoinManyMatches` | before | 2.481 | 39.08 | over 60 s |
| at most one link, lexical | `JoinManyMatches` | after | 0.0136 | 0.094 | 0.6613 |
| at most one link, lexical | `JoinManyMatches` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, cast | `construct` | before | refused | refused | over 60 s |
| beneath a contextual frame, cast | `construct` | after | refused | refused | over 60 s |
| beneath a contextual frame, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, cast | `JoinUnmatched` | before | 0.3419 | 5.084 | 43.92 |
| beneath a contextual frame, cast | `JoinUnmatched` | after | 0.0201 | 0.1558 | 0.2745 |
| beneath a contextual frame, cast | `JoinUnmatched` | keyed | 0.1486 | 5.107 | 43.58 |
| beneath a contextual frame, cast | `JoinAmbiguous` | before | refused | refused | over 60 s |
| beneath a contextual frame, cast | `JoinAmbiguous` | after | refused | over 60 s | not run |
| beneath a contextual frame, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `construct` | before | 3.941 | 53.84 | over 60 s |
| beneath a contextual frame, lexical | `construct` | after | 0.0367 | 0.1857 | 1.116 |
| beneath a contextual frame, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `JoinUnmatched` | before | 0.0185 (rows differ) | 0.1127 (rows differ) | 0.5225 (rows differ) |
| beneath a contextual frame, lexical | `JoinUnmatched` | after | 0.0165 | 0.0769 | 0.4684 |
| beneath a contextual frame, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| beneath a contextual frame, lexical | `JoinAmbiguous` | before | 3.184 | over 60 s | not run |
| beneath a contextual frame, lexical | `JoinAmbiguous` | after | 0.0311 | 0.3568 | 0.6857 |
| beneath a contextual frame, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, cast | `construct` | before | refused | refused | over 60 s |
| candidate, no guard, cast | `construct` | after | refused | refused | over 60 s |
| candidate, no guard, cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, cast | `JoinUnmatched` | before | 0.2412 | 2.105 | 38.76 |
| candidate, no guard, cast | `JoinUnmatched` | after | 0.01 | 0.1035 | 0.2677 |
| candidate, no guard, cast | `JoinUnmatched` | keyed | 0.1275 | 2.061 | 42.43 |
| candidate, no guard, cast | `JoinAmbiguous` | before | refused | refused | over 60 s |
| candidate, no guard, cast | `JoinAmbiguous` | after | refused | refused | over 60 s |
| candidate, no guard, cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `construct` | before | 3.491 | 36.38 | over 60 s |
| candidate, no guard, lexical | `construct` | after | 0.0382 | 0.0852 | 0.6833 |
| candidate, no guard, lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `JoinUnmatched` | before | 0.0152 (rows differ) | 0.0705 (rows differ) | 0.248 (rows differ) |
| candidate, no guard, lexical | `JoinUnmatched` | after | 0.0104 | 0.0367 | 0.2736 |
| candidate, no guard, lexical | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| candidate, no guard, lexical | `JoinAmbiguous` | before | 2.25 | 36.33 | over 60 s |
| candidate, no guard, lexical | `JoinAmbiguous` | after | 0.0353 | 0.0855 | 0.5644 |
| candidate, no guard, lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `construct` | before | 3.426 | 37.28 | over 60 s |
| cast, no datatype | `construct` | after | 0.0386 | 0.1133 | 0.7245 |
| cast, no datatype | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `JoinUnmatched` | before | 0.0229 (rows differ) | 0.0568 (rows differ) | 0.3484 (rows differ) |
| cast, no datatype | `JoinUnmatched` | after | 0.0118 | 0.0354 | 0.2665 |
| cast, no datatype | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| cast, no datatype | `JoinAmbiguous` | before | 2.299 | 36.88 | over 60 s |
| cast, no datatype | `JoinAmbiguous` | after | 0.0346 | 0.1233 | 0.6494 |
| cast, no datatype | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:integer | `construct` | before | refused | refused | over 60 s |
| cast to xsd:integer | `construct` | after | refused | refused | over 60 s |
| cast to xsd:integer | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:integer | `JoinUnmatched` | before | 0.2956 | 4.977 | 39.54 |
| cast to xsd:integer | `JoinUnmatched` | after | 0.0112 | 0.1237 | 0.2568 |
| cast to xsd:integer | `JoinUnmatched` | keyed | 0.1324 | 4.795 | 44.62 |
| cast to xsd:integer | `JoinAmbiguous` | before | refused | refused | over 60 s |
| cast to xsd:integer | `JoinAmbiguous` | after | refused | refused | over 60 s |
| cast to xsd:integer | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:string | `construct` | before | refused | refused | over 60 s |
| cast to xsd:string | `construct` | after | refused | refused | over 60 s |
| cast to xsd:string | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| cast to xsd:string | `JoinUnmatched` | before | 0.2647 | 5.099 | 38.67 |
| cast to xsd:string | `JoinUnmatched` | after | 0.0111 | 0.1205 | 0.34 |
| cast to xsd:string | `JoinUnmatched` | keyed | 0.1369 | 4.715 | 45.04 |
| cast to xsd:string | `JoinAmbiguous` | before | refused | refused | over 60 s |
| cast to xsd:string | `JoinAmbiguous` | after | refused | over 60 s | not run |
| cast to xsd:string | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `construct` | before | 3.672 | 35.81 | over 60 s |
| lexical comparison | `construct` | after | 0.0381 | 0.1134 | 0.7634 |
| lexical comparison | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `JoinUnmatched` | before | 0.0236 (rows differ) | 0.0552 (rows differ) | 0.361 (rows differ) |
| lexical comparison | `JoinUnmatched` | after | 0.0122 | 0.0532 | 0.249 |
| lexical comparison | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| lexical comparison | `JoinAmbiguous` | before | 2.278 | 35.58 | over 60 s |
| lexical comparison | `JoinAmbiguous` | after | 0.0359 | 0.0941 | 0.6518 |
| lexical comparison | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `construct` | before | 0.0916 | 0.1651 | 0.3283 |
| term comparison | `construct` | after | 0.0424 | 0.1206 | 0.2131 |
| term comparison | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `JoinUnmatched` | before | 0.2382 | 3.185 | over 60 s |
| term comparison | `JoinUnmatched` | after | 0.016 | 0.0447 | 0.4359 |
| term comparison | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| term comparison | `JoinAmbiguous` | before | 0.0241 | 0.0638 | 0.3378 |
| term comparison | `JoinAmbiguous` | after | 0.0322 | 0.0466 | 0.3525 |
| term comparison | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, cast and lexical | `construct` | before | refused | refused | over 60 s |
| two conditions, cast and lexical | `construct` | after | 0.0715 | 0.2838 | 1.223 |
| two conditions, cast and lexical | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, cast and lexical | `JoinUnmatched` | before | 0.0291 (rows differ) | 0.0822 (rows differ) | 0.6024 (rows differ) |
| two conditions, cast and lexical | `JoinUnmatched` | after | 0.0189 | 0.0963 | 0.4846 |
| two conditions, cast and lexical | `JoinUnmatched` | keyed | 0.0412 (rows differ) | 0.08 (rows differ) | 0.309 (rows differ) |
| two conditions, cast and lexical | `JoinAmbiguous` | before | refused | refused | over 60 s |
| two conditions, cast and lexical | `JoinAmbiguous` | after | 0.0516 | 0.617 | 0.9587 |
| two conditions, cast and lexical | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `construct` | before | 1.598 | 12.34 | over 60 s |
| two conditions, lexical and term | `construct` | after | 0.0462 | 0.1797 | 1.283 |
| two conditions, lexical and term | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `JoinUnmatched` | before | 0.0348 (rows differ) | 0.082 (rows differ) | 0.4655 (rows differ) |
| two conditions, lexical and term | `JoinUnmatched` | after | 0.0143 | 0.0716 | 0.3711 |
| two conditions, lexical and term | `JoinUnmatched` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, lexical and term | `JoinAmbiguous` | before | 0.8288 | 11.99 | over 60 s |
| two conditions, lexical and term | `JoinAmbiguous` | after | 0.0352 | 0.1115 | 1.302 |
| two conditions, lexical and term | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, term and cast | `construct` | before | refused | refused | refused |
| two conditions, term and cast | `construct` | after | refused | refused | refused |
| two conditions, term and cast | `construct` | keyed | no keyed form | no keyed form | no keyed form |
| two conditions, term and cast | `JoinUnmatched` | before | 0.438 | 5.961 | over 60 s |
| two conditions, term and cast | `JoinUnmatched` | after | 0.0277 | 0.0916 | 0.4752 |
| two conditions, term and cast | `JoinUnmatched` | keyed | 0.402 | 5.654 | over 60 s |
| two conditions, term and cast | `JoinAmbiguous` | before | refused | refused | refused |
| two conditions, term and cast | `JoinAmbiguous` | after | refused | refused | refused |
| two conditions, term and cast | `JoinAmbiguous` | keyed | no keyed form | no keyed form | no keyed form |

## What it does not cover

Any Oxigraph version but 0.5.13, any engine but Oxigraph, Jena ARQ and dotNetRDF and any other version of them, and memory. What the MLK-5 run did not run is listed in its section above. The case that reads an earlier mapping's output needs a run's kept graphs, so `tools/mork_rdf`'s own tests compare its rows and this check leaves it out.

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
