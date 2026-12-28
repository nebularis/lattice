<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A112: Wording layer

**Status:** Accepted
**Described in:** [Ontology architecture](../ontology-architecture.md), [Wording README](../../../ontology/wording/README.md)
**Date:** 2026-10-01 (proposed), 2026-10-01 (accepted)
**Related:** ADR-A01 (amended by the addendum there), ADR-A07b, ADR-A86, ADR-A104, ADR-A106,
ADR-A113, ADR-A-C2

## Context

**Premise.** A contract's text has a structure of its own, independent of what it means in law.
Parts nest and are ordered. Text embeds values supplied per instance. Tables fix their rows in a
standard form and take their columns from the instance. A library form offers variants and
conditional clauses, and an instance is assembled from it. Later documents change the text by
inserting, deleting or replacing parts. None of this says who owes what to whom.

**Examples.**

1. *Facility agreement.* Clause 4.1 reads "The Borrower shall pay interest at {margin} per
   annum". The margin is supplied when the facility is signed. A later amendment letter
   substitutes clause 4.1. The clause is the same clause in every facility drawn from the form,
   and its number changes if a clause is inserted before it.
2. *Clinical trial protocol.* The protocol's schedule of assessments is a table whose rows (visits)
   are fixed by the sponsor's template and whose columns (study arms) are set per trial. An
   optional pharmacokinetic sub-study section is included only when the trial has one.

**The problem.** Instrument holds no wording. Its `ins:Provision` (ADR-A07b) is a node with no text, structure or variables, so the examples above cannot be stated, and a term's meaning cannot be traced to the words that state it. The one consumer that needed wording, Open CBAA, built its own model (`wim:`), nothing in which is specific to its domain. The design was tested against four instruments.

## Decision

1. **A Wording layer**, namespace prefix `wrd:`, holds what a contract's documents say and how they are built. "Computable contract" names the composition of Wording, Instrument and Behaviour. 
2. **The layer order.** Wording sits above Eligibility and below Instrument. Behaviour moves below
   Instrument (ADR-A106 splits it into configuration and runtime documents). The order replaces
   the diagram of ADR-A01, whose addendum restates it:

   | Layer | Imports |
   |---|---|
   | Wording | Foundation, Vocabulary, Quantification, Eligibility |
   | Behaviour | Foundation, Vocabulary, Quantification, Party, Eligibility. No longer Instrument |
   | Instrument | Foundation, Vocabulary, Quantification, Party, Eligibility, Wording, Behaviour configuration |

   ADR-A01's rule stands: no layer imports, or names a term of, a layer above it.
3. **Contents.** The [Wording README](../../../ontology/wording/README.md) holds the design, and its §7.3 the laws W1 to W7, which are the layer's laws. In summary, the layer holds:

   - wordings and versioned elements in a tree, ordered by rank key, numbered by a derived object id
   - content classes: text as ordered text parts (literal, variable reference, object reference), table, variable, reference, metadata
   - variables, embedded and governing, with value contracts, spaces and admissible values
   - tables: fields in the wording, entries at the instance or in the wording, in either orientation, long lists as multi-valued variables (amended 2026-10-02)
   - assembly: inclusion modes, variation slots, inclusion conditions over governing variables
   - the assembled wording of an instance, with its variable values
   - textual amendments
4. **What Wording does not hold.** Legal meaning (Instrument, ADR-A104). The London market's typing schemes (an applied profile under `applied/insurance/wording/`). Identifiers (Foundation).

**Rejected.** A layer named Contract, which would claim the whole while holding only its text. Wording inside Instrument, which would merge the two strata Open CBAA's design principle DP3 keeps apart.

## Consequences

- `ontology/wording/` is created, under this ADR, at `0.1.0`. Nothing imports it until the Instrument rewrite, so its first releases cascade nowhere.
- The import-closure check ADR-A01 promised is built by later work.
- The root README, `ontology/README.md`, `ontology-architecture.md` and the solution design specification are updated when the layer lands and when that work is complete.
- Open CBAA's `wim:` migrates to this layer.

