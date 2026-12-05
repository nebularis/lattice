<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1b, the corpus format and the runner

**Unit:** `eligibility-conformance` ([plan](../plans/eligibility-conformance.md)). Its status record is under `docs/developer/status/`. **Branch:** `eligibility/conformance-corpus`. Commits are the maintainer's.
**Plan and test cases:** [Eligibility conformance plan](../plans/eligibility-conformance.md) (ECC-1b in detail)
**Design:** [sketch](../sketches/eligibility-conformance.md), ECC-Q2, ECC-Q4, ECC-Q5 and ECC-Q8

## Invariant

The corpus manifest uses declared terms and is itself checked. An input never holds a decision value. The runner fails on a decision that differs from the expected file, on a manifest that breaks the shapes, and on an expected refusal that does not happen. It reports decision values (level 1) and reasons (level 2) apart, and counts a reading that gives no reason as not compared, never as a pass or a failure.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | +/- |
|---|---|---|---|---|---|
| ECC1B-01 | Given the corpus as committed, when the runner runs, then every case holds | L5 | Both readings reach the expected decision for every record | 4 cases, 16 level-1 comparisons, none failing | + |
| ECC1B-02 | Given an expected file with a wrong decision value, when the runner runs, then it fails | L5 | A seeded wrong expectation fails the runner | `RuntimeError` naming level 1 | - |
| ECC1B-03 | Given a case with both `ecc:caseFile` and `ecc:surfaceContractFile`, when the manifest is validated, then it is refused | L3 | The manifest breaks the corpus shapes | `RuntimeError` naming the shapes | - |
| ECC1B-04 | Given a case expecting a refusal that compiles and runs, when the runner runs, then it fails | L5 | An expected refusal that does not happen fails | `RuntimeError` naming the expected refusal | - |
| ECC1B-05 | Given a case expecting a refusal and an input the compiler refuses, when the runner runs, then it passes with the law not compared | L5 | A refusal is level 1 and its law is not yet compared | 1 refusal, 1 refusal law not compared | + |
| ECC1B-06 | Given the inputs of e1 and e2, when they are read, then none holds `elg:decisionValue` | L3 | An input never holds a decision value | No input file matches the term | + |
| ECC1B-07 | Given the Surface cases of the manifest, when parity runs on the renamed terms, then each holds | L5 | Surface's reader moved onto `ecc:` with no change of result | 3 Surface parity cases pass | + |

## One command

Run from the repository root. It runs the Surface and MORK compiler unit tests, the runner and the runner's tests.

```bash
mise run check:conformance-corpus
```

A pass prints `Phase 8 conformance passed: 3 Surface parity cases, 4 Eligibility cases`, then the totals for level 1 and level 2. ECC1B-01 to ECC1B-05 run in `tools/test_phase8_conformance.py`, ECC1B-06 by `git grep elg:decisionValue test/conformance/cases` printing nothing, and ECC1B-07 in `surface.test_surface` and the runner.

## Artefacts to inspect

`test/conformance/vocabulary.ttl`, `shapes.ttl`, `manifest.ttl` and `README.md`, the inputs `cases/eligibility-e1-undetermined.ttl` and `cases/eligibility-e2-contained.ttl`, `tools/phase8_conformance.py`, `tools/test_phase8_conformance.py`, and the `CONFORMANCE` namespace of `tools/surface/src/surface/parity.py`.

## Deliberate non-coverage

- Reasons from the reference evaluator, and a reason from either compiled reading, are ECC-4. Level 2 has no case that compares, and every expected reason is reported as not compared.
- The layer terms the runner reads, `elg:undeterminedReason` and its scheme, are ECC-1a's. The runner references the property by its IRI.
- A refusal that names a law or a diagnostic is ECC-3f. A refusal case passes on the compiler's `IRCompileError` alone and its law and diagnostic are reported as not compared.
- No case in the corpus is a refusal case yet. The refusal path is exercised by the runner's tests on a copy.

## Handoff

Built 2026-12-05 and ready for the maintainer to commit. Checks run on macOS on this branch.

| Check | Result |
|---|---|
| `mise run check:python-root` | 356 unittest tests OK, then the corpus printed 3 Surface parity cases, 4 Eligibility cases, 16 level 1 comparisons held, and 0 level 2 comparisons, since no case states a reason yet |
| `mise exec -- python -m pytest tools/test_phase8_conformance.py -q` | 5 passed |
| the pre-commit hook over the staged change | every check ok |

Not run: the full `mise run check`. `check:python-root` was run before its new pytest line was added to `mise.toml`, and the pytest file passed on its own afterwards. The compiled query's `?diagnostic` names an `exe:` diagnostic that no term relates to a reason, so level 2 compares nothing until ECC-1a and ECC-4.

## Results

Written at verification.
