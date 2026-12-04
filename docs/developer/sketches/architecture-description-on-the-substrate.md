<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Architecture description on the substrate: a second applied domain

Version 0.1, draft for the maintainer's review, 2026-12-03. A sketch of what the layers below Instrument give an applied ontology for enterprise architecture and technology, where Instrument is needed, and what LATTICE lacks for it. **Backlog:** BL-29. **Related:** [applied ontology readiness](applied-ontology-readiness.md), [.NET versions of the Java services](dotnet-services.md).

**The position it argues.** The layers below Instrument fit this domain closely. Asset and architecture classes sit on Foundation, Vocabulary, Quantification and Party as an applied ontology of its own. Policies, standards and controls are Wording, which already has reusable library elements, variables and assembly. Checks are Eligibility, whose three-valued decision and evidence bindings suit a control evaluated over every asset of a class. A rule that binds someone, and ODRL with it, needs Instrument. An application for this domain is outside LATTICE, and this sketch covers only what LATTICE supplies to one.

## 1. How this was checked

Read on 2026-12-03 from `main` at `ffaa4fcb` and from the tips of the other remote branches. Nothing was run. Statements about a layer come from its README and the decision records. No active branch changes Foundation, Vocabulary, Quantification, Party, Eligibility, Wording, Behaviour, Instrument, Surface, MORK or the document markup ahead of `main`, so the support levels of section 4 are levels on `main`.

## 2. The domain

1. Vocabularies for the asset classes a configuration management database holds, such as technologies, systems, applications and networks.
2. Vocabularies for architectural elements, such as patterns, principles and capabilities.
3. Documents that hold policies, standards and controls, whose wordings are reused.
4. Rules stated as eligibility criteria, or in ODRL.
5. Individuals brought in from other systems, with some elements mastered in the graph.
6. Documents with variables, and checks against data in the model.
7. Publication of a document to a word processor's format.

## 3. How each part maps to LATTICE

```mermaid
flowchart TB
  subgraph SRC["Sources"]
    CMDB["systems of record"]
    DOCS["existing policies and standards"]
  end
  subgraph ING["Bringing data in"]
    MORK["MORK mapping schemes, compiled to transforms"]
    MINT["identity minting recipes"]
  end
  subgraph KG["The graph"]
    APP["applied ontology, assets and architecture elements"]
    SUB["Foundation, Vocabulary, Quantification, Party"]
    WRD["Wording, policies, standards, controls"]
    ELG["Eligibility, checks and decisions"]
    INS["Instrument, optional, who must or may do what"]
    BHV["Behaviour, lifecycles"]
  end
  subgraph USE["An application, outside LATTICE"]
    SURF["Surface, read models"]
    PUB["publication"]
  end
  CMDB --> MORK
  MORK --> APP
  MINT --> APP
  DOCS --> WRD
  APP --> SUB
  WRD --> ELG
  ELG --> APP
  INS --> WRD
  INS --> ELG
  BHV --> ELG
  APP --> SURF
  WRD --> SURF
  WRD --> PUB
```

### 3.1 Assets and architecture elements

The [ontology architecture](../../architecture/ontology-architecture.md) says a different applied domain could sit atop Instrument or replace it, composing with Party, Eligibility and Behaviour. This is that case. The domain's classes live in a namespace of their own, in a module that imports the substrate and that the substrate never imports.

| Need | Layer | What it gives |
|---|---|---|
| every asset and element has a stable identity, versions, a status and a period it holds for | Foundation | `fnd:Versioned`, `fnd:Governable`, `fnd:Evidenced`, `fnd:TemporallyScoped`. An application retired last March is a fact with a period, and the source a fact came from is evidence |
| classifications an organisation owns and changes, such as lifecycle stage, criticality, data classification, technology category and hosting model | Vocabulary | a property is bound to a concept scheme through a scheme contract, with scoped and dated bindings, so a taxonomy is revised without touching the class that uses it |
| measured facts, such as cost, capacity, recovery time, versions that order and dates of support | Quantification | declared value spaces, ordered values, bounds and ranges, which a rule such as "recovery time under four hours" compares against |
| owners, teams, roles, delegation | Party | actors, roles and role occupancy with periods, so the owner of a system is a role someone holds from a date |