## Addendum (2026-10-06): references by identity

**Status:** Proposed 2026-10-06. The examples are `reused-clause.ttl`, `facility-agreement.ttl`, `facility-form.ttl` and `trial-protocol.ttl` in `ontology/wording/examples/`, and Instrument's `facility-parameters.ttl`, `framework-lots.ttl` and `services-schedule.ttl`.

1. **A reference names what it refers to, never which version**. `wrd:refersToObject`, `wrd:refersToVariable` and `wrd:linksTo` name a persistent identity: an element's, a variable's, a wording's, or a document's outside the wording. A revised definition or a redeclared variable therefore leaves every clause mentioning it at the same version, with the same hash and the same stated meaning.
2. **The wording fixes the version.** Inside the wording, the version is the one the wording holds:
   in a form, the version it comprises. In an assembled wording, the version it includes, or for a
   variable the version an included element declares (law W5).
3. **Outside documents have editions.** An external document or a document object has a persistent identity and an edition for each text in force, each a version under Foundation's versioning. A wording relies on an outside document either at one edition (`wrd:reliesOnEdition`, static: "as in force on 1 January 2027") or as amended (`wrd:reliesAsAmended`, ambulatory: "as amended from time to time"). An ambulatory reliance names no edition. The edition in force when a case is evaluated is a value the evaluation context supplies, which evaluation resolves. An attachment is part of what the parties agreed, and is relied on at one edition.
4. **Resolution is derived, and checked**. Law W8: within a form and within an assembled wording, every reference to something inside the wording finds exactly one version, and every reference to an outside document finds exactly one reliance, in the wording holding the clause or the form it was assembled from. No resolution is stored per instance. A resolution record remains available should a resolution policy appear that the graph does not determine.
5. **Display text**. `wrd:displayText` on a referring text part holds the words shown, as the drafter wrote them: an inflected form ("Lessee's") or a variable's printed name.
6. **Code**. W8 is a shape. Instrument's reference instantiator finds a variable's version from its identity at both tiers. No renderer exists yet: the assembly interface's `render` will resolve references the same way. Called the reference binder until 2026-10-08, renamed because "binder" is a market word.
7. **Breaking at major version zero** (ADR-A113). Wording 0.6.0 → 0.7.0, and Instrument re-pinned.
8. **Deferred.** One element version in two different forms needs transclusion, since law W1 places an element version in versions of one wording only. Resolving an ambulatory reliance at evaluation time.

## Provenance

**Unit:** [`computable-contract-substrate`](../../developer/plans/computable-contract-substrate.md) (plan), slice C0, decisions CC-D1, CC-D2, CC-D6 and CC-D8. Accepted at Gate A.

The design and its tests against four instruments are in the [computable contract substrate sketch](../../developer/sketches/computable-contract-substrate.md) §1 and §4, and the names are argued in its §1.1. Decision 3's parts are its sections §4.1 (wordings, elements, content classes), §4.2 (variables), §4.3 (tables, CC-D6), §4.4 (assembly), §4.5 (assembled wording), §4.6 (amendments) and §4.7 (laws). The rejected alternatives are §1.1 and §3.1. The insurance profile is decision CC-D3 and identifiers are slice F1. The plan's slices C3, C6, C10a and C16 deliver the consequences, and Open CBAA's migration is its §7.

The 2026-10-06 addendum is slice C8b, questions C8b-Q1 to C8b-Q4, with the problem and each option's consequences in the plan's C8b section. It takes over IMA-3.3 and the identity half of IMA-D8. The resolution record is H5 of the assembly interface sketch, the renderer is IMA-4.1, transclusion is IMA-3.1, evaluation is slices C12 and C13, and the instantiator was renamed under C9-Q10.
