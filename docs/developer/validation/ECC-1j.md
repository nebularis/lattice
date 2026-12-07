<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1j, the closure benchmark on Oxigraph and Jena ARQ

**Slice:** ECC-1j
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A124](../../architecture/decisions/ADR-A124-benchmark-root.md), [ADR-A125](../../architecture/decisions/ADR-A125-test-support-tooling.md), and ECC-Q18 in the [sketch](../sketches/eligibility-conformance.md)

## Invariant

Option (d)'s write path for the closure among a scheme's members is Core SPARQL 1.1, so it holds on every engine we support, not only on dotNetRDF. The benchmark of ECC-1i runs the same schemes, write path, laws and decisions on dotNetRDF, Oxigraph and Jena ARQ, and fails on a wrong result on any of them, never on time. rdflib is left out at the maintainer's word.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1J-01 | Given the hand schemes and a tree of 900 members, when the benchmark publishes, checks and decides each version on each engine, then everything is right | L4 | the write path keeps L9 on every engine | `test_bench_t2`, `t3` pass for `dotnetrdf`, `oxigraph` and `jena`, none skipped | positive |
| ECC1J-02 | Given a write path that stops after one round, a publish that leaves its staging graph, and a law whose `ASK` never reports, when the check runs on each engine, then each fails it | L4 | the check can fail on every engine | `test_bench_t4` to `t6` pass for each engine | negative |
| ECC1J-03 | Given the tree of 9,000 members in three variants, when the benchmark runs in full, then every scheme and its second version is right on each engine | L7 | the same at scale | `WRONG RESULT` absent, exit 0 | positive |

## One command

```bash
mise run check:eligibility-closure-among-members
```

## Artefacts to inspect

- `benchmark/eligibility-closure-among-members/check.py`, its engines and `main`, and `test_check.py`
- the README and the task in `mise.toml`
- `report.md` after a run, one row per engine, scheme and version

## Deliberate non-coverage

- rdflib, at the maintainer's word.
- Jena TDB2 and Oxigraph on disk. Both engines run in memory, as the kits do.
- The engines' latest releases. The run uses the versions the kits pin, and BL-32 holds the monthly run on the latest.

## Handoff

Built 2026-12-07. `mise run check:eligibility-closure-among-members` exited 0 in 349 s, its own tests 46 passed with none skipped, and all 14 schemes right on each of the three engines, on macOS arm64 with Python 3.14.7, rdflib 7.6.0, dotNetRDF 3.5.2 on .NET 10.0.15, pyoxigraph 0.5.13 and Jena ARQ 5.1.0. On the 9,000-member tree every engine wrote 63,413 pairs in 8 rounds, 57,023 for version 2. Publishing took 0.39 to 0.53 s on Oxigraph, 9.0 to 10.9 s on dotNetRDF and 26.8 to 27.6 s on Jena, and a decision 0.09 to 0.11 s, 0.41 to 0.58 s and 0.67 to 0.73 s. Jena's time was not broken down, so how much of it is the kit's transport and how much the `MINUS` step is not known.

## Results

Filled at verification.
