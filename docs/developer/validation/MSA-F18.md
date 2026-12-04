<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: MSA-F18, generated updates every conformance engine reads alike

**Unit:** [`multi-store-architecture`](../status/multi-store-architecture.md)
**Plan:** [multi-store-architecture](../plans/multi-store-architecture.md), MSA-F18.
**Placement:** T0, public. The persistence compiler's generated SPARQL, its probes and its conformance table, nothing domain-specific.
**Status:** building 2026-12-04.

## Invariant

A generated guard that fails on one conformance engine fails on all four. The forms the generator writes are the ones rdflib, Oxigraph, Jena and dotNetRDF read alike, for the five causes the slice names, and the results on rdflib, Oxigraph and Jena do not change.

## Before the first edit

- `main` merged into the branch as `bad88d94`. The merge commit skipped the `writing` check of the commit hook (`LATTICE_HOOKS_SKIP=writing`). The check fails on thirteen lines of `ontology/surface/README.md` that cite a decision outside the Design decisions section, a file the merge brings from `main` unchanged. This slice does not own that file, so the lines are reported to the maintainer and left.

## Baseline

To be filled from the runs.

## Forms

To be filled, one section a form, each with its probe, its figures before and after, and its rows deleted.

## Commands

To be filled, each with its real result.

## Not covered

- TSD-89, 2 rows, no agreed form.
- TSD-82, 77 rows, the question MSA-Q38.
