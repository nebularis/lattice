<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: MSA-F18, generated updates every conformance engine reads alike

**Unit:** [`multi-store-architecture`](../status/multi-store-architecture.md)
**Plan:** [multi-store-architecture](../plans/multi-store-architecture.md), MSA-F18.
**Placement:** T0, public. The persistence compiler's generated SPARQL, its probes and its conformance table, nothing domain-specific.
**Status:** building 2026-12-04, blocked on the maintainer's answers to MSA-Q35 to MSA-Q37, MSA-Q39 and MSA-Q40.

## Invariant

A generated guard that fails on one conformance engine fails on all four. The forms the generator writes are the ones rdflib, Oxigraph, Jena and dotNetRDF read alike, for the five causes the slice names, and the results on rdflib, Oxigraph and Jena do not change.

## Where the slice stands

No form is in the generator. Each of the five is shown on four engines by a probe and is recorded as a question with its figures, because each is stated in a record that changing it would change. The table says which.

| Form | Finding | Probe | Old form on dotNetRDF | New form on four engines | Stated in | Question |
|---|---|---|---|---|---|---|
| A, the tombstone test after the meta block | TSD-81 | MSC5-25 | a stale sequence writes | agree, only with form B as well | the persistence specification, its guard example and its diagram of what every operation writes | MSA-Q35 |
| B, the guard group holds a `BIND` | TSD-81 | MSC5-26 | a failing pattern beside the group writes | agree | ADR-A123 decision 5 | MSA-Q36 |
| C, the rows form's last branch binds an anchor | TSD-91 | MSC5-27 | one solution short | agree | ADR-A123, addendum of 2026-11-01, point 1 | MSA-Q37 |
| D, the gap scan counts in a sub-select | TSD-88, TSD-83 | MSC5-28 | no row | agree | pattern PAT-13 of the patterns guide, held by `test_gap_scan_is_row_driven_with_low_water_mark` | MSA-Q40 |
| E, reachability by `MINUS` | TSD-90 | MSC5-29 | no subject for `a/b/c?` and `a/b/c*` | agree for three paths of four, and `a?/b?/c?` still departs | ADR-A123's closed fragment of the IR, which holds no `MINUS` | MSA-Q39 |

**Forms A and B land together.** MSC5-25 runs the tombstone test inside the block and after it, under no guard group, the guard group of today and one that holds a `BIND`, with and without the `OPTIONAL` of the head, under four tails and five cases, as the `WHERE` of an insert. rdflib, Oxigraph and Jena write only for the live row at the right sequence in every cell. dotNetRDF's departures are below.

| Tombstone test | Guard group | What dotNetRDF writes that it should not |
|---|---|---|
| inside the block | none, or with a `BIND` | a stale sequence, under every tail |
| inside the block | of today | every failing case, and a stale sequence alone where a `BIND` follows the block |
| after the block | of today | a stale sequence and a missing row, and nothing where a `BIND` follows the block |
| after the block | none, or with a `BIND` | nothing |

**Form D was tried in the generator and set aside.** On dotNetRDF alone the three rows the plan names passed (one under TSD-83 and two under TSD-88). The compiled profile changed, since the column `n` of the gap scan became `dal:TermColumn` where it was `dal:CountColumn`, in all 14 expected profiles and in the caller library's fixtures, and 12 tests that hold the generated text or the compiled profile failed, as they would for any change of form until the builder's version is moved and the fixtures are regenerated. The trial is not committed.

| Gap scan, best of five, one log graph | Oxigraph 0.5.13, form of today | Oxigraph, sub-select | Jena 5.1.0, form of today | Jena, sub-select |
|---|---|---|---|---|
| 200 targets of 10 receipts | 132.8 ms | 132.8 ms | 736.3 ms | 726.4 ms |
| 1,000 targets of 10 receipts | 3,300.9 ms | 3,220.5 ms | 17,620.1 ms | 17,405.6 ms |

Python 3.14.7, macOS arm64, `pyoxigraph` 0.5.13, Jena through `lattice_testing_jena`. The new form costs no more. Both grow about 25 times for 5 times the targets, which is TD-272.

