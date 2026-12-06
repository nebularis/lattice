<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# How the layers work together

**What this is.** The record of how LATTICE's layers work together at design time and at runtime. Each layer's README says what the layer is, and the [repository catalogue](../../repository-catalogue.md) says what it imports. This record says which layer's documents are written when, what is authored and what is derived, by which mechanism one kind of document becomes another, and who reads whose records when an event is evaluated.

**Status:** a living record, begun 2026-12-06. It describes what is decided. Where a decided interaction is not yet in a released document or a tool, section 8 says so, and the sections before it mark the same with "decided, not built". It restates no layer's terms, and each section links the README or the decision that defines what it names.

**Keeping it current.** A change that alters how two layers work together updates this record in the same change. That covers an import, a term one layer writes and another reads, a derivation, and where a setting lives.

## 1. The strata

A LATTICE deployment holds six kinds of statement. Each is written at a different moment, by a different hand, and a later one never alters an earlier one.

```mermaid
flowchart TB
    W["Wording<br/>forms, clauses, variables, an assembled wording and its values"]
    S["Stated meaning<br/>what a clause means, with roles, defined words and placeholders"]
    B["Bound meaning<br/>the same meaning for one instrument version, with its parties and values"]
    C["Configuration<br/>state spaces, account definitions, conditions, profiles"]
    R["Runtime records<br/>stimuli, executions, occupancies, postings, decisions"]
    X["Restatements<br/>surfaces, compiled queries and shapes, generated write paths"]
    W -- "an author writes the meaning beside the clause" --> S
    S -- "instantiation" --> B
    B -. "derivation, decided, not built" .-> C
    C -- "an evaluator reads it and writes" --> R
    C -- "compilation" --> X
    R -- "projection" --> X
```

| Stratum | Held in | Authored or derived | Changes when |
|---|---|---|---|
| Wording | [Wording](../../ontology/wording/README.md) | authored. An assembled wording and its values are recorded for each instance | a new version of a form or a clause is written |
| Stated meaning | [Instrument](../../ontology/instrument/README.md), owned by one version of a wording element | authored with the clause, once | the clause's version changes |
| Bound meaning | Instrument, owned by one instrument version | derived by instantiation, a derived artefact with its derivation run ([ADR-A92](decisions/ADR-A92-derived-artefact-contract-and-prov-o-alignment.md)) | it is generated again, never edited |
| Configuration | the configuration document of [Behaviour](../../ontology/behaviour/README.md) and of [Ledger](../../ontology/ledger/README.md), [Eligibility](../../ontology/eligibility/README.md)'s conditions and profiles, [Vocabulary](../../ontology/vocabulary/README.md)'s contracts and bindings, and the profiles of [Surface](../../ontology/surface/README.md) and [Persistence](../../ontology/persistence/README.md) | authored, or derived where a derivation exists (section 4) | a new version is published |
| Runtime records | the runtime document of Behaviour and of Ledger, Eligibility's questions and decisions, Instrument's acts document | written by an application for a fact, and by the evaluator for a conclusion | never. A record is appended |
| Restatements | Surface's generated symbols, the artefacts [MORK](../../ontology/mork/README.md)'s compilers write, Persistence's compiled profiles | generated | their source or their profile changes |

Three rules hold across the strata.

- **Layers state, code executes.** Every stratum is data, Behaviour's runtime document included. An evaluator counts, sums and decides, and a layer checks what was recorded against its laws.
- **A judgement is evaluated from facts and never authored.** Whether a condition was met, an act took effect or a limit is exhausted is a record the evaluator writes. The fact it was concluded from is a record an application writes.
- **A regime has one tier.** A relation is stated once and bound for each instrument. A regime is stated once and never bound, and each instrument's progress through it is runtime state ([ADR-A104](decisions/ADR-A104-instrument-terms-and-legal-relations.md), [ADR-A106](decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md)).

## 2. Two documents a layer

Behaviour and Ledger each publish two specification documents in one namespace, under one version.

