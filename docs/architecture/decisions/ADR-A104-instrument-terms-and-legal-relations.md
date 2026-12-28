<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A104: Instrument: terms and legal relations

**Status:** Accepted
**Described in:** [Ontology architecture](../ontology-architecture.md), [Instrument README](../../../ontology/instrument/README.md)
**Date:** 2026-10-01 (proposed), 2026-10-01 (accepted)
**Supersedes:** ADR-A07b. Carries ADR-A96 onto terms
**Related:** ADR-A01 (addendum), ADR-A86, ADR-A87, ADR-A92, ADR-A102, ADR-A103, ADR-A105, ADR-A106, ADR-A112, ADR-A113, ADR-A-C2

## Context

**Premise.** An agreement binds its parties by terms, and the terms create legal relations: a
party must do something for another, must not do it, may do it despite a duty not to, need not
do it, or may by an act change another's position. A relation arises on an event, falls due by
a time, ends, and can be excepted in some cases. Some terms create no relation at all: they define
words or deem facts. Whether a relation applies can depend on where the agreement stands, in a
notice period or a suspension, which changes over time while what was agreed does not.

**Examples.**

1. *Facility agreement.* The borrower must repay each loan on its maturity date, must ensure its
   leverage stays below a ratio while the facility is in force, and must not grant security over
   its assets, except security the agreement permits. An event of default gives the lenders, acting
   by a majority, the power to declare every loan due.
2. *Clinical trial protocol.* An investigator must report a serious adverse event to the sponsor
   within 24 hours of learning of it. Unblinding is prohibited, except where the sponsor waives
   the prohibition for a patient's safety. The sponsor may end a site's participation, and the
   site's duties to report survive the ending.

**The problem.** ADR-A07b gave Instrument the smallest shape Behaviour could target: `ins:Element`, `ins:Provision`, `ins:Obligation` and `ins:Qualifier`, with no modality, deadline, fulfilment, breach, exception, power or time. Neither example can be stated in it. The design that fixes this was tested clause by clause against four instruments, giving 101 scenarios and sixteen laws. This ADR records what is decided.

## Decision

1. **Instrument and term**. `ins:Instrument` is a versioned legal instrument, `ins:expressedIn` exactly one assembled `wrd:Wording` (ADR-A112). `ins:Term` is a provision the parties are bound by. It is not a version: it belongs to an owner and changes only with it (decision 2). `ins:Provision` is retired: a clause is a `wrd:Element`, and what it provides is an `ins:Term`. `ins:Element` is retired with it, since nothing needs a common superclass. A term stated in several elements (another language, a consolidated text) is ADR-A96's many-provision attachment, carried as `ins:alsoExpressedIn` beside the one element that owns it.
2. **Meaning belongs to its text**. Every clause's meaning has two tiers, each with exactly one owner:
   - **Stated meaning** (`ins:Template`) says what the clause says in its own words, naming roles,
     defined words and variables. It is part of exactly one element version
     (`ins:expressedIn`). A library clause's stated meaning is shared by every instrument that
     includes the clause. A bespoke clause's is a template used once.
   - **Bound meaning** says what the clause says for one instrument, naming occupancies and values.
     It is part of exactly one instrument version (`ins:boundIn`), `ins:boundFrom` exactly one
     stated node, or `ins:impliedBy` a source for a term implied by law. It is a derived artefact
     (ADR-A92) of stated meaning, the wording's variable values and the instance's definitions.

   Relations, definitions, deemings, qualifiers and regimes arise under a term and belong to it.
   Only `ins:Instrument` is a version in this layer: the text carries the history. A change of
   meaning is therefore a new element version, reached through an amendment (decision 11), or
   regenerated stated meaning for the same element version, which is a correction and not an
   amendment (law I18). An instrument version binds exactly the stated meaning of the elements its
   wording includes (law I17).
