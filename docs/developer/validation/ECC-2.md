<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-2, the cases generated from the three differential sweeps

**Slice:** ECC-2
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md) decisions 5, 6 and 8, Proposed. The slice's own choices are ECC-Q24 to ECC-Q28 in the sketch, taken and waiting on the maintainer
**Design:** [sketch](../sketches/eligibility-conformance.md), section 5 and ECC-Q5, ECC-Q6 and ECC-Q11

## Invariant

A generated case is a derived artefact, so it is committed only with a check that it regenerates unchanged (STD-003). Each of the 103 inputs of the three differential sweeps becomes a case only where every reading LATTICE has gives the same decision for every decision node, and an input the readings disagree on is no case and is listed. An input holds no decision value (ADR-A158 decision 5), an expected file states decisions at level 1 and no reason (decision 6), and each case names the semantic laws its outcomes rest on (decision 8). Generation reads no clock, no random number and no order of a set, so two runs give the same bytes (PRI-58).

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | +/- |
|---|---|---|---|---|---|
| ECC2-01 | Given the corpus as committed, when the cases are generated again, then every file and the manifest's block are the same | L2 | The committed cases are the generated ones | no difference, 28, 27 and 48 cases, no disagreement | + |
| ECC2-02 | Given a generated expected file with one decision changed, when the check runs, then it names the file | L2 | A generated file edited by hand is found | one difference naming the file | - |
| ECC2-03 | Given a generated case renamed, when the check runs, then it names the missing file and the stray one | L2 | A missing or a stray generated file is found | two differences | - |
| ECC2-04 | Given the manifest's block with one case's laws changed, when the check runs, then it fails, and writing again restores the manifest whole | L2 | The block is derived, and the hand cases above it are untouched | one difference, then the manifest's first bytes | - |
| ECC2-05 | Given two hash seeds, when the check runs in a fresh process under each, then both pass | L2 | Generation takes no order from a set | exit 0 under seeds 1 and 2 | + |
| ECC2-06 | Given the generated files, when they are read, then no input holds `elg:decisionValue` and no expected file a reason | L3 | Decision 5, and level 1 only | 206 files, the term only in expected files | + |
| ECC2-07 | Given one set comparison case, when the runner runs, then five subjects are compared through their decision nodes by each reading, and a wrong expected value fails | L5 | A bound subject's decision is compared as a question's is | 10 more comparisons, then `RuntimeError` naming level 1 | +/- |
| ECC2-08 | Given a reference evaluator that permits everything, when the cases are generated, then the inputs it disagrees on are no cases and are listed | L2 | A disagreement is never written as an expectation | fewer than 28 concept cases, the input listed, its file absent | - |
| ECC2-09 | Given the whole corpus, when the runner runs, then every generated case holds by the compiled SPARQL and the compiled SHACL | L5 | Both compiled readings reach each expected decision | 117 cases, 990 comparisons at level 1 | + |

## One command

Run from the repository root.

```bash
mise run check:conformance-corpus
```

A pass prints `103 cases generated from the three differential sweeps: 28 from concept matching, 27 from hierarchy relation, 48 from set comparison`, then `The committed cases are the generated ones`, then `Phase 8 conformance passed: 3 Surface parity cases, 117 Eligibility cases (SPARQL and SHACL), 2 of them refusals` with 990 compared at level 1, then `22 passed`. ECC2-01 to ECC2-08 are in `tools/test_phase8_conformance.py`, and ECC2-09 is the task's second command. `mise run build:conformance-cases` writes the cases again with every reading, and `git status` then shows no change.

## Artefacts to inspect

`tools/conformance_cases.py`, the 206 files `test/conformance/cases/eligibility-g*.ttl` and `test/conformance/expected/eligibility-g*.ttl`, the block of `test/conformance/manifest.ttl` between its two ECC-2 comments, the Generated cases section and the Format section of `test/conformance/README.md`, `_by_decision` and `_shacl_decisions` in `tools/phase8_conformance.py`, and the two tasks in `mise.toml`.