| Layer | Configuration document | Runtime document |
|---|---|---|
| Behaviour | state spaces, states, transition, trigger, guard and effect definitions, and policies | stimuli, transition executions, effect applications, state occupancies, occasions and records of findings |
| Ledger | account definitions, their tree, owner kinds, merge policies, recurrences and keys | accounts, passes, postings, balance records, merge records with their grants, and checkpoints |

- **Who imports which.** A model that only declares behaviour imports the configuration document and never meets a runtime record. Instrument imports Behaviour's configuration document alone. A runtime evaluator imports both.
- **What a design-time check reads.** Only the configuration document. Ledger's shapes over records are in a file of their own, which no design-time check loads. A configuration can therefore be validated, versioned and reviewed before any record exists.
- **Where a cost setting belongs.** A setting that tunes cost and changes no meaning is not part of a contract's configuration. It belongs in a profile the deployment owns, or it is derived. Ledger's closing recurrence, which sets how often a checkpoint is written, is such a setting. It is on the account definition in the released document and is decided to move to a ledger profile ([ADR-A131](decisions/ADR-A131-ledger-layer.md), section 8). A setting a contract's wording fixes is meaning and stays in configuration.

## 3. Imports against use

**What each module imports**, as each README's catalogue entry states it. The import guard holds the substrate to this table.

| Module | Kind | Imports |
|---|---|---|
| foundation | substrate | |
| vocabulary | substrate | foundation |
| quantification | substrate | foundation, vocabulary |
| ledger | substrate | foundation, vocabulary, quantification |
| party | substrate | foundation, vocabulary, quantification |
| eligibility | substrate | foundation, vocabulary, quantification, party |
| wording | substrate | foundation, vocabulary, quantification, party, eligibility |
| behaviour | substrate | foundation, vocabulary, quantification, party, eligibility |
| instrument | substrate | foundation, vocabulary, quantification, party, eligibility, wording, behaviour |
| surface | standalone | foundation, vocabulary, quantification |
| mork | standalone | foundation, eligibility |
| persistence | standalone | foundation |

No layer imports upward, and a lower layer never names a term of a higher one ([ADR-A01](decisions/ADR-A01-layer-dependency-order.md)). The direction of an import is not the direction of action at runtime, and four cases show the difference.

```mermaid
flowchart LR
    subgraph imports["Imports, design time"]
        direction BT
        I1["Instrument"] --> B1["Behaviour configuration"]
        B1 -. "decided, not built" .-> L1["Ledger"]
        L1 --> Q1["Quantification"]
    end
    subgraph use["Who acts on whom, runtime"]
        direction LR
        I2["Instrument<br/>declares regimes"] -- "its classes are Behaviour's by subclass" --> B2["Behaviour's evaluator"]
        B2 -- "an effect draws or credits, decided" --> L2["Ledger accounts"]
        L2 -- "a balance, read by a threshold regime, decided" --> B2
    end
```

- **Instrument specialises Behaviour by subclass.** A regime is a state space, a regime transition is a transition definition, and each kind of trigger is a trigger definition. Each node also carries its Behaviour type explicitly, so no inference is needed at runtime. Behaviour's evaluator reads Behaviour's terms only, and its properties that point at what a state machine is about have no range, so Behaviour records state for things a higher layer declares without naming that layer ([ADR-A106](decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md)).
- **Behaviour acts on Ledger, and Ledger imports neither Behaviour nor Instrument.** A running amount is data a state machine carries, never a state in a declared space. It is modelled in its own layer below Behaviour, which acts on it by effects, and it is never rebuilt from states, transitions and guards. Ledger names no term of Party, Eligibility, Wording, Instrument or Behaviour, so a consumer that needs only accounts imports four layers. Behaviour's import of Ledger, its effects on accounts and a threshold regime's reading of a balance are decided and not built ([ADR-A131](decisions/ADR-A131-ledger-layer.md)). Until they are, Behaviour's own allowance terms stand in the released document.
- **Eligibility decides, and others ask.** Wording, Behaviour and Instrument import Eligibility and state conditions in its terms. A guard or a threshold is a condition, and its outcome is one of Permitted, Denied and Undetermined. Undetermined never becomes a breach.
- **The standalone modules stand beside the order.** Surface, MORK and Persistence name the terms of the layers they restate, map or store without those layers importing them. A substrate layer never binds a persistence profile to its own classes, and that authority belongs to the applied ontology that deploys the class ([ADR-A78](decisions/ADR-A78-persistence-profile-substrate-and-aggregate-boundaries.md)).

