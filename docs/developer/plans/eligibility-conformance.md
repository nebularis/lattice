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

The decision record ECC-1c begins gains the answers to ECC-Q1 to ECC-Q4, ECC-Q8, ECC-Q9 and ECC-Q11. The substrate gains `elg:UndeterminedReason`, a closed scheme, with `elg:undeterminedReason` on `elg:EligibilityDecision`, and `voc:resolutionTime` and `voc:resolutionScope` with no domain in Vocabulary, since Eligibility, which defines the question, imports Vocabulary, and an Eligibility shape that types them on a question. No shape requires a reason, since the SHACL reading gives none until ECC-4. The substrate's version moves at the merge into `main`, as every substrate change does. MORK's nine meaning diagnostics are replaced by the reasons, as ECC-Q9 answers, with `elg:UndeterminedReason rdfs:subClassOf exe:Diagnostic` stated in MORK and the compiled SPARQL emitting the `elg:` IRIs. Vocabulary's resolution rules become its first laws, typed by Foundation's class. Blocked on ECC-1c.

### ECC-1c, the law class in Foundation

Foundation declares the law class, its register class, `lawRegister`, the registers `SemanticLaw`, `StaticConstraint` and `RuntimeConformance`, and the discharge record, as ECC-Q10 answers. Quantification's, Eligibility's and Surface's laws keep their IRIs and are typed by them, and the layers' own copies are deprecated, while a discharge class a layer specialises, Quantification's three and Surface's `srf:LawDischarge`, stays as a subclass. `tools/check_formal_freshness.py` reads Foundation's class. Surface's version moves with Foundation's at the merge into `main`. The slice drafts the unit's decision record, Proposed, with this as its first decision.

### ECC-1d, the laws the cases rest on

Eligibility gains semantic laws for the meaning its README states only in prose, at least match by equality, interval containment, composition by `AllRequired` and `AnySufficient`, and an absent candidate, as ECC-Q11 answers. Each states meaning the layer already has, and no law changes. e1, e2 and e4 name them with `ecc:tests`. The corpus check fails where a semantic law has no case or an Eligibility case that expects decisions names no semantic law, and a refusal case names the static constraint it breaks. Blocked on ECC-1c.

### ECC-1e, where the Eligibility sources disagree

A second implementation, reading the plan module, the reference evaluator and the compiled SPARQL side by side, found four places where they disagree and one law the layer does not state. Each is verified here with a graph run through every source, put to the maintainer as a design question, and once decided becomes a case in the corpus and a fix to the source that was wrong, with its tests. A question not decided now becomes a debt or backlog row, so the index holds it.

1. A hierarchy link through a concept that is not a member of the scheme.
2. A condition with exclusions only and no scheme contract.
3. The order of the reasons when more than one applies, for example no applicable binding and no candidate.
4. How far the refusal of a cyclic scheme reaches, beyond the hierarchical conditions the shape covers.
5. Whether removing a fact can move a decision to Permitted, and which narrowed law holds.

A change to the compiled query's form is measured on every engine before it is proposed.

### ECC-1b, the corpus format and the runner

The manifest's terms move from the example namespace to a declared corpus vocabulary under `test/conformance/`, `https://www.nebularis.org/neuro-semantic/lattice/test/conformance#`, with a shape that checks the manifest. The case IRIs stay in the example namespace, so no Surface or Behaviour case changes beyond its terms. An input keeps its decision nodes, each with its profile and question, and holds no `elg:decisionValue`, which only the expected file states, so e1 and e2 lose theirs. The runner compares decisions at level 1 and, where an expected decision states `elg:undeterminedReason`, reasons at level 2, and reports the two apart. A case may expect a refusal by naming the law or rule broken and, optionally, the diagnostic, as ECC-Q2 answers. The runner fails on a seeded wrong expectation, which a test shows. Surface's parity reader moves onto the new terms.

### ECC-1m, the links graph built

ECC-Q17, ECC-Q18 and ECC-Q19 are answered (e), (d) and (c). Every hierarchical concept condition reads a graph that holds only the links of its relation whose two ends are members of the scheme version, with no exception list and no threshold. The slice first measures what ECC-1k left out, the form on rdflib and beside today's plain walk and the `NOT IN` list in one harness, and stops if rdflib is wrong or unusably slow on the generated spelling. It then writes the three answers into ADR-A158 as a dated addendum, and builds the graph and its law in Vocabulary, the generated update that writes the graph when a scheme version is published, and the compiled concept condition in `tools/mork_compilers` that reads it, with the plan module and the reference evaluator kept in agreement. Cases e3, e5, e7, e7b, e10a and e10b keep their expected files. A choice the answers do not settle is recorded as a numbered question in the status record with what was taken. Not in scope: a hierarchical set comparison's walk (TD-275), Surface's closure (TD-276), and how the store SPI sends a query (PDD-27).

### ECC-1n, the bound subject's term declared

ECC-Q25 and ECC-Q29 are answered (a), and the maintainer accepted `elg:aboutSubject` on 2026-12-10. The slice declares the property in the Eligibility README beside `elg:subjectRoleOccupancy`, with its shape, and extracts the layer. The 48 generated cases and the runner already use it. Its domain is ECC-Q45, put to the maintainer first. The layer's minor version moves at the merge into `main`.