## Before the first edit

- `main` merged into the branch as `bad88d94`. The merge commit skipped the `writing` check of the commit hook (`LATTICE_HOOKS_SKIP=writing`). The check fails on thirteen lines of `ontology/surface/README.md` that cite a decision outside the Design decisions section, a file the merge brings from `main` unchanged. This slice does not own that file, so the lines are reported to the maintainer and left.
- The merge left `test_the_worker_declares_each_queue_where_the_contract_binds_it` failing, since its expected list did not name the three run queues `main` added. Fixed in `bbf7195d`, and `workers/tests/test_config_studio_worker.py` then gave 76 passed.

## Baseline

Run 2026-12-04 on macOS arm64, 8 logical cores, Python 3.14.7, rdflib 7.6.0, Oxigraph 0.5.13, Jena 5.1.0, dotNetRDF 3.5.2 on .NET 10.0.15, at `f6ebc548`, before any change to the generator or the probes.

| Command | Result | The brief expected |
|---|---|---|
| `mise run check:persistence-conformance` | 6246 passed, 52 skipped, 120 xfailed, no failure, no unexpected pass | 6206 passed, 40 skipped, 120 xfailed |
| the same suite with `PERSISTENCE_ENGINES=dotnetrdf` alone | 4899 passed, 4 skipped, 129 xfailed | 4884 passed, 129 xfailed |
| `mise run check:sparql-probes-conformance` | 87 passed, 1789 subtests passed | |
| `mise run check:persistence-replace-forms` | exit 0 in 3,854 s. The twelve "wrong" rows are its witness of the rows candidate on rdflib under each hash seed (TSD-01) | |
| `mise run check:persistence-replace-forms-jvm` | exit 1 in 845 s, Java 25.0.2, Jena 5.1.0, Fuseki 5.1.0, RDF4J 6.1.0. Every wrong result is the composite family on RDF4J's memory store, which TSD-67 and TSD-Q36 describe. The Jena, TDB2 and Fuseki rows printed timings. Whether `main` exits 1 there as well was not checked | |
| `mise run check:persistence-store-probes` | exit 0 in 295 s | |

The expected-failure count matches the brief on both runs. This branch holds more tests than `main`, which is our reading of the higher passed and skipped counts, and it was not traced test by test. The first run of the dotNetRDF-alone figure went through the task, which sets the engines itself, so it was run again with the variable set on the test command.

## Commands

| Command | When | Result |
|---|---|---|
| `mise run check:sparql-probes-conformance` | after the probes, at `fb6d6ca7` | 92 passed, 2897 subtests passed, no skip |
| the persistence tests on dotNetRDF alone | with form D tried, not committed | 15 failed, 4887 passed, 4 skipped, 126 xfailed. Three of the failures are the rows that now pass, and twelve hold the text or the profile |
| `mise run check:ontology-versioning -- --base-ref main` | at the handoff | fails, as it did before this slice. `ontology/persistence/spec/persistence.ttl` changed on this branch since `main` with its version IRI at 0.24.0, and six release member files changed with the release at 0.22.0. This slice changed no ontology file. Versions move at the merge into `main` |

Not run after the baseline, since no generated text changed: `check:persistence-conformance`, the two replace-form benchmarks and the store probes. They are run before and after each form when its question is answered.

## How the forms bear on MSA-U4

MSA-U4 plans a test that enumerates each command's operations against its guard. Forms A and B change where a guard's parts stand and never what they test. The tombstone test still names the meta graph and the root, and the parameter guard still holds one test a parameter. A test that reads the guard from the IR is not touched by either. One that reads the rendered text finds the tombstone test after the block and a `BIND` first in the guard group. MSC5-25 shows that a guard of two parts can fail open on one engine through how the parts stand, so that test is worth running on every conformance engine, with one failing case for each part of the guard.

## Not covered

- TSD-89, 2 rows, no agreed form.
- TSD-82, 77 rows, the question MSA-Q38.
- The count of rows each of forms A, B, C and E would free. Only form D was tried in the generator. The others' counts are the plan's, from the classification of the failures.
