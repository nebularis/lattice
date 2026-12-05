<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Plan: an Eligibility conformance corpus another implementation runs as data

**Unit ID:** `eligibility-conformance`
**Prefix:** ECC
**Unit type:** multi-slice unit, validation gate per slice
**Status:** proposed 2026-12-05. ECC-0, the sketch, is building. Its questions were answered 2026-12-05, and ECC-1a and ECC-1b are briefed from them.
**Sketch:** [eligibility-conformance.md](../sketches/eligibility-conformance.md)
**Status record:** [eligibility-conformance.md](../status/eligibility-conformance.md)
**Builds on:** [ADR-A15](../../architecture/decisions/ADR-A15-realisation-strategy-neutrality.md), that Eligibility's semantics hold whatever realises them, and [ADR-A85](../../architecture/decisions/ADR-A85-vocabulary-scoped-temporal-binding-resolution.md) for how a scheme is resolved.
**Serves:** the [.NET services](dotnet-services.md) plan and BL-28, which ask for .NET versions held to the same cases.
**Depends on:** nothing unmerged.

## 1. Goal and acceptance

A corpus under `test/conformance/` that an implementation with no Python loads from one manifest and runs. It covers every Eligibility law with a run-time meaning and every resolution rule of ADR-A85, and states each expected decision, each expected reason and each expected refusal as RDF. A runner in LATTICE proves the corpus against LATTICE's own readings, and the .NET kit runs it too.

Accepted when every law in the register `elg:SemanticLaw` has a case, a check fails where one has none, the runner passes on every reading LATTICE has and fails on a seeded wrong expectation, and the .NET kit gives the runner's totals.

Not in scope: Behaviour and Surface cases, the persistence suites, any change to a law, and any implementation outside LATTICE.

## 2. Slices

The slice board of the status record lists them. The first slice after the sketch was split by the sizing rule into ECC-1a and ECC-1b, since together they touch the substrate, MORK, the corpus and two runners.

### ECC-1a, the decision record and the layer terms

A decision record, drafted Proposed, holds the answers to ECC-Q1 to ECC-Q4, ECC-Q8, ECC-Q9 and ECC-Q10. The substrate gains `elg:UndeterminedReason`, a closed scheme, with `elg:undeterminedReason` on `elg:EligibilityDecision`, and `voc:resolutionTime` and `voc:resolutionScope` with no domain in Vocabulary, since Eligibility, which defines the question, imports Vocabulary, and an Eligibility shape that types them on a question. No shape requires a reason, since the SHACL reading gives none until ECC-4. MORK relates its diagnostics to the reasons as ECC-Q9 answers. The substrate's version moves at the merge into `main`, as every substrate change does. Blocked on ECC-Q9 and ECC-Q10.

### ECC-1b, the corpus format and the runner

The manifest's terms move from the example namespace to a declared corpus vocabulary under `test/conformance/`, `https://www.nebularis.org/neuro-semantic/lattice/test/conformance#`, with a shape that checks the manifest. The case IRIs stay in the example namespace, so no Surface or Behaviour case changes beyond its terms. An input keeps its decision nodes, each with its profile and question, and holds no `elg:decisionValue`, which only the expected file states, so e1 and e2 lose theirs. The runner compares decisions at level 1 and, where an expected decision states `elg:undeterminedReason`, reasons at level 2, and reports the two apart. A case may expect a refusal by naming the law or rule broken and, optionally, the diagnostic, as ECC-Q2 answers. The runner fails on a seeded wrong expectation, which a test shows. Surface's parity reader moves onto the new terms.
