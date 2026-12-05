<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# An Eligibility conformance corpus another implementation runs as data - Status

**Unit ID:** `eligibility-conformance`
**Status:** building 2026-12-05
**Last updated:** 2026-12-05
**Plan:** [eligibility-conformance.md](../plans/eligibility-conformance.md)
**Sketch:** [eligibility-conformance.md](../sketches/eligibility-conformance.md)

## Current position

The maintainer asked on 2026-12-05 for this work as a unit of its own, on a branch from `main`. A project built on LATTICE evaluates Eligibility in .NET with no Python and needs cases it can run as data. The corpus under `test/conformance/` holds four Eligibility cases and eight decisions today, and the breadth is in Python tests.

**Next action:** brief ECC-1 from the answers in the sketch's section 3. Its decision record promotes them.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| ECC-0 | the sketch, the coverage of every law and rule, and the design questions answered | building 2026-12-05 | |
| ECC-1 | the case format and the runner, a decision record, and e1 to e4 in the new format with no decision in an input | planned | ECC-0 |
| ECC-2 | cases generated from the three differential sweeps, committed, with a check that they regenerate unchanged | planned | ECC-1 |
| ECC-3a | hand cases for admission profiles | planned | ECC-1 |
| ECC-3b | hand cases for evidence bindings and their steps | planned | ECC-1 |
| ECC-3c | hand cases for readings, negation and closures | planned | ECC-1 |
| ECC-3d | hand cases for intervals and set comparison | planned | ECC-1 |
| ECC-3e | hand cases for scheme bindings resolved by time and scope | planned | ECC-1 |
| ECC-3f | hand cases for refusals | planned | ECC-1 |
| ECC-4 | reasons for Undetermined from the reference evaluator, agreed by two readings | planned | ECC-0 |
| ECC-5 | the corpus run through the compiled SPARQL by the .NET kit, with the Python runner's totals | planned | ECC-1 |
| ECC-6 | the index's records for the corpus and the laws it covers | planned | ECC-3a |

## History

- 2026-12-05: unit opened at the maintainer's word, on its own branch from `main`, after a handover from a project that evaluates Eligibility in .NET. ECC-0 marked building. ECC-Q7, which unit owns the work, is answered by opening this one.
- 2026-12-05: the sketch is written. Its facts were read on `main` at `e1828ad9`. Two differ from the handover. Ten reasons for Undetermined already exist as `exe:Diagnostic` individuals, though no property relates a decision to one, and the laws are `elg:Law` individuals with a register that marks the ones with a run-time meaning. The corpus runs through `check:surface` on rdflib alone, and its vocabulary is in an example namespace, which raises ECC-Q8.
- 2026-12-05: the maintainer answered ECC-Q1 to ECC-Q6 and ECC-Q8 with the leanings, except ECC-Q2, answered (d), a case names the law or rule broken and may add the `exe:Diagnostic` the refusal gives. The decision record of ECC-1 promotes the answers.
