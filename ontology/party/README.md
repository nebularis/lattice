<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Party Ontology — Description Logic Elements

Literate specification for the Party layer, in the layout of [literate specifications](../../docs/architecture/literate-specifications.md).

---

## 1. Purpose and Scope

Party provides Actor, Role, and the reified qualified-relation individual (Role Occupancy) that connects them, scoped and time-bound. Participation Groups with outward and inward shares and composition rules, Delegation between an accountable role and a performing one, are both built on that reification.

## 2. Namespace and Prefixes

| Document | Ontology IRI | Version IRI | Imports |
|---|---|---|---|
| `spec/party.ttl` | <https://www.nebularis.org/neuro-semantic/party> | <https://www.nebularis.org/neuro-semantic/lattice/party/0.22.0> | <https://www.nebularis.org/neuro-semantic/lattice/foundation/0.22.0> |
| `vocab/party-vocab.ttl` | <https://www.nebularis.org/neuro-semantic/party-vocab> | <https://www.nebularis.org/neuro-semantic/lattice/party-vocab/0.22.0> | <https://www.nebularis.org/neuro-semantic/lattice/party/0.22.0> |

| Prefix | Namespace |
|---|---|
| `pty:` | <https://www.nebularis.org/neuro-semantic/lattice/party#> |
| `fnd:` | <https://www.nebularis.org/neuro-semantic/lattice/foundation#> |

| Identifier | Role | Display name |
|---|---|---|
| <https://github.com/nebularis> | creator | Nebularis |

## 3. Extraction Contract

- Sections 1, 2 and 6 generate `spec/party.ttl` and `vocab/party-vocab.ttl`. Section 6.4's individuals go to the vocabulary document, and the rest of section 6 to the spec document.
- Party has no shape file. Every restriction row of section 6 is asserted in OWL only.
- Extraction rewrites the class diagram (section 4) and the Axiom Index (6.7), which are never edited by hand.
- `turtle-example` blocks are illustrative only.
- `projection/behaviour.ttl` is written by hand and declares nothing yet.

```bash
mise exec -- python tools/literate_extract.py ontology/party/README.md --layer party --root . --check
```

The module's entry in the [repository catalogue](../../repository-catalogue.md) follows.

```toml repository-catalogue
[module]
kind = "substrate"
roles = ["projection", "spec", "vocab"]
imports = ["foundation", "vocabulary", "quantification"]

[module.extract]
spec = ["spec/party.ttl"]
vocab = ["vocab/party-vocab.ttl"]
```

## 4. Overview

A `pty:RoleOccupancy` says that an actor occupies a role, for a period, and can exist before any actor fills it. A `pty:ParticipationGroup` sets occupancies standing together on one side of something, each through a `pty:GroupMembership` that carries its shares. A `pty:Delegation` says that one occupancy performs what another remains accountable for.

The class diagram below is generated from section 6.

<!-- start: {"generated": "class-diagram"} -->

```mermaid
classDiagram
    class Actor
    class CompositionRule
    class Delegation {
        delegatesFrom, exactly one
        delegatesTo, exactly one
    }
    class Evidenced
    class GroupMembership {
        inwardShare (xsd:decimal)
        memberOccupancy, exactly one
        memberOf, exactly one
        outwardShare (xsd:decimal)
    }
    class ParticipationGroup {
        hasCompositionRule, at most one
        hasParticipant, at least one
    }
    class Role
    class RoleOccupancy {
        inRole, exactly one
    }
    class TemporallyScoped
    class Versioned
    Delegation --> RoleOccupancy : delegatesFrom
    Delegation --> RoleOccupancy : delegatesTo
    Evidenced <|-- Delegation
    Evidenced <|-- ParticipationGroup
    Evidenced <|-- RoleOccupancy
    GroupMembership --> ParticipationGroup : memberOf
    GroupMembership --> RoleOccupancy : memberOccupancy
    ParticipationGroup --> CompositionRule : hasCompositionRule
    ParticipationGroup --> GroupMembership : hasParticipant
    RoleOccupancy --> Actor : occupiedBy
    RoleOccupancy --> Role : inRole
    TemporallyScoped <|-- Delegation
    TemporallyScoped <|-- RoleOccupancy
    Versioned <|-- ParticipationGroup
    Versioned <|-- RoleOccupancy
```

