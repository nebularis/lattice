<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Spike: reproductions of SPARQL engine faults found by the Eligibility conformance work

**Status:** a spike, not production. It defines no interface and changes no tool. Nothing in `tools/`, `benchmark/` or `platform/` imports it.

## Question

Three upstream reports are drafted in `docs/developer/notes/upstream-sparql-engine-reports.md`, and a fourth finding has a store record and no report yet. This folder holds the reproductions, so a report can be proven on a release, and later on `main`, before the maintainer files it. The numbers are in that note and in `docs/architecture/triple-store-discovery.md`.

## Findings and files

| Report | Finding | File | How to run |
|---|---|---|---|
| TSD-143, rdflib | An `OPTIONAL` match of a sub-select is dropped when the `FILTER` names an outer variable | `test_rdflib_optional_subselect.py` | pytest, with and without the patch |
| TSD-143, rdflib | The same query as a timing, the sub-select evaluated again for each outer row | `scale.py` | `python scale.py <engine> <n> ...` |
| TSD-144, rdflib | A basic graph pattern is ordered statically, so a chain of member tests runs as a cross product | `test_rdflib_bgp_order.py` | pytest, with and without the patch |
| TSD-144, TSD-145 | The same chain over a tree, as a chain and a union of chains, on any engine | `dn_min.py` | `python dn_min.py <engine> <n>,<n> <k>,<k> member` |
| TSD-145, dotNetRDF | A union's right branch is ordered without joins | `Repro.cs` | `dotnet run Repro.cs` |
| TSD-146, dotNetRDF | `FILTER NOT EXISTS` is quadratic where `MINUS` is not | `notexists_scale.py` | `python notexists_scale.py <n>` |
| TSD-143, TSD-144 | The proposed rdflib patches | `rdflib-patches/sitecustomize.py` | put `rdflib-patches` on `PYTHONPATH` |

TSD-146 has a store record and no drafted report.

## How to run

Run from this folder, through mise. The rdflib tests, as released, then with the patches loaded. The unpatched pattern test takes seconds at 100 nodes and about 36 seconds at 200, so `-k "released and 100"` keeps it short.

```bash
mise exec -- python -m pytest -q test_rdflib_optional_subselect.py
mise exec -- python -m pytest -q -s -k "released and 100" test_rdflib_bgp_order.py
PYTHONPATH=$PWD/rdflib-patches RDFLIB_PATCH_SAY=1 mise exec -- python -m pytest -q -s test_rdflib_optional_subselect.py test_rdflib_bgp_order.py
```

Python imports a module named `sitecustomize` at start-up, so a folder on `PYTHONPATH` that holds one loads the patches into any Python started afterwards, and `RDFLIB_PATCH_SAY=1` prints a line when it does. Both tests also carry a `patched` parameter that applies the same fix with `monkeypatch`, so each test file runs both modes by itself. Without the patch folder, the sub-select case of the first file fails, and the 100-node case of the second takes about 4.5 s and fails its 1 s bound. With it, all eight tests pass.

The dotNetRDF reproduction needs .NET 10 and fetches the package its first line names.

```bash
mise exec dotnet@10.0 -- dotnet run Repro.cs
```

It prints two lines. Both count 257, the first in about 0.03 s and the second in about 1.7 s.

The scripts that use the engines run from the repository root.

```bash
mise exec -- python spikes/upstream-engine-faults/scale.py rdflib 500 1000
mise exec dotnet@10.0 -- python spikes/upstream-engine-faults/dn_min.py dotnetrdf 100,200,400 3,4 member
mise exec dotnet@10.0 -- python spikes/upstream-engine-faults/notexists_scale.py 500
```

`notexists_scale.py` takes the closure step and seed from `../eligibility-walk-forms/prove_d.py`. At 500 members it prints `MINUS` at 0.02 s and `FILTER NOT EXISTS` at about 1 s, and it grows quadratically with n, so do not run the 9,000-member case on a machine in use.
