<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1c, the law class in Foundation

**Slice:** ECC-1c
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decision 1

## Invariant

Every law of the substrate and of Surface is a `fnd:Law` with exactly one `fnd:lawRegister`, and every discharge discharges exactly one law by `fnd:dischargesLaw`, so a layer that gains laws declares individuals and no classes. Each law keeps its IRI, so nothing that names a law changes. The layers' own law classes, register classes, registers and properties stay declared and deprecated. A discharge class a layer specialises, Quantification's three and `srf:LawDischarge`, is a subclass of `fnd:LawDischarge` and keeps its own requirements.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1C-01 | Given the literate READMEs, when the formal-methods freshness check runs, then it finds every semantic law typed `fnd:Law` with `fnd:lawRegister fnd:SemanticLaw` | L1 | the laws are found through Foundation's class | `check:formal-freshness` consistent | positive |
| ECC1C-02 | Given every ontology document, when the OWL profile check runs, then no new finding appears | L3 | the moved axioms stay in profile | `check:owl-profile` none new | positive |
| ECC1C-03 | Given the substrate's imports, when the import guard runs, then no layer names a term of a layer it does not import | L3 | Foundation's terms are reachable from every layer that uses them | `check:import-guard` no violation | positive |
| ECC1C-04 | Given Surface's compiler, when it emits law discharges, then each is a `srf:LawDischarge` discharging one law by `fnd:dischargesLaw`, and Surface's tests pass | L4 | Surface's discharges keep their surface and time | `check:python-root` OK | positive |
| ECC1C-05 | Given the corpus, when it runs, then every decision holds as before | L4 | no outcome changes | `check:conformance-corpus` passes | positive |
| ECC1C-06 | Given the reference evaluator, when its suite runs, then it passes | L4 | the laws it covers are unchanged | `check:reference-eligibility` passes | positive |
| ECC1C-07 | Given the extracted Turtle, when the literate check runs at commit, then every extracted file matches its README | L0 | nothing is hand-edited | the pre-commit hook's `literate` check ok | positive |

## One command

```bash
mise run check:formal-freshness && mise run check:owl-profile && mise run check:import-guard && mise run check:python-root && mise run check:conformance-corpus && mise run check:reference-eligibility
```

## Artefacts to inspect

- `ontology/foundation/README.md` and `vocab/foundation-vocab.ttl`, the new terms
- the law sections of the Quantification, Eligibility and Surface READMEs, and their extracted `spec`, `vocab` and `shapes` files
- `tools/check_formal_freshness.py` and `tools/surface/src/surface/compile.py`

## Deliberate non-coverage

- Versions are not moved. `check:ontology-versioning -- --base-ref main` reports the substrate and Surface unbumped, and versions move at the merge into `main`.
- No release note is written, which follows the version move.
- Vocabulary's laws are ECC-1a, and the semantic laws the cases lack are ECC-1d.
- The reasoner tests skip on this machine, since the reasoning test kit is not installed.

## Handoff

Built 2026-12-05 and ready for the maintainer to commit. Checks run on macOS on this branch.

| Check | Result |
|---|---|
| `check:formal-freshness` | 3 formal-methods artefacts consistent with their literate READMEs |
| `check:owl-profile` | 47 documents, 5 known findings, none new, then 5 passed |
| `check:import-guard` | 0 violations across 9 substrate layers and 5 standalone modules |
| `check:python-root` | 356 tests OK, after the Surface discharge class was restored |
| `check:conformance-corpus` | 3 Surface parity cases and 4 Eligibility cases passed, then 5 passed |
| `check:reference-eligibility` | 81 passed, before the Surface discharge class was restored, which it does not read |
| `check:ontology-catalog` | 1246 passed, 1 failed, 79 skipped. The failure, `test_rc3_t16`, was on `main` since `e2083c86`, which listed a fourteenth exception while the test counted 13, and is mended on this branch |
| the pre-commit hook over the staged change | all 11 checks ok |

`mise run --continue-on-error check` ran every task on the staged change, 40 tasks in all. Every task passed but two. `check:ontology-versioning` reports Surface and the substrate unbumped, which the merge into `main` resolves. `check:portability` reported 12 files reading or writing text with no encoding (STD-322). One of them, `tools/test_phase8_conformance.py` from ECC-1b, now names `utf-8`. The other eleven are on `main` and outside this branch. The same run mended two failures this branch had caused, a pointer of MEC-21 to a heading Quantification's README no longer has, now Foundation's `fnd:Law`, and the decision count while ADR-A158 was untracked. It also mended two tutorial excerpts that had drifted on `main` since release 0.22.0.

| Task | Result |
|---|---|
| `check:persistence` | 4981 passed |
| `check:ontology-catalog` | 1248 passed, 78 skipped |
| `check:mork` | 506 passed |
| `check:workers` | 414 passed |
| `check:mork-rdf` | 394 passed |
| `check:python-root` | 356 tests OK |
| `check:mork-compilers` | 183 passed, 12 skipped |
| `check:java` | every suite 0 failures, build success |
| `check:frontend` | 842, 65 and 21 tests passed |
| `check:knowledge` | 30 passed |
| `check:identifiers` | 0 unresolved, 0 defined twice |
| `check:tutorial-snippets` | 49 excerpts and 35 links match, 11 passed |
| `check:conformance-corpus` | passed, 5 passed |

## Results

Filled at verification.