<!-- end -->

## 5. Detailed Design

### 5.1 Design decisions

**Role Occupancy has no property pointing back at whatever it's scoped to.** A property such as `pty:withinInstrument` ranging over `ins:Instrument` would make Party depend on a layer above it in the dependency order. Scoping is established entirely from the referencing side.

**`occupiedBy` is optional and `inRole` is required.** This is the formal mechanism behind contingent role occupancy, the case where a role exists in an instrument's design from the outset but no actor occupies it until some event triggers a state change.

**Group membership is its own reified class, not a property on `RoleOccupancy`.** A share is a property of *participating in a specific group*, not of the occupancy in isolation. If an occupancy belonged to more than one group, a share on the occupancy would not say which group it referred to. `GroupMembership` reifies exactly that participation, the same qualified-relation move `RoleOccupancy` itself already makes for Actor-in-Role.

**`Role` and `CompositionRule` are open at the T-box level, with a baseline in the vocabulary document.** This design pattern is common, as in Foundation's `GovernanceState` and Vocabulary's implicit treatment of scheme-contract structure, and [CONTRIBUTING](../../CONTRIBUTING.md) names "role type" and "composition-rule type" specifically as mechanism-intrinsic vocabulary, distinct from the domain-specific vocabulary that goes through Vocabulary's scheme-contract mechanism. Obligor, Obligee, Accountable, and Performing are properties of *how a directed relationship or a delegation works*, in any domain, not of insurance, lending or clinical trials, which is what makes them mechanism-intrinsic rather than something a downstream implementation should have to supply.

**The vocabulary is a baseline, not a closed set.** "Closed" describes what ships by default, not a ceiling nothing may ever cross. A downstream implementation needing an additional composition rule (such as a proportional cap or a layered-cost structure) adds its own named individuals. Role types are no less extensible than composition rules, since both are mechanism-intrinsic baselines a downstream domain may reasonably need to extend, for example with a "Witness" or "Indemnifier" role, without that extension being domain vocabulary in the sense Vocabulary's scheme-contract mechanism exists to gate.

