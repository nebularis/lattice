<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1i, the measurements kept and ECC-1h's proof as a benchmark

**Slice:** ECC-1i
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A124](../../architecture/decisions/ADR-A124-benchmark-root.md), STD-335, and ECC-Q18 in the [sketch](../sketches/eligibility-conformance.md)

## Invariant

Every figure in the sketch's measurements of ECC-1e to ECC-1h, and every reproduction in the upstream reports for TSD-143 to TSD-145, can be rerun from the repository. ECC-1h's proof that option (d)'s write path holds on dotNetRDF runs on demand and fails on a wrong result, never on time.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1I-01 | Given the hand schemes and a tree of 900 members, when the benchmark publishes, checks and decides each version on dotNetRDF, then everything is right | L4 | the write path keeps L9 | `test_bench_t2`, `t3` pass | positive |
| ECC1I-02 | Given a write path that stops after one round, a publish that leaves its staging graph, and a law whose `ASK` never reports, when the check runs, then each fails it | L4 | the check can fail | `test_bench_t4` to `t6` pass | negative |
| ECC1I-03 | Given the reference walk, when a scheme has a link through a non-member or a cycle, then the closure does not cross the non-member | L1 | the reference is L9's | `test_bench_t1` passes | positive |
| ECC1I-04 | Given the tree of 9,000 members in three variants, when the benchmark runs in full, then every scheme and its second version is right | L7 | the same at scale | `WRONG RESULT` absent, exit 0 | positive |
| ECC1I-05 | Given the rdflib tests, when run without and then with the patch folder, then the faults show and the patches remove them | L4 | the reproductions still reproduce | one failure without, all pass with | positive and negative |

## One command

```bash
mise run check:eligibility-closure-among-members
```

ECC1I-05 runs from `spikes/upstream-engine-faults/` as its README says.

## Artefacts to inspect

- `benchmark/eligibility-closure-among-members/`, its README, `check.py` and `test_check.py`
- `spikes/eligibility-walk-forms/` and `spikes/upstream-engine-faults/`, each with a README
- the task in `mise.toml`, and the links from the sketch and the upstream reports note

## Deliberate non-coverage

- The benchmark runs on dotNetRDF only, the engine option (d) had to be shown on. The write path is Core SPARQL 1.1 and was not run on rdflib, Oxigraph or Jena.
- The spikes' scale runs, of 9,000 members on four engines, were not rerun after the move. Their small cases and imports were.
- The rdflib bound of 200 nodes without the patch, about 36 s, was not rerun.

## Handoff

Built 2026-12-07. `mise run check:eligibility-closure-among-members` exited 0 in 106 s, its own tests 16 passed, and every scheme right, on macOS arm64 with Python 3.14.7, rdflib 7.6.0, dotNetRDF 3.5.2 and .NET 10.0.15. On the spikes: both rdflib tests gave one failure without the patch folder and all eight passed with it, `notexists_scale.py` at 250 and 500 nodes, `scale.py rdflib 100`, the ECC-1h proof and the staged `MOVE` on the small schemes, `fullcheck.py` on Oxigraph, and `Repro.cs`, which printed 257 twice in 0.026 s and 1.857 s.

## Results

Filled at verification.