Two modelling choices matter early.

- **A class or a concept.** A configuration management database has hundreds of types. Most are classifications and belong as concepts in a scheme, as Wording does for the kind of an element, beside a small number of classes such as an application, a technology, a network and a deployment. A type is a class only where it has properties or constraints of its own. The ontology stays small and an organisation extends its taxonomy without a release.
- **Which facts the graph masters.** A fact mastered elsewhere is a copy with its source as evidence, and the graph says so, since a rule's answer is only as good as the copy's age.

### 3.2 Bringing individuals in

MORK states a mapping from a source to a target ontology as data and compiles it to RML, XSLT 3.0 or JOLT. An export in JSON, XML or CSV is a mapping scheme a source, with template libraries for the patterns that repeat. Identity minting gives each individual a stable IRI from the source's key by a recipe, so a second load of the same record is the same node.

MORK gives no pipeline. Nothing in LATTICE schedules a pull, detects what changed, or retires an individual that has left its source, and there is no runtime for RML (BL-25).

### 3.3 Policies, standards and controls

Wording models what a document says and how it is built, apart from what it means.

| Need | Wording |
|---|---|
| a document with sections, clauses and schedules | a wording and its elements, the kind of each a concept |
| a clause reused across documents | a library form's element is shared by every wording that includes it. A revision is a new version under the same identity, and a document says which version it holds |
| a standard with variants by context, for example by data classification | variation slots, optional elements, and conditional elements whose inclusion condition is an Eligibility profile over the document's governing variables |
| a value shown in the text | an embedded variable, whose value is a concept, a quantity, a literal, a party or another instrument |
| a reference to a defined term, another clause, or a regulation outside | references by identity, with editions and reliance for outside documents |
| an exception or local amendment | textual amendments, which never change the library element |

A variable's value is supplied when a document is assembled, and the assembled wording is then fixed. That suits a published policy. It is not a live figure, which section 3.5 takes up.

### 3.4 Rules

A control mostly says what must be true of an asset. That is admissibility, and Eligibility models it.

- A **condition** matches a concept exactly, by set membership or by hierarchy, or a quantity within an interval. A **profile** composes conditions.
- An **evidence binding** evaluates a profile over every subject of a class the applied ontology describes, reaching each subject's value by a path over the domain's own properties.
- A **decision** is Permitted, Denied or Undetermined. A subject with no value at the end of the path is Undetermined, which is a data quality finding and not a breach, so a report separates "fails" from "cannot tell".
- The conditions compile to SPARQL, SHACL and SWRL through one intermediate form.

An ODRL rule is different in kind. It is a permission, a prohibition or a duty of a party over an asset, with constraints. The ODRL 2.2 import turns each rule into an Instrument term and its constraints into an Eligibility profile, so the constraint half lands below Instrument and the deontic half needs Instrument.

| The rule says | Model it as |
|---|---|
| what must hold of an asset, checked from data | an Eligibility profile with an evidence binding, linked from the clause that states it |
| who must do something, by when, and what follows if they do not | an Instrument obligation on a role, with its due range and its consequence |
| who may do something, and under what conditions | an Instrument permission whose scope is an Eligibility profile, which is the shape ODRL has |
| a waiver or exception for a period | Instrument's regimes and terms in time, or more lightly a dated amendment in Wording with a Behaviour lifecycle |

Instrument also records a term's stated meaning against the wording element that expresses it, so a control clause and its computable rule are two views of one thing.

### 3.5 Values in a document

| Kind | Example | Mechanism |
|---|---|---|
| a parameter of the document | "passwords of at least **14** characters" | a Wording embedded variable, valued at assembly, on a declared value space so a rule can compare against it |
| a check | "all tier 1 applications have a tested recovery plan" | an Eligibility profile with an evidence binding, linked from the element. The document shows its result |
| a figure read from the graph | "**37** applications are in scope" | a derived value, which Surface restates as a promoted value or a projection |

