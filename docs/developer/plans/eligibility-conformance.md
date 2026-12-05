<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Plan: an Eligibility conformance corpus another implementation runs as data

**Unit ID:** `eligibility-conformance`
**Prefix:** ECC
**Unit type:** multi-slice unit, validation gate per slice
**Status:** proposed 2026-12-05. ECC-0, the sketch, is building, and no other slice is briefed until ECC-Q1 to ECC-Q6 are answered.
**Sketch:** to be written in ECC-0, `docs/developer/sketches/eligibility-conformance.md`
**Status record:** [eligibility-conformance.md](../status/eligibility-conformance.md)
**Builds on:** [ADR-A15](../../architecture/decisions/ADR-A15-realisation-strategy-neutrality.md), that Eligibility's semantics hold whatever realises them, and [ADR-A85](../../architecture/decisions/ADR-A85-vocabulary-scoped-temporal-binding-resolution.md) for how a scheme is resolved.
**Serves:** the [.NET services](dotnet-services.md) plan and BL-28, which ask for .NET versions held to the same cases.
**Depends on:** nothing unmerged.

## 1. Goal and acceptance

A corpus under `test/conformance/` that an implementation with no Python loads from one manifest and runs. It covers every Eligibility law with a run-time meaning and every resolution rule of ADR-A85, and states each expected decision, each expected reason and each expected refusal as RDF. A runner in LATTICE proves the corpus against LATTICE's own readings, and the .NET kit runs it too.

Accepted when every law in the register `elg:SemanticLaw` has a case, a check fails where one has none, the runner passes on every reading LATTICE has and fails on a seeded wrong expectation, and the .NET kit gives the runner's totals.

Not in scope: Behaviour and Surface cases, the persistence suites, any change to a law, and any implementation outside LATTICE.

## 2. Slices

The slice board of the status record lists them. Their briefs follow the answers to the sketch's questions.