A layer that orders several instruments into one operation, above Instrument, is proposed and not decided. Nothing in this record depends on it.

## 4. How one stratum becomes the next

Five mechanisms turn one kind of document into another. Each is deterministic, each records what it read, and none is a place where meaning may be added.

| Mechanism | From | To | May originate | Stays current by |
|---|---|---|---|---|
| Instantiation | stated meaning, an assembled wording's values and an instance's parties | bound meaning for one instrument version | nothing. A placeholder with no value takes its stated default, or the node is not generated and the instantiator reports it | generating again for a new instrument version. Bound meaning is never stored with the instrument or edited |
| Projection | a source graph and a Surface contract under a profile | generated symbols and assertions that answer a class of question by direct lookup | nothing. A surface restates and never originates, and its authority is capped below authoritative | a read set of input hashes. A surface is stale exactly when a recorded hash differs from the current one |
| Lowering | a Surface projection contract | a MORK mapping scheme | nothing. Surface never emits an executable artefact for a projection, only a mapping graph that MORK validates ([ADR-A18](decisions/ADR-A18-surface-to-mork-lowering-boundary.md)) | lowering again when the contract's version changes |
| Mapping | a source, RDF or not, and a validated mapping scheme | a target graph, written by a compiled artefact such as a SPARQL query, an RML mapping, an XSLT stylesheet or a JOLT chain | what the mapping states. A language model may propose a mapping, a validator and a person check it before anything compiles, and no model runs when a mapping executes | compiling again, a deterministic function of the validated graph ([ADR-A19](decisions/ADR-A19-staged-compiler-architecture-and-backend-fanout.md)) |
| Compilation of a profile | a persistence configuration, or Eligibility's conditions and profiles | generated SPARQL operations and identity recipes, or queries, shapes and rules | nothing. A write path governed by a profile is generated and never written by hand ([ADR-A79](decisions/ADR-A79-persistence-compiler-toolchain.md)) | compiling again at design time |

**A derived configuration, decided and not built.** An account definition may be derived from an instrument's bound meaning. The derivation is stated once for each kind of qualifier as a Surface projection contract, which lowers into a MORK mapping and compiles to a query, and it names the terms of both layers without either importing the other ([ADR-A131](decisions/ADR-A131-ledger-layer.md), [ADR-A17](decisions/ADR-A17-surface-unified-projection-authoring-model.md)). Three rules bound it.

- **A derivation invents nothing.** Section 5 says where each value may come from. Where every source is silent the derivation refuses.
- **Authored and derived never both.** An account definition written directly stays legal. An authored definition and a derived one that answer the same source are refused, and neither silently overrides the other.
- **A cited record keeps its name.** A derived definition that postings fold against is named by its content under Ledger's own rule, never the generator's, and every version a record cites is kept. A generated lookup surface that nothing cites may be discarded and generated again.

## 5. Where a value may come from

A value in bound meaning or in a derived configuration has exactly four legitimate sources.

| Source | For example | Stated in |
|---|---|---|
| The contract's own clauses | a placeholder that takes its value from a variable of the wording, resolved to the value the instance records | Instrument and Wording |
| A document the contract refers to | a schedule relied on at a fixed edition, or as amended, where the evaluation supplies the edition in force | Wording |
| A rule the deployment imposes | whether a withdrawal counts, where the instrument is silent and an evaluation profile says | the deployment's profiles |
| A layer's documented default | a placeholder's stated default, or a ceiling that equals the stated amount where none is given | the layer's README |

- **Silence refuses.** Where all four are silent, a derivation refuses and names the field. It never guesses.
- **Concept values resolve through a binding.** A property that takes a concept is bound to a scheme for a scope and a period. A narrower scope prevails over a wider one, a tie is a governance error, and a record states the binding its values were resolved under, so its meaning survives a later change ([ADR-A85](decisions/ADR-A85-vocabulary-scoped-temporal-binding-resolution.md)).
- **Precedence between provisions is not settled here.** Instrument states that one definition prevails over another. Which source prevails where two of the four disagree is a question of precedence between terms, which no released layer answers yet.