A published edition is an assembled wording, fixed, whose figures and results are as known at a stated date. This follows Wording's rule that assembly happens once.

### 3.6 Lifecycles

A pattern is proposed, approved and deprecated. A waiver is requested, granted and expires. Behaviour models states, transitions and guards, and a guard is an Eligibility decision, so "a pattern may be approved only when it cites a principle" is a guard and not code.

### 3.7 Reading and writing

- **Persistence** states how changing data is written to an RDF store. Each element mastered in the graph is an aggregate with a version row, and a write that expects a stale version is refused. A clause is the natural aggregate, since Wording versions elements individually, so two authors of different clauses of one document do not collide.
- **Surface** declares how part of the graph is restated for a class of question. A screen such as applications by capability, or controls by owner, is a projection.

## 4. Support levels

Levels are **released** (on `main`, in a tagged release of the ontologies), **accepted** (on `main` under an accepted decision), **proposed** (on `main`, its decision still proposed), **proof of concept**, **branch only** and **absent**.

| Capability | Where | Level | Note |
|---|---|---|---|
| Foundation, Vocabulary, Quantification, Party | `ontology/` | released | Vocabulary has a reference resolver |
| Eligibility: conditions, profiles, decisions, evidence bindings over a class of subjects | `ontology/eligibility`, ADR-A91, ADR-A103 | released | the design-time OWL backend compiles only paths claimed single-valued |
| Eligibility compiled to SPARQL, SHACL and SWRL | `tools/mork_compilers` | accepted | a compiler, not a service that schedules checks or stores results |
| Wording: elements, variables, references, tables, assembly, amendments | `ontology/wording` | released | |
| Wording assembly, a reference implementation | `tools/wording_assembler`, ADR-A139, ADR-A140 | accepted | in Python |
| Behaviour: states, transitions, guards | `ontology/behaviour` | released | |
| Instrument: terms, the legal relations, terms in time | `ontology/instrument` | released | optional here |
| ODRL 2.2 import, to Instrument terms and Eligibility profiles | the studio, behind a feature setting, ADR-A144 | proposed | lands in Instrument |
| a cross-layer governance module | `ontology/governance` | absent | the folder holds no artefact |
| MORK: mapping schemes, template libraries, compilation to RML, XSLT, JOLT | `ontology/mork`, `tools/mork*` | released vocabulary, backends proposed (ADR-A148, ADR-A156) | |
| a runtime for RML, and an integration pipeline | none | absent | BL-25 |
| identity minting, Python and Java | `packages/minting` | on `main`, decision proposed (ADR-A84) | |
| Persistence: profiles, a compiler to SPARQL, caller libraries | `ontology/persistence`, `tools/persistence`, `packages/persistence` | released | |
| stores other than Fuseki | the multi-store branches | branch only | |
| Surface: promotion, indexing, projection, a compiler | `ontology/surface`, `tools/surface` | released | |
| document markup and its conversion to Wording | `contracts/document`, `contracts/xml`, ADR-A137 | accepted | |
| word processor XML read and write, as a flat package | `apps/word-authoring-addin`, ADR-A118 | proof of concept | outside the platform by its own decision |
| access control over the graph | `platform/semantic-policy` | a skeleton nothing runs | |
| the generated SPARQL run on a .NET engine | ADR-A157 | accepted, being built | dotNetRDF in memory, in the conformance runs |
| .NET versions of the services and caller libraries | the [plan](../plans/dotnet-services.md) | planned only | |

The substrate is released, and what an application needs around it is absent or young.

## 5. A worked example

A standard says that internet-facing applications must run on an operating system version its vendor still supports.

