<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Spike: forms of a hierarchical eligibility decision

**Status:** a spike, not production. It defines no interface and changes no tool. Nothing in `tools/`, `benchmark/` or `platform/` imports it.

## Question

A hierarchical eligibility decision keeps a walk among a scheme's members, so a link that passes through a non-member must not count. These scripts compare the forms of that decision on four SPARQL engines, rdflib, Oxigraph, Jena ARQ and dotNetRDF, reached through `mork_compilers.engines.run_query` and the test-support package in `tools/testing/dotnetrdf/src`. The numbers and the reading of them are in `docs/developer/sketches/eligibility-conformance.md`, sections ECC-Q17 to ECC-Q19. They came from the Eligibility conformance slices ECC-1e to ECC-1h, ECC-1k and ECC-1m.

## Scripts

| Script | Slice | What it measures |
|---|---|---|
| `measure.py` | ECC-1e | Today's query against the `NOT IN` exception form, on the small cases and a scale tree. Holds its own `Case` and cases |
| `fullcheck.py` | ECC-1e | Today's query against an oracle that walks the full graph, per engine. It separates an engine's path fault (TSD-104) from the scheme-law gap |
| `measure_long.py` | ECC-1f | The same two forms with long exception lists on a larger tree. Holds the `Case` class, the small cases and the scale cases that the scripts below import |
| `measure_forms.py` | ECC-1g | The `NOT IN` list against an unrolled walk among members (`decide_sub`, built on `reached_set`) and against a derived closure among members |
| `prove_d.py` | ECC-1h | ECC-Q18 option (d) on dotNetRDF. A generated update writes the closure among members into a graph of the scheme version, four laws check it, the decision reads it, and a second version leaves the first unchanged |
| `move_check.py` | ECC-1h | The staged publish. The rounds write a staging graph and one `MOVE` makes the closure, which must equal the reference and leave no staging |
| `links_beside_walk.py` | ECC-1m | What ECC-1k left out. The links graph beside today's plain walk and the `NOT IN` list in one harness, on rdflib and Oxigraph, and on Jena ARQ and dotNetRDF when they are named, with the scheme in the default graph as the compiled query reads it. It runs the generated update of `vocabulary.member_links`, times the same update written as three triple patterns, and runs the two `ASK` queries of law V7, which must catch a triple put in and a link taken out |
| `links_missing_or_stale.py` | ECC-1m | What a caller sees on Oxigraph where a scheme version's links graph was never written, or is stale after a member or a link changed, the compiled decision beside the reference evaluator's and a plain walk's, with what law V7's two checks say |
| `member_links.py` | ECC-1k | Two forms that keep the walk among members without storing its closure, on the benchmark's schemes and both versions of each, on Oxigraph, Jena ARQ and dotNetRDF. A graph of only the links among members, read by a path in three spellings, and interval labels read by a range filter. It imports the schemes and engines of `benchmark/eligibility-closure-among-members/check.py` |

## How to run

Run from the repository root, through mise. Each measurement takes one engine per run. A run that uses dotNetRDF goes through `mise exec dotnet@10.0`.

```bash
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/measure_forms.py --engine oxigraph --out <dir>/oxigraph.json
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/measure_forms.py --engine dotnetrdf --out <dir>/dotnetrdf.json
mise exec -- python spikes/eligibility-walk-forms/measure_forms.py --report <dir>
```

`measure.py` and `measure_long.py` take the same three forms of the command, with `<dir>` holding one `<engine>.json` per engine. Each uses a case name as its key, so give each script its own `<dir>`. The engines are `rdflib`, `oxigraph`, `jena` and `dotnetrdf`. `measure_forms.py` reads the environment variable `SKIP_UNROLLED_TIMED` to leave the unrolled form out of the timed cases.

```bash
mise exec -- python spikes/eligibility-walk-forms/fullcheck.py oxigraph
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/prove_d.py --out <dir>/ecc1h.json
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/move_check.py
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/member_links.py
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/links_beside_walk.py oxigraph jena dotnetrdf rdflib
mise exec -- python spikes/eligibility-walk-forms/links_missing_or_stale.py
```

The scale cases hold about 9,000 members and take minutes to hours, depending on the engine and the form. Run one at a time, since the timings are of a single process.

## Where the proof runs now

The proof of ECC-1h now runs as a check in `benchmark/eligibility-closure-among-members/`. This folder keeps the earlier script and the other measurements it was compared with.

## Notes

- The IRIs are under `example.org` and are left as they were. `measure.py` and `measure_long.py` use different namespaces, and the timings depend on them.
- `notexists_scale.py` in `../upstream-engine-faults/` imports `prove_d.py` for its step and seed.