## 6. What a deployment chooses

LATTICE is a framework. It offers options and configuration and imposes nothing that correctness does not need, so a deployment makes these choices and a layer ships none of them.

| Choice | Made in | Reach |
|---|---|---|
| Which concept schemes bind which properties, for which scopes and periods | Vocabulary's bindings | every layer's concept-valued properties |
| Units, currencies, calendars and conversions | Quantification's declarations | every quantity |
| How a surface is generated, its naming, symbol mode, entailment regime and budgets | a Surface profile, a versioned node | every artefact under the profile. A profile change regenerates the estate |
| Aggregate boundaries, concurrency, ordering, history, uniqueness, identity minting and erasure, for each class | Persistence's scopes and profiles, authored by the adopter | the generated write paths |
| Whether a rule outside the contract supplies an effect its terms leave open | an evaluation profile | the instruments it governs |
| Whether a ceiling above a stated amount is admitted, and the ledger's cost settings | a ledger profile, a versioned node, decided and not built | every ledger the deployment runs |
| Whether a derived definition is used or one is authored | the deployment or the applied module that owns the kind of qualifier | the accounts of that kind |

A profile is the deployment's and is versioned, so a record made under one can name it. A contract's author never chooses a deployment's cost, and a deployment never changes a contract's meaning.

## 7. Two events, end to end

Both events follow one path. The path is the mechanism, and only the names and the amounts belong to a domain.

```mermaid
sequenceDiagram
    participant App as Application
    participant Ev as Evaluator
    participant Bhv as Behaviour records
    participant Ldg as Ledger records
    App->>Bhv: a fact, recorded as a stimulus at a position
    Ev->>Bhv: read configuration and current occupancies
    Ev->>Ev: one pass, select, exit, enter
    Ev->>Bhv: transition execution and effect application
    Ev->>Ldg: a pass, and one posting at the drawn account
    Ev->>Ldg: read the balance along the path to the root
    Ev->>Bhv: where a range boundary is crossed, a derived trigger and a new occupancy
```

**The steps, with what each reads and writes.**

| Step | Reads | Writes | Built |
|---|---|---|---|
| 1. A fact arrives as a positioned stimulus. A scheduled trigger is one too, and the evaluator never reads a clock | | a stimulus, in Behaviour's runtime document | the terms are released. The runtime evaluator is not built |
| 2. One pass. For each active state the innermost enabled transition preempts its ancestors, the selection policy orders transitions within a state, a tie across regions is Undetermined, exits run deepest first and entries outermost first | configuration, the stimulus, current occupancies, and other regimes' states a guard names | a transition execution naming its stimulus, and occupancies entered and exited | as step 1 |
| 3. A transition's effect draws on or credits an account | the effect definition | an effect application | the effect on a Ledger account is decided, not built |
| 4. The draw is posted once, at the account drawn. A merge policy grants it in full, in part or not at all | the account definition and its merge policy | a ledger pass, a merge record with its grant, and one posting with an effective and a recorded position | released |
| 5. Each ancestor's balance is derived by a fold over its subtree, and what is available is the least remaining along the path | postings since the last checkpoint | a balance record for each account moved, and a checkpoint at each close | released. The decided design replaces the balance record with a running balance (section 8) |
| 6. A threshold regime's states partition the balance into ranges, and a condition over one range enters each state | the balance and the range set | a derived trigger, then a further pass at the same position | decided, not built |

**An insurance event.** A policy has an annual cap of 20,000,000 above an aggregate of 10,000,000, with sections of 6,000,000 and 4,000,000 under the aggregate and a sublimit of 1,000,000 under the first section. The figures are those of the ledger's [aggregate example](../../ontology/ledger/examples/insurance-aggregate.ttl).