3. **Five legal relations**: `ins:Obligation`, with `ins:ContinuingObligation` and `ins:Prohibition` beneath it, `ins:Permission`, `ins:Exclusion` and `ins:Power`. Each arises under exactly one term and belongs to it (decision 2), and the four top classes are pairwise disjoint. `ins:excepts` links a permission to a prohibition, and an exclusion to an obligation or a power. They map onto Hohfeld's relations and deontic logic with one modal verb per class in controlled English. The [Instrument README](../../../ontology/instrument/README.md) §4.4 sets out the mapping and §4.5 the modal verbs.
4. **Parties**. `ins:obligor` and `ins:obligee`, `ins:holder` and `ins:counterparty`, ranging over role occupancies, participation groups and, on templates only, roles. A party that depends on the case is a contingent occupancy (ADR-A102) with `ins:resolvedBy` an evidence binding. A group holds a joint power under an `ins:ConsentRule`. **Parties are fixed at arising** (law I11). A relation that resolves to a group whose mode of acting the instrument does not state is Undetermined until the graph holds an assertion of that mode.
5. **Content**: `ins:activity` (a concept), `ins:scope` (an Eligibility condition), `ins:maintains`, `ins:fulfilledWhen` (generated from the activity by default, and met by the obligor's act or a delegate's under `pty:Delegation`, replacing ADR-A07b's `ins:fulfilledBy`), and `ins:Qualifier`s that `ins:qualifies` a term or a relation. Qualifiers hold static parameters. Dynamic quantities, a running total against a limit, belong to capacity through a Surface projection capacity defines.
6. **Legal triggers**. `ins:OnExercise` (`ins:ofPower`), `ins:OnBreach` (`ins:ofObligation`), `ins:OnAct` (an activity, `ins:by` a party), `ins:OnCondition` (an Eligibility condition) and `ins:OnExpiry` (`ins:after` a duration, or `ins:computedBy`), each a subclass of `bhv:TriggerDefinition` with its ranges set. A relation `ins:arisesOn` and `ins:endsOn` a legal trigger. `ins:arisesOnBreachOf` and `ins:arisesOnExerciseOf` are short forms. `ins:due` is a range anchored at a named valid time, never evaluation time (law I9).
7. **Regimes**. `ins:Regime ⊑ bhv:StateSpace`, with `skos:altLabel "Dispensation"`, is a state space whose states gate relations. A regime arises under a term and belongs to it, like a relation (decision 2). `ins:RegimeTransition ⊑ bhv:TransitionDefinition` carries value restrictions for single-match selection and immediate activation, so authors never state them, and takes legal triggers only. States stay `bhv:State`s, typed by `ins:stateKind` concepts. `ins:appliesInState` gates a relation on a regime's state. The three kinds are period, switching and threshold. No class names a contract state or a state change, and the T-Box does not use the word "lifecycle".
8. **Structure and state stay apart**. `ins:appliesInState` never enters a design-time comparison (authority envelopes, materiality, overlaps, gaps). A state may be a fixed parameter of a comparison, never a variable within one (law B8, ADR-A106).
9. **Constitutive terms**. `ins:Definition` (`ins:defines`, `ins:means`, optionally scoped) and `ins:Deeming` (`ins:deems`, `ins:when`, `ins:conclusive`, `ins:forPurposeOf`). A deeming is a closure source: the instrument licenses the absence its condition reads (ADR-A105 as revised).
10. **Exceptions carry a burden** (law I7). An exception applies to a case only when its scope is Permitted. An Undetermined exception does not apply, and nothing that would follow from its not applying is derived as a breach: the outcome is Undetermined with `exe:ExceptionNotEstablished`, naming the party that bears the burden.
11. **Change and composition**. `ins:Amendment` from one instrument version to the next, with agreed, operational and effective times, `ins:affectsExisting` (default false, law I14), `ins:byExerciseOf` a power under its consent rule, and `ins:textChanges` to the wording amendments. `ins:incorporates`, `ins:boundUnder` (an instrument created by exercising a power) and `ins:takesEffectWhen`.
12. **Sections**. A section is a wording element of type Section within one instrument. `ins:appliesWithin` and `ins:notWithin` place terms, relations, definitions and qualifiers. A case's section is fixed by the power it was bound under (law I15). Definitions of one word combine by union where their parts overlap, unless one prevails, and every overlap is reported at design time (law I16).
13. **Binding and the template library**. Stated meaning is bound per instance through `ins:ParameterBinding`s to wording variables. Only bound meaning is evaluated (law I13). Binding asserts the explicit `bhv:` type beside every `ins:` type (law B4). The substrate's library lives in `ontology/instrument/templates/`, a new directory carried by this ADR: library wording elements and the stated meaning they own, for periods, switching and threshold regimes, relation patterns, and term and qualifier templates. Domain templates live in their applied layers.
14. **Calculated values**. Every slot that takes a duration or an amount also admits `ins:computedBy`, whose target is defined by the contract amounts work. A value not yet computable evaluates Undetermined with a diagnostic.
15. **Evaluation**. One algorithm per class, over Eligibility's three values, at a stimulus-log position. A condition may read another relation's recorded occasion state when the graph of breach, exercise and state-read edges is acyclic (law I6), which revises ADR-A109.
16. **Laws I1 to I18** are the layer's laws, each with its register. I17 and I18 are decision 2's. The 2026-10-05 addendum revises I5 and the 2026-10-04 addendum restates I13.

    | Law | Statement | Register |
    |---|---|---|
    | I1 | An instrument version is expressed in exactly one assembled wording | SHACL |
    | I2 | A stated term is part of exactly one element version. A bound term is part of exactly one instrument version, and is bound from exactly one stated term or implied by a source | SHACL Core |
    | I3 | A relation arises under exactly one term. It can arise only while its arising condition allows, which may extend beyond the term's in-force period (a discovery period, a run-off). Once arisen, an occasion persists until performed, breached or ended, unless its term's survival says otherwise | OWL and semantic |
    | I4 | All conditions on one relation bind one subject class, the case | SHACL |
    | I5 | An obligation has exactly one due range unless continuing or a prohibition, which have none | SHACL and OWL |
    | I6 | The graph of `arisesOnBreachOf`, `arisesOnExerciseOf` and state reading (§6.2) is acyclic. Multiple values of a trigger are alternatives. A breach or exercise for case c triggers occasions for case c | SHACL |
    | I7 | Breach is derived only as §6.1 states. Undetermined never yields breach. An exception applies only when established, and a breach never rests on an unestablished exception | semantic, mandatory adversarial probe |
    | I8 | A Permission's holder is the excepted prohibition's obligor with the same activity. An Exclusion's holder is the excepted obligation's obligor or the power's counterparty | SHACL |
    | I9 | A due range is anchored at a named valid time, never at evaluation time. Expiry enters as a positioned stimulus (R3) | static and semantic |
    | I10 | A power's exercise takes effect only when its scope is Permitted at the exercise position and its consent rule is met | semantic |
    | I11 | An occasion's parties are resolved at the valid time it arises | semantic |
    | I12 | Nothing is implied between relations. A relation depends on another only through an explicit trigger or state reading (IUA 36.7, "any failure … shall not affect the automatic termination") | design |
    | I13 | Only bound meaning is evaluated. Stated meaning names roles, defined words and variables. Bound meaning names occupancies and values | SHACL |
    | I14 | An amendment does not change bound instruments or arisen occasions unless it says so | semantic |
    | I15 | A case has exactly one section where the instrument is sectioned, fixed by the power it was bound under | SHACL and semantic |
    | I16 | Definitions of one word whose parts or scopes overlap combine by union unless one prevails, and every overlap is reported at design time | SHACL, design-time check |
    | I17 | An instrument version binds exactly the stated meaning of the elements its wording includes: nothing from text it does not include, and every element marked `Expresses` | SHACL-SPARQL |
    | I18 | Meaning changes only with its owner: a new element version (an amendment) or regenerated stated meaning of the same element version (a correction). No term, relation or regime is a version | design, and I2 |

**Versioning.** ADR-A07b's contract (R-B7) carries for `ins:Instrument`: an instrument version is never updated in place, and a material change is a new version superseding the old, made by an `ins:Amendment`. Terms, relations and regimes need no contract of their own, because each belongs to an immutable owner (decision 2). What changed between two instrument versions is computed from their wordings. Where a replaced clause continues an earlier obligation for live occasions, the amendment states it with `prov:wasRevisionOf`.

## Consequences

- Instrument is rewritten in several steps, each a breaking MINOR under ADR-A113 (`0.9.0` to `0.13.0`, after Foundation's keys cascade takes `0.8.0`, ADR-A114). Instrument imports Wording and Behaviour configuration. Once ADR-A106 lands, nothing outside Instrument imports it, so the rewrite cascades only to its own documents.
- Instrument's shapes check ownership in SHACL Core and law I17 in two SHACL-SPARQL shapes, shipped for consumers who do not use the LATTICE runtime.
- Party's README reference to `ins:fulfilledBy` is updated with the rewrite.
- `ins:InstrumentTarget` is declared in Instrument's vocabulary (ADR-A106 removes it from
  Behaviour's).
- Eight neutral examples are authored before the README, under ADR-A-C2 and its 2026-10-01 addendum.
- ADR-A105 and ADR-A109 are revised in NRS. Applied insurance builds on this ADR. Open CBAA migrates.

## Addendum (2026-10-04): a regime is stated once

**Status:** Accepted 2026-10-05, proposed 2026-10-04. The examples are `licence-notice.ttl`, `supply-suspension.ttl`, `facility-cure-period.ttl` and `service-dispute.ttl` in `ontology/instrument/examples/`.

1. **One tier for regimes** (revises decisions 2 and 13). A regime is stated meaning only. It arises under the stated term of the clause that states it, and its states, transitions and triggers are shared by every instrument whose wording includes that clause. Each instrument's progress through it is an occupancy `bhv:forSubject` the instrument's persistent identity, so an amendment that leaves the regime's clause alone leaves the occupancy alone. A value the instance supplies, such as a notice length from a variable, is resolved per instrument at runtime from its assembled wording. A bound term may therefore own no relation: a term whose clause states only a regime binds nothing.
2. **Law I13 restated.** Only bound *relations* are evaluated. Regimes are read as stated, per
   subject. A bound relation names the stated regime's state in `ins:appliesInState`.
3. **Triggers name stated relations.** A regime's `ins:ofPower` and `ins:ofObligation` name the
   stated relation, and match the exercise or breach of any bound relation instantiated from it.
   A per-occasion regime (`bhv:perOccasionOf`) likewise names the stated relation, and covers the
   occasions of every bound relation instantiated from it. A bound relation's own `ins:arisesOn`,
   `ins:arisesOnBreachOf`, `ins:arisesOnExerciseOf`, `ins:endsOn` and `ins:excepts` name bound
   nodes, since it restates its template in full.
4. **Whose state gates a relation**. A gate reads the occupancy of the relation's own instrument identity, or, for a per-occasion regime, of the occasion its arising chain reaches (decision 9 of ADR-A106's addendum). Gates on another subject, one participant's share or another agreement, are held.
5. **Behaviour's terms on a stated regime, with or without a reasoner** (revises decisions 7 and
   13, decided 2026-10-04). Behaviour's engine reads only Behaviour's terms: `bhv:StateSpace`,
   `bhv:TransitionDefinition` with its `bhv:selectionPolicy` and `bhv:activationPolicy`, and
   `bhv:TriggerDefinition` with its `bhv:triggerKind`. Behaviour's structural shapes require each
   policy (minimum one), and Instrument's require each legal trigger's kind, which Behaviour leaves
   optional. Decision 13 had instantiation assert them beside the `ins:`
   types. A regime is stated only (decision 1), so nothing instantiates it, and the `bhv:` terms
   come from one of two places:

   - **Asserted, for data read without a reasoner.** This is the baseline, and every example
     follows it. Each regime node carries its `bhv:` type beside its `ins:` type. Each
     `ins:RegimeTransition` states `bhv:selectionPolicy bhv:SingleMatch` and `bhv:activationPolicy
     bhv:ImmediateActivation`. Each legal trigger states its `bhv:triggerKind`. Law B4's shapes
     require the explicit `bhv:` type, because the engine matches the `rdf:type` triple as
     written, and a node typed only `ins:RegimeTransition` would be invisible to it. They check
     the triple itself (`sh:path rdf:type ; sh:hasValue`): `sh:class` follows the subclass axioms
     in the data graph, and would pass without it.
   - **Entailed, for authors working with a reasoner.** An optional convenience. Each Instrument
     class states its fixed Behaviour terms as axioms, so an author with an OWL 2 RL reasoner (or
     a more expressive one) writes the `ins:` type alone:

     | Class | Axioms (`rdfs:subClassOf`) |
     |---|---|
     | `ins:Regime` | `bhv:StateSpace` |
     | `ins:RegimeTransition` | `bhv:TransitionDefinition`, `owl:hasValue bhv:SingleMatch` on `bhv:selectionPolicy`, `owl:hasValue bhv:ImmediateActivation` on `bhv:activationPolicy` |
     | `ins:OnExercise`, `ins:OnAct` | `bhv:TriggerDefinition`, `owl:hasValue bhv:ExternalStimulus` on `bhv:triggerKind` |
     | `ins:OnBreach`, `ins:OnCondition` | `bhv:TriggerDefinition`, `owl:hasValue bhv:DerivedTrigger` on `bhv:triggerKind` |
     | `ins:OnExpiry` | `bhv:TriggerDefinition`, `owl:hasValue bhv:ScheduledTrigger` on `bhv:triggerKind` |

     The restrictions are `owl:hasValue`, not `owl:allValuesFrom`. An `allValuesFrom` restriction
     only constrains a value already stated, while `hasValue` in a superclass makes a reasoner add
     the value (OWL 2 RL rule cls-hv1). RDFS alone gives the `bhv:` types through `rdfs:subClassOf`
     but not the values, so the convenience needs the OWL 2 RL profile. `ins:ofPower`,
     `ins:ofObligation` and `ins:tolledIn` each have a domain (`ins:OnExercise`, `ins:OnBreach`,
     `ins:OnExpiry`), so a reasoner also derives the trigger's class, and from it the `bhv:` type
     and kind, from the property alone. Each of these properties has only that one subject, which
     meets the domain rule in `.github/copilot-instructions.md`. `ins:condition` and `ins:after`
     have no domain, since terms in time may reuse them.

   **Validate the graph the engine reads.** Without a reasoner, that is the asserted graph. With
   one, it is the closed graph, and B4's shape holds there because the reasoner added the `bhv:`
   types. A library template (decision 13) is written in the asserted form, so it serves both.

   **A wrong stated value.** All three properties are functional, and Behaviour does not declare
   its policy or kind individuals distinct. An author who states `bhv:selectionPolicy
   bhv:AllMatches` on a regime transition, with the axioms above and a reasoner, leads it to infer
   `bhv:AllMatches owl:sameAs bhv:SingleMatch`, after which every transition in the graph has both
   values. Two measures, combined:

   - **Instrument's value shapes**, which list the one permitted value (`sh:in ( bhv:SingleMatch
     )`, and so on for activation and each trigger kind). On the asserted graph they report the
     wrong value at the node that states it, in either mode, and let a value the reasoner will add
     be absent. On the closed graph they report the wrong value at every node the merge reached.
     `sh:hasValue` is not used: it would reject correct data written for a reasoner (the value is
     not yet there), and miss a wrong value after the merge (the right one is also there).
     Presence stays with the minimum counts, Behaviour's for the policies and Instrument's for the
   kinds, on the graph the engine reads.
   - **Distinct individuals in Behaviour** (a follow-up): `owl:AllDifferent` over the selection policies, the activation policies and the trigger kinds, so that a reasoner reports the merge as an inconsistency at the triple that caused it.

6. **Smaller settlements.** `ins:activity` has no domain, so `ins:OnAct` reuses it for the act a trigger fires on. Decision 5's three trigger domains follow the same rule. `ins:arisesOn`, `ins:arisesOnBreachOf`, `ins:arisesOnExerciseOf` and `ins:endsOn` (decision 6) land with the triggers. They take the four triggers other than `ins:OnExpiry`, which counts from entering a state, and a relation has none to enter. A relation's own periods are due ranges. `ins:tolledIn` names the states in which an `ins:OnExpiry` period does not run (ADR-A106 addendum decision 9). `ins:stateKind` takes a concept under `ins-voc:StateKindContract`, with a baseline scheme bound as fallback.

## Addendum (2026-10-05): terms in time

**Status:** Accepted 2026-10-05, proposed the same day. The examples are `trial-reporting.ttl`, `lease-expiry.ttl`, `licence-survival.ttl` and `service-renewal.ttl` in `ontology/instrument/examples/`.

1. **Due ranges** (revises decision 6 and law I5). An obligation has at most one due range (`ins:due`, a `qnt:Range`), and none where its words fix no time. A continuing obligation and a prohibition have none. This layer does not model the reasonable time the law implies where no time is fixed, unless a contract's express words define one. A due range is anchored at a `qnt:ContextValue` (ADR-A115) whose role is a named time, never evaluation time (law I9): the occasion's arising, the instrument's inception or ending, the start or end of a recurrence period, or a date the wording defines and instantiation binds. Its offsets carry units, business days included. `ins:dueTolledIn` names states in which its time does not run, as `ins:tolledIn` does for an expiry.
2. **Recurrences.** `ins:recurrence` gives an obligation one occasion per period of a
   `qnt:Recurrence` anchored at a context value. A continuing obligation's recurrence gives its test
   dates.
3. **Windows.** `ins:window` on a power or a permission is the range in which it may be exercised
   or used. An exercise outside it has no effect (law I10). An offer or option lapses when its
   window closes, with no trigger of its own.
4. **Ending is entering a state** (revises decision 6, `ins:ends`). `ins:ends` on a state of a
   regime names what entering the state ends: the instrument (`ins-voc:TheInstrument`) or stated
   terms, matched to the bound terms instantiated from them. Expiry, termination on notice, for
   breach, on an event, by performance and at a long-stop date are each a transition into an ending
   state on a legal trigger. `ins:OnExpiry` takes `ins:at`, a value such as the Expiry Date, as an
   alternative to `ins:after`.
5. **A sixth legal trigger.** `ins:OnEntry ⊑ bhv:TriggerDefinition`, with `ins:ofState` and the kind
   `bhv:DerivedTrigger` fixed by an `owl:hasValue` restriction (decision 5 of the 2026-10-04
   addendum), fires when the subject enters a state. A relation may arise on it, and another regime
   may react to it.
6. **What ending does.** On entering an ending state, no new occasion arises under an ended term,
   arisen occasions persist (accrued rights and liabilities, law I3), pending occasions end, and
   relations arising on an `ins:OnEntry` of the state arise.
7. **Survival.** `ins:survives` on a stated term names an `ins:Survival`, with an optional `ins:survivalPeriod` from the ending and an optional `ins:survivesUntil` condition. With neither, the term survives without limit. It is read for each instrument through the bound term's `ins:boundFrom`. A term whose relations arise on entering an ending state survives for that purpose without saying so, since requiring express wording would not work in practice.
8. **Deferred.** `ins:computedBy` (decision 14) waits for contract amounts. Rescission ab initio, frustration, termination by agreement, and a party's or a section's ending are outside this addendum. Business day conventions and times of day are a held design question.

## Addendum (2026-10-06): what terms are, and who they bind

**Status:** Accepted 2026-10-06, proposed the same day. Restates decisions 4 and 12, details decision 9, and revises the 2026-10-05 addendum's decision 4. The examples are `framework-lots.ttl`, `service-towers.ttl`, `facility-definitions.ttl`, `trial-definitions.ttl` and `supply-classification.ttl` in `ontology/instrument/examples/`.

1. **What an instance stores**. An instance stores only what differs from its form: identity and keys, parties, the values it gives the wording's variables, the elements its wording includes, `ins:boundUnder`, and records filling a contingent party. Stated meaning is content-addressed with its element version, so a wording matched on its hash is never restated, and it is context-free: a stated term never names another element's version, and scopes and endings name a section's persistent identity, resolved within the assembled wording. Bound meaning is a derived artefact (ADR-A92), generated on demand, cached as need dictates, and kept in its own subgraph where processing allows. Only bound meaning is evaluated (law I13).
2. **Generation shares**. Binding resolves every word in each section, and sections whose words resolve alike share one bound term, recorded with `ins:boundWithin`. Generated nodes have deterministic identities. Sharing across instruments is later work, under its own ADR.
3. **Sections** (restating decision 12). A sectioning term (`ins:Sectioning`, `ins:section`) declares the sections and places within each the terms it contains. Without one, the instrument is one section, the whole, and an element a term's words scope to is a section by being named. Sections nest. `ins:appliesWithin` values are alternatives, `ins:notWithin` excludes what lies at or below it, and a term with no scope governs the whole.
4. **Cases** (law I15). `ins:boundUnder`, brought forward from decision 11, names the bound power whose exercise created an instrument, and that instrument falls in the one section the power is bound within. Any other case is not placed: each section's bound relations evaluate it in their own right.
5. **Cross-section terms and ending** (revising the 2026-10-05 addendum's decision 4). A qualifier spanning sections is bound once and qualifies each section's bound relations. A cross-section term whose words vary by section is split and reported while drafting. `ins:ends` may name a section, and entering the state ends, for that section's cases, every term bound within it.
6. **Constitutive terms** (detailing decision 9). An `ins:Definition` defines exactly one word, the node stated meaning names in its place (a role, or a concept for a condition or concept word), and means at least one thing. Stated meaning names words and bound meaning names meanings: a condition slot on stated meaning may take a defined word, which binding replaces. `ins:actingRule` states how several parties act together. Overlapping definitions combine at binding, per section (law I16), as the [Instrument README](../../../ontology/instrument/README.md) §16.7 sets out, and `ins:prevailsOver` between definitions removes an overlap. An `ins:Deeming` deems one condition, on at most one footing, conclusively or not, for named purposes or all. `ins:classification` is read, never evaluated, under a scheme bound to `ins-voc:TermClassificationContract`.
7. **Who terms bind** (restating decision 4). Bound relations always name their parties. A party that depends on the case is a contingent occupancy with at most one `ins:resolvedBy`, an `ins:PartyResolution` (`ins:resolvesFrom`, `ins:resolutionStep`, `ins:resolutionFilter`), and is otherwise filled by a record of each occasion. A group's duty is decided by its composition rule. A group's power, and a group with no rule, are Undetermined until consent rules are built.
8. **Party is domain-neutral**. Party states a member's outward and inward shares (`pty:outwardShare`, `pty:inwardShare`), and two composition rules, `pty:EachForOwnShare` and `pty:EachForWhole`, replacing `pty:share`, `pty:SeveralOnly` and `pty:JointAndSeveral`. What a share means is the instrument's or the applied layer's. Caps are qualifiers.
9. **Deferred.** Evaluation of all of the above. Date and amount words, and the values parameter bindings carry. Consent rules. The closure declaration, rebuttal and supersession of deemings (ADR-A105). Precedence between terms. Sharing across instruments. A shared path type in Foundation. Portions of one order.

## Addendum (2026-10-06): values in stated meaning

**Status:** Proposed 2026-10-06. Restates decision 13. The examples are `facility-parameters.ttl`, `framework-lots.ttl` and `services-schedule.ttl` in `ontology/instrument/examples/`.

1. **A placeholder takes its value from a variable** (restates decision 13). Where stated meaning needs a value an instance supplies, it holds a placeholder of the slot's own kind, a quantity, a concept or a role, with `ins:valueFrom` naming the variable's persistent identity. There is no `ins:ParameterBinding` node and no vocabulary of parameter kinds. A placeholder may sit anywhere stated meaning reaches, inside an Eligibility condition or a Quantification range included, so scope parameters need nothing more. A placeholder may carry a default value.
2. **Resolution across the tiers.** A library element's stated meaning names the variable's
   identity. A template resolves it to the variable version it declares, so a clause reused under
   another schedule keeps its stated meaning. An instance resolves it to the value its assembled
   wording records for a version of that identity, following `wrd:populatedFrom`, with one value per
   entry for a table field's variable. Variables are declarations, never included (law W5).
3. **Schedules**. A party word's stated definition means a placeholder role taking its value from a variable, whose value is an occupancy or a group.
4. **Value words**. An amount word's definition means a placeholder quantity, and a placeholder may take its value from an amount word as from a variable. A chain of words and variables must not loop: a cycle, found on the form and by the instantiator over every hop, per section and through `wrd:populatedFrom`, is a violation whose report names each hop. A concept word may stand in an Eligibility concept slot, where shapes check that it is not also a concept of the condition's scheme and that its meaning suits the slot. Entered values only: computed amounts, bases and `ins:computedBy` wait for contract amounts. Date words, and how context roles from several sources are bound, wait for formal methods work.
5. **Which text is expected to mean something**. By convention, a leaf of text, a `wrd:Text` with no children, is expected to have stated meaning, and containers, variables, references, fields and entries are not. `ins:encodingStatus ins-voc:NoMeaning` marks a leaf reviewed as binding nobody. An expected leaf with neither stated meaning nor the mark is not yet assessed, and is reported as a warning. Whether an element expresses meaning is read, never asserted.
6. **Generation**. A reference instantiator generates one instrument's bound meaning from its form and instance: words and variables resolved per section, the path from a slot down to a placeholder generated anew, sharing where words and values resolve alike, deterministic identities. It reports unresolved words, variables with no value, and overlaps. Sharing across instruments, the cache and the subgraph are later work. Called the reference binder until 2026-10-08, renamed because "binder" is a market word.
7. **Checks** (law I17). A bound node names values, never variables or words. Nothing bound comes from text the wording does not include, and every included leaf of text has stated meaning bound in the instrument or is marked. Overlapping definitions and unresolved words are checked on the form as well as on generated meaning.
8. **Deferred.** Date words, and how context roles from several sources are bound. Computed amounts, rates in qualifiers and bases (contract amounts). Wording's text references by identity. Evaluation.

## Addendum (2026-10-08): amendments, assents and taking effect

**Status:** Proposed 2026-10-08. Revises decision 11.

1. **An amendment** (`ins:Amendment ⊑ prov:Activity`) names the version it amends (`ins:amends ⊑ prov:used`), the version it produces (`ins:resultsIn ⊑ prov:generated`), and where it is stated (`ins:statedIn`, the amending document or a part of it). Its text changes are the Wording amendments expressed there. Its effective time is its `fnd:hasTemporalScope`, and when it was recorded is its `fnd:hasEvidence`. The separate properties first designed, `ins:agreedOn`, `ins:operationalFrom`, `ins:effectiveFrom` and `ins:textChanges`, are not built. When systems may act on a change ahead of its legal effect is an application's concern.
2. **Assents** (`ins:Assent`) are Instrument facts. Each records one party's assent to one instrument version, with its valid time and its evidence. An amendment by agreement is agreed when every party to the amended version has assented, and its agreed time is the valid time of the last assent. Nothing asserts it. Behaviour's runtime records are not read, since Instrument imports only Behaviour's configuration and how an application gathers consent is its own design. Consent rules for powers held by groups read the same facts.
3. **The facts arrive in any order.** An amendment exists from its proposal, and may be recorded
   before it is agreed and take effect before both. A version's governance state concerns its
   text's review, not its legal effect. `fnd:supersededBy` from one version to the next is asserted
   once the amendment is agreed.
4. **One agreed chain.** A version has at most one agreed amendment. An amendment taking effect before the amendment that made the version it amends is reported, and the version for the overtaken window is derived when needed rather than authored. Deriving it is later work, which revisits this rule.
5. **Taking effect**. A regime stated by a clause holds an instrument whose effect waits on its parties' signatures or on conditions. `ins:begins`, the counterpart of `ins:ends`, names what entering a state brings into effect. Before that, nothing arises under it. The legal trigger `ins:OnAcceptance` fires when every named party (`ins:by`), or every `ins:party`, has assented to the version.
6. **A party leaving and ending by agreement are amendments**. The leaving party's occasions already arisen keep their parties (law I11). Ending by agreement adds an ending at the agreed date, so every ending stays a regime's (the 2026-10-05 addendum, item 4).
7. **Deferred.** Consent rules, materiality and per-amendment regimes. Incorporation. A subscription placement, each insurer bound from its own assent. Assents with a share or a condition.

## Addendum (2026-10-09): the legal acts tier

**Status:** Accepted 2026-10-10, proposed 2026-10-09. Revises the 2026-10-08 addendum, items 2 and 7.

1. **What the parties did is an Instrument fact, in its own document.** `spec/instrument-acts.ttl`
   (ADR-A120) imports Instrument's main document and holds `ins:LegalAct ⊑ prov:Activity,
   fnd:TemporallyScoped, fnd:Evidenced`: the declarations `ins:Assent` (moved from the main
   document), `ins:Consent`, `ins:Objection` and `ins:Withdrawal` (`ins:withdraws`), `ins:Exercise`
   (`ins:exercises` a bound power) and `ins:Proposal` (`ins:proposedBy`, `ins:proposes`). Every act
   names who did it (`ins:actBy`, with `ins:assentBy` and `ins:proposedBy` as sub-properties), and
   may name its case (`ins:forCase`) and the acts it relies on (`ins:pursuantTo`, possibly under
   another instrument). A consent or an objection is directed at one proposal (`ins:directedAt`). A
   consumer that only states meaning never imports an act. In LATTICE only examples and tests read
   the acts document.
2. **A proposal is an act that proposes a matter**. Its valid time is when it was made. An amendment it proposes is unchanged, and keeps its effective time.
3. **Effect is evaluated.** An exercise records only that it was done. `ins:OnExercise` fires on an
   exercise the evaluator finds effective (law I10), so its kind is `bhv:DerivedTrigger`, and
   Behaviour's stimulus for it is `prov:wasDerivedFrom` the exercise. The shapes check the facts an
   effect needs that can be checked without evaluation: an exercise by the power's holder, where the
   holder is a role occupancy, and an act relied on done no later than the act relying on it.
4. **Withdrawal has no substrate default**. The agreement rule and `ins:OnAcceptance` read assents and are unchanged.
5. **Implied terms** may be implied by a judgment as well as by statute, custom or course of dealing.
6. **Juristic acts only**. Acts of performance stay performance facts.
7. **Deferred.** No approval yields Undetermined rather than Denied until closures (ADR-A105). Who may act for a power held by a group, and whether consents qualify, are later work. Whether a withdrawal counts is the instrument's rule or a deployment's profile. The import guard does not tell Behaviour's runtime document from its configuration, so a per-document test checks that the acts document imports no runtime.

## Addendum (2026-10-10): where ADR-A105 and ADR-A109 are revised

**Status:** Accepted 2026-10-10. Updates the Consequences line "ADR-A105 and ADR-A109 are revised in
NRS". ADR-A105 (closure declarations) is drafted in this unit, in slice HQ-6a, which takes over NRS
slice N5. ADR-A109 is revised with NRS slice N2, which also moves to this unit (NRS NQ-2).

## Provenance

**Unit:** [`computable-contract-substrate`](../../developer/plans/computable-contract-substrate.md) (plan), slice C1, decisions CC-D5, CC-D8, CC-D10, CC-D11 and CC-D12. It delivers slice N4 of the [`normative-rule-substrate`](../../developer/plans/normative-rule-substrate.md) plan. Accepted at Gate A.

The design is the [computable contract substrate sketch](../../developer/sketches/computable-contract-substrate.md) §5 to §7, which this ADR records the decisions of and points to. The sections by decision are 1 §5.1, 2 §5.9, 3 §5.2 and §8, 4 §5.3, 5 §5.4 and §7.8, 6 §5.5 and §7.3, 7 §6.3 and §7.4, 8 §6.3, 9 §5.6, 10 §5.7, 11 §5.8, 12 §5.10, 13 §5.9 and §5.11, 14 §7.9, 15 §6.1 and §6.2, and 16 §5.12. The laws table under decision 16 is §5.12, and the §6.1, §6.2 and R3 it names are the sketch's. The versioning paragraph is §5.8, the shapes §5.9, the neutral examples §9 and Open CBAA's migration §7 of the plan.

Related, and not yet accepted, is ADR-A109. Decision 15 revises it in slice N2 of the normative rule substrate. Applied insurance builds on this ADR in its Phase 5 (ADR-A101). Instrument's rewrite is the plan's slices C6 to C9 and C8a, and Party's README changes in C6.

The 2026-10-04 addendum is slice C7a, questions C7a-Q1 to C7a-Q5, with its reasoning and an example use-case in the sketch §7.4.1. Its held gates are HQ-2 and its Behaviour follow-up is FU-C7a-a.

The 2026-10-05 addendum is slice C7b, questions C7b-Q1 to C7b-Q7 and TQ1 to TQ7, and summarises the [terms in time sketch](../../developer/sketches/terms-in-time.md). Business day conventions are held question HQ-3.

The first 2026-10-06 addendum is slice C7c. It records C7c-Q1 to C7c-Q9 as revised after the examples phase, as decisions D1 to D22 of the plan's C7c section, which states each in full. Its items follow D1 to D5, D6 to D9, D10 and D11, D12 to D15, D16 to D18 and D19 in order, and D13 sets out how overlapping definitions combine. Deferred work is slices C8, C9, C12, C13 and C16b, slice N10 of the normative rule substrate, and held questions HQ-5 to HQ-7.

The second 2026-10-06 addendum is slice C8, questions C8-Q1 to C8-Q6 (C8-Q3 in part) and C7c-Q7, each stated with its consequences in the plan's C8 section. Its deferred work is the formal-methods epic's track C2, held question HQ-4 and slices C8b, C12, C13 and C16b. The instantiator was renamed under C9-Q10.

The 2026-10-08 addendum is slice C9a, questions C9-Q2, C9-Q5, C9-Q6 and C9a-Q1, with options and consequences in the plan under C9 in detail. The terms it does not build were the sketch's. Its deferred work is slices C9b, C9c and C16b and held question HQ-7.

The 2026-10-09 addendum is slice CCS-9b.1, questions C9b1-Q1 and C9b1-Q2 (answer (a) for each), with its reasoning in the [consent sketch](../../developer/sketches/consent-and-group-powers.md) §2.1, §2.6, §3 and §4.3 and its decisions 4 and 7. Its deferred work is slice CCS-9b.4, held question HQ-6 and technical debt TD-32.
