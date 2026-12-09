<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A158: an Eligibility conformance corpus run as data, with laws in Foundation, reasons in Eligibility and a resolution context in Vocabulary

**Status:** Proposed, 2026-12-05
**Date:** 2026-12-05
**Related:** [ADR-A15](ADR-A15-realisation-strategy-neutrality.md) (Eligibility's semantics hold whatever realises them), [ADR-A85](ADR-A85-vocabulary-scoped-temporal-binding-resolution.md) (how a scheme is resolved), [ADR-A28](ADR-A28-parity-and-conformance-release-gate.md) (parity and the conformance release gate), [ADR-A126](ADR-A126-literate-specification-layout-and-grammar.md) (literate layers)
**Unit:** [`eligibility-conformance`](../../developer/plans/eligibility-conformance.md), slices ECC-1a to ECC-1d

## Context

An implementation of Eligibility with no Python, for example one in .NET, can be held to LATTICE's meaning only by cases it loads and runs as data. The corpus under `test/conformance/` held four Eligibility cases and eight decisions, with its breadth in Python tests. Its manifest's terms were in an example namespace no ontology declared, two of its inputs held the decision they were meant to produce, and nothing said why a decision was Undetermined or which law a case tested.

Three facts of the layers constrain the answer. Quantification, Eligibility and Surface each declare a law class, a register class, a `lawRegister` property and the register individuals, and Quantification and Surface each a discharge record, so the substrate holds three copies of one idea. MORK's executable vocabulary holds ten diagnostics, nine of which state meaning an Eligibility law already words, and MORK imports Eligibility, so Eligibility cannot name them. The resolution time and scopes of ADR-A85 are arguments in code, and the configuration studio states them in its own namespace.

## Decision

1. **Foundation declares the law class.** `fnd:Law`, `fnd:LawRegister`, `fnd:lawRegister`, the registers `fnd:SemanticLaw`, `fnd:StaticConstraint` and `fnd:RuntimeConformance`, `fnd:LawDischarge` and `fnd:dischargesLaw` are Foundation's. Each layer's laws keep their IRIs, for example `elg:L9`, and are typed by Foundation's class. Quantification's, Eligibility's and Surface's own classes, properties and registers are deprecated. A layer keeps what is its own as subclasses and properties of Foundation's, for example Quantification's three discharge subclasses and `srf:LawDischarge`, a discharge of a Surface law for one generated surface, with the properties that name what a discharge was made for.
2. **A reason for Undetermined is Eligibility's.** `elg:UndeterminedReason` is a closed scheme of the reasons that are meaning, and `elg:undeterminedReason` relates an `elg:EligibilityDecision` to one. Quantification's `qnt:NoBoundInUnit` is also typed a reason, so it has one record. MORK states `elg:UndeterminedReason rdfs:subClassOf exe:Diagnostic`, deprecates its own nine diagnostics that state meaning, and keeps `exe:RefusedOperation`, which is about compiling. A compiled artefact gives the `elg:` reasons. No shape requires a reason, since a reading may give none.
3. **The resolution context is Vocabulary's.** `voc:resolutionTime` and `voc:resolutionScope` state the instant and the active scopes at which ADR-A85 resolves a scheme. Vocabulary gives them no domain, since Eligibility, which defines the question, imports Vocabulary, and an Eligibility shape types them on a question. ADR-A85's rules, such as the binding conflict and the cyclic scheme, become Vocabulary's laws.
4. **The corpus has a declared vocabulary.** Its terms are under `https://www.nebularis.org/neuro-semantic/lattice/test/conformance#`, prefix `ecc:`, in `test/conformance/vocabulary.ttl`, and a shape in `test/conformance/shapes.ttl` checks the manifest before any case runs. It is not an ontology module and has no version of its own. A consumer reads it at a release tag, which names both the semantics and the cases that test them.
5. **An input never holds what its expected file states.** An input holds the declarations, the questions and the decision nodes, each with its profile and question, and no decision value or reason.
6. **Decisions and reasons are compared at two levels.** Level 1 compares the decision value of every decision. Level 2 compares the reason of every Undetermined decision whose expected file states one. A case states both, an implementation declares the level it conforms at, and a runner reports the two apart, counting a reason the reading does not give as not compared.
7. **A refusal names the law or rule the input breaks.** A case that expects a refusal names the law with `ecc:expectsRefusal` and may name the diagnostic the refusal gives with `ecc:expectsDiagnostic`. A refusal conforms whenever it happens before a decision is recorded, at compile, at load or at evaluation. What one realisation cannot compile breaks no law and is never an expected refusal.
8. **Every case names the semantic laws its expected outcomes rest on.** It names them with `ecc:tests`, and only a refusal case names a static constraint, the one it breaks. The corpus check fails where a semantic law has no case, and where a case that expects decisions names no semantic law. Meaning the layer states only in prose gains a semantic law before a case tests it.
9. **A hierarchical walk stays among the scheme's members, in every reading.** L9 says so. The compiled query keeps its property path and excludes the exceptions, the candidates that reach a condition's concept, or that an excluded concept reaches, only through a concept outside the scheme. The plan lists them for each concept when it resolves the scheme, and the query tests them as an `IN` list beside that concept's walk, so a vocabulary whose links stay among its members compiles to today's query. The plan warns where a stray link makes many exceptions, and refuses or warns on a cycle through a non-member wherever an engine is found to walk one wrongly. The form is measured on every conformance engine first.
10. **A condition with no required concept is constrained by a scheme contract.** Without one it has no members to include, so a shape refuses it at authoring, and every reading refuses it.
11. **An Undetermined decision gives one reason, by a stated order.** The resolution of the scheme comes before the candidates, since a candidate cannot be judged against a scheme that did not resolve. The layer states the order beside its decision table.
12. **A cyclic scheme is refused only for a condition that walks its relation.** L9 gives a cycle no truth condition under hierarchical match, and membership does not depend on the relation, so an exact condition decides on a cyclic scheme as on any other. Every reading refuses the hierarchical condition and none refuses the exact one.
13. **Two laws state what removing a fact cannot do.** Removing the fact that offers the one candidate or places it in the scheme never moves a decision to Permitted, negated or not, since the decision becomes Undetermined. Under a condition that is not negated, neither does removing a link on no route between the candidate and an excluded concept, in either direction. The layer says first that a decision is not monotone under removal in general.

## Consequences

- One law class serves every layer, and a layer that gains laws, Vocabulary first, declares individuals and no classes. `tools/check_formal_freshness.py` reads Foundation's class. The substrate's version moves at the merge into `main`, and Surface's and MORK's move with it.
- A consumer reads a reason from the layer that defines the decision, never from the compiler's vocabulary. The compiled SPARQL's diagnostics change IRI for nine reasons, and the studio's fixtures follow.
- A runner may conform on decisions before it gives reasons. The reference evaluator gives reasons too, so level 2 compares two readings, the compiled SPARQL and the reference evaluator, for the conditions the reference evaluator reads.
- The corpus vocabulary is a contract a consumer depends on, so a change to it is a change of the corpus, released with the tag that carries it.
- Adding a law states meaning the layer already has. It changes no outcome.

## Alternatives considered

- **A law class in each layer**, as today. Three copies drift, and Vocabulary would add a fourth.
- **Naming ADR-A85's rules by corpus individuals citing the decision record.** The decision records and the corpus would be kept in step by hand.
- **Reasons in MORK.** An implementation that interprets and never compiles would depend on the compiler's vocabulary for meaning.
- **A closed scheme of refusal reasons.** It would make one compiler's limits part of the contract, or restate the law register.
- **The studio's resolution terms.** A substrate corpus would depend on an application's namespace.