**`Guarantor` is included, and it is the least mechanically complete of the vocabulary.** Unlike Obligor and Obligee (to which Instrument's `ins:obligor` and `ins:obligee` give a direction) and Accountable and Performing (which `Delegation` already formalises), nothing gives Guarantor a mechanism of its own. A guarantee's real content, contingent liability that activates on another occupancy's default, looks like it needs Instrument's Obligation and a Behaviour trigger together, not Party alone.

**Shares and composition rules say how members stand, not what that means.** A member's `outwardShare` is the proportion it stands for towards the other side, and its `inwardShare` the proportion it bears among the members. A group's rule says whether each member stands for its own outward share (`EachForOwnShare`) or for the whole (`EachForWhole`). Party does not say what the proportions are of, or which legal reading applies: several liability, joint and several liability, a subscription line and a contribution arrangement are the readings a layer above gives them (§8.1). Caps on what a member stands for belong to that layer too. Both shares and the rule are optional, since an instrument may be silent, and a layer above may treat silence as undetermined rather than guess.

**Delegation carries no formal scope property.** Formalising a scope property here, even a simple one, would mean either duplicating Eligibility's mechanism or depending on a layer above Party in the order. `Delegation` states only that a performing occupancy discharges an accountable one. Whether a given instance of performance is *within scope* is composed on top, by Eligibility, exactly the way Behaviour composes state transitions on top of Foundation's bare `GovernanceState`.

**`Actor` and `Role` are bare classes, with no Foundation mixins and no internal structure.** Nothing in the established design required an actor's own details to be versioned, or a role to carry properties of its own beyond being what an occupancy points at. Party prescribes no identification fields for an Actor.

**No alignments and no annotation properties of its own.** Party introduces no external-vocabulary dependency the way Vocabulary aligns with SKOS or Foundation aligns with PROV-O. Everything here is either LATTICE-internal or a reuse of Foundation's mixins, and `fnd:utility` is reused unchanged.

### 5.2 Usage notes

Use `fnd:hasEvidence` on a Delegation to record its authorisation, and `fnd:hasTemporalScope` for the covered period. A RoleOccupancy's `fnd:hasTemporalScope` is its validity period.

Neither `delegatesFrom` nor `delegatesTo` is globally functional. The same accountable occupancy may have several delegations over time or in parallel (different scopes to different performers), and the same performing occupancy may discharge obligations delegated from more than one accountable occupancy (one CRO serving several sponsors). Each `Delegation` names exactly one of each, so the multiplicity lives in there being many `Delegation` individuals.

## 6. Description Logic Encoding

### 6.1 Classes

#### `pty:Actor`

**Definition.** A real-world party — a person, an organisation, or any other agent capable of occupying a role.

**Utility.** A real-world party — a person, an organisation, or any other agent. Reference an Actor from a RoleOccupancy's occupiedBy property. Add whatever identifying properties your own domain needs to this class or a subclass of it.

#### `pty:Role`

**Definition.** A capacity in which an actor may occupy a Role Occupancy.

**Utility.** A capacity that a RoleOccupancy is filling, independent of which actor fills it. Use role individuals such as Obligor, Obligee, Accountable, Performing, or Guarantor to type occupancies appropriately.

#### `pty:RoleOccupancy`

**Definition.** An actor's occupancy of a role, reified so it can carry a time scope and exist before it's filled.

**Utility.** Represents one actor's occupancy of one role, for a period of time. Set inRole when the occupancy is created, since the role slot can exist before anyone fills it. Filling it is a new version of the occupancy that carries occupiedBy and supersedes the unfilled one, never an edit of the existing node (Foundation section 4), which may happen later or not at all. If the occupant changes, create a new RoleOccupancy sharing the old one's fnd:hasIdentity and link them with fnd:supersededBy. Use fnd:hasEvidence to record why a particular actor was bound.

**Subclass of.** `fnd:Versioned`, `fnd:Evidenced`, `fnd:TemporallyScoped`

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `pty:inRole` | exactly 1 | OWL | |

#### `pty:ParticipationGroup`

**Definition.** A set of Role Occupancies standing together on one side of something, under at most one composition rule.

**Utility.** A set of Role Occupancies standing together on one side. Give it a hasCompositionRule to say how its members stand towards the other side, and connect members through GroupMembership individuals rather than a direct property. If composition changes, create a new version and link it with fnd:supersededBy.

**Subclass of.** `fnd:Versioned`, `fnd:Evidenced`

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `pty:hasCompositionRule` | max 1 | OWL | |
| `pty:hasParticipant` | min 1 | OWL | |

#### `pty:CompositionRule`

**Definition.** How a Participation Group's members stand towards the other side.

**Utility.** Whether each member stands for its own outward share only (pty:EachForOwnShare) or each stands for the whole (pty:EachForWhole). Named values are declared in vocab/party-vocab.ttl. The legal readings a layer above gives them, such as several or joint and several liability, are that layer's.

#### `pty:GroupMembership`

**Definition.** One Role Occupancy's participation in one Participation Group, carrying that occupancy's shares.

**Utility.** Connects one RoleOccupancy to one ParticipationGroup, with its optional outward and inward shares. Create one for each occupancy added to a group, rather than putting a share directly on the occupancy.

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `pty:memberOccupancy` | exactly 1 | OWL | |
| `pty:memberOf` | exactly 1 | OWL | |

#### `pty:Delegation`

**Definition.** A performing Role Occupancy's discharge of an accountable one, without transferring the accountability itself.

**Utility.** Records that a performing Role Occupancy is carrying out what an accountable one owes, without the accountable occupancy losing its accountability. Set delegatesFrom to the accountable occupancy and delegatesTo to the performing one. If the scope changes materially, create a new Delegation rather than editing this one.

**Subclass of.** `fnd:Evidenced`, `fnd:TemporallyScoped`

**Restrictions.**

| Property | Values | Asserted in | Message |
|---|---|---|---|
| `pty:delegatesFrom` | exactly 1 | OWL | |
| `pty:delegatesTo` | exactly 1 | OWL | |

### 6.2 Object Properties

#### `pty:occupiedBy`

**Definition.** The actor currently occupying a Role Occupancy, if one has been bound yet.

**Utility.** Points a RoleOccupancy at the actor currently occupying it. Leave unset for a role that's designed in but not yet filled — the normal state for a contingent occupancy until something binds an actor to it.

**Domain.** `pty:RoleOccupancy`

**Range.** `pty:Actor`

**Characteristics.** functional

#### `pty:inRole`

**Definition.** The role a Role Occupancy is an occupancy of.

**Utility.** Required, unlike occupiedBy — the role slot is designed in from the outset even when nobody has yet filled it.

**Domain.** `pty:RoleOccupancy`

**Range.** `pty:Role`

**Characteristics.** functional

#### `pty:memberOccupancy`

**Definition.** The Role Occupancy a GroupMembership represents.

**Utility.** Functional and required (§6) — a membership always names exactly one occupancy.

**Domain.** `pty:GroupMembership`

**Range.** `pty:RoleOccupancy`

**Characteristics.** functional

#### `pty:memberOf`

**Definition.** The Participation Group a GroupMembership belongs to.

**Utility.** Functional and required (§6) — a membership always names exactly one group.

**Domain.** `pty:GroupMembership`

**Range.** `pty:ParticipationGroup`

**Characteristics.** functional

#### `pty:hasParticipant`

**Definition.** The inverse of memberOf.

**Utility.** The inverse of memberOf — points a ParticipationGroup at its GroupMembership individuals. Typically used for querying a group's members rather than asserted directly.

**Domain.** `pty:ParticipationGroup`

**Range.** `pty:GroupMembership`

**Inverse of.** `pty:memberOf`

#### `pty:hasCompositionRule`

**Definition.** The rule governing how a Participation Group's members stand towards the other side.

**Utility.** Functional: a group has at most one composition rule. A group whose rule is not stated is silent about how its members stand, which a layer above may treat as undetermined rather than guess.

**Domain.** `pty:ParticipationGroup`

**Range.** `pty:CompositionRule`

**Characteristics.** functional

#### `pty:delegatesFrom`

**Definition.** The accountable Role Occupancy whose performance is being delegated.

**Utility.** Not globally functional — an accountable occupancy may have several delegations over time or in parallel. Each Delegation individual names exactly one (§6). The multiplicity is in there being many Delegation individuals.

**Domain.** `pty:Delegation`

**Range.** `pty:RoleOccupancy`

#### `pty:delegatesTo`

**Definition.** The performing Role Occupancy actually carrying out the delegated obligation.

**Utility.** Points a Delegation at the performing RoleOccupancy that carries out the delegated obligation. One performing occupancy may appear in multiple delegations.

**Domain.** `pty:Delegation`

**Range.** `pty:RoleOccupancy`

### 6.3 Datatype Properties

#### `pty:outwardShare`

**Definition.** The proportion a group member stands for towards the other side, outside the group.

**Utility.** A decimal, 0.4 for 40%. Optional: state it where each member stands for its own proportion (pty:EachForOwnShare), and leave it out where each stands for the whole (pty:EachForWhole) or where the proportion is found later. Where stated for every member of an EachForOwnShare group, the shares sum to 1. What the proportion is of is for the layer that uses the group to say.

**Domain.** `pty:GroupMembership`

**Range.** `xsd:decimal`

**Characteristics.** functional

#### `pty:inwardShare`

**Definition.** The proportion a group member bears among the members of its group.

**Utility.** A decimal, 0.5 for half. Optional: state it only where the members' arrangement among themselves is known. Where stated for every member, the shares sum to 1. What the proportion is of, and what follows from it, is for the layer that uses the group to say.

**Domain.** `pty:GroupMembership`

**Range.** `xsd:decimal`

**Characteristics.** functional

### 6.4 Individuals

The role types and composition rules are the baseline the vocabulary ships with, written to the vocabulary document. They are mechanism-intrinsic, not the domain vocabulary bound through Vocabulary's scheme-contract mechanism, and §5.1 says how they extend. Obligor pairs with Obligee, and a `Delegation`'s `delegatesFrom` side is typed Accountable and its `delegatesTo` side Performing.

| Individual | Type | Label | Definition | Utility |
|---|---|---|---|---|
| `pty:Obligor` | `owl:NamedIndividual`, `pty:Role` | "Obligor"@en | The role of owing an obligation. | The role of owing an obligation. Type a RoleOccupancy with this role when it represents the party who owes something. |
| `pty:Obligee` | `owl:NamedIndividual`, `pty:Role` | "Obligee"@en | The role of being owed an obligation. | The direction-of-obligation counterpart to Obligor. Also the role a contingent occupancy — a third party with no relationship to an instrument until some event binds them in — is typed as, once occupiedBy is eventually set. |
| `pty:Guarantor` | `owl:NamedIndividual`, `pty:Role` | "Guarantor"@en | The role of backing another occupancy's obligation, becoming answerable if that occupancy fails to perform. | The role of backing another occupancy's obligation — becoming answerable if that occupancy fails to perform. Type a RoleOccupancy with this role for a party standing behind someone else's commitment. |
| `pty:Accountable` | `owl:NamedIndividual`, `pty:Role` | "Accountable"@en | The role that remains answerable for an obligation's performance even when a different occupancy actually carries it out. | One side of the delegation split formalised by pty:Delegation. Accountability does not transfer to a Performing occupancy even when performance does. |
| `pty:Performing` | `owl:NamedIndividual`, `pty:Role` | "Performing"@en | The role that actually carries out an obligation's performance, discharging an Accountable occupancy's obligation without taking on its accountability. | The other side of the delegation split. A pty:Delegation's delegatesTo always points at an occupancy in this role, whilst delegatesFrom always at one in the Accountable role. |

A composition rule says how members stand towards the other side, not what a layer above makes of it. Several liability and joint and several liability are the readings Instrument's examples give them (§8.1).

| Individual | Type | Label | Definition | Utility |
|---|---|---|---|---|
| `pty:EachForOwnShare` | `owl:NamedIndividual`, `pty:CompositionRule` | "Each for its own share"@en | A composition rule under which each member stands towards the other side for its own outward share only. | No member stands for another's shortfall. State each member's pty:outwardShare. A layer above may read it as several liability, a subscription line or any other several arrangement. |
| `pty:EachForWhole` | `owl:NamedIndividual`, `pty:CompositionRule` | "Each for the whole"@en | A composition rule under which each member stands towards the other side for the whole. | The other side may look to any member for all of it. How the members bear it among themselves is their pty:inwardShare, where stated. A layer above may read it as joint and several liability. |

### 6.5 Disjointness and Keys

Actor, Role, RoleOccupancy, ParticipationGroup, GroupMembership, and Delegation are distinct kinds of thing. One individual should never be classified as more than one of them.

**All disjoint.** `pty:Actor`, `pty:Delegation`, `pty:GroupMembership`, `pty:ParticipationGroup`, `pty:Role`, `pty:RoleOccupancy`

### 6.6 Other Axioms

None.

### 6.7 Axiom Index

<!-- start: {"generated": "axiom-index"} -->

| Term | Kind | Summary |
|---|---|---|
| `pty:Actor` | Class | Disjoint with `pty:Delegation`, `pty:GroupMembership`, `pty:ParticipationGroup`, `pty:Role`, `pty:RoleOccupancy`. |
| `pty:CompositionRule` | Class |  |
| `pty:Delegation` | Class | Subclass of `fnd:Evidenced`, `fnd:TemporallyScoped`. Disjoint with `pty:Actor`, `pty:GroupMembership`, `pty:ParticipationGroup`, `pty:Role`, `pty:RoleOccupancy`. Restrictions `pty:delegatesFrom` exactly 1 (OWL only), `pty:delegatesTo` exactly 1 (OWL only). |
| `pty:GroupMembership` | Class | Disjoint with `pty:Actor`, `pty:Delegation`, `pty:ParticipationGroup`, `pty:Role`, `pty:RoleOccupancy`. Restrictions `pty:memberOccupancy` exactly 1 (OWL only), `pty:memberOf` exactly 1 (OWL only). |
| `pty:ParticipationGroup` | Class | Subclass of `fnd:Evidenced`, `fnd:Versioned`. Disjoint with `pty:Actor`, `pty:Delegation`, `pty:GroupMembership`, `pty:Role`, `pty:RoleOccupancy`. Restrictions `pty:hasCompositionRule` max 1 (OWL only), `pty:hasParticipant` min 1 (OWL only). |
| `pty:Role` | Class | Disjoint with `pty:Actor`, `pty:Delegation`, `pty:GroupMembership`, `pty:ParticipationGroup`, `pty:RoleOccupancy`. |
| `pty:RoleOccupancy` | Class | Subclass of `fnd:Evidenced`, `fnd:TemporallyScoped`, `fnd:Versioned`. Disjoint with `pty:Actor`, `pty:Delegation`, `pty:GroupMembership`, `pty:ParticipationGroup`, `pty:Role`. Restrictions `pty:inRole` exactly 1 (OWL only). |
| `pty:delegatesFrom` | Object property | Domain `pty:Delegation`. Range `pty:RoleOccupancy`. |
| `pty:delegatesTo` | Object property | Domain `pty:Delegation`. Range `pty:RoleOccupancy`. |
| `pty:hasCompositionRule` | Object property | Domain `pty:ParticipationGroup`. Range `pty:CompositionRule`. Functional. |
| `pty:hasParticipant` | Object property | Domain `pty:ParticipationGroup`. Range `pty:GroupMembership`. Inverse of `pty:memberOf`. |
| `pty:inRole` | Object property | Domain `pty:RoleOccupancy`. Range `pty:Role`. Functional. |
| `pty:memberOccupancy` | Object property | Domain `pty:GroupMembership`. Range `pty:RoleOccupancy`. Functional. |
| `pty:memberOf` | Object property | Domain `pty:GroupMembership`. Range `pty:ParticipationGroup`. Functional. |
| `pty:occupiedBy` | Object property | Domain `pty:RoleOccupancy`. Range `pty:Actor`. Functional. |
| `pty:inwardShare` | Datatype property | Domain `pty:GroupMembership`. Range `xsd:decimal`. Functional. |
| `pty:outwardShare` | Datatype property | Domain `pty:GroupMembership`. Range `xsd:decimal`. Functional. |
| `pty:Accountable` | Individual | Type `owl:NamedIndividual`, `pty:Role`. |
| `pty:EachForOwnShare` | Individual | Type `owl:NamedIndividual`, `pty:CompositionRule`. |
| `pty:EachForWhole` | Individual | Type `owl:NamedIndividual`, `pty:CompositionRule`. |
| `pty:Guarantor` | Individual | Type `owl:NamedIndividual`, `pty:Role`. |
| `pty:Obligee` | Individual | Type `owl:NamedIndividual`, `pty:Role`. |
| `pty:Obligor` | Individual | Type `owl:NamedIndividual`, `pty:Role`. |
| `pty:Performing` | Individual | Type `owl:NamedIndividual`, `pty:Role`. |

<!-- end -->

## 7. Shapes

Not applicable. Party ships no shapes (§13).

## 8. Examples

Illustration only. `ins:` and `ex:` prefixes are not part of Party's own namespace.

### 8.1 Several, and joint and several, liability

Party states how members stand. A layer above reads that as liability. Several liability is each member standing for its own outward share. Here three occupancies owe one obligation, none for more than its own share.

```turtle-example
ex:group-1
    a pty:ParticipationGroup ;
    pty:hasCompositionRule pty:EachForOwnShare .

ex:occ-a a pty:RoleOccupancy ;
    pty:inRole pty:Obligor ;
    pty:occupiedBy ex:syndicate-a ;
    fnd:hasTemporalScope [ fnd:validFrom "2026-01-01T00:00:00Z"^^xsd:dateTime ] .

ex:mem-a a pty:GroupMembership ;
    pty:memberOccupancy ex:occ-a ;
    pty:memberOf ex:group-1 ;
    pty:outwardShare "0.40"^^xsd:decimal .

# ex:occ-b / ex:mem-b (0.35) and ex:occ-c / ex:mem-c (0.25) follow the same pattern.
```

Joint and several liability is each member standing for the whole, so no outward share is stated. Where the members have agreed how they bear it between themselves, their inward shares say so: the creditor may look to either for all of it, and the one who pays recovers half from the other.

```turtle-example
ex:group-2
    a pty:ParticipationGroup ;
    pty:hasCompositionRule pty:EachForWhole .

ex:mem-d a pty:GroupMembership ;
    pty:memberOccupancy ex:occ-d ;
    pty:memberOf ex:group-2 ;
    pty:inwardShare "0.5"^^xsd:decimal .

# ex:mem-e for ex:occ-e follows the same pattern, with 0.5.
```

A cap on what one member stands for, such as a limit of liability for one member of a joint and several group, is stated by the instrument that creates the obligation, not by Party.

Note what's absent: nothing here says which obligation this group owes or is owed. That reference is Instrument's: an `ins:Obligation` names the group as its `ins:obligor` or `ins:obligee`, pointing *at* `ex:group-1` from the relation's side (§5.1).

### 8.2 Contingent occupancy and delegation

A role designed in from the outset, unoccupied until later, and an accountable and performing split.

```turtle-example
# Designed in from the start — inRole is set, occupiedBy is not.
ex:third-party-occ a pty:RoleOccupancy ;
    pty:inRole pty:Obligee .

# Later, a separate Effect (Behaviour's, not Party's) writes a new version of the occupancy,
#   ex:third-party-occ-2 a pty:RoleOccupancy ; fnd:hasIdentity ex:third-party-occ-id ; pty:inRole pty:Obligee ; pty:occupiedBy ex:claimant-x .
#   ex:third-party-occ fnd:supersededBy ex:third-party-occ-2 .
# together with evidence recording why. The unfilled version stays as the record that the slot was open.

# Accountable/performing split — the sponsor remains accountable;
# the CRO performs, under a delegation with its own evidence and period.
ex:sponsor-occ a pty:RoleOccupancy ; pty:inRole pty:Accountable .
ex:cro-occ a pty:RoleOccupancy ; pty:inRole pty:Performing .

ex:delegation-1
    a pty:Delegation ;
    pty:delegatesFrom ex:sponsor-occ ;
    pty:delegatesTo ex:cro-occ ;
    fnd:hasTemporalScope [ fnd:validFrom "2026-02-01T00:00:00Z"^^xsd:dateTime ] .
```

## 9. Canonicalisation

Not applicable.

## 10. Formalisation

Not applicable.

## 11. Dependencies

Party's documents import Foundation only. The catalogue entry (§3) lists the layers it may import. Party is imported in turn by Instrument, Eligibility, and Behaviour, per the established dependency order. The direction matters more here than in prior ontologies, because upward references (for example an Obligation's obligor and obligee, an Effect populating a contingent occupancy, or a Guard testing a delegation's scope) are deliberately left to the higher layer to declare, in its own spec or a projection file.

## 12. Release Notes

- **Unreleased**.
  - no effect. The README follows the layout of [ADR-A126](../../docs/architecture/decisions/ADR-A126-literate-specification-layout-and-grammar.md) and is the source of the spec and vocabulary documents, which gain a `dct:description` and a `dct:creator`.
- **0.20.0**.
  - no effect. An occupancy is filled by a new version that supersedes the unfilled one, never by an edit (Foundation section 4). The Quantification import the spec never used is dropped, and the three empty shape files are deleted with the `shapes` role, so Party's rules on shares and delegation are unchecked.
- **0.8.0**.
  - changes meaning. `pty:share` is replaced by `pty:outwardShare`, the proportion a member stands for towards the other side, and `pty:inwardShare`, the proportion it bears among the members, and a `pty:GroupMembership` no longer requires a share. `pty:hasCompositionRule` is at most one per group, no longer exactly one. The composition rules `pty:SeveralOnly` and `pty:JointAndSeveral` are replaced by `pty:EachForOwnShare` and `pty:EachForWhole`, and a `pty:ParticipationGroup` is a set of occupancies standing together on one side, no longer one sharing responsibility for one obligation. A graph migrates by renaming `pty:SeveralOnly` to `pty:EachForOwnShare` and the `pty:share` of its members to `pty:outwardShare`, and by renaming `pty:JointAndSeveral` to `pty:EachForWhole`, where a member's `pty:share` becomes `pty:inwardShare` if it recorded how the members bear the whole among themselves and is otherwise removed.

Earlier versions are listed in the [ontology release register](../../docs/architecture/ontology-releases.md).

## 13. Open Issues

- **Shares and delegation are unchecked.** Party ships no shapes, so nothing checks on data the restrictions of section 6, that the shares of a group sum to 1, or that `delegatesFrom` points at an Accountable occupancy and `delegatesTo` at a Performing one.
- **Guarantor's activation mechanism**, contingent liability triggered by another occupancy's default, needs Instrument's Obligation and a Behaviour trigger together, and is not stated.
- **A constraint over the role and composition-rule baselines**, such as `sh:in`, and the pattern by which a downstream implementation extends or overrides it, are not built.
