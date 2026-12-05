<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# An Eligibility conformance corpus another implementation runs as data - Status

**Unit ID:** `eligibility-conformance`
**Status:** building 2026-12-05
**Last updated:** 2026-12-05
**Plan:** [eligibility-conformance.md](../plans/eligibility-conformance.md)
**Sketch:** [eligibility-conformance.md](../sketches/eligibility-conformance.md)

## Current position

The maintainer asked on 2026-12-05 for this work as a unit of its own, on a branch from `main`. A project built on LATTICE evaluates Eligibility in .NET with no Python and needs cases it can run as data. The corpus under `test/conformance/` holds four Eligibility cases and eight decisions today, and the breadth is in Python tests.

**Next action:** the maintainer's answers to ECC-Q9 and ECC-Q10, which unblock ECC-1a. ECC-1b needs neither and is built first.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| ECC-0 | the sketch, the coverage of every law and rule, and the design questions answered | built 2026-12-05, building 2026-12-05 |  |
| ECC-1a | the decision record, and the layer terms for a reason and a resolution context | planned | ECC-Q9, ECC-Q10 |
| ECC-1b | the corpus vocabulary and its shape, the two-level runner, and e1 to e4 with no decision value in an input | building 2026-12-05 |  |
| ECC-2 | cases generated from the three differential sweeps, committed, with a check that they regenerate unchanged | planned | ECC-1b |
| ECC-3a | hand cases for admission profiles | planned | ECC-1b |
| ECC-3b | hand cases for evidence bindings and their steps | planned | ECC-1b |
| ECC-3c | hand cases for readings, negation and closures | planned | ECC-1b |
| ECC-3d | hand cases for intervals and set comparison | planned | ECC-1b |
| ECC-3e | hand cases for scheme bindings resolved by time and scope | planned | ECC-1b |
| ECC-3f | hand cases for refusals | planned | ECC-1b |
| ECC-4 | reasons for Undetermined from the reference evaluator, agreed by two readings | planned | ECC-1a |
| ECC-5 | the corpus run through the compiled SPARQL by the .NET kit, with the Python runner's totals | planned | ECC-1b |
| ECC-6 | the index's records for the corpus and the laws it covers | planned | ECC-3a |

## History

- 2026-12-05: unit opened at the maintainer's word, on its own branch from `main`, after a handover from a project that evaluates Eligibility in .NET. ECC-0 marked building. ECC-Q7, which unit owns the work, is answered by opening this one.
- 2026-12-05: the sketch is written. Its facts were read on `main` at `e1828ad9`. Two differ from the handover. Ten reasons for Undetermined already exist as `exe:Diagnostic` individuals, though no property relates a decision to one, and the laws are `elg:Law` individuals with a register that marks the ones with a run-time meaning. The corpus runs through `check:python-root` on rdflib alone, and its vocabulary is in an example namespace, which raises ECC-Q8.
- 2026-12-05: the maintainer answered ECC-Q1 to ECC-Q6 and ECC-Q8 with the leanings, except ECC-Q2, answered (d), a case names the law or rule broken and may add the `exe:Diagnostic` the refusal gives. The decision record of ECC-1a promotes the answers.
- 2026-12-05: the first slice after the sketch split by the slice sizing rule, since it touched the substrate, MORK, the corpus and two runners. ECC-1a holds the decision record and the layer terms, ECC-1b the corpus format and the runner. Briefing ECC-1a raised ECC-Q9 and ECC-Q10.
- 2026-12-05: ECC-0 built, its questions answered but ECC-Q9 and ECC-Q10. ECC-1b marked building.
- 2026-12-05: ECC-1b built. The manifest's terms are declared under `test/conformance/` and checked by a shape, the runner compares decisions and reasons apart, and no input holds a decision value. Case e3 names L9, L10 and L11. Its Validation Pack records the checks run.
