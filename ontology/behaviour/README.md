<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Behaviour Ontology — State, Transition, Trigger, Guard, Effect, and Allowance

Literate specification for the Behaviour layer, in the layout of [literate specifications](../../docs/architecture/literate-specifications.md).

---

## 1. Purpose and Scope

Behaviour models declared state spaces, transitions, triggers, guards, effects, executions, and durable state records.

Behaviour imports Foundation, Vocabulary, Quantification, Party and Eligibility. It sits below Instrument, which builds on it, and names no term of any layer above it.

Behaviour is two documents in one namespace, configuration and runtime. A model that only declares behaviour imports configuration and never meets a runtime record.

<!-- start: {"exclude": true} -->

| Document | File | Holds | Imported by |
|---|---|---|---|
| configuration | `spec/behaviour.ttl` | the declaration tier: state spaces, states, transitions, triggers, guards, effects, allowance definitions, policies | Instrument, applied layers, `behaviour-vocab`, the runtime document |
| runtime | `spec/behaviour-runtime.ttl` | the occurrence, execution and state record tiers: stimuli, executions, effect applications, state occupancies, allowance accounts | the runtime evaluator, applied runtime modules (`applied/capacity`'s execution profile) |

<!-- end -->

## 2. Namespace and Prefixes

| Document | Ontology IRI | Version IRI | Imports |
|---|---|---|---|
| `spec/behaviour.ttl` | <https://www.nebularis.org/neuro-semantic/behaviour> | <https://www.nebularis.org/neuro-semantic/lattice/behaviour/0.22.0> | <https://www.nebularis.org/neuro-semantic/lattice/foundation/0.22.0>, <https://www.nebularis.org/neuro-semantic/lattice/vocabulary/0.22.0>, <https://www.nebularis.org/neuro-semantic/lattice/quantification/0.22.0>, <https://www.nebularis.org/neuro-semantic/lattice/party/0.22.0>, <https://www.nebularis.org/neuro-semantic/lattice/eligibility/0.22.0> |
| `spec/behaviour-runtime.ttl` | <https://www.nebularis.org/neuro-semantic/behaviour-runtime> | <https://www.nebularis.org/neuro-semantic/lattice/behaviour-runtime/0.22.0> | <https://www.nebularis.org/neuro-semantic/lattice/behaviour/0.22.0> |
| `vocab/behaviour-vocab.ttl` | <https://www.nebularis.org/neuro-semantic/behaviour-vocab> | <https://www.nebularis.org/neuro-semantic/lattice/behaviour-vocab/0.22.0> | <https://www.nebularis.org/neuro-semantic/lattice/behaviour/0.22.0> |

| Prefix | Namespace |
|---|---|
| `bhv:` | <https://www.nebularis.org/neuro-semantic/lattice/behaviour#> |
| `fnd:` | <https://www.nebularis.org/neuro-semantic/lattice/foundation#> |
| `voc:` | <https://www.nebularis.org/neuro-semantic/lattice/vocabulary#> |
| `qnt:` | <https://www.nebularis.org/neuro-semantic/lattice/quantification#> |
| `pty:` | <https://www.nebularis.org/neuro-semantic/lattice/party#> |
| `elg:` | <https://www.nebularis.org/neuro-semantic/lattice/eligibility#> |
| `skos:` | <http://www.w3.org/2004/02/skos/core#> |

| Identifier | Role | Display name |
|---|---|---|
| <https://github.com/nebularis> | creator | Nebularis |

## 3. Extraction Contract

- Sections 1, 2 and 6 generate `spec/behaviour.ttl`, the configuration document, `vocab/behaviour-vocab.ttl`, and, from section 6's `output-file` regions and the blocks that name it, `spec/behaviour-runtime.ttl`, the runtime document. The two spec documents share one version.
- The individuals tables and the `turtle-vocab` block of section 6 go to the vocabulary document.
- The hidden blocks of section 7 generate `shapes/structural.ttl`, `shapes/constraints.ttl` and `shapes/rules.ttl`, each naming its file.
- The restriction rows of section 6 are asserted in OWL only. The structural shapes are written by hand in section 7, since a README whose rows generate `shapes/structural.ttl` cannot also hand-write shapes into that file.
- The files under `projection/` are written by hand.
- Extraction rewrites the class diagram (section 4) and the Axiom Index (6.7), which are never edited by hand.
- `turtle-example` blocks are illustrative only.

```bash
mise exec -- python tools/literate_extract.py ontology/behaviour/README.md --layer behaviour --root . --check
```

The module's entry in the [repository catalogue](../../repository-catalogue.md) follows.

```toml repository-catalogue
[module]
kind = "substrate"
roles = ["examples", "execution", "projection", "shapes", "spec", "test", "vocab"]
imports = ["foundation", "vocabulary", "quantification", "party", "eligibility"]

[module.extract]
spec = ["spec/behaviour.ttl", "spec/behaviour-runtime.ttl"]
vocab = ["vocab/behaviour-vocab.ttl"]
shapes = ["shapes/structural.ttl", "shapes/constraints.ttl", "shapes/rules.ttl"]
```

## 4. Overview

Behaviour distinguishes four tiers:

- declaration: `StateSpace`, `State`, `TransitionDefinition`, `TriggerDefinition`, `GuardDefinition`, `EffectDefinition`, `AllowanceDefinition`, policy classes. The configuration document
- occurrence: `Stimulus`. The runtime document
- execution: `TransitionExecution`, `EffectApplication`. The runtime document
- state record: `StateOccupancy`, `AllowanceAccount`. The runtime document

<!-- start: {"generated": "class-diagram"} -->

```mermaid
classDiagram
    class AbsorptionPolicy
    class AcceptanceRecord
    class ActRecord
    class ActivationPolicy
    class AdmissionProfile
    class AllowanceAccount {
        availableBalance, exactly one
        tracksAllowance, exactly one
    }
    class AllowanceDefinition {
        absorptionPolicy, exactly one
        allowanceSpace, exactly one
    }
    class BreachRecord {
        closureReliedOn
    }
    class Concept
    class Condition
    class DeemedFactRecord {
        deeming
    }
    class DeterminationRecord {
        determinedValue
        matter
    }
    class EffectApplication
    class EffectDefinition {
        targets
    }
    class EntryMode
    class Evidenced
    class ExerciseRecord {
        exercised
        reasonNotTaken (xsd:string)
        tookEffect (xsd:boolean)
    }
    class GuardDefinition
    class Occasion {
        occasionOf
    }
    class OperationalProfile
    class Quantity
    class Record
    class Recurrence
    class RoleOccupancy
    class SelectionPolicy
    class State {
        inStateSpace, exactly one
    }
    class StateOccupancy {
        forSubject
        isCurrent (xsd:boolean)
        isHypothetical (xsd:boolean)
    }
    class StateSpace {
        perOccasionOf
    }
    class Stimulus
    class TargetKind
    class TemporallyScoped
    class TransitionDefinition {
        activationPolicy, exactly one
        fromState, exactly one
        hasTrigger, at least one
        priority (xsd:integer)
        selectionPolicy, exactly one
        toState, exactly one
    }
    class TransitionExecution
    class TransitionType
    class TriggerDefinition
    class TriggerKind
    class ValueSpace
    class Versioned
    AcceptanceRecord --> Versioned : accepted
    ActRecord --> Concept : activity
    AllowanceAccount --> AllowanceDefinition : tracksAllowance
    AllowanceAccount --> Quantity : availableBalance
    AllowanceDefinition --> AbsorptionPolicy : absorptionPolicy
    AllowanceDefinition --> Recurrence : resetRecurrence
    AllowanceDefinition --> ValueSpace : allowanceSpace
    BreachRecord --> Occasion : ofOccasion
    DeemedFactRecord --> Condition : conditionSatisfied
    DeterminationRecord --> RoleOccupancy : determiner
    EffectApplication --> EffectDefinition : appliesEffect
    EffectDefinition --> AllowanceDefinition : targetsAllowance
    EffectDefinition --> AllowanceDefinition : usesAllowance
    EffectDefinition --> Quantity : consumesAmount
    EffectDefinition --> RoleOccupancy : targetsOccupancy
    EffectDefinition --> TargetKind : targetKind
    Evidenced <|-- AllowanceAccount
    Evidenced <|-- EffectApplication
    Evidenced <|-- Occasion
    Evidenced <|-- Record
    Evidenced <|-- StateOccupancy
    Evidenced <|-- Stimulus
    Evidenced <|-- TransitionExecution
    GuardDefinition --> AdmissionProfile : requiresEligibility
    GuardDefinition --> State : excludesState
    GuardDefinition --> State : requiresState
    Occasion --> RoleOccupancy : occasionParty
    Record --> RoleOccupancy : actor
    Record --> Stimulus : fromStimulus
    Record <|-- AcceptanceRecord
    Record <|-- ActRecord
    Record <|-- BreachRecord
    Record <|-- DeemedFactRecord
    Record <|-- DeterminationRecord
    Record <|-- ExerciseRecord
    State --> StateSpace : inStateSpace
    StateOccupancy --> State : occupiesState
    StateOccupancy --> StateOccupancy : resumedFrom
    StateOccupancy --> TransitionExecution : enteredBy
    StateOccupancy --> TransitionExecution : exitedBy
    StateSpace --> State : initialState
    StateSpace --> State : regionOf
    TemporallyScoped <|-- Record
    TemporallyScoped <|-- StateOccupancy
    TransitionDefinition --> ActivationPolicy : activationPolicy
    TransitionDefinition --> EffectDefinition : hasEffect
    TransitionDefinition --> EntryMode : entryMode
    TransitionDefinition --> GuardDefinition : hasGuard
    TransitionDefinition --> SelectionPolicy : selectionPolicy
    TransitionDefinition --> State : fromState
    TransitionDefinition --> State : toState
    TransitionDefinition --> TransitionType : transitionType
    TransitionDefinition --> TriggerDefinition : hasTrigger
    TransitionExecution --> OperationalProfile : usesProfile
    TransitionExecution --> Stimulus : causedByStimulus
    TransitionExecution --> TransitionDefinition : executedTransition
    TriggerDefinition --> TriggerKind : triggerKind
    Versioned <|-- AllowanceDefinition
    Versioned <|-- OperationalProfile
    Versioned <|-- StateSpace
    Versioned <|-- TransitionDefinition
    class ObjectProperty_forCase["Object Property - forCase"]
```

<!-- end -->

## 5. Detailed Design

### 5.1 Configuration

The configuration document declares state spaces, states, transitions, triggers, guards, effects, allowance definitions and policies. Its terms are in section 6.

### 5.2 Runtime

`spec/behaviour-runtime.ttl` imports the configuration document and declares the other three tiers:

| Tier | Classes | Properties |
|---|---|---|
| occurrence | `Stimulus`, `Occasion`, and the records below | `occasionOf`, `forCase`, `occasionParty`, `fromStimulus`, `actor` |
| execution | `TransitionExecution`, `EffectApplication` | `executedTransition`, `appliesEffect`, `causedByStimulus`, `usesProfile` |
| state record | `StateOccupancy`, `AllowanceAccount` | `occupiesState`, `forSubject`, `enteredBy`, `exitedBy`, `resumedFrom`, `isHypothetical`, `isCurrent`, `tracksAllowance`, `availableBalance` |

`bhv:forSubject` has no range: a state occupancy may be for a role occupancy, an instrument's persistent identity, a section, a term or an occasion. Where the subject is versioned, the occupancy is for its persistent identity, so its state outlives a new version. Every runtime class is disjoint from every other Behaviour class.

**Occasions.** An occasion is one declaration (a legal relation, in practice) applied to one case. `bhv:occasionOf` and `bhv:forCase` have no range, so Behaviour names nothing of the layer that declares the relation. Its parties are role occupancy versions, fixed when it arises: a later version of a party's occupancy does not change them (law I11). Its states are `bhv:OccasionStates` (section 5.5).

**Records.** Each record is a `bhv:Record`, evidenced and temporally scoped: it carries a `fnd:Evidence` (when it was recorded, and by whom when it is asserted) and a `fnd:TemporalScope` (its valid time). It points at what it is about through properties with no range.

| Record | Records | Carries |
|---|---|---|
| `bhv:ActRecord` | an act of an activity by an actor for a case | `activity`, `actor`, `forCase` |
| `bhv:BreachRecord` | a breach of an occasion, derived or asserted by an adjudicator | `ofOccasion`, `closureReliedOn` |
| `bhv:ExerciseRecord` | the evaluator's finding about an exercise of a power: whether it took effect, and why not | `exercised`, `tookEffect`, `reasonNotTaken`. `actor` is deprecated here |
| `bhv:DeterminationRecord` | a determination by the party a contract names | `matter`, `determiner`, `determinedValue` |
| `bhv:DeemedFactRecord` | a fact taken to hold by a deeming | `deeming`, `conditionSatisfied` |
| `bhv:AcceptanceRecord` | deprecated: a party's acceptance of a version | `accepted`, `actor` |

**Facts and findings.** What the parties did, such as the exercise of a power, a consent, an assent or a notice with legal effect, is a legal act, a fact of the layer above, written by any application. What the evaluator concluded about it is a record here. An exercise record is the finding about one exercise: `bhv:exercised` names the act, which names its party, so `bhv:actor` on an exercise record is deprecated, since a second copy can disagree. `bhv:AcceptanceRecord` is deprecated, reported by a warning shape, and removed in a later release: a party's acceptance of a version is the layer above's fact, and whether a version is agreed is read from those facts. An act record keeps a fact of performance, such as a payment or a delivery. Where an example keeps a notice with legal effect as an act record, the record shows the notice's performance, and the notice itself is the layer above's act.

**Every state entry is recorded** (law B6). An occupancy names the execution that entered it (`bhv:enteredBy`), which names its stimulus, or carries evidence: of the subject taking effect when it occupies its space's initial state, of an external log entry otherwise. An occupancy of an occasion state is a derived artefact (law B1), `prov:wasDerivedFrom` the records it rests on.

### 5.3 Nested states, history, and concurrent regimes

Behaviour takes W3C SCXML as its reference for statecharts, without claiming conformance to it. The decisions behind it are listed in section 5.4. The worked state machines of section 8 show each construct on a full record.

```mermaid
---
config:
  layout: elk
---
classDiagram
    direction TB
    class StateSpace
    class State
    class TransitionDefinition
    class GuardDefinition
    class StateOccupancy
    class TransitionExecution
    State --> StateSpace : inStateSpace
    StateSpace --> State : regionOf
    StateSpace --> State : initialState
    TransitionDefinition --> State : fromState, toState
    TransitionDefinition --> EntryMode : entryMode
    TransitionDefinition --> TransitionType : transitionType
    TransitionDefinition --> GuardDefinition : hasGuard
    GuardDefinition --> State : requiresState, excludesState
    StateOccupancy --> State : occupiesState
    StateOccupancy --> TransitionExecution : enteredBy, exitedBy
    StateOccupancy --> StateOccupancy : resumedFrom
```

**Regions.** A state holds sub-states through regions. A region is a state space that names the state it refines with `bhv:regionOf`, and has its own `bhv:initialState`. A state with one region is compound, a state with several is parallel. A transition may leave from, or arrive at, a state at any level of one tree. Arriving at a composite enters each region at its initial state. Leaving a composite leaves every state inside it.

**When to nest.** States that happen at the same time are not nested on that account. Nest a machine inside a state only when one of these holds:

| Test | Holds when | Example |
|---|---|---|
| existence | its states mean nothing outside the parent | a cure period is a stage of a default |
| exit | every way out of the parent must end it | leaving run-off ends claims servicing and premium collection |
| return | re-entering the parent must find it again | a standstill ends and the default resumes where it was |

Otherwise the machines are separate state spaces on the same subject. A dependency between them is a guard that reads a state (`bhv:requiresState`, `bhv:excludesState`), or a trigger on something a party does. Garden leave during notice is the worked case (section 8.5).

**History** belongs to the transition that enters a composite state, so one transition may start it afresh and another resume it:

| `bhv:entryMode` | Each region of the target is entered at |
|---|---|
| `bhv:DefaultEntry` (when absent) | its initial state |
| `bhv:ShallowHistory` | the state it held when the target was last exited. Below that, initial states |
| `bhv:DeepHistory` | the whole configuration below the target, as it was when last exited |

A target never exited before is entered by default. History stores nothing of its own: every occupancy an execution ends records `bhv:exitedBy`, and a history entry finds the occupancies the target's last exit ended. Each occupancy it creates names the one it resumes with `bhv:resumedFrom`.

```mermaid
sequenceDiagram
    participant S as Stimulus log
    participant E as Evaluator
    participant G as Runtime records
    S->>E: standstill agreed (exec 3)
    E->>G: uncured, default, operative: exitedBy exec 3 (deepest first)
    E->>G: standstill: enteredBy exec 3
    S->>E: standstill expires (exec 4, DeepHistory)
    E->>G: read the occupancies exec 3 ended
    E->>G: operative, default, uncured: enteredBy exec 4, each resumedFrom its predecessor
```

**Internal transitions.** A transition from a state to itself is internal unless it declares `bhv:transitionType bhv:External`. It applies its effects and records an execution, and creates no occupancy, so the state's entry time and its history are unchanged. This is the reverse of SCXML's default, on purpose: an effect-only reaction must never restart a period anchored on entry. A self-transition that must restart one (notice re-served) says `bhv:External`.

**Concurrent regimes** take two forms. Separate state spaces on one subject are independent machines that may overlap at any time. Parallel regions exist only while their state does. Behaviour never ranks one regime over another. A relation gated on states of several regimes applies when, for each regime, the subject is in one of the states named for it. A conflict between the relations two regimes gate is resolved by the layer that declares the relations.

**Occasions.** `bhv:perOccasionOf` gives a state space one instance per occasion of a declaration. With `bhv:regionOf` a core occasion state, it refines that state for that relation's occasions, and its transitions stay inside it (B9). Without, it is a regime running beside each occasion, such as a dispute (sections 8.7 and 8.8).

**The pass.** The evaluator takes one pass per positioned stimulus:

```mermaid
flowchart TB
    P0["positioned stimulus"] --> P1
    P1["1. select: for each active atomic state, the innermost<br/>state with an enabled transition preempts its ancestors"]
    P2["2. within a state: the selection policy.<br/>AllMatches: every enabled internal transition,<br/>in descending priority, each guard reading<br/>what the one before it left"]
    P3["3. across regions: deeper source wins, then priority.<br/>A remaining tie takes no transition: Undetermined"]
    P4["4. exit, deepest first: exitedBy"]
    P5["5. enter, outermost first, by entry mode:<br/>enteredBy, resumedFrom"]
    P6["6. derived triggers read the new configuration.<br/>Repeat from 1 until none is enabled (B10)"]
    P1 --> P2 --> P3 --> P4 --> P5 --> P6
    P6 -. "further transitions at the same position" .-> P1
```

Internal transitions fire before the state's state-changing transition on the same trigger. `bhv:AllMatches` applies only to internal transitions. State-changing transitions from one state on one trigger declare one selection policy between them.

**Laws.** B1, B5, B6, B9 and B11 are shapes (section 7). B10 needs what each derived trigger reads, which the layer above declares, so the evaluator's compile step checks it.

| Law | Statement |
|---|---|
| B1 | An occupancy of an occasion state, or of a state nested in one, is derived from a record |
| B5 | A history entry enters the configuration its target held when last exited, shallow or deep as declared. Each occupancy it creates names the occupancy it resumes |
| B6 | Every occupancy an execution creates or ends names it, including ancestors and default sub-states, and the execution names its stimulus |
| B9 | A transition's source and target belong to one top-level state space. A refinement's transitions stay inside it |
| B10 | Derived triggers cannot form a cycle of transitions at one position |
| B11 | Current occupancies form a well-formed configuration: a nested state's parent is occupied, and each region of an occupied state that applies to the subject holds exactly one current state |

### 5.4 Design decisions

The model rests on these decisions.

- **Layer order.** Behaviour sits below Instrument and imports only the layers before it ([ADR-A01](../../docs/architecture/decisions/ADR-A01-layer-dependency-order.md), [ADR-A106](../../docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md)).
- **Configuration, runtime, occasions and records.** The declaration tier and the occurrence, execution and state record tiers are separate documents, an effect's target has no range, records are findings and a transition needs no effect ([ADR-A106](../../docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md)).
- **Nested states, history and concurrent regimes** follow W3C SCXML, with each departure recorded ([ADR-A106](../../docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md)).
- **Two spec documents, one version** ([ADR-A120](../../docs/architecture/decisions/ADR-A120-literate-specs-with-several-documents.md)).
- **Selection is declared on the transition**, never left to an engine ([ADR-A09](../../docs/architecture/decisions/ADR-A09-behaviour-selection-policy.md)).
- **Activation is declared on the transition** ([ADR-A10](../../docs/architecture/decisions/ADR-A10-behaviour-activation-policy.md)).
- **An effect names a target kind and a target.** Sequential absorption is supported and proportional absorption is declared and refused ([ADR-A11](../../docs/architecture/decisions/ADR-A11-effect-and-target-binding.md)).
- **A target kind is declared by the layer that owns the target** ([ADR-A104](../../docs/architecture/decisions/ADR-A104-instrument-terms-and-legal-relations.md)).
- **Absence decides only under a closure** ([ADR-A105](../../docs/architecture/decisions/ADR-A105-closure-declarations.md)).
- **An account definition belongs to Ledger**, so the allowance terms are deprecated ([ADR-A131](../../docs/architecture/decisions/ADR-A131-ledger-layer.md)).
- **A transition's trigger, guard and effect definitions bear its meaning** ([ADR-A142](../../docs/architecture/decisions/ADR-A142-meaning-bearing-edges.md)).

### 5.5 Mechanism vocabulary and occasion states

The policies, trigger and target kinds, entry modes and transition types are named individuals. The occasion state space is a fixed core whose transitions are the evaluator's (law I7 of the layer above). `bhv:Live` holds the two states an occasion can be suspended from, so reinstatement follows deep history into it (law B5), and restores any refinement a deployment adds:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Live
    state Live {
        [*] --> Pending
        Pending --> Arisen : arising trigger
        state "Arisen (a deployment may refine it)" as Arisen
    }
    Arisen --> Performed : fulfilled
    Arisen --> Breached : due range ends, or a prohibited act
    Arisen --> Ended : ending trigger
    Live --> Suspended : suspended
    Suspended --> Live : reinstated (DeepHistory)
```

The evaluator's transitions are derived from the legal algorithms and protected by law I7, so they are not declared. A deployment refines a core state with a region of its own (`bhv:regionOf`, `bhv:perOccasionOf`) and adds regimes per occasion, never a new state of this space.

### 5.6 Extent profile

The allowance extent profile is how an allowance is measured and drawn down. The profile binds directly to Quantification:

- `bhv:AllowanceDefinition` binds to one `qnt:ValueSpace`.
- `bhv:AllowanceAccount` carries one current `qnt:Quantity` balance.
- `bhv:Sequential` absorption is supported.
- `bhv:Proportional` is declared but rejected by a shape (`bhv:SequentialOnlyAtGate3`), so its deferred status is visible rather than silent.

`bhv:Proportional` stays unusable until the repository carries two non-domain motivating examples, an explicit proportional conservation law, and cross-profile conformance coverage. Reset edge cases are deferred for the same reason: they need explicit law statements and fixtures, not inferred behaviour. Proportional absorption is the merge rule of a parallel environment, which a later design of the evaluation context takes up.

State occupancy records distinguish hypothetical from current execution state through `bhv:isHypothetical` and `bhv:isCurrent`. A non-hypothetical subject may have at most one current occupancy in a given state space.

## 6. Description Logic Encoding

### 6.1 Classes

#### `bhv:StateSpace`

**Definition.** A declared state space.

**Subclass of.** `fnd:Versioned`

#### `bhv:State`

**Definition.** A declared state belonging to one state space.

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `bhv:inStateSpace` | exactly 1 | OWL | |

#### `bhv:TransitionDefinition`

**Definition.** A versioned definition of a declared transition between states. It may have no effect: entering the state is often the whole effect. Its trigger, guard and effect definitions are its parts, minted under it and written and swept with it, never shared between definitions or edited in place, since which guard fired for a recorded execution depends on them (`fnd:meaningBearing`, Foundation section 4).

**Subclass of.** `fnd:Versioned`

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `bhv:fromState` | exactly 1 | OWL | |
| `bhv:toState` | exactly 1 | OWL | |
| `bhv:hasTrigger` | min 1 | OWL | |
| `bhv:selectionPolicy` | exactly 1 | OWL | |
| `bhv:activationPolicy` | exactly 1 | OWL | |

#### `bhv:TriggerDefinition`

**Definition.** A declared trigger condition for a transition.

#### `bhv:GuardDefinition`

**Definition.** A declared eligibility or policy guard.

#### `bhv:EffectDefinition`

**Definition.** A declared effect on a target, of one target kind.

#### `bhv:AllowanceDefinition`

**Definition.** A declared allowance or quota model. Deprecated 2026-10-28 with `bhv:AllowanceAccount`: an account definition is Ledger's.

**Subclass of.** `fnd:Versioned`

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `bhv:allowanceSpace` | exactly 1 | OWL | |
| `bhv:absorptionPolicy` | exactly 1 | OWL | |

#### `bhv:SelectionPolicy`

**Definition.** A rule for choosing among the transitions enabled from one state on one trigger.

#### `bhv:ActivationPolicy`

**Definition.** A rule for when a selected transition takes effect.

#### `bhv:TriggerKind`

**Definition.** A kind of trigger, by what raises it.

#### `bhv:TargetKind`

**Definition.** A kind of thing an effect targets.

#### `bhv:AbsorptionPolicy`

**Definition.** A rule for how the draws on an allowance are absorbed.

#### `bhv:OperationalProfile`

**Definition.** A named, versioned profile of evaluation that an execution declares it used.

**Subclass of.** `fnd:Versioned`

#### `bhv:EntryMode`

**Definition.** How a transition enters a composite state: by default, or by shallow or deep history (behaviour-vocab).

#### `bhv:TransitionType`

**Definition.** Whether a transition from a state to itself leaves and enters it again (External) or not (Internal) (behaviour-vocab).

<!-- start: {"output-file": "spec/behaviour-runtime.ttl"} -->

#### `bhv:Stimulus`

**Definition.** An observed stimulus or event.

**Subclass of.** `fnd:Evidenced`

#### `bhv:TransitionExecution`

**Definition.** A recorded transition execution.

**Subclass of.** `fnd:Evidenced`

#### `bhv:EffectApplication`

**Definition.** A recorded effect application.

**Subclass of.** `fnd:Evidenced`

#### `bhv:StateOccupancy`

**Definition.** A current or hypothetical occupancy of a state.

**Subclass of.** `fnd:Evidenced`, `fnd:TemporallyScoped`

#### `bhv:AllowanceAccount`

**Definition.** A durable state record tracking allowance balance. Deprecated 2026-10-28: a stored balance overwritten in place, beside Ledger's derived balance. Use a Ledger account once Behaviour imports Ledger.

**Subclass of.** `fnd:Evidenced`

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `bhv:tracksAllowance` | exactly 1 | OWL | |
| `bhv:availableBalance` | exactly 1 | OWL | |

#### `bhv:Occasion`

**Definition.** One declaration, in practice a legal relation, applied to one case. Its states are `bhv:OccasionStates`.

**Utility.** Not a version: it is created once, and its state changes are its occupancies. Its parties are fixed when it arises (law I11).

**Subclass of.** `fnd:Evidenced`

#### `bhv:Record`

**Definition.** A fact the runtime records that can change an occasion's or a subject's state.

**Utility.** Carry when it was recorded, and by whom when asserted, on its `fnd:Evidence`, and its valid time on its `fnd:TemporalScope`.

**Subclass of.** `fnd:Evidenced`, `fnd:TemporallyScoped`

#### `bhv:ActRecord`

**Definition.** An act of an activity by an actor for a case.

**Subclass of.** `bhv:Record`

#### `bhv:BreachRecord`

**Definition.** A breach of an occasion, derived by the evaluator or asserted by an adjudicator.

**Subclass of.** `bhv:Record`

#### `bhv:ExerciseRecord`

**Definition.** The evaluator's finding about an exercise of a power: whether it took effect, and why not.

**Utility.** The exercise itself is a fact of the layer above, which names its party (§5.2).

**Subclass of.** `bhv:Record`

#### `bhv:DeterminationRecord`

**Definition.** A determination of a matter by the party a contract names to decide it.

**Subclass of.** `bhv:Record`

#### `bhv:DeemedFactRecord`

**Definition.** A fact taken to hold by a deeming.

**Subclass of.** `bhv:Record`

#### `bhv:AcceptanceRecord`

**Definition.** Deprecated: a party's acceptance of a version.

**Utility.** A party's acceptance of a version is a fact of the layer above, and whether a version is agreed is read from those facts. Reported by a warning shape, and removed in a later release.

**Subclass of.** `bhv:Record`

<!-- end -->

### 6.2 Object Properties

#### `bhv:inStateSpace`

**Definition.** The state space a state belongs to. Subject: a state. Value: a state space, exactly one.

**Domain.** `bhv:State`

**Range.** `bhv:StateSpace`

**Characteristics.** functional

#### `bhv:initialState`

**Definition.** The state a subject is in when it takes effect, before any transition. Subject: a state space. Value: one of its own states, at most one.

**Utility.** An occupancy of the initial state needs no transition execution: it carries evidence of the subject taking effect (law B6). Nested states reuse this property for a composite state's initial sub-state.

**Domain.** `bhv:StateSpace`

**Range.** `bhv:State`

**Characteristics.** functional

#### `bhv:regionOf`

**Definition.** The state this space refines: a region of it. Subject: a state space. Value: a state, at most one.

**Utility.** A state with one region is compound, with several parallel. Give the region its own `bhv:initialState`. Nest a machine only when its states mean nothing outside the parent, must end on every exit from it, or must be found again on return. Otherwise make it a separate state space on the same subject.

**Domain.** `bhv:StateSpace`

**Range.** `bhv:State`

**Characteristics.** functional

#### `bhv:perOccasionOf`

**Definition.** A declaration whose every occasion gets its own instance of this space. Subject: a state space. Value: any resource, in practice a relation.

**Utility.** Deliberately has no range (B7). With `bhv:regionOf` a core occasion state, the space refines that state for the relation's occasions. Without it, the space is a regime running beside each occasion's core states.

**Domain.** `bhv:StateSpace`

#### `bhv:fromState`

**Definition.** The state a transition leaves. Subject: a transition definition. Value: a state, exactly one.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:State`

**Characteristics.** functional

#### `bhv:toState`

**Definition.** The state a transition enters. Subject: a transition definition. Value: a state, exactly one.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:State`

**Characteristics.** functional

#### `bhv:entryMode`

**Definition.** How the transition enters its target's regions. Subject: a transition definition. Value: an entry mode, at most one, `bhv:DefaultEntry` when absent.

**Utility.** `bhv:ShallowHistory` and `bhv:DeepHistory` need a target with a region. History is a property of the entering transition, so one transition may start a state afresh and another resume it.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:EntryMode`

**Characteristics.** functional

#### `bhv:transitionType`

**Definition.** Whether a transition from a state to itself leaves and enters it again. Subject: a transition definition. Value: a transition type, at most one. Internal when absent and source equals target, External otherwise.

**Utility.** Declare `bhv:External` only to restart what is anchored on entry, such as a notice period re-served. Internal is the default so that an effect-only reaction never restarts a period.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:TransitionType`

**Characteristics.** functional

#### `bhv:hasTrigger`

**Definition.** A trigger of a transition. Subject: a transition definition. Value: a trigger definition, at least one.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:TriggerDefinition`

**Meaning bearing.** "true"^^xsd:boolean

#### `bhv:hasGuard`

**Definition.** A guard that must hold for the transition to be enabled. Subject: a transition definition. Value: a guard definition, any number.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:GuardDefinition`

**Meaning bearing.** "true"^^xsd:boolean

#### `bhv:hasEffect`

**Definition.** An effect a transition applies. Subject: a transition definition. Value: an effect definition, any number.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:EffectDefinition`

**Meaning bearing.** "true"^^xsd:boolean

#### `bhv:triggerKind`

**Definition.** The kind of a trigger. Subject: a trigger definition. Value: a trigger kind, at most one.

**Domain.** `bhv:TriggerDefinition`

**Range.** `bhv:TriggerKind`

**Characteristics.** functional

#### `bhv:selectionPolicy`

**Definition.** How the transition is chosen among those enabled from the same state on the same trigger. Subject: a transition definition. Value: a selection policy, exactly one.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:SelectionPolicy`

**Characteristics.** functional

#### `bhv:activationPolicy`

**Definition.** When the transition takes effect once selected. Subject: a transition definition. Value: an activation policy, exactly one.

**Domain.** `bhv:TransitionDefinition`

**Range.** `bhv:ActivationPolicy`

**Characteristics.** functional

#### `bhv:requiresEligibility`

**Definition.** The admission profile a guard requires. Subject: a guard definition. Value: an admission profile, at most one.

**Domain.** `bhv:GuardDefinition`

**Range.** `elg:AdmissionProfile`

**Characteristics.** functional

#### `bhv:requiresState`

**Definition.** A state the subject must be in for the guard to hold. Subject: a guard definition. Value: a state, any number: one of them per top-level state space they belong to.

**Utility.** Reads another regime's state on the same subject, as SCXML's In(). A dependency between two regimes is a guard or a trigger, not a nesting.

**Domain.** `bhv:GuardDefinition`

**Range.** `bhv:State`

#### `bhv:excludesState`

**Definition.** A state the subject must not be in for the guard to hold. Subject: a guard definition. Value: a state, any number. The guard fails if any is active.

**Domain.** `bhv:GuardDefinition`

**Range.** `bhv:State`

#### `bhv:targetKind`

**Definition.** The kind of thing an effect targets. Subject: an effect definition. Value: a target kind, exactly one.

**Domain.** `bhv:EffectDefinition`

**Range.** `bhv:TargetKind`

**Characteristics.** functional

#### `bhv:targets`

**Definition.** What an effect acts on. Subject: an effect definition. Value: any resource.

**Utility.** Deliberately has no range: an effect may target a relation, an occasion, an instrument or anything else, and a range would classify every target as one kind. The layer that declares a target kind checks proper targets with its own shapes. Use `bhv:targetsOccupancy` or `bhv:targetsAllowance` where they fit.

**Domain.** `bhv:EffectDefinition`

#### `bhv:targetsOccupancy`

**Definition.** An effect's target that is a role occupancy. Subject: an effect definition. Value: a role occupancy.

**Subproperty of.** `bhv:targets`

**Domain.** `bhv:EffectDefinition`

**Range.** `pty:RoleOccupancy`

#### `bhv:targetsAllowance`

**Definition.** An effect's target that is an allowance. Subject: an effect definition. Value: an allowance definition.

**Subproperty of.** `bhv:targets`

**Domain.** `bhv:EffectDefinition`

**Range.** `bhv:AllowanceDefinition`

#### `bhv:usesAllowance`

**Definition.** The allowance an effect draws on. Subject: an effect definition. Value: an allowance definition, at most one.

**Domain.** `bhv:EffectDefinition`

**Range.** `bhv:AllowanceDefinition`

**Characteristics.** functional

#### `bhv:consumesAmount`

**Definition.** The quantity an effect consumes from an allowance. Subject: an effect definition. Value: a quantity, at most one.

**Domain.** `bhv:EffectDefinition`

**Range.** `qnt:Quantity`

**Characteristics.** functional

#### `bhv:allowanceSpace`

**Definition.** The value space an allowance is measured in. Subject: an allowance definition. Value: a value space, exactly one.

**Domain.** `bhv:AllowanceDefinition`

**Range.** `qnt:ValueSpace`

**Characteristics.** functional

#### `bhv:resetRecurrence`

**Definition.** How often an allowance is restored. Subject: an allowance definition. Value: a recurrence, at most one.

**Domain.** `bhv:AllowanceDefinition`

**Range.** `qnt:Recurrence`

**Characteristics.** functional

#### `bhv:absorptionPolicy`

**Definition.** How the draws on an allowance are absorbed. Subject: an allowance definition. Value: an absorption policy, exactly one.

**Domain.** `bhv:AllowanceDefinition`

**Range.** `bhv:AbsorptionPolicy`

**Characteristics.** functional

<!-- start: {"output-file": "spec/behaviour-runtime.ttl"} -->

#### `bhv:executedTransition`

**Definition.** The transition definition an execution ran. Subject: a transition execution. Value: a transition definition, at most one.

**Domain.** `bhv:TransitionExecution`

**Range.** `bhv:TransitionDefinition`

**Characteristics.** functional

#### `bhv:appliesEffect`

**Definition.** The effect definition an effect application applied. Subject: an effect application. Value: an effect definition, at most one.

**Domain.** `bhv:EffectApplication`

**Range.** `bhv:EffectDefinition`

**Characteristics.** functional

#### `bhv:causedByStimulus`

**Definition.** A stimulus that caused an execution. Subject: a transition execution. Value: a stimulus, at least one where the execution entered or ended a state (law B6).

**Domain.** `bhv:TransitionExecution`

**Range.** `bhv:Stimulus`

#### `bhv:usesProfile`

**Definition.** The operational profile an execution was evaluated under. Subject: a transition execution. Value: an operational profile, at most one.

**Domain.** `bhv:TransitionExecution`

**Range.** `bhv:OperationalProfile`

**Characteristics.** functional

#### `bhv:occupiesState`

**Definition.** The state occupied. Subject: a state occupancy. Value: a state, at most one.

**Domain.** `bhv:StateOccupancy`

**Range.** `bhv:State`

**Characteristics.** functional

#### `bhv:forSubject`

**Definition.** What is in the state. Subject: a state occupancy. Value: any resource.

**Utility.** Deliberately has no range: a role occupancy, an instrument's persistent identity, a section, a term or an occasion may each be in a state. Where the subject is versioned, use its persistent identity, so the state outlives a new version.

**Domain.** `bhv:StateOccupancy`

#### `bhv:enteredBy`

**Definition.** The execution that entered the state, which names the stimulus that caused it (law B6). Subject: a state occupancy. Value: a transition execution, at most one.

**Utility.** An occupancy with none carries evidence instead: of the subject taking effect, when it occupies its space's initial state, or of an external log entry.

**Domain.** `bhv:StateOccupancy`

**Range.** `bhv:TransitionExecution`

**Characteristics.** functional

#### `bhv:exitedBy`

**Definition.** The execution that ended the occupancy. Subject: a state occupancy. Value: a transition execution, at most one.

**Utility.** Leaving a composite state ends every occupancy inside it with the same execution. History reads what the target's last exit ended.

**Domain.** `bhv:StateOccupancy`

**Range.** `bhv:TransitionExecution`

**Characteristics.** functional

#### `bhv:resumedFrom`

**Definition.** The earlier occupancy of the same state, for the same subject, that a history entry resumed. Subject: a state occupancy. Value: a state occupancy, at most one (law B5).

**Utility.** A resumed state is a new occupancy: records are never reopened. Its own valid time starts at the resumption.

**Domain.** `bhv:StateOccupancy`

**Range.** `bhv:StateOccupancy`

**Characteristics.** functional

#### `bhv:tracksAllowance`

**Definition.** The allowance definition an account tracks. Subject: an allowance account. Value: an allowance definition, exactly one.

**Domain.** `bhv:AllowanceAccount`

**Range.** `bhv:AllowanceDefinition`

**Characteristics.** functional

#### `bhv:availableBalance`

**Definition.** The balance left in an allowance account. Subject: an allowance account. Value: a quantity, exactly one. Deprecated with `bhv:AllowanceAccount`.

**Domain.** `bhv:AllowanceAccount`

**Range.** `qnt:Quantity`

**Characteristics.** functional

#### `bhv:occasionOf`

**Definition.** The declaration the occasion applies. Subject: an occasion. Value: any resource, exactly one.

**Utility.** Deliberately has no range, so Behaviour names nothing of the layer that declares the relation (law B7).

**Domain.** `bhv:Occasion`

**Characteristics.** functional

#### `bhv:forCase`

**Definition.** The case an occasion or an act is for. Subject: an occasion or an act record. Value: any resource, exactly one.

**Utility.** Deliberately has no domain or range: two classes use it, and what a case is belongs to the layer above.

**Characteristics.** functional

#### `bhv:occasionParty`

**Definition.** A party to the occasion, resolved when it arose. Subject: an occasion. Value: a role occupancy version, any number.

**Utility.** Point at the occupancy version in force at arising, never its persistent identity, so a later version does not change the occasion's parties (law I11).

**Domain.** `bhv:Occasion`

**Range.** `pty:RoleOccupancy`

#### `bhv:fromStimulus`

**Definition.** The stimulus the record came from. Subject: a record. Value: a stimulus, at most one.

**Domain.** `bhv:Record`

**Range.** `bhv:Stimulus`

**Characteristics.** functional

#### `bhv:actor`

**Definition.** Who acted, exercised or accepted. Subject: a record. Value: a role occupancy.

**Utility.** Deprecated on an exercise record: the exercise names its party, and a second copy can disagree.

**Domain.** `bhv:Record`

**Range.** `pty:RoleOccupancy`

#### `bhv:activity`

**Definition.** The activity acted. Subject: an act record. Value: a concept, exactly one.

**Domain.** `bhv:ActRecord`

**Range.** `skos:Concept`

**Characteristics.** functional

#### `bhv:ofOccasion`

**Definition.** The occasion breached. Subject: a breach record. Value: an occasion, exactly one.

**Domain.** `bhv:BreachRecord`

**Range.** `bhv:Occasion`

**Characteristics.** functional

#### `bhv:closureReliedOn`

**Definition.** The closure licence that let absence decide the breach. Subject: a breach record. Value: any resource.

**Domain.** `bhv:BreachRecord`

#### `bhv:exercised`

**Definition.** The exercise the finding is about. Subject: an exercise record. Value: any resource, exactly one, the exercise act.

**Utility.** Deliberately has no range: the exercise, and the power it exercises, are declared by the layer above (law B7).

**Domain.** `bhv:ExerciseRecord`

**Characteristics.** functional

#### `bhv:matter`

**Definition.** The matter determined. Subject: a determination record. Value: any resource, exactly one.

**Domain.** `bhv:DeterminationRecord`

**Characteristics.** functional

#### `bhv:determiner`

**Definition.** The party that determined it. Subject: a determination record. Value: a role occupancy, exactly one.

**Domain.** `bhv:DeterminationRecord`

**Range.** `pty:RoleOccupancy`

**Characteristics.** functional

#### `bhv:determinedValue`

**Definition.** What was determined. Subject: a determination record. Value: any resource.

**Domain.** `bhv:DeterminationRecord`

#### `bhv:deeming`

**Definition.** The deeming that took the fact to hold. Subject: a deemed-fact record. Value: any resource, exactly one.

**Utility.** Deliberately has no range: a deeming is declared by the layer above (law B7).

**Domain.** `bhv:DeemedFactRecord`

**Characteristics.** functional

#### `bhv:conditionSatisfied`

**Definition.** The deeming's condition, as it was satisfied. Subject: a deemed-fact record. Value: an Eligibility condition, at most one.

**Domain.** `bhv:DeemedFactRecord`

**Range.** `elg:Condition`

**Characteristics.** functional

#### `bhv:accepted`

**Definition.** The version accepted. Subject: an acceptance record. Value: a version, exactly one.

**Utility.** Deprecated with `bhv:AcceptanceRecord`.

**Domain.** `bhv:AcceptanceRecord`

**Range.** `fnd:Versioned`

**Characteristics.** functional

<!-- end -->

### 6.3 Datatype Properties

#### `bhv:priority`

**Definition.** The rank of a transition among those enabled with it, a higher value first. Subject: a transition definition. Value: an integer, at most one, required under `bhv:PriorityOrdered` and `bhv:AllMatches`.

**Domain.** `bhv:TransitionDefinition`

**Range.** `xsd:integer`

**Characteristics.** functional

<!-- start: {"output-file": "spec/behaviour-runtime.ttl"} -->

#### `bhv:isHypothetical`

**Definition.** Whether the occupancy is hypothetical and not part of what actually happened. Subject: a state occupancy. Value: a boolean, exactly one.

**Domain.** `bhv:StateOccupancy`

**Range.** `xsd:boolean`

**Characteristics.** functional

#### `bhv:isCurrent`

**Definition.** Whether the occupancy holds now. Subject: a state occupancy. Value: a boolean, at most one.

**Domain.** `bhv:StateOccupancy`

**Range.** `xsd:boolean`

**Characteristics.** functional

#### `bhv:tookEffect`

**Definition.** Whether the exercise took effect. Subject: an exercise record. Value: a boolean, exactly one.

**Domain.** `bhv:ExerciseRecord`

**Range.** `xsd:boolean`

**Characteristics.** functional

#### `bhv:reasonNotTaken`

**Definition.** Why an exercise did not take effect. Subject: an exercise record. Value: a string, at most one.

**Domain.** `bhv:ExerciseRecord`

**Range.** `xsd:string`

**Characteristics.** functional

<!-- end -->

### 6.4 Individuals

Every individual below goes to the vocabulary document.

**Trigger kinds, selection and activation policies, and absorption policies.**

| Individual | Type | Definition |
|---|---|---|
| `bhv:ExternalStimulus` | `bhv:TriggerKind` | A trigger raised by a stimulus observed outside the evaluator. |
| `bhv:ScheduledTrigger` | `bhv:TriggerKind` | A trigger raised when a scheduled time is reached. |
| `bhv:DerivedTrigger` | `bhv:TriggerKind` | A trigger raised by what the evaluator derives, such as a state entered, a condition that comes to hold or a breach found, and not directly by an observed stimulus. |
| `bhv:SingleMatch` | `bhv:SelectionPolicy` | At most one transition from a state on a trigger is expected to be enabled, and it fires. More than one enabled is a conflict, and none is chosen by priority. |
| `bhv:AllMatches` | `bhv:SelectionPolicy` | Every enabled internal transition fires, in descending priority, each guard reading what the one before it left. |
| `bhv:PriorityOrdered` | `bhv:SelectionPolicy` | Only the enabled transition of highest priority fires. |
| `bhv:ImmediateActivation` | `bhv:ActivationPolicy` | A selected transition takes effect at once. |
| `bhv:DeferredActivation` | `bhv:ActivationPolicy` | A selected transition takes effect at a later point than its selection. |
| `bhv:ManualActivation` | `bhv:ActivationPolicy` | A selected transition takes effect only when it is manually released. |
| `bhv:Sequential` | `bhv:AbsorptionPolicy` | Draws are absorbed by an allowance one after another, each against what the previous one left. |
| `bhv:Proportional` | `bhv:AbsorptionPolicy` | Draws made together share an allowance in proportion. Declared, and refused by a shape until it is supported. |

**Target kinds.** `bhv:InstrumentTarget` is deprecated, since a target kind is declared by the layer that owns the target.

| Individual | Type | Definition | `owl:deprecated` |
|---|---|---|---|
| `bhv:InstrumentTarget` | `bhv:TargetKind` | Deprecated in behaviour-vocab 0.8.0. A target kind is declared by the layer that owns the target, so Instrument declares its own. | true |
| `bhv:PartyTarget` | `bhv:TargetKind` | The effect targets a party's role occupancy. |  |
| `bhv:AllowanceTarget` | `bhv:TargetKind` | The effect targets an allowance. |  |

**Entry modes and transition types.**

| Individual | Type | Label | Definition |
|---|---|---|---|
| `bhv:DefaultEntry` | `bhv:EntryMode` | "Default entry"@en | Each region of the target is entered at its initial state. The mode when none is declared. |
| `bhv:ShallowHistory` | `bhv:EntryMode` | "Shallow history"@en | Each region of the target resumes the state it held when the target was last exited. Below those, regions start at their initial states. |
| `bhv:DeepHistory` | `bhv:EntryMode` | "Deep history"@en | The whole configuration below the target is resumed as it was when the target was last exited. |
| `bhv:Internal` | `bhv:TransitionType` | "Internal"@en | Applies its effects without leaving its state: no occupancy is ended or created. Only from a state to itself, and the default there. |
| `bhv:External` | `bhv:TransitionType` | "External"@en | Leaves its source and enters its target. Always so between two states. Declared on a self-transition that must restart what is anchored on entry. |

**Operational profiles.**

| Individual | Type | Definition |
|---|---|---|
| `bhv:B-P1` | `bhv:OperationalProfile` | Direct transition-evaluation profile |
| `bhv:B-P2` | `bhv:OperationalProfile` | Sequential allowance-evaluation profile |

**The occasion state space.** A fixed core, explained in section 5.5.

| Individual | Type | Label | Definition | `fnd:hasIdentity` | `bhv:initialState` | `bhv:regionOf` |
|---|---|---|---|---|---|---|
| `bhv:OccasionStates` | `bhv:StateSpace` | "Occasion states"@en | The states of an occasion: one legal relation applied to one case. | `bhv:OccasionStates-identity` | `bhv:Live` |  |
| `bhv:LiveStates` | `bhv:StateSpace` | "Live states"@en | The region of `bhv:Live`. | `bhv:LiveStates-identity` | `bhv:Pending` | `bhv:Live` |

| Individual | Type | Label | Definition | `bhv:inStateSpace` |
|---|---|---|---|---|
| `bhv:Live` | `bhv:State` | "Live"@en | The occasion has not been performed, breached or ended, and is not suspended: it is pending or arisen. The initial state. The evaluator's. | `bhv:OccasionStates` |
| `bhv:Performed` | `bhv:State` | "Performed"@en | The relation has been fulfilled for the case. The evaluator's. | `bhv:OccasionStates` |
| `bhv:Breached` | `bhv:State` | "Breached"@en | The relation has been breached for the case, as derived or as asserted by an adjudicator. The evaluator's. | `bhv:OccasionStates` |
| `bhv:Ended` | `bhv:State` | "Ended"@en | The relation ended for the case without being performed or breached. The evaluator's. | `bhv:OccasionStates` |
| `bhv:Suspended` | `bhv:State` | "Suspended"@en | The relation is suspended for the case. Entered from `bhv:Live`. Reinstatement enters `bhv:Live` by deep history, resuming the state, and any refinement of it, the suspension interrupted (law B5). The evaluator's. | `bhv:OccasionStates` |
| `bhv:Pending` | `bhv:State` | "Pending"@en | The relation applies to the case, and has not yet arisen. The initial state of `bhv:LiveStates`. The evaluator's. | `bhv:LiveStates` |
| `bhv:Arisen` | `bhv:State` | "Arisen"@en | The relation has arisen for the case and is live. The state deployments most often refine. The evaluator's. | `bhv:LiveStates` |

### 6.5 Disjointness and Keys

**All disjoint.** `bhv:StateSpace`, `bhv:State`, `bhv:TransitionDefinition`, `bhv:TriggerDefinition`, `bhv:GuardDefinition`, `bhv:EffectDefinition`, `bhv:AllowanceDefinition`, `bhv:SelectionPolicy`, `bhv:ActivationPolicy`, `bhv:TriggerKind`, `bhv:TargetKind`, `bhv:AbsorptionPolicy`, `bhv:OperationalProfile`, `bhv:EntryMode`, `bhv:TransitionType`

<!-- start: {"output-file": "spec/behaviour-runtime.ttl"} -->

Every runtime class is disjoint from every other Behaviour class, and the record classes from each other.

**All disjoint.** `bhv:ActRecord`, `bhv:BreachRecord`, `bhv:ExerciseRecord`, `bhv:DeterminationRecord`, `bhv:DeemedFactRecord`, `bhv:AcceptanceRecord`

**All disjoint.** `bhv:StateSpace`, `bhv:State`, `bhv:TransitionDefinition`, `bhv:TriggerDefinition`, `bhv:GuardDefinition`, `bhv:EffectDefinition`, `bhv:AllowanceDefinition`, `bhv:SelectionPolicy`, `bhv:ActivationPolicy`, `bhv:TriggerKind`, `bhv:TargetKind`, `bhv:AbsorptionPolicy`, `bhv:OperationalProfile`, `bhv:EntryMode`, `bhv:TransitionType`, `bhv:Stimulus`, `bhv:TransitionExecution`, `bhv:EffectApplication`, `bhv:StateOccupancy`, `bhv:AllowanceAccount`, `bhv:Occasion`, `bhv:Record`

<!-- end -->

### 6.6 Other Axioms

The deprecation flags and the document each vocabulary individual is defined by, which the entries and tables above do not express.

```turtle-spec
bhv:AllowanceDefinition owl:deprecated true .
```

```turtle-spec
# @output-file "spec/behaviour-runtime.ttl"
bhv:AllowanceAccount owl:deprecated true .
bhv:AcceptanceRecord owl:deprecated true .
bhv:availableBalance owl:deprecated true .
bhv:accepted owl:deprecated true .
```

```turtle-vocab
bhv:B-P1 rdfs:isDefinedBy <https://www.nebularis.org/neuro-semantic/behaviour-vocab> .
bhv:B-P2 rdfs:isDefinedBy <https://www.nebularis.org/neuro-semantic/behaviour-vocab> .
bhv:OccasionStates rdfs:isDefinedBy <https://www.nebularis.org/neuro-semantic/behaviour-vocab> .
bhv:LiveStates rdfs:isDefinedBy <https://www.nebularis.org/neuro-semantic/behaviour-vocab> .
```

### 6.7 Axiom Index

Every restriction marked OWL only, except `bhv:State`'s, is also checked by the hand-written shapes of 7.1.

<!-- start: {"generated": "axiom-index"} -->

| Term | Kind | Summary |
|---|---|---|
| `bhv:AbsorptionPolicy` | Class | Disjoint with `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:AcceptanceRecord` | Class | Subclass of `bhv:Record`. Disjoint with `bhv:ActRecord`, `bhv:BreachRecord`, `bhv:DeemedFactRecord`, `bhv:DeterminationRecord`, `bhv:ExerciseRecord`. |
| `bhv:ActRecord` | Class | Subclass of `bhv:Record`. Disjoint with `bhv:AcceptanceRecord`, `bhv:BreachRecord`, `bhv:DeemedFactRecord`, `bhv:DeterminationRecord`, `bhv:ExerciseRecord`. |
| `bhv:ActivationPolicy` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:AllowanceAccount` | Class | Subclass of `fnd:Evidenced`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. Restrictions `bhv:availableBalance` exactly 1 (OWL only), `bhv:tracksAllowance` exactly 1 (OWL only). |
| `bhv:AllowanceDefinition` | Class | Subclass of `fnd:Versioned`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. Restrictions `bhv:absorptionPolicy` exactly 1 (OWL only), `bhv:allowanceSpace` exactly 1 (OWL only). |
| `bhv:BreachRecord` | Class | Subclass of `bhv:Record`. Disjoint with `bhv:AcceptanceRecord`, `bhv:ActRecord`, `bhv:DeemedFactRecord`, `bhv:DeterminationRecord`, `bhv:ExerciseRecord`. |
| `bhv:DeemedFactRecord` | Class | Subclass of `bhv:Record`. Disjoint with `bhv:AcceptanceRecord`, `bhv:ActRecord`, `bhv:BreachRecord`, `bhv:DeterminationRecord`, `bhv:ExerciseRecord`. |
| `bhv:DeterminationRecord` | Class | Subclass of `bhv:Record`. Disjoint with `bhv:AcceptanceRecord`, `bhv:ActRecord`, `bhv:BreachRecord`, `bhv:DeemedFactRecord`, `bhv:ExerciseRecord`. |
| `bhv:EffectApplication` | Class | Subclass of `fnd:Evidenced`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:EffectDefinition` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:EntryMode` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:ExerciseRecord` | Class | Subclass of `bhv:Record`. Disjoint with `bhv:AcceptanceRecord`, `bhv:ActRecord`, `bhv:BreachRecord`, `bhv:DeemedFactRecord`, `bhv:DeterminationRecord`. |
| `bhv:GuardDefinition` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:Occasion` | Class | Subclass of `fnd:Evidenced`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:OperationalProfile` | Class | Subclass of `fnd:Versioned`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:Record` | Class | Subclass of `fnd:Evidenced`, `fnd:TemporallyScoped`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:SelectionPolicy` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:State` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. Restrictions `bhv:inStateSpace` exactly 1 (OWL only). |
| `bhv:StateOccupancy` | Class | Subclass of `fnd:Evidenced`, `fnd:TemporallyScoped`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:StateSpace` | Class | Subclass of `fnd:Versioned`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:Stimulus` | Class | Subclass of `fnd:Evidenced`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:TargetKind` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:TransitionDefinition` | Class | Subclass of `fnd:Versioned`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. Restrictions `bhv:activationPolicy` exactly 1 (OWL only), `bhv:fromState` exactly 1 (OWL only), `bhv:hasTrigger` min 1 (OWL only), `bhv:selectionPolicy` exactly 1 (OWL only), `bhv:toState` exactly 1 (OWL only). |
| `bhv:TransitionExecution` | Class | Subclass of `fnd:Evidenced`. Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionType`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:TransitionType` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TriggerDefinition`, `bhv:TriggerKind`. |
| `bhv:TriggerDefinition` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerKind`. |
| `bhv:TriggerKind` | Class | Disjoint with `bhv:AbsorptionPolicy`, `bhv:ActivationPolicy`, `bhv:AllowanceAccount`, `bhv:AllowanceDefinition`, `bhv:EffectApplication`, `bhv:EffectDefinition`, `bhv:EntryMode`, `bhv:GuardDefinition`, `bhv:Occasion`, `bhv:OperationalProfile`, `bhv:Record`, `bhv:SelectionPolicy`, `bhv:State`, `bhv:StateOccupancy`, `bhv:StateSpace`, `bhv:Stimulus`, `bhv:TargetKind`, `bhv:TransitionDefinition`, `bhv:TransitionExecution`, `bhv:TransitionType`, `bhv:TriggerDefinition`. |
| `bhv:absorptionPolicy` | Object property | Domain `bhv:AllowanceDefinition`. Range `bhv:AbsorptionPolicy`. Functional. |
| `bhv:accepted` | Object property | Domain `bhv:AcceptanceRecord`. Range `fnd:Versioned`. Functional. |
| `bhv:activationPolicy` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:ActivationPolicy`. Functional. |
| `bhv:activity` | Object property | Domain `bhv:ActRecord`. Range `skos:Concept`. Functional. |
| `bhv:actor` | Object property | Domain `bhv:Record`. Range `pty:RoleOccupancy`. |
| `bhv:allowanceSpace` | Object property | Domain `bhv:AllowanceDefinition`. Range `qnt:ValueSpace`. Functional. |
| `bhv:appliesEffect` | Object property | Domain `bhv:EffectApplication`. Range `bhv:EffectDefinition`. Functional. |
| `bhv:availableBalance` | Object property | Domain `bhv:AllowanceAccount`. Range `qnt:Quantity`. Functional. |
| `bhv:causedByStimulus` | Object property | Domain `bhv:TransitionExecution`. Range `bhv:Stimulus`. |
| `bhv:closureReliedOn` | Object property | Domain `bhv:BreachRecord`. |
| `bhv:conditionSatisfied` | Object property | Domain `bhv:DeemedFactRecord`. Range `elg:Condition`. Functional. |
| `bhv:consumesAmount` | Object property | Domain `bhv:EffectDefinition`. Range `qnt:Quantity`. Functional. |
| `bhv:deeming` | Object property | Domain `bhv:DeemedFactRecord`. Functional. |
| `bhv:determinedValue` | Object property | Domain `bhv:DeterminationRecord`. |
| `bhv:determiner` | Object property | Domain `bhv:DeterminationRecord`. Range `pty:RoleOccupancy`. Functional. |
| `bhv:enteredBy` | Object property | Domain `bhv:StateOccupancy`. Range `bhv:TransitionExecution`. Functional. |
| `bhv:entryMode` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:EntryMode`. Functional. |
| `bhv:excludesState` | Object property | Domain `bhv:GuardDefinition`. Range `bhv:State`. |
| `bhv:executedTransition` | Object property | Domain `bhv:TransitionExecution`. Range `bhv:TransitionDefinition`. Functional. |
| `bhv:exercised` | Object property | Domain `bhv:ExerciseRecord`. Functional. |
| `bhv:exitedBy` | Object property | Domain `bhv:StateOccupancy`. Range `bhv:TransitionExecution`. Functional. |
| `bhv:forCase` | Object property | Functional. |
| `bhv:forSubject` | Object property | Domain `bhv:StateOccupancy`. |
| `bhv:fromState` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:State`. Functional. |
| `bhv:fromStimulus` | Object property | Domain `bhv:Record`. Range `bhv:Stimulus`. Functional. |
| `bhv:hasEffect` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:EffectDefinition`. |
| `bhv:hasGuard` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:GuardDefinition`. |
| `bhv:hasTrigger` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:TriggerDefinition`. |
| `bhv:inStateSpace` | Object property | Domain `bhv:State`. Range `bhv:StateSpace`. Functional. |
| `bhv:initialState` | Object property | Domain `bhv:StateSpace`. Range `bhv:State`. Functional. |
| `bhv:matter` | Object property | Domain `bhv:DeterminationRecord`. Functional. |
| `bhv:occasionOf` | Object property | Domain `bhv:Occasion`. Functional. |
| `bhv:occasionParty` | Object property | Domain `bhv:Occasion`. Range `pty:RoleOccupancy`. |
| `bhv:occupiesState` | Object property | Domain `bhv:StateOccupancy`. Range `bhv:State`. Functional. |
| `bhv:ofOccasion` | Object property | Domain `bhv:BreachRecord`. Range `bhv:Occasion`. Functional. |
| `bhv:perOccasionOf` | Object property | Domain `bhv:StateSpace`. |
| `bhv:regionOf` | Object property | Domain `bhv:StateSpace`. Range `bhv:State`. Functional. |
| `bhv:requiresEligibility` | Object property | Domain `bhv:GuardDefinition`. Range `elg:AdmissionProfile`. Functional. |
| `bhv:requiresState` | Object property | Domain `bhv:GuardDefinition`. Range `bhv:State`. |
| `bhv:resetRecurrence` | Object property | Domain `bhv:AllowanceDefinition`. Range `qnt:Recurrence`. Functional. |
| `bhv:resumedFrom` | Object property | Domain `bhv:StateOccupancy`. Range `bhv:StateOccupancy`. Functional. |
| `bhv:selectionPolicy` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:SelectionPolicy`. Functional. |
| `bhv:targetKind` | Object property | Domain `bhv:EffectDefinition`. Range `bhv:TargetKind`. Functional. |
| `bhv:targets` | Object property | Domain `bhv:EffectDefinition`. |
| `bhv:targetsAllowance` | Object property | Domain `bhv:EffectDefinition`. Range `bhv:AllowanceDefinition`. Subproperty of `bhv:targets`. |
| `bhv:targetsOccupancy` | Object property | Domain `bhv:EffectDefinition`. Range `pty:RoleOccupancy`. Subproperty of `bhv:targets`. |
| `bhv:toState` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:State`. Functional. |
| `bhv:tracksAllowance` | Object property | Domain `bhv:AllowanceAccount`. Range `bhv:AllowanceDefinition`. Functional. |
| `bhv:transitionType` | Object property | Domain `bhv:TransitionDefinition`. Range `bhv:TransitionType`. Functional. |
| `bhv:triggerKind` | Object property | Domain `bhv:TriggerDefinition`. Range `bhv:TriggerKind`. Functional. |
| `bhv:usesAllowance` | Object property | Domain `bhv:EffectDefinition`. Range `bhv:AllowanceDefinition`. Functional. |
| `bhv:usesProfile` | Object property | Domain `bhv:TransitionExecution`. Range `bhv:OperationalProfile`. Functional. |
| `bhv:isCurrent` | Datatype property | Domain `bhv:StateOccupancy`. Range `xsd:boolean`. Functional. |
| `bhv:isHypothetical` | Datatype property | Domain `bhv:StateOccupancy`. Range `xsd:boolean`. Functional. |
| `bhv:priority` | Datatype property | Domain `bhv:TransitionDefinition`. Range `xsd:integer`. Functional. |
| `bhv:reasonNotTaken` | Datatype property | Domain `bhv:ExerciseRecord`. Range `xsd:string`. Functional. |
| `bhv:tookEffect` | Datatype property | Domain `bhv:ExerciseRecord`. Range `xsd:boolean`. Functional. |
| `bhv:AllMatches` | Individual | Type `bhv:SelectionPolicy`. |
| `bhv:AllowanceTarget` | Individual | Type `bhv:TargetKind`. |
| `bhv:Arisen` | Individual | Type `bhv:State`. |
| `bhv:B-P1` | Individual | Type `bhv:OperationalProfile`. |
| `bhv:B-P2` | Individual | Type `bhv:OperationalProfile`. |
| `bhv:Breached` | Individual | Type `bhv:State`. |
| `bhv:DeepHistory` | Individual | Type `bhv:EntryMode`. |
| `bhv:DefaultEntry` | Individual | Type `bhv:EntryMode`. |
| `bhv:DeferredActivation` | Individual | Type `bhv:ActivationPolicy`. |
| `bhv:DerivedTrigger` | Individual | Type `bhv:TriggerKind`. |
| `bhv:Ended` | Individual | Type `bhv:State`. |
| `bhv:External` | Individual | Type `bhv:TransitionType`. |
| `bhv:ExternalStimulus` | Individual | Type `bhv:TriggerKind`. |
| `bhv:ImmediateActivation` | Individual | Type `bhv:ActivationPolicy`. |
| `bhv:InstrumentTarget` | Individual | Type `bhv:TargetKind`. |
| `bhv:Internal` | Individual | Type `bhv:TransitionType`. |
| `bhv:Live` | Individual | Type `bhv:State`. |
| `bhv:LiveStates` | Individual | Type `bhv:StateSpace`. |
| `bhv:ManualActivation` | Individual | Type `bhv:ActivationPolicy`. |
| `bhv:OccasionStates` | Individual | Type `bhv:StateSpace`. |
| `bhv:PartyTarget` | Individual | Type `bhv:TargetKind`. |
| `bhv:Pending` | Individual | Type `bhv:State`. |
| `bhv:Performed` | Individual | Type `bhv:State`. |
| `bhv:PriorityOrdered` | Individual | Type `bhv:SelectionPolicy`. |
| `bhv:Proportional` | Individual | Type `bhv:AbsorptionPolicy`. |
| `bhv:ScheduledTrigger` | Individual | Type `bhv:TriggerKind`. |
| `bhv:Sequential` | Individual | Type `bhv:AbsorptionPolicy`. |
| `bhv:ShallowHistory` | Individual | Type `bhv:EntryMode`. |
| `bhv:SingleMatch` | Individual | Type `bhv:SelectionPolicy`. |
| `bhv:Suspended` | Individual | Type `bhv:State`. |

<!-- end -->

## 7. Shapes

### 7.1 Structural shapes

`shapes/structural.ttl` holds the cardinality, typing and subject shapes. Its restrictions on classes are also stated in OWL in section 6.

The target rule is checked without inference: the alternative path names `bhv:targets` and its sub-properties, so an effect targeting an allowance conforms without a reasoner deriving `bhv:targets`. Selection and activation policies stay required on every transition.

<!-- hidden: {"output-file": "shapes/structural.ttl"}
```turtle-shapes
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix bhv:  <https://www.nebularis.org/neuro-semantic/lattice/behaviour#> .
@prefix pty:  <https://www.nebularis.org/neuro-semantic/lattice/party#> .
@prefix fnd:  <https://www.nebularis.org/neuro-semantic/lattice/foundation#> .
@prefix elg:  <https://www.nebularis.org/neuro-semantic/lattice/eligibility#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

bhv:TransitionDefinitionShape a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:property [ sh:path bhv:fromState ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:toState ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:hasTrigger ; sh:minCount 1 ] ;
	sh:property [ sh:path bhv:selectionPolicy ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:activationPolicy ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:entryMode ; sh:maxCount 1 ;
		sh:in ( bhv:DefaultEntry bhv:ShallowHistory bhv:DeepHistory ) ;
		sh:message "A transition has at most one entry mode: default, shallow history or deep history." ] ;
	sh:property [ sh:path bhv:transitionType ; sh:maxCount 1 ;
		sh:in ( bhv:Internal bhv:External ) ;
		sh:message "A transition is Internal or External, at most one." ] .

bhv:TransitionSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:entryMode , bhv:transitionType ;
	sh:class bhv:TransitionDefinition ;
	sh:message "Only a transition definition has an entry mode or a transition type." .

# ---- Regions and occasions -------------------------------------------------------

bhv:RegionShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:regionOf , bhv:perOccasionOf ;
	sh:class bhv:StateSpace ;
	sh:property [ sh:path bhv:regionOf ; sh:maxCount 1 ; sh:class bhv:State ;
		sh:message "A region refines at most one state." ] ;
	sh:message "Only a state space is a region or is instantiated per occasion." .

# ---- Guards that read a state ----------------------------------------------------

bhv:StateGuardShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:requiresState , bhv:excludesState ;
	sh:class bhv:GuardDefinition ;
	sh:property [ sh:path bhv:requiresState ; sh:class bhv:State ] ;
	sh:property [ sh:path bhv:excludesState ; sh:class bhv:State ] ;
	sh:message "Only a guard requires or excludes a state." .

bhv:EffectDefinitionShape a sh:NodeShape ;
	sh:targetClass bhv:EffectDefinition ;
	sh:property [ sh:path bhv:targetKind ; sh:minCount 1 ; sh:maxCount 1 ;
		sh:message "An effect declares exactly one target kind." ] ;
	sh:property [ sh:path [ sh:alternativePath ( bhv:targets bhv:targetsOccupancy bhv:targetsAllowance ) ] ; sh:minCount 1 ;
		sh:message "An effect names at least one target, through bhv:targets or one of its sub-properties." ] .

bhv:AllowanceDefinitionShape a sh:NodeShape ;
	sh:targetClass bhv:AllowanceDefinition ;
	sh:property [ sh:path bhv:allowanceSpace ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:absorptionPolicy ; sh:minCount 1 ; sh:maxCount 1 ] .

bhv:AllowanceAccountShape a sh:NodeShape ;
	sh:targetClass bhv:AllowanceAccount ;
	sh:property [ sh:path bhv:tracksAllowance ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:availableBalance ; sh:minCount 1 ; sh:maxCount 1 ] .

bhv:InitialStateShape a sh:NodeShape ;
	sh:targetClass bhv:StateSpace ;
	sh:property [ sh:path bhv:initialState ; sh:maxCount 1 ; sh:class bhv:State ;
		sh:message "A state space has at most one initial state." ] .

# ---- B6: every state entry is recorded ---------------------------------------

bhv:StateEntryRecordedShape a sh:NodeShape ;
	sh:targetClass bhv:StateOccupancy ;
	sh:or (
		[ sh:path bhv:enteredBy ; sh:minCount 1 ]
		[ sh:path fnd:hasEvidence ; sh:minCount 1 ]
	) ;
	sh:message "A state occupancy names the execution that entered it, or carries evidence (law B6)." ;
	sh:property [ sh:path bhv:enteredBy ; sh:maxCount 1 ; sh:class bhv:TransitionExecution ;
		sh:node [ sh:property [ sh:path bhv:causedByStimulus ; sh:minCount 1 ;
			sh:message "An execution that entered a state names the stimulus that caused it (law B6)." ] ] ] .

bhv:EnteredBySubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:enteredBy , bhv:exitedBy , bhv:resumedFrom ;
	sh:class bhv:StateOccupancy ;
	sh:message "Only a state occupancy is entered, exited or resumed." .

bhv:StateExitRecordedShape a sh:NodeShape ;
	sh:targetClass bhv:StateOccupancy ;
	sh:property [ sh:path bhv:exitedBy ; sh:maxCount 1 ; sh:class bhv:TransitionExecution ;
		sh:node [ sh:property [ sh:path bhv:causedByStimulus ; sh:minCount 1 ] ] ;
		sh:message "An execution that ended a state names the stimulus that caused it (law B6), and an occupancy is ended at most once." ] ;
	sh:property [ sh:path bhv:resumedFrom ; sh:maxCount 1 ; sh:class bhv:StateOccupancy ;
		sh:message "An occupancy resumes at most one earlier occupancy." ] .

# ---- Occasions, with parties fixed at arising (I11) -------------------------------

bhv:OccasionSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:occasionOf , bhv:occasionParty ;
	sh:class bhv:Occasion ;
	sh:message "Only an occasion applies a declaration or has occasion parties." .

bhv:ForCaseSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:forCase ;
	sh:or ( [ sh:class bhv:Occasion ] [ sh:class bhv:ActRecord ] ) ;
	sh:message "Only an occasion or an act record is for a case." .

bhv:OccasionShape a sh:NodeShape ;
	sh:targetClass bhv:Occasion ;
	sh:property [ sh:path bhv:occasionOf ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:forCase ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:occasionParty ; sh:class pty:RoleOccupancy ;
		sh:not [ sh:class fnd:PersistentIdentity ] ;
		sh:message "An occasion's parties are role occupancy versions, fixed at arising, never persistent identities (law I11)." ] .

# ---- Records ----------------------------------------------------------------------

bhv:RecordSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:fromStimulus , bhv:actor ;
	sh:class bhv:Record ;
	sh:message "Only a record comes from a stimulus or names an actor." .

bhv:RecordShape a sh:NodeShape ;
	sh:targetClass bhv:Record ;
	sh:property [ sh:path bhv:fromStimulus ; sh:maxCount 1 ; sh:class bhv:Stimulus ] ;
	sh:property [ sh:path bhv:actor ; sh:class pty:RoleOccupancy ] .

bhv:ActRecordSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:activity ; sh:class bhv:ActRecord ;
	sh:message "Only an act record names an activity." .
bhv:ActRecordShape a sh:NodeShape ;
	sh:targetClass bhv:ActRecord ;
	sh:property [ sh:path bhv:activity ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI ] ;
	sh:property [ sh:path bhv:forCase ; sh:minCount 1 ; sh:maxCount 1 ] .

bhv:BreachRecordSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:ofOccasion , bhv:closureReliedOn ; sh:class bhv:BreachRecord ;
	sh:message "Only a breach record names an occasion or a closure relied on." .
bhv:BreachRecordShape a sh:NodeShape ;
	sh:targetClass bhv:BreachRecord ;
	sh:property [ sh:path bhv:ofOccasion ; sh:minCount 1 ; sh:maxCount 1 ; sh:class bhv:Occasion ] .

bhv:ExerciseRecordSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:exercised , bhv:tookEffect , bhv:reasonNotTaken ; sh:class bhv:ExerciseRecord ;
	sh:message "Only an exercise record names what was exercised and whether it took effect." .
bhv:ExerciseRecordShape a sh:NodeShape ;
	sh:targetClass bhv:ExerciseRecord ;
	sh:property [ sh:path bhv:exercised ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:tookEffect ; sh:minCount 1 ; sh:maxCount 1 ; sh:datatype xsd:boolean ] ;
	sh:property [ sh:path bhv:reasonNotTaken ; sh:maxCount 1 ; sh:datatype xsd:string ] .

bhv:DeterminationRecordSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:matter , bhv:determiner , bhv:determinedValue ; sh:class bhv:DeterminationRecord ;
	sh:message "Only a determination record names a matter, a determiner or a determined value." .
bhv:DeterminationRecordShape a sh:NodeShape ;
	sh:targetClass bhv:DeterminationRecord ;
	sh:property [ sh:path bhv:matter ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:determiner ; sh:minCount 1 ; sh:maxCount 1 ; sh:class pty:RoleOccupancy ] ;
	sh:property [ sh:path bhv:determinedValue ; sh:minCount 1 ] .

bhv:DeemedFactRecordSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:deeming , bhv:conditionSatisfied ; sh:class bhv:DeemedFactRecord ;
	sh:message "Only a deemed-fact record names a deeming or the condition satisfied." .
bhv:DeemedFactRecordShape a sh:NodeShape ;
	sh:targetClass bhv:DeemedFactRecord ;
	sh:property [ sh:path bhv:deeming ; sh:minCount 1 ; sh:maxCount 1 ] ;
	sh:property [ sh:path bhv:conditionSatisfied ; sh:maxCount 1 ; sh:class elg:Condition ] .

bhv:AcceptanceRecordSubjectShape a sh:NodeShape ;
	sh:targetSubjectsOf bhv:accepted ; sh:class bhv:AcceptanceRecord ;
	sh:message "Only an acceptance record names a version accepted." .
bhv:AcceptanceRecordShape a sh:NodeShape ;
	sh:targetClass bhv:AcceptanceRecord ;
	sh:property [ sh:path bhv:accepted ; sh:minCount 1 ; sh:maxCount 1 ; sh:class fnd:Versioned ] ;
	sh:property [ sh:path bhv:actor ; sh:minCount 1 ] .
bhv:AcceptanceRecordDeprecatedShape a sh:NodeShape ;
	sh:targetClass bhv:AcceptanceRecord ;
	sh:severity sh:Warning ;
	sh:not [ sh:class bhv:AcceptanceRecord ] ;
	sh:message "bhv:AcceptanceRecord is deprecated and will be removed in a later release: a party's acceptance of a version is a fact of the layer above, from which agreement is read (§5.2)." .
```
-->

### 7.2 Constraints

`shapes/constraints.ttl` adds the checks that need SPARQL: an initial state belongs to its own space, an occupancy of an occasion state, or of a state nested in one, is derived from a record (law B1), and the nested-state rules of section 5.3: regions nest without a cycle, history targets a composite, only a self-transition is internal, one tree per transition and closed refinements (B9), `AllMatches` only on internal transitions with distinct priorities, one selection policy among state-changing competitors, resumption as history (B5) and a well-formed configuration (B11).

<!-- hidden: {"output-file": "shapes/constraints.ttl"}
```turtle-shapes
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix bhv:  <https://www.nebularis.org/neuro-semantic/lattice/behaviour#> .

bhv:PriorityOrderedNeedsPriority a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "PriorityOrdered transitions must declare bhv:priority." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this WHERE {
				$this bhv:selectionPolicy bhv:PriorityOrdered .
				FILTER NOT EXISTS { $this bhv:priority ?p }
			}
		"""
	] .

bhv:SequentialOnlyAtGate3 a sh:NodeShape ;
	sh:targetClass bhv:AllowanceDefinition ;
	sh:sparql [
		sh:message "Only bhv:Sequential absorption is supported. bhv:Proportional is declared and not yet usable." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this WHERE {
				$this bhv:absorptionPolicy bhv:Proportional .
			}
		"""
	] .

bhv:AllowanceTargetRequiresTargetedAllowance a sh:NodeShape ;
	sh:targetClass bhv:EffectDefinition ;
	sh:sparql [
		sh:message "An effect with bhv:AllowanceTarget must declare bhv:targetsAllowance." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this WHERE {
				$this bhv:targetKind bhv:AllowanceTarget .
				FILTER NOT EXISTS { $this bhv:targetsAllowance ?allowance }
			}
		"""
	] .

bhv:HypotheticalStateIsolation a sh:NodeShape ;
	sh:targetClass bhv:StateOccupancy ;
	sh:property [ sh:path bhv:isHypothetical ; sh:minCount 1 ; sh:maxCount 1 ] .

bhv:SingleCurrentOccupancyPerStateSpace a sh:NodeShape ;
	sh:targetClass bhv:StateOccupancy ;
	sh:sparql [
		sh:message "A non-hypothetical subject may not have more than one current state occupancy in the same state space." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this WHERE {
				$this bhv:forSubject ?subject ;
					  bhv:occupiesState ?state1 ;
					  bhv:isHypothetical false ;
					  bhv:isCurrent true .
				?state1 bhv:inStateSpace ?space .
				?other bhv:forSubject ?subject ;
					   bhv:occupiesState ?state2 ;
					   bhv:isHypothetical false ;
					   bhv:isCurrent true .
				?state2 bhv:inStateSpace ?space .
				FILTER (?other != $this)
			}
		"""
	] .

bhv:InitialStateInItsSpace a sh:NodeShape ;
	sh:targetSubjectsOf bhv:initialState ;
	sh:sparql [
		sh:message "A state space's initial state is one of its own states." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this WHERE {
				$this bhv:initialState ?state .
				FILTER NOT EXISTS { ?state bhv:inStateSpace $this }
			}
		"""
	] .

bhv:OccasionOccupancyDerived a sh:NodeShape ;
	sh:targetClass bhv:StateOccupancy ;
	sh:sparql [
		sh:message "An occupancy of an occasion state, or of a state nested in one, is a derived artefact, derived from at least one record (law B1)." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			PREFIX fnd: <https://www.nebularis.org/neuro-semantic/lattice/foundation#>
			PREFIX prov: <http://www.w3.org/ns/prov#>
			PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
			SELECT $this WHERE {
				$this bhv:occupiesState ?state .
				?state bhv:inStateSpace/(bhv:regionOf/bhv:inStateSpace)* bhv:OccasionStates .
				FILTER NOT EXISTS {
					$this a fnd:DerivedArtefact ; prov:wasDerivedFrom ?record .
					?record a/rdfs:subClassOf* bhv:Record .
				}
			}
		"""
	] .

# ---- Nested states, history and concurrent regimes -------

bhv:RegionsNestWithoutCycle a sh:NodeShape ;
	sh:targetClass bhv:State ;
	sh:sparql [
		sh:message "A state does not contain itself through its regions." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this (bhv:inStateSpace/bhv:regionOf)+ $this .
				BIND ($this AS ?value)
			}
		"""
	] .

bhv:HistoryNeedsAComposite a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "A transition entering by history targets a state with a region." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:entryMode ?value ; bhv:toState ?target .
				FILTER (?value IN (bhv:ShallowHistory, bhv:DeepHistory))
				FILTER NOT EXISTS { ?region bhv:regionOf ?target }
			}
		"""
	] .

bhv:InternalOnlyOnItself a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "Only a transition from a state to itself can be internal." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:transitionType bhv:Internal ; bhv:fromState ?from ; bhv:toState ?value .
				FILTER (?from != ?value)
			}
		"""
	] .

bhv:OneTreePerTransition a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "A transition's source and target belong to one top-level state space (law B9)." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:fromState ?from ; bhv:toState ?to .
				?from bhv:inStateSpace/(bhv:regionOf/bhv:inStateSpace)* ?value . FILTER NOT EXISTS { ?value bhv:regionOf ?p1 }
				?to bhv:inStateSpace/(bhv:regionOf/bhv:inStateSpace)* ?root . FILTER NOT EXISTS { ?root bhv:regionOf ?p2 }
				FILTER (?value != ?root)
			}
		"""
	] .

bhv:RefinementsAreClosed a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "A transition declared in a refinement of an occasion state stays inside that refinement (law B9)." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:fromState|bhv:toState ?inside .
				?inside bhv:inStateSpace/(bhv:regionOf/bhv:inStateSpace)* ?value .
				?value bhv:regionOf ?core ; bhv:perOccasionOf ?declaration .
				$this bhv:fromState|bhv:toState ?other .
				FILTER NOT EXISTS { ?other bhv:inStateSpace/(bhv:regionOf/bhv:inStateSpace)* ?value }
			}
		"""
	] .

bhv:AllMatchesOnlyInternal a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "AllMatches applies only to internal transitions: every enabled one fires, in descending priority, without leaving the state." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:selectionPolicy bhv:AllMatches ; bhv:fromState ?from ; bhv:toState ?to .
				FILTER (?from != ?to || EXISTS { $this bhv:transitionType bhv:External })
				BIND (?to AS ?value)
			}
		"""
	] .

bhv:AllMatchesNeedsDistinctPriorities a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "AllMatches transitions from one state on one trigger each declare a priority, and no two the same." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:selectionPolicy bhv:AllMatches .
				{ FILTER NOT EXISTS { $this bhv:priority ?any } BIND ($this AS ?value) }
				UNION
				{ $this bhv:fromState ?from ; bhv:hasTrigger ?trigger ; bhv:priority ?p .
				  ?value bhv:selectionPolicy bhv:AllMatches ; bhv:fromState ?from ; bhv:hasTrigger ?trigger ; bhv:priority ?p .
				  FILTER (?value != $this) }
			}
		"""
	] .

bhv:CompetitorsAgreeOnPolicy a sh:NodeShape ;
	sh:targetClass bhv:TransitionDefinition ;
	sh:sparql [
		sh:message "State-changing transitions from one state on one trigger declare the same selection policy." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:fromState ?from ; bhv:toState ?to ; bhv:hasTrigger ?trigger ; bhv:selectionPolicy ?mine .
				?value bhv:fromState ?from ; bhv:toState ?to2 ; bhv:hasTrigger ?trigger ; bhv:selectionPolicy ?theirs .
				FILTER (?value != $this && ?mine != ?theirs)
				FILTER (?from != ?to || EXISTS { $this bhv:transitionType bhv:External })
				FILTER (?from != ?to2 || EXISTS { ?value bhv:transitionType bhv:External })
			}
		"""
	] .

bhv:ResumptionIsHistory a sh:NodeShape ;
	sh:targetSubjectsOf bhv:resumedFrom ;
	sh:sparql [
		sh:message "A resumed occupancy is of the same subject and state as an occupancy that was exited, and was entered by a history transition or by the evaluator (law B5)." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:resumedFrom ?value .
				FILTER (
					NOT EXISTS { $this bhv:occupiesState ?s . ?value bhv:occupiesState ?s }
					|| NOT EXISTS { $this bhv:forSubject ?x . ?value bhv:forSubject ?x }
					|| NOT EXISTS { ?value bhv:exitedBy ?exit }
					|| NOT EXISTS { $this bhv:enteredBy ?entry .
						FILTER (NOT EXISTS { ?entry bhv:executedTransition ?t }
							|| EXISTS { ?entry bhv:executedTransition/bhv:entryMode ?m . FILTER (?m IN (bhv:ShallowHistory, bhv:DeepHistory)) }) }
				)
			}
		"""
	] .

bhv:NestedStateNeedsItsParent a sh:NodeShape ;
	sh:targetClass bhv:StateOccupancy ;
	sh:sparql [
		sh:message "A current occupancy of a nested state has a current occupancy of the parent state, for the same subject (law B11)." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:isCurrent true ; bhv:isHypothetical false ;
					bhv:forSubject ?subject ; bhv:occupiesState ?state .
				?state bhv:inStateSpace/bhv:regionOf ?value .
				FILTER NOT EXISTS {
					?parent bhv:forSubject ?subject ; bhv:occupiesState ?value ;
						bhv:isCurrent true ; bhv:isHypothetical false }
			}
		"""
	] .

bhv:OccupiedCompositeFillsItsRegions a sh:NodeShape ;
	sh:targetClass bhv:StateOccupancy ;
	sh:sparql [
		sh:message "A current occupancy of a composite state has a current state in each of its regions that applies to the subject (law B11)." ;
		sh:select """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			SELECT $this ?value WHERE {
				$this bhv:isCurrent true ; bhv:isHypothetical false ;
					bhv:forSubject ?subject ; bhv:occupiesState ?state .
				?value bhv:regionOf ?state .
				FILTER (NOT EXISTS { ?value bhv:perOccasionOf ?d }
					|| EXISTS { ?value bhv:perOccasionOf ?d2 . ?subject bhv:occasionOf ?d2 })
				FILTER NOT EXISTS {
					?child bhv:forSubject ?subject ; bhv:occupiesState ?inner ;
						bhv:isCurrent true ; bhv:isHypothetical false .
					?inner bhv:inStateSpace ?value }
			}
		"""
	] .
```
-->

### 7.3 Rules

`shapes/rules.ttl` holds one rule, which materialises the effect of an execution's transition as `bhv:appliesEffect` on the execution.

<!-- hidden: {"output-file": "shapes/rules.ttl"}
```turtle-shapes
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix bhv:  <https://www.nebularis.org/neuro-semantic/lattice/behaviour#> .

bhv:MaterialiseExecutionEffectLink a sh:NodeShape ;
	sh:targetClass bhv:TransitionExecution ;
	sh:rule [
		a sh:SPARQLRule ;
		sh:construct """
			PREFIX bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#>
			CONSTRUCT {
				$this bhv:appliesEffect ?effect .
			}
			WHERE {
				$this bhv:executedTransition ?transition .
				?transition bhv:hasEffect ?effect .
			}
		"""
	] .
```
-->

## 8. Examples

### 8.1 Example files

Examples are authored in:

- `ontology/behaviour/examples/state-transition.ttl`
- `ontology/behaviour/examples/sequential-allowance.ttl`
- `ontology/behaviour/examples/adverse-event-occasion.ttl`: an occasion of a reporting duty that arises on an event and is breached when its window closes, each state derived from its record
- `ontology/behaviour/examples/licence-suspension.ttl`: a state space with an initial state, exercise records that took effect and one that did not, each naming the exercise it is about, and determination and deemed-fact records. A party's acceptance of a version is an assent of the layer above, so the example no longer keeps an acceptance record
- eight worked state machines for nested states, history, internal transitions and concurrent regimes, each taken in turn below

```turtle-example
@prefix bhv: <https://www.nebularis.org/neuro-semantic/lattice/behaviour#> .
@prefix ex:  <https://example.org/lattice/behaviour/> .

ex:exec-1 a bhv:TransitionExecution .
```

Each example below is a full configuration and a full record of what happened, in `examples/`. Every occupancy names the execution that entered it and the one that ended it, every execution names its stimulus, and every occupancy has its valid time. The sections show the statechart, the configuration that matters in Turtle, the occupancies as a timeline, and what the example proves.

Relations gated on states belong to the layer above. The examples point at them with `ex:` names and describe them in words, since Behaviour names no term of a higher layer (B7).

| Section | Example | Construct |
|---|---|---|
| 8.2 | [`covenant-default.ttl`](examples/covenant-default.ttl) | a compound state, default entry, leaving from a composite |
| 8.3 | [`run-off.ttl`](examples/run-off.ttl) | a parallel state, regions moving independently, all ending together |
| 8.4 | [`standstill.ttl`](examples/standstill.ttl) | three levels, deep history and shallow history |
| 8.5 | [`garden-leave.ttl`](examples/garden-leave.ttl) | separate regimes instead of nesting, a guard reading a state, an external self-transition |
| 8.6 | [`force-majeure.ttl`](examples/force-majeure.ttl) | overlapping regimes acting on each other through an exercise |
| 8.7 | [`occasion-refinement.ttl`](examples/occasion-refinement.ttl) | refining `bhv:Arisen`, suspension and reinstatement into `bhv:Live` |
| 8.8 | [`disputed-occasion.ttl`](examples/disputed-occasion.ttl) | a regime per occasion |
| 8.9 | [`ordered-draws.ttl`](examples/ordered-draws.ttl) | `AllMatches` over internal transitions, then a state change, in one pass |

### 8.2 A cure period within default

A facility tests a leverage covenant each quarter. A failed test puts it in default, which starts with a cure period of 20 business days and is then uncured. The lenders may accelerate only once it is uncured. Meeting the covenant again cures the default from either stage.

The cure period passes the first test of section 5.3: it means nothing outside a default. So default is compound.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Performing
    Performing --> InDefault : covenant breached
    state InDefault {
        [*] --> CurePeriod
        CurePeriod --> Uncured : 20 business days after entry
    }
    InDefault --> Performing : covenant met again
```

The region is a state space naming its parent. The cure leaves from the composite, so it ends whichever stage holds:

```turtle-example
ex:default-stages a bhv:StateSpace ;
    bhv:regionOf ex:default ;
    bhv:initialState ex:cure-period .

ex:cure a bhv:TransitionDefinition ;
    bhv:fromState ex:default ;
    bhv:toState ex:performing ;
    bhv:hasTrigger ex:on-covenant-met ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .
```

```mermaid
gantt
    title The facility's occupancies (acceleration available in the critical bar)
    dateFormat YYYY-MM-DD
    axisFormat %b
    section covenant regime
    performing          : 2027-01-01, 2027-03-31
    default             : 2027-03-31, 2027-05-15
    performing          : 2027-05-15, 2027-09-30
    default             : 2027-09-30, 2027-10-20
    performing (current): 2027-10-20, 2027-12-31
    section default stages
    cure period         : 2027-03-31, 2027-04-28
    uncured             : crit, 2027-04-28, 2027-05-15
    cure period         : 2027-09-30, 2027-10-20
```

| Date | Stimulus | Exited | Entered |
|---|---|---|---|
| 2027-01-01 | takes effect | | performing, with evidence |
| 2027-03-31 | Q1 test failed | performing | default and cure period, by one execution |
| 2027-04-28 | 20 business days pass | cure period | uncured |
| 2027-05-15 | equity cure | uncured, then default | performing |
| 2027-09-30 | Q3 test failed | performing | default, cure period |
| 2027-10-20 | cured within the cure period | cure period, then default | performing |

**Proves:** entry into a composite enters its initial stage with it (B6 names one execution for both), and a transition from a composite ends its stages first, deepest first.

### 8.3 Run-off as a parallel state

A terminated binding authority goes into run-off for six years. The coverholder keeps servicing claims and collecting premium. The insurer may suspend and reinstate claims authority while premium collection runs on. When run-off ends, both end.

Both machines pass the exit test, and each runs on its own, so run-off has two regions.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Active
    Active --> RunOff : terminated
    state RunOff {
        [*] --> Servicing
        Servicing --> ServicingSuspended : claims authority suspended
        ServicingSuspended --> Servicing : reinstated
        --
        [*] --> Collecting
        Collecting --> Collected : all premium collected
    }
    RunOff --> Closed : six years after entry
```

Two regions name the same state, which makes it parallel:

```turtle-example
ex:claims-servicing a bhv:StateSpace ;
    bhv:regionOf ex:run-off ;
    bhv:initialState ex:servicing .

ex:premium-collection a bhv:StateSpace ;
    bhv:regionOf ex:run-off ;
    bhv:initialState ex:collecting .
```

```mermaid
gantt
    title The authority's occupancies
    dateFormat YYYY-MM-DD
    axisFormat %Y
    section authority regime
    active              : 2027-01-01, 2027-12-31
    run-off             : 2027-12-31, 2033-12-31
    closed (current)    : 2033-12-31, 2034-06-30
    section claims servicing
    servicing           : 2027-12-31, 2028-03-01
    suspended           : crit, 2028-03-01, 2028-06-15
    servicing           : 2028-06-15, 2033-12-31
    section premium collection
    collecting          : 2027-12-31, 2028-05-01
    collected           : 2028-05-01, 2033-12-31
```

**Proves:** one execution enters a parallel state and every region's initial state. Each region holds exactly one current state while its parent holds (B11). Leaving the parent ends both regions' states, then the parent, with one execution.

### 8.4 Standstill: deep and shallow history

Two facilities on the same terms fall into default, let the cure period run out, and agree a standstill. Facility A's standstill expires and it resumes exactly where it was: uncured. Facility B's lenders reinstate it early with a fresh cure period: it returns to default, but its stages start again.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Operative
    state Operative {
        [*] --> InForce
        InForce --> InDefault : covenant breached
        state InDefault {
            [*] --> CurePeriod
            CurePeriod --> Uncured : 20 business days
        }
        InDefault --> InForce : cured
    }
    Operative --> Standstill : standstill agreed
    Standstill --> Operative : expires (DeepHistory)
    Standstill --> Operative : lenders reinstate (ShallowHistory)
```

History is declared on each returning transition, not on `Operative`:

```turtle-example
ex:standstill-expires a bhv:TransitionDefinition ;
    bhv:fromState ex:standstill ;
    bhv:toState ex:operative ;
    bhv:entryMode bhv:DeepHistory ;
    bhv:hasTrigger ex:on-standstill-expiry ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .

ex:reinstate-with-fresh-cure a bhv:TransitionDefinition ;
    bhv:fromState ex:standstill ;
    bhv:toState ex:operative ;
    bhv:entryMode bhv:ShallowHistory ;
    bhv:hasTrigger ex:on-reinstatement ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .
```

The standstill's execution ends three occupancies. Facility A's return resumes each of them:

```turtle-example
ex:a-occ-uncured-1 a bhv:StateOccupancy ;
    bhv:forSubject ex:facility-a ;
    bhv:occupiesState ex:uncured ;
    bhv:enteredBy ex:a-exec-2 ;
    bhv:exitedBy ex:a-exec-3 .          # the standstill

ex:a-occ-uncured-2 a bhv:StateOccupancy ;
    bhv:forSubject ex:facility-a ;
    bhv:occupiesState ex:uncured ;
    bhv:enteredBy ex:a-exec-4 ;         # the expiry, DeepHistory
    bhv:resumedFrom ex:a-occ-uncured-1 .
```

```mermaid
gantt
    title Facility A (deep) and facility B (shallow)
    dateFormat YYYY-MM-DD
    axisFormat %b
    section A: regime
    operative           : 2027-01-01, 2027-05-10
    standstill          : 2027-05-10, 2027-08-10
    operative (resumed) : 2027-08-10, 2027-10-31
    section A: stages
    in force            : 2027-01-01, 2027-03-31
    default             : 2027-03-31, 2027-05-10
    default (resumed)   : 2027-08-10, 2027-10-31
    section A: default stages
    cure period         : 2027-03-31, 2027-04-28
    uncured             : crit, 2027-04-28, 2027-05-10
    uncured (resumed)   : crit, 2027-08-10, 2027-10-31
    section B: regime
    operative           : 2027-01-01, 2027-05-10
    standstill          : 2027-05-10, 2027-07-01
    operative (resumed) : 2027-07-01, 2027-10-31
    section B: stages
    in force            : 2027-01-01, 2027-03-31
    default             : 2027-03-31, 2027-05-10
    default (resumed)   : 2027-07-01, 2027-10-31
    section B: default stages
    cure period         : 2027-03-31, 2027-04-28
    uncured             : crit, 2027-04-28, 2027-05-10
    fresh cure period   : 2027-07-01, 2027-07-29
```

**Proves:** history stores nothing of its own. It reads what the target's last exit ended (`bhv:exitedBy`), and each resumed occupancy points back with `bhv:resumedFrom` (B5). Deep history restores every level. Shallow history restores one level and enters the rest by default, so facility B's fresh cure period resumes nothing.

### 8.5 Garden leave: separate regimes, not nesting

An employment has a termination regime and an attendance regime. Garden leave can start with no notice given, notice can be served during garden leave, and garden leave depends on no stage of notice. None of the tests of section 5.3 holds, so the two are separate regimes on one subject.

```mermaid
stateDiagram-v2
    direction LR
    state "termination regime" as T
    state T {
        [*] --> InForce
        InForce --> Notice : notice served
        Notice --> Notice : notice re-served (External)
        Notice --> InForce : notice withdrawn
        Notice --> Terminated : 3 months after entry
    }
    state "attendance regime" as A
    state A {
        [*] --> Working
        Working --> GardenLeave : placed on garden leave
        GardenLeave --> Working : recalled, or notice withdrawn
    }
```

Two contracts differ only in their attendance regime. Ben's allows garden leave only during notice, which is a guard reading the other regime, and ends it when notice is withdrawn, which is a transition on the same trigger as the withdrawal:

```turtle-example
ex:only-during-notice a bhv:GuardDefinition ;
    bhv:requiresState ex:notice .

ex:b-place-on-garden-leave a bhv:TransitionDefinition ;
    bhv:fromState ex:b-working ;
    bhv:toState ex:b-garden-leave ;
    bhv:hasTrigger ex:on-garden-leave-directed ;
    bhv:hasGuard ex:only-during-notice ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .

ex:b-end-garden-leave-on-withdrawal a bhv:TransitionDefinition ;
    bhv:fromState ex:b-garden-leave ;
    bhv:toState ex:b-working ;
    bhv:hasTrigger ex:on-notice-withdrawn ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .
```

Re-serving notice must restart the three months, which are anchored on entry, so it is external:

```turtle-example
ex:re-serve-notice a bhv:TransitionDefinition ;
    bhv:fromState ex:notice ;
    bhv:toState ex:notice ;
    bhv:transitionType bhv:External ;
    bhv:hasTrigger ex:on-notice-served ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .
```

```mermaid
gantt
    title Ada (garden leave first) and Ben (notice first, then withdrawn)
    dateFormat YYYY-MM-DD
    axisFormat %b
    section Ada: termination
    in force            : 2027-01-04, 2027-02-15
    notice              : 2027-02-15, 2027-03-01
    notice (re-served)  : 2027-03-01, 2027-06-01
    terminated          : 2027-06-01, 2027-07-01
    section Ada: attendance
    working             : 2027-01-04, 2027-02-01
    garden leave        : crit, 2027-02-01, 2027-07-01
    section Ben: termination
    in force            : 2027-01-04, 2027-02-01
    notice              : 2027-02-01, 2027-03-01
    in force            : 2027-03-01, 2027-07-01
    section Ben: attendance
    working             : 2027-01-04, 2027-02-03
    garden leave        : crit, 2027-02-03, 2027-03-01
    working             : 2027-03-01, 2027-07-01
```

On 2027-01-20 the employer tried to put Ben on garden leave before any notice. The guard failed: no execution, no occupancy, and an exercise record with `bhv:tookEffect false` and its reason. On 2027-03-01 one stimulus took a transition in each of Ben's regimes, in one pass.

**Proves:** a dependency between regimes is a guard or a trigger, and either order of events is an ordinary configuration. An external self-transition gives a new occupancy and a new entry time. An internal one would not.

### 8.6 Force majeure overlapping notice

A supply agreement has a termination regime and a force majeure regime. A flood stops the supplier. While it continues the buyer serves notice for convenience. When the force majeure has lasted 90 days it is prolonged, and the buyer terminates at once for prolonged force majeure.

```mermaid
stateDiagram-v2
    direction LR
    state "termination regime" as T
    state T {
        [*] --> InForce
        InForce --> Notice : notice for convenience
        Notice --> Terminated : 60 days after entry
        InForce --> Terminated : terminated for prolonged force majeure
        Notice --> Terminated : terminated for prolonged force majeure
    }
    state "force majeure regime" as F
    state F {
        [*] --> Normal
        Normal --> ForceMajeure : event notified
        ForceMajeure --> Prolonged : 90 days after entry
        ForceMajeure --> Normal : event ends
        Prolonged --> Normal : event ends
    }
```

The regimes do not refer to each other. The power to terminate for prolonged force majeure is gated on `ex:prolonged` by the layer above, and its exercise is the termination regime's trigger:

```turtle-example
ex:on-termination-for-force-majeure a bhv:TriggerDefinition ;
    bhv:triggerKind bhv:ExternalStimulus .

ex:terminate-for-force-majeure-on-notice a bhv:TransitionDefinition ;
    bhv:fromState ex:notice ;
    bhv:toState ex:terminated ;
    bhv:hasTrigger ex:on-termination-for-force-majeure ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .
```

```mermaid
gantt
    title The supply agreement's two regimes
    dateFormat YYYY-MM-DD
    axisFormat %b
    section termination
    in force            : 2027-01-01, 2027-04-01
    notice              : 2027-04-01, 2027-04-20
    terminated          : 2027-04-20, 2027-06-30
    section force majeure
    normal              : 2027-01-01, 2027-01-15
    force majeure       : crit, 2027-01-15, 2027-04-15
    prolonged           : crit, 2027-04-15, 2027-06-30
```

The notice's own expiry, due on 2027-05-31, never becomes a stimulus: the notice state was left first. Whether a notice period runs during force majeure is a term of the contract, declared on the expiry trigger by the layer above. This contract says it runs.

**Proves:** concurrent regimes need no ranking. One regime acts on another only through something a party does.

### 8.7 Refining an occasion, and reinstating it

An insurer's duty to indemnify arises for each claim. The deployment refines `bhv:Arisen` with claims handling. Claim 41 is notified, an adjuster appointed, and cover suspended for unpaid premium. On reinstatement the claim returns under assessment, not back to notified.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Live
    state Live {
        [*] --> Pending
        Pending --> Arisen : claim notified (evaluator)
        state Arisen {
            [*] --> Notified
            Notified --> UnderAssessment : adjuster appointed
            UnderAssessment --> Assessed : assessment issued
        }
    }
    Live --> Suspended : cover suspended (evaluator)
    Suspended --> Live : reinstated, DeepHistory (evaluator)
    Arisen --> Performed : claim paid (evaluator)
```

The refinement is a region of the core state, instantiated for one relation's occasions. Its own transitions stay inside it (B9). The evaluator's transitions are not configuration:

```turtle-example
ex:claims-handling a bhv:StateSpace ;
    bhv:regionOf bhv:Arisen ;
    bhv:perOccasionOf ex:indemnify-insured ;
    bhv:initialState ex:notified .

ex:appoint-adjuster a bhv:TransitionDefinition ;
    bhv:fromState ex:notified ;
    bhv:toState ex:under-assessment ;
    bhv:hasTrigger ex:on-adjuster-appointed ;
    bhv:selectionPolicy bhv:SingleMatch ;
    bhv:activationPolicy bhv:ImmediateActivation .
```

```mermaid
gantt
    title Claim 41's occasion
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section occasion states
    Live                : 2027-01-20, 2027-03-01
    Suspended           : crit, 2027-03-01, 2027-03-20
    Live (resumed)      : 2027-03-20, 2027-04-30
    Performed           : 2027-04-30, 2027-05-31
    section live states
    Pending             : 2027-01-20, 2027-02-01
    Arisen              : 2027-02-01, 2027-03-01
    Arisen (resumed)    : 2027-03-20, 2027-04-30
    section claims handling
    notified            : 2027-02-01, 2027-02-10
    under assessment    : 2027-02-10, 2027-03-01
    under assessment (resumed) : 2027-03-20, 2027-04-10
    assessed            : 2027-04-10, 2027-04-30
```

Every occupancy is derived from the record it rests on (B1), the refinement's included.

**Proves:** a deployment can see where an arisen occasion has got to without reaching the evaluator's transitions. Suspension and reinstatement use the same deep history as any other state, so the refinement survives them.

### 8.8 A dispute per occasion

A services agreement obliges the client to pay each invoice within 30 days. A dispute regime runs once per occasion of that duty. Invoice 101 goes unpaid and is disputed, so its occasion is breached and disputed at once until an expert determines it. Invoice 102 is paid on time.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Undisputed
    Undisputed --> Disputed : dispute notice
    Disputed --> Settled : expert's determination
```

```turtle-example
ex:dispute-regime a bhv:StateSpace ;
    bhv:perOccasionOf ex:pay-invoice ;
    bhv:initialState ex:undisputed .
```

```mermaid
gantt
    title Two occasions of one duty, each with its own dispute regime
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section invoice 101: core
    Live (Arisen)       : 2027-03-01, 2027-03-31
    Breached            : crit, 2027-03-31, 2027-06-01
    section invoice 101: dispute
    undisputed          : 2027-03-01, 2027-04-02
    disputed            : crit, 2027-04-02, 2027-05-15
    settled             : 2027-05-15, 2027-06-01
    section invoice 102: core
    Live (Arisen)       : 2027-03-05, 2027-04-04
    Performed           : 2027-04-04, 2027-06-01
    section invoice 102: dispute
    undisputed          : 2027-03-05, 2027-06-01
```

The dispute does not change the occasion's core state: invoice 101 is breached whatever the dispute. What it changes is a consequence the layer above gates on `ex:disputed`, an exclusion of the power to terminate for non-payment, read from the dispute regime of the occasion the breach belongs to.

**Proves:** a regime per occasion keeps each case's history separate, and runs beside the core states without touching them.

### 8.9 Ordered draws in one pass

A licence comes with a prepaid bundle of 3 seats and a quota of 3 low-balance alerts a year. Each seat activation draws a seat, then an alert if the activation leaves fewer than 2 seats, then moves the licence to overage billing once the bundle is empty.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> WithinBundle
    WithinBundle --> WithinBundle : seat activated / draw a seat (priority 20)
    WithinBundle --> WithinBundle : seat activated / draw an alert (priority 10)
    WithinBundle --> OnOverage : seat activated [bundle empty]
```

The two draws are internal transitions under `bhv:AllMatches`, with distinct priorities. The state change is a separate transition on the same trigger, which fires after them:

```turtle-example
ex:draw-a-seat a bhv:TransitionDefinition ;
    bhv:fromState ex:within-bundle ;
    bhv:toState ex:within-bundle ;
    bhv:hasTrigger ex:on-seat-activated ;
    bhv:hasGuard ex:while-a-seat-remains ;
    bhv:hasEffect ex:take-a-seat ;
    bhv:selectionPolicy bhv:AllMatches ;
    bhv:priority 20 ;
    bhv:activationPolicy bhv:ImmediateActivation .

ex:draw-an-alert a bhv:TransitionDefinition ;
    bhv:fromState ex:within-bundle ;
    bhv:toState ex:within-bundle ;
    bhv:hasTrigger ex:on-seat-activated ;
    bhv:hasGuard ex:when-few-seats-remain ;
    bhv:hasEffect ex:send-an-alert ;
    bhv:selectionPolicy bhv:AllMatches ;
    bhv:priority 10 ;
    bhv:activationPolicy bhv:ImmediateActivation .
```

```mermaid
sequenceDiagram
    participant S as activation 2
    participant T1 as draw a seat (20)
    participant B as seat bundle
    participant T2 as draw an alert (10)
    participant Q as alert quota
    S->>T1: guard: bundle at least 1? (2: yes)
    T1->>B: debit 1, bundle 2 to 1
    S->>T2: guard: bundle below 2? (reads 1: yes)
    T2->>Q: debit 1, quota 3 to 2
    Note over S: no state change: bundle not empty
```

| Activation | Seat draw | Alert draw | State change |
|---|---|---|---|
| 1 | bundle 3 to 2 | no: 2 seats remain | no |
| 2 | bundle 2 to 1 | yes: quota 3 to 2 | no |
| 3 | bundle 1 to 0 | yes: quota 2 to 1 | within bundle to on overage |

The licence holds one occupancy of `within-bundle` from taking effect until the third activation: the internal transitions created none.

**Proves:** under `AllMatches` every enabled internal transition fires, in descending priority, each guard reading what the one before it left, and the state change follows in the same pass. A guard reading the bundle as the pass found it would have sent no alert on activation 2. That reading is the parallel environment, which is deferred to a later design of the evaluation context. Either-or consequences, such as "from the bundle, else from overage", are `bhv:PriorityOrdered` instead, where only the highest enabled transition fires.

## 9. Canonicalisation

Not applicable.

## 10. Formalisation

Not applicable.

## 11. Dependencies

Behaviour imports Foundation, Vocabulary, Quantification, Party and Eligibility. Quantification gives an allowance its value space, a consumed amount and a reset recurrence, Party gives the role occupancies that act and are targeted, and Eligibility gives the admission profiles a guard requires.

## 12. Release Notes

- **Unreleased**.
  - no effect. The README follows the literate layout, and generates every spec, vocabulary and shapes file of the layer. Each document gains a `dct:description` and a `dct:creator`. Every class, property and individual has a definition.
  - no effect. Comments, utilities and vocabulary comments no longer name decision records or working documents.
- **0.22.0**, **0.21.2**, **0.21.1** and **0.21.0**. Every document takes the release's number and imports the other layers at it (no effect). No other change.
- **0.20.0**.
  - may invalidate ([ADR-A142](../../docs/architecture/decisions/ADR-A142-meaning-bearing-edges.md)). `bhv:hasTrigger`, `bhv:hasGuard` and `bhv:hasEffect` are `fnd:meaningBearing`, and a transition definition's parts are minted under it (Foundation section 4). Foundation's shape warns on a definition whose part is shared or referenced by identity.
  - may invalidate ([ADR-A131](../../docs/architecture/decisions/ADR-A131-ledger-layer.md)). `bhv:AllowanceAccount`, `bhv:AllowanceDefinition` and `bhv:availableBalance` are deprecated and reported by warning shapes, since a balance is derived from Ledger's postings and never stored and overwritten. They are removed when Behaviour imports Ledger.
- 0.19.0. Every document takes the release's number and imports the other layers at it (no effect). No other change.
- 0.18.0, the first release of the substrate and standalone modules as one set ([ADR-A129](../../docs/architecture/decisions/ADR-A129-one-release-for-the-substrate.md)). Every document of the layer takes the release's number and imports the other layers at it (no effect). The shapes and projection directories no longer carry a `.version` of their own. No other change.
- 0.15.0 (`behaviour`, `behaviour-runtime` and `behaviour-vocab`, breaking): re-pinned to Eligibility 0.12.0, whose set readings decide on completeness only under a closure ([ADR-A105](../../docs/architecture/decisions/ADR-A105-closure-declarations.md)), and the layers re-pinned with it, with no other change.
- 0.14.0 (`behaviour`, `behaviour-runtime` and `behaviour-vocab`, breaking, [ADR-A106](../../docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md) 2026-10-09 addendum): records are findings. `bhv:ExerciseRecord` is the evaluator's finding about an exercise, and `bhv:exercised` names the exercise act, still with no range. `bhv:actor` on an exercise record is deprecated. `bhv:AcceptanceRecord` and `bhv:accepted` are deprecated, to be removed in a later release. Shapes 0.5.0 (additive, a warning): an acceptance record is reported as deprecated. Re-pinned to Quantification 0.8.0 and the layers re-pinned with it.
- 0.13.1 (`behaviour`, `behaviour-runtime` and `behaviour-vocab`, patch): the runtime document is extracted from §5.2 instead of authored as a file, with the same triples, and the three move together ([ADR-A120](../../docs/architecture/decisions/ADR-A120-literate-specs-with-several-documents.md)).
- 0.13.0 (`behaviour`, `behaviour-runtime` and `behaviour-vocab`, breaking): re-pinned to Party 0.8.0, whose shares and composition rules are renamed (`pty:outwardShare`, `pty:inwardShare`, `pty:EachForOwnShare`, `pty:EachForWhole`), and to Eligibility 0.10.0, with no other change ([ADR-A104](../../docs/architecture/decisions/ADR-A104-instrument-terms-and-legal-relations.md) 2026-10-06 addendum).
- 0.12.0 (`behaviour`, `behaviour-runtime` and `behaviour-vocab`): re-pinned to Quantification 0.7.0 and the layers re-pinned with it, with no other change ([ADR-A115](../../docs/architecture/decisions/ADR-A115-quantification-context-values.md)).
- 0.11.0 (`behaviour`, `behaviour-runtime` and `behaviour-vocab`): re-pinned to Foundation 0.4.0 and the layers re-pinned with it, with no other change ([ADR-A114](../../docs/architecture/decisions/ADR-A114-external-and-natural-keys.md)).
- 0.10.0: regions (`bhv:regionOf`), per-occasion spaces (`bhv:perOccasionOf`), entry modes and transition types, guards that read a state, and `bhv:exitedBy` and `bhv:resumedFrom` (`behaviour` and `behaviour-runtime` 0.10.0, additive). `behaviour-vocab` 0.10.0 (breaking): `bhv:Live` becomes the occasion space's initial state, with `bhv:Pending` and `bhv:Arisen` moved into its region `bhv:LiveStates`, so data reading `bhv:inStateSpace bhv:OccasionStates` for those two finds nothing. Shapes 0.4.0 (breaking): the nested-state rules of §5.3, `AllMatches` only on internal transitions with distinct priorities, one selection policy among state-changing competitors, and laws B5, B9 and B11. [ADR-A106](../../docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md) addendum (2026-10-02).
- 0.9.0: occasions, records and `bhv:initialState` added (`behaviour` and `behaviour-runtime` 0.9.0, additive). Shapes 0.3.0 (breaking): every state occupancy must name the execution that entered it or carry evidence (law B6), and an occasion's parties must be role occupancy versions (law I11). [ADR-A106](../../docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md).
- 0.8.0 (breaking): Behaviour no longer imports Instrument, and moves below it. `bhv:targetsElement` is replaced by `bhv:targets`, with no range. `bhv:forSubject` loses its range. A transition needs no effect. The occurrence, execution and state record tiers move to `behaviour-runtime` 0.8.0. `bhv:InstrumentTarget` is deprecated. [ADR-A106](../../docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md).

Breaking versions at major version zero follow [ADR-A113](../../docs/architecture/decisions/ADR-A113-breaking-changes-at-major-version-zero.md). Earlier versions are listed in the [ontology release register](../../docs/architecture/ontology-releases.md).

## 13. Open Issues

- **Proportional absorption is not usable.** `bhv:Proportional` waits for two non-domain motivating examples, an explicit conservation law and cross-profile conformance coverage (section 5.6).
- **The allowance terms are deprecated** and are removed when Behaviour imports Ledger.
- **The projection files are not generated.**