## What the readings gave

| Sweep | Inputs | Cases | Decisions | Readings compared |
|---|---|---|---|---|
| concept matching | 28 | 28 | 112 | the plan module's table for 16 inputs, the reference evaluator, SPARQL on rdflib and on Oxigraph, SHACL |
| hierarchy relation | 27 | 27 | 108 | the plan module's table, the reference evaluator, SPARQL on rdflib and on Oxigraph, SHACL |
| set comparison | 48 | 48 | 240 | the reference evaluator, SPARQL on rdflib and on Oxigraph, SHACL |

No input was left out, since no two readings disagreed on any of the 460 decisions. The plan module states a decision table only where a condition needs its scheme, so it gives no reading for the twelve concept inputs under set membership with a required concept, nor for a set comparison.

## Deviations and non-weakening

- **The runner's own tests run on the hand cases.** Seven tests of ECC-1b and ECC-1a copy the corpus, break one hand case and run the runner. They now take the copy without the generated cases, through the fixture `hand_corpus`, since each run over all 117 cases takes 50 s. No assertion changed. The whole corpus runs once, as the task's second command.
- **`test_ecc1d_05` passes its own awaiting map.** It showed that an awaited law which gains a case fails, with L16. L16 now has cases, so the test gives the coverage check `{L16: "ECC-3c"}` itself and asserts the same message.
- **L16, L17 and L18 no longer await cases.** The set comparison cases name them, so `AWAITING_CASES` keeps L15 alone. ECC-3c and ECC-3d still write their hand cases.
- **Each query text is parsed once in the SHACL reading.** pySHACL runs a shape's query for each focus node and rdflib parsed it each time, 187 s of a profiled 212 s over the generated cases. The runner wraps its validation in `tools/conftest.py`'s `_sparql_translated_once`, which took the runner from 107 s to 51 s. The task was about seven seconds and is now about 77 s.
- **A hierarchy relation case holds part of the example.** The sweep reads the whole of `ontology/eligibility/examples/hierarchy-relation.ttl`. A case keeps its diagnosis scheme, the scheme's contract and members and the two relations, and none of the example's other schemes and conditions.

## Deliberate non-coverage

- Reasons for Undetermined. No generated case states one. ECC-4 compares the reasons the hand cases state.
- The laws a sweep does not reach: L15, L20, L21, L23, L24 and L25 are named by no generated case, and ECC-3a to ECC-3f write the hand cases.
- `elg:aboutSubject` is not declared by Eligibility (ECC-Q25), so no shape checks it.
- The compiled readings on Jena and dotNetRDF. The sweeps run there on demand, by `mise run check:reference-eligibility-conformance`, and the generator does not.
- A new version of rdflib that lays Turtle out differently changes the bytes with no change of meaning. The check then fails and the cases are written again.

## Handoff

Built 2026-12-09 on macOS. Checks run on this branch.

| Check | Result |
|---|---|
| `mise run check:conformance-corpus` | passed in 77 s: 103 generated cases unchanged, 3 Surface and 117 Eligibility cases, 990 compared at level 1, 9 at level 2 and 9 not compared, 22 tests passed |
| `mise run build:conformance-cases` under `PYTHONHASHSEED` 7 and 11 | the same bytes, by one digest over the 206 files and the manifest, 37 s a run |
| one line added to a generated expected file, then `python -m tools.conformance_cases --check` | exit 1, naming the file |
| `mise run check:reference-eligibility` | 96 passed in 59 s |
| `mise run check:catalogue`, `check:licences`, `check:portability` | passed, after the generator's path to the corpus moved onto the catalogue's reader, which `check:catalogue` had refused |

Not run: the whole `mise run check`, the conformance runs on Jena and dotNetRDF, and Isabelle. `ROADMAP.md` is not on this branch, so no section was refreshed.

## Results

Written at verification.