| Position | Fact | Posting | Balances after |
|---|---|---|---|
| 1 | a loss of 700,000 within the sublimit | a debit of 700,000 at the sublimit | sublimit 300,000, section 5,300,000, aggregate 9,300,000, annual cap 19,300,000 |
| 2 | a recovery of 300,000 | a credit of 300,000 at the sublimit | each account on the path 300,000 higher |
| 3 | a loss of 9,600,000 | a debit at the aggregate | aggregate 0, annual cap 10,000,000 |
| 4 | the aggregate is reinstated | a credit of 10,000,000 at the aggregate | aggregate 10,000,000, annual cap 10,000,000 |

At position 3 the aggregate's balance reaches zero. A threshold regime over the aggregate, with a state for a balance of zero, would enter its exhausted state in the same pass, and a transition out of that state could carry the reinstatement as its effect. At position 4 the released example writes a second posting, a debit at the annual cap, so that the reinstatement does not raise total capacity. The decided design writes one posting. A credit carries a kind, each account declares the kinds that restore it, and the annual cap accepts a recovery and not a reinstatement, so it stays at 10,000,000 with no correcting debit ([ADR-A131](decisions/ADR-A131-ledger-layer.md)).

**A lending event.** A borrower has a revolving facility of 20,000,000. The figures are those of the ledger's [revolving facility example](../../ontology/ledger/examples/revolving-facility.ttl), in the account's unit.

| Position | Fact | Posting | Balance after |
|---|---|---|---|
| 1 | a drawing of 10,005,000 | a debit, granted in full under a policy that refuses a draw beyond the balance | 9,995,000 |
| 2 | a repayment of 4,400,000 | a credit, with no merge and no grant | 14,395,000 |

The commitment is the account definition's stated amount and is never a record. It does not change when the facility is drawn, and what can still be drawn is always a balance read from postings.

**What is the mechanism and what is the domain.** The stimulus, the pass, the posting at the drawn account, the fold and the least along the path are the same in both events. The domain supplies the tree of accounts, the kinds of credit and which accounts each restores, the ranges that partition a balance, and the wording those came from. A sublimit and a facility are both an account definition. A reinstatement and a repayment are both a credit.

## 8. Decided and not yet built

Each row is an interaction between layers that an accepted decision states and that no released document or tool yet carries. The sections above describe each as decided.

| Interaction | Decided by | Released today |
|---|---|---|
| Behaviour's configuration document imports Ledger, an effect draws on or credits an account, and Behaviour's allowance terms go | [ADR-A131](decisions/ADR-A131-ledger-layer.md), [ADR-A01](decisions/ADR-A01-layer-dependency-order.md) | Behaviour imports no Ledger term, and its allowance terms stand |
| A threshold regime reads a ledger balance | [ADR-A131](decisions/ADR-A131-ledger-layer.md) | Instrument's README says the measured value is held by an applied layer's capacity model, which is stale |
| An account definition derived from bound meaning through a Surface projection contract | [ADR-A131](decisions/ADR-A131-ledger-layer.md) | account definitions are authored. Surface's lowering into MORK is built for every kind of projection |
| A ledger profile holding the admission of a ceiling above a stated amount and the cost settings | [ADR-A131](decisions/ADR-A131-ledger-layer.md) | no profile class. The closing recurrence and the credit ceiling are on the account definition |
| A credit's kind, the amount applied beside the amount offered, and a cut recorded at each ancestor with less room | [ADR-A131](decisions/ADR-A131-ledger-layer.md) | proved in the ledger's kernel theory. The runtime document has no such terms, and the aggregate example corrects by a second posting |
| A running balance on the posting in place of a balance record for each account and pass | [ADR-A131](decisions/ADR-A131-ledger-layer.md) | the balance record and its fold shapes |
| Every draw arrives in its account's unit, and conversion leaves Ledger | [ADR-A131](decisions/ADR-A131-ledger-layer.md) | conversion terms on the definition and the posting, used by the revolving facility example |
| An account definition as a versioned node | [ADR-A142](decisions/ADR-A142-meaning-bearing-edges.md) | a plain class. A merge policy is already versioned |
| A runtime evaluator that takes Behaviour's pass and writes Ledger's records | [ADR-A106](decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md) | the documents, their shapes and reference tools. Nothing evaluates an instrument end to end |
| A promotion's rows kept current by the write that changes their source | proposed, not decided | a surface is regenerated when its read set shows it stale |