- **The data.** An application has a hosting exposure, a concept. It runs on a technology, which has a version and a support end date, a quantity on a date value space. These arrive by a mapping scheme, each with its source as evidence.
- **The clause.** A library element of the standard's form, with one governing variable, the exposure the standard applies to.
- **The check.** A profile of two conditions. A set membership condition on exposure scopes the rule. An interval condition says the support end date is after the date of evaluation. An evidence binding names the class of applications and the path from an application to its technology's support end date.
- **The result.** Permitted for an application on a supported version. Denied for one past its date. Undetermined for one with no technology recorded, or with two and no reading declared for several values.
- **The duty.** If the standard also says the owner must remediate within 90 days, that is an Instrument obligation on the owner role arising on a Denied decision, with a due range. Without Instrument it is a sentence in the clause.
- **Reuse.** A second standard includes the same clause from the library with a tighter variable. Both hold the same element version, and each chooses when to take a revision.
- **In ODRL.** The same rule is a prohibition on operating the asset under the constraint that its support end date is before today. Imported, the constraint becomes the profile above and the prohibition an Instrument term.

## 6. Fit, stretch and gaps

**Fits as it stands.** Versioned, evidenced, dated facts. Governed taxonomies an organisation can change. Reusable clauses with variables and variants. Three-valued checks over a class of assets. Lifecycles with guards. A document model and markup that separate structure from meaning.

**A stretch.**

- **Stored decisions.** A decision stored for every asset, control and run is the product of the three. The leaning is to store a decision only when it changes, with the evidence it read.
- **Vocabulary born in contracts.** Wording speaks of forms and instances, and Instrument of obligations and counterparties. The terms fit policies, and their labels for this domain would be the applied ontology's own.
- **ODRL.** Supported by import under a proposed decision, behind a setting, and only into Instrument.

**Absent.** An integration pipeline, an RML runtime, a service that schedules checks and records results, a writer for a zipped word processor document, and access control. The governance module is empty.

## 7. What an implementation on another runtime needs from LATTICE

An application for this domain may run on a platform none of LATTICE's reference implementations is written for. What it then needs is stated here as a hypothesis for a plan to test.

- **The compilers, run by the project that owns their inputs.** A compiler reads a project's own applied ontology and profiles at design time and writes SPARQL, SHACL and declarative profiles. The runtime executes those files, so no compiler is ported to it. The project needs the compilers at the same pinned release as the ontologies, installed and run outside a LATTICE checkout, over inputs that are not LATTICE's. Whether each compiler already runs that way is for the plan to measure.
- **Evidence that its engine reads the outputs as the specification says.** The conformance runs give this for each engine they include (ADR-A125, ADR-A157).
- **Cases a second implementation can be held to.** The shared conformance corpus for the evaluators, and the vectors of the minting and persistence caller libraries. Where a component has no such cases, a second implementation has nothing to be held to, which the [.NET sketch](dotnet-services.md) sets out for the services.
- **Ontologies at a pinned release**, resolved through the catalog, with no network fetch.

## 8. Questions

**AD-Q1. Where does the applied ontology live?** (a) In LATTICE, as a second applied module beside Instrument, which exercises the substrate in public. (b) In the project that builds the application, with LATTICE holding only this sketch and what it learns. Leaning (b) until the model has met real use, then promote what is generic.

**AD-Q2. Is Instrument in or out at the start?** (a) Out, with checks in Eligibility and duties as text. (b) In for controls that bind a role, and for ODRL. Leaning (a), with the model shaped so that (b) adds to it.

**AD-Q3. Is ODRL an authoring language or an interchange format?** Leaning interchange, since ODRL needs Instrument to mean anything here.

**AD-Q4. How much of a source system is in the graph?** (a) Everything. (b) The classes and properties some rule or reading uses. Leaning (b), by the rule that a term is added only when a query or check answers differently because of it.

**AD-Q5. Does Wording need labels for a domain outside contracts?** (a) The applied ontology relabels through its own schemes. (b) Wording gains neutral alternative labels. Leaning (a), since Wording is released and neutral enough in its definitions.

**AD-Q6. Which of section 7 becomes LATTICE work?** Each item is a candidate slice of the `dotnet-services` unit or a unit of its own, for the maintainer to place.
