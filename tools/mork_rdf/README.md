<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# mork_rdf: MORK mappings between RDF vocabularies, compiled to SPARQL

`mork_rdf` compiles a MORK mapping scheme whose source is RDF into SPARQL 1.1 queries. Each mapping node that writes triples becomes one `CONSTRUCT`, and each way a mapping can fail on real data becomes one check `SELECT` that names the focus nodes it could not map. Running the constructs over a source graph gives the target graph, and running the checks says what was left out and why.

It is the RDF-to-RDF backend of MORK's compiler family. [`tools/mork/src/mork2rml.py`](../mork/src/mork2rml.py) compiles the same mapping vocabulary to RML for sources that are not RDF (JSON, XML, CSV), [`tools/mork_transforms`](../mork_transforms) compiles a mapping over XML to XSLT and over JSON to JOLT with this package's reader, and [`tools/mork_compilers`](../mork_compilers) compiles Eligibility conditions to SPARQL, SHACL and SWRL. One mapping graph serves several backends, and the backend is chosen by the source.

Status: built 2026-10-29 for the contract builder's rule-language import (CB5), autonomously, and not yet reviewed. The decisions this document takes are listed for ratification in §17, and the questions it leaves open in §18.

## Contents

1. [Why compile, and why to SPARQL](#1-why-compile-and-why-to-sparql)
2. [Where it sits](#2-where-it-sits)
3. [Using it](#3-using-it)
4. [Inputs](#4-inputs)
5. [Reading a scheme](#5-reading-a-scheme)
6. [Identity](#6-identity)
7. [Values](#7-values)
8. [Templates](#8-templates)
9. [Time, governance and confidence](#9-time-governance-and-confidence)
10. [Findings](#10-findings)
11. [Output](#11-output)
12. [Running](#12-running)
13. [Security](#13-security)
14. [Cost](#14-cost)
15. [Worked example](#15-worked-example)
16. [Tests](#16-tests)
17. [Decisions for ratification](#17-decisions-for-ratification)
18. [Open questions](#18-open-questions)
19. [Relation to mork2rml, and what comes next](#19-relation-to-mork2rml-and-what-comes-next)

## 1. Why compile, and why to SPARQL

A source that is RDF in every serialisation, such as an ODRL policy in JSON-LD, Turtle or RDF/XML, is a graph whatever bytes carry it. Mapping it as JSON would need a framing step to fix one JSON shape first, and mapping it as a tree throws away the graph it already is. So the mapping is RDF to RDF.

We compile rather than interpret. A compiled query is an artefact a reviewer can read, cache by the mapping graph's digest, and run by hand in any SPARQL 1.1 engine when a result looks wrong. An interpreter would be a second, partial implementation of MORK's semantics, held only in code. The compiler is also smaller than an interpreter, because SPARQL already does what an interpreter would have to: joins, property paths, list membership, grouping and absence.

SPARQL `CONSTRUCT` fits MORK's model closely. A MORK data mapping says which source nodes to visit, what target node each becomes, and what to assert about it. A `CONSTRUCT` says which solutions to find and what triples each writes. A contextual mapping, which MORK evaluates in its parent's context, is a join that the query's WHERE clause states directly. That is why the RML backend's hardest part, join conditions between triples maps, has no counterpart here.

## 2. Where it sits

```mermaid
flowchart LR
    MG["MORK mapping graph<br/>one mork:MappingScheme"] --> V["MORK shapes<br/>(§4.3)"]
    V --> R["read<br/>labelling, templates,<br/>time, confidence (§5, §8, §9)"]
    R --> C["compile<br/>one CONSTRUCT per writing node,<br/>check SELECTs (§6, §7, §10)"]
    C --> A["compiled mapping<br/>queries, findings, digests (§11)"]
    A --> X["run (§12)<br/>Oxigraph"]
    SRC["source graph"] --> SK["skolemise<br/>RDFC-1.0"] --> X
    REF["reference graph<br/>(lookups only)"] --> X
    X --> OUT["target graph"]
    X --> F["check rows<br/>as findings"]
```

The compiler reads only the mapping graph, MORK's own specification and shapes, and an optional target vocabulary. It never reads source data. The runner is separate, so a deployment can run the compiled queries in Fuseki or another engine instead.

## 3. Using it

```python
from datetime import datetime, timezone
from rdflib import Graph
from mork_rdf import compile_scheme, run

mapping = Graph().parse("catalogue-mapping.ttl")
compiled = compile_scheme(
    mapping, "http://example.org/mapping#Catalogue",
    base="http://example.org/out/",                     # the namespace minted IRIs fall under
    at=datetime(2026, 10, 29, tzinfo=timezone.utc),     # the instant the mappings in force are read at
    target_vocabulary=Graph().parse("vocabulary.ttl"),  # optional: types the target terms
)
print(compiled.text())          # every query, each headed by the mapping it comes from
result = run(compiled, Graph().parse("source.ttl"), reference=Graph().parse("reference.ttl"))
result.graph                    # the target triples
result.findings                 # the focus nodes the checks report
```

The tests run with `mise run check:mork-rdf`. The package installs with the rest of the environment through `mise run bootstrap`.

## 4. Inputs

### 4.1 The mapping graph and its scheme

The compiler compiles one `mork:MappingScheme` at a time. A mapping node belongs to the scheme when it names it with `mork:mappingScheme`, as MORK's class axiom entails it is then a `mork:DataMapping`. Nodes of other schemes in the same graph are ignored, so one graph can hold several schemes, except the templates of the libraries the scheme reads (§8.1).

### 4.2 The source side in RDF

MORK describes a source with representation schemes, whose `mork:format` is JSON, XML, YAML or `mork:RDF`. A concept whose scheme names another format is left to that format's backend (`OtherBackend`), and a concept in no scheme, or in one with no format, is read as RDF. An RDF source needs no further description, because its vocabulary already names every class and property. So the representations of an RDF source are the source vocabulary's own terms:

- **What a root iterates.** A root datum's `mork:mappingFor` names a `mork:DataConcept`, and the concept's `mork:representedAs` names the source classes, each declared `a mork:Entity` in the mapping graph. The root visits every node typed with one of them. Several classes are alternatives, as `src:Book` and `src:Pamphlet` are in §15.
- **Where a contextual datum's focus is.** Its concept's `mork:path` is a property path from the parent's focus node, as `src:author` is from a book to its author. A concept with no path keeps the parent's focus, so a mapping can make a second target node from the same source node, as the loan example's principal does.
- **Where a value is.** A mapping's `mork:dataRef` is a property path from its focus node to the value.
- **Prefixes.** A path may write IRIs in full, `<http://…>`, or as prefixed names whose prefixes the scheme declares with SHACL's own vocabulary for declaring prefixes as data, `sh:declare [ sh:prefix "src" ; sh:namespace "http://example.org/src#"^^xsd:anyURI ]`, on the scheme or on a node that the scheme's `sh:prefixes` names. Turtle's own prefixes are syntax and not data, so a path cannot rely on them.

A path is SPARQL 1.1's property path language: a sequence `/`, alternatives `|`, an inverse `^`, the modifiers `*`, `+` and `?`, groups, `a`, and negated property sets `!(…)`. So an RDF list's members are `src:items/rdf:rest*/rdf:first`, and no collection construct is needed. A path is parsed into a tree and written back from the tree (§13).

A root concept's `mork:path` is not read, since a root iterates its classes, and the compiler warns (`RootPathIgnored`). A JSON mapping's root path is `$`, which has no RDF meaning.

### 4.3 Validation before compiling

The mapping graph is validated against MORK's shapes, with MORK's and Foundation's specifications as the ontology, before anything is read (each component validates what it receives, PRI-75). The shapes refuse a cycle in `mork:precedes` and the properties it derives from, a governance state outside Foundation's four, and, in production mode, a generative mapping still in draft (MEC-75). A violation is an error finding (`MorkShape`), and a warning a warning. A caller outside the repository passes the shapes as a `MorkLayer`.

The shapes read the mapping graph under RDFS, so pySHACL would close the mapping graph and both specifications on every compile, which was nearly all of a compile's time. The specifications never change, so the compiler closes them once and keeps the closure, and adds for each mapping graph only what its own triples entail against it: each superproperty's triples, the types each domain and range gives, and each type's superclasses. A mapping graph that states schema of its own, such as `rdfs:subClassOf`, takes the full closure, since its consequences reach the specification's. A test holds the two to the same findings on every mapping graph the suite has. A compile's validation fell from 0.33 s to 0.05 s, and the suite from 15 s to 5 s.

### 4.4 Options

| Option | Meaning |
|---|---|
| `base` | the namespace every minted IRI falls under, absolute and ending in `/` or `#`. Each query declares it as `BASE`, so a relative IRI an identity forms resolves against it |
| `at` | the instant the mappings in force are read at (§9.1). It is an input with a timezone and never the clock (PRI-56) |
| `target_vocabulary` | a graph typing the target terms. It decides a generic match's stratum (§5.1) and adds the term-kind check (§10.3). Without it neither applies |
| `shapes` | MORK's specification and shapes, `layer.load()` by default |
| `min_confidence` | drops a mapping whose effective confidence is below it, with its descendants (§9.4) |
| `libraries` | the graphs of the template libraries the compiler is given beside the scheme, each in a graph of its own or already in the mapping graph. The scheme reads only those it names (§8.1) |

## 5. Reading a scheme

### 5.1 Classification

Each mapping node in force is classified by the case analysis of the MORK foundations' Definition 10.7, in the order `mork2rml` uses, so both backends read a graph alike. A node that fits no case is an error (`Unclassified`), never a guess. The RML backend's pass-through case, which emits a best-effort triples map for such a node, has no counterpart here.

| Kind | Recognised by | Writes |
|---|---|---|
| lookup (Case 6) | `a mork:Lookup`, or `mork:referenceDataPath` | the R-Box property, its value the reference node whose `referenceDataPath` value equals the source value (§7.3) |
| contextual datum (Case 4) | `mork:broaderApplicative`, or a deferred class, a parent and an R-Box match with no value | a target node per focus node, typed, and glued to its parent's target node by the R-Box match |
| assertion from a datum | `a mork:Datum` with an R-Box match, a value, a parent and no T-Box match | the value on the parent's target node, as an assertion writes it |
| derivation | `mork:valueExpression`, an R-Box match and a parent | the value expression's value as the property on the parent's target node, which is the source node itself beneath a source-node datum (§7.8) |
| source-node datum | `mork:identityRule mork:SourceNodeIdentity` | nothing itself. Its target node is the node it iterates, so the mappings beneath it write on that node, and no node is minted or typed (§6) |
| join (Case 7) | `mork:joinsOn`, with the source-node identity, an R-Box match and a parent | the R-Box property from the parent's target node to the node of the datum's class whose values equal the parent's, and nothing else (§7.10) |
| expansion | an assertion with a `mork:dataRef` and an R-Box match directly beneath a source-node datum | the property on the source node itself, one statement for each node the path reaches, and nothing minted (§7.11) |
| datum made for each member | `mork:memberRef`, an R-Box match and a parent that is a source-node root | a node for each node the path reaches, typed, glued to the parent's node by the R-Box match, and identified by the member (§7.12) |
| datum (Case 2) | `a mork:Datum`, or `mork:deferredMapping` | a target node per focus node, typed with each `mork:exactTBoxMatch`, or the class it defers to (§7.5) |
| class creation (Case 1a) | `mork:broadTBoxCategoryMatch` | a new class in the T-Box, `rdfs:subClassOf` each broad match |
| property creation | a broad R-Box match, no parent, no value and no children | a new property in the T-Box, `rdfs:subPropertyOf` the broad match, with its domain and range axioms (§7.6) |
| deferred context | `a mork:DeferredContext` with no match of its own | nothing. It names what a mapping yields, for others to refer to (§7.5) |
| class reference (Case 1b) | `mork:exactTBoxMatch` and no R-Box match | nothing. It names a class a datum defers to |
| assertion (Case 3) | an R-Box match and a parent | the property on the parent's target node, its value from §7 |
| correspondence | an A-Box match and a parent assertion | nothing alone. It is one row of its parent's table (§7.2) |

The R-Box match is `mork:exactRBoxMatch` (subject to value), `mork:inverseRBoxMatch` (value to subject), or `mork:broadRBoxCategoryMatch`, which creates a subproperty of the broad match named by `mork:conceptName` and asserts that.

**Generic matches.** `mork:intransitiveExactMatch`, `mork:broadCategoryMatch` and `mork:narrowCategoryMatch` name no stratum. The compiler reads the stratum from the target vocabulary's typing of the target term (a class, a property, or an individual) and treats the match as the specific one. A term the vocabulary does not type is an error (`StratumUnknown`).

**Narrow matches.** A narrow match in any stratum says the target is narrower than the source, so a compiled mapping would claim more than the source says. It is refused (`NarrowMatch`). A broad match compiles, with a warning (`BroadMatch`), since it loses detail but claims nothing false.

### 5.2 The DAG

A node's parent is the node that lists it with `mork:compositeNarrowerMapping`, or that it names with `mork:compositeBroaderMapping` or `mork:broaderApplicative`. Declaring the same edge both ways is allowed and counts once. A node beneath several parents is compiled once in each parent's context, so each path from a root is a context of its own, as MORK's example of one `laysEggs` assertion beneath two species shows. A node none of whose parents is compiled is dropped with a warning (`ParentNotCompiled`). The DAG is acyclic by MORK's shapes (§4.3).

The ordering properties (`mork:precedes`, `mork:softPrecedes`, `mork:deferredMapping`, `mork:dependentMapping`) need nothing more of a query that reads only the source, since its result does not depend on when it runs. A query that reads what another mapping made does depend on it, and runs in a later stratum (§12). The compiler derives the strata from what each query reads, so a dependency the author declares and one the reading implies are kept alike.

### 5.3 Frames: how a query's WHERE is built

A query's WHERE clause is the chain of frames from the root to the mapping. Each frame holds a focus variable, the target term, the patterns that find the focus, and the patterns and `BIND` that form the target.

- A root frame finds its focus by type: `?f a <S>`, or `VALUES ?s { <S1> <S2> } ?f a ?s` for alternatives.
- A contextual frame follows its concept's path from the parent's focus, `?fParent <path> ?f`, or reuses the parent's focus when there is no path.
- An assertion adds its value patterns to its parent's chain.

So a mapping three levels deep is one query with three frames, and a reviewer reading it sees the whole context in which its triples are written.

## 6. Identity

A datum's target node is formed by the first rule that applies.

| Rule | Target node |
|---|---|
| `mork:identityRule mork:SourceNodeIdentity` | the focus node itself |
| `mork:identityRule mork:MemberIdentity` | the member the datum is made for (§7.12) |
| `mork:individualIRI` | that IRI, for every focus node |
| an A-Box match on the datum | that individual, for every focus node |
| `mork:identityTemplateMapping` to a template expression, or a template expression that `mork:resolvesIdentityFor` the datum | `IRI(expression)` (§7.4) |
| `mork:conceptFQNameTemplate` or `mork:conceptNameTemplate`, with `{$path}` or `${path}` placeholders | the base, then the template with each placeholder's value |
| `mork:conceptName` beginning with `#` | the base and the name, one node for every focus node |
| `mork:conceptName` and `mork:dataRef` | `base` + name + `/` + the value of the path, encoded |
| `mork:conceptName` alone | `base` + name + `/` + the SHA-256 of the focus node's IRI |
| none | `base` + the mapping's local name + `/` + the SHA-256 of the focus node's IRI |

A datum made for each member (§7.12) adds the member to the last three rules, as `/` and the member spelled and encoded, so the default is one node for each focus node and member.

The source-node identity forms no IRI and binds no variable, so a datum that takes it writes onto the node as the source holds it, with no `BASE`-relative IRI, no identity pattern and no `IdentityUnbound` or `IdentityAmbiguous` check. It names no class to type the node with. MORK's shapes refuse a datum that states it beside another identity or a type, and a `mork:identityRule` other than `mork:SourceNodeIdentity` is refused (`IdentityRuleUnknown`).

A value read inside a concatenation, an interpolation or a name template is encoded with `ENCODE_FOR_URI`, as RML encodes a template's references. A reference or a lookup that is the whole identity is taken as it is, as RML takes a column whose term type is IRI, since it is already an IRI.

A focus node that lacks a value its identity reads gets no target node, and the check `IdentityUnbound` names it. A focus node whose identity reads several values gets one target node per value, and `IdentityAmbiguous` names it.

The default hash rule is what makes a blank-node source usable. The runner gives every blank node an IRI from the source's canonical form first (§12), so `STR(?f)` is defined and the same source always gives the same target IRIs.

## 7. Values

### 7.1 Paths, constants and individuals

An assertion's value is, in order:

1. the value its `mork:dataRef` path reaches from the parent's focus, one triple per value, translated through its correspondences when it has any (§7.2)
2. `mork:dataInline`, a constant literal with its datatype or language
3. its A-Box match, a constant individual

A value keeps its RDF term as the source gives it, with its datatype or language. Nothing is coerced. With a target vocabulary, the check `TermKind` reports a literal reaching an `owl:ObjectProperty`, or an IRI reaching an `owl:DatatypeProperty`.

### 7.2 Correspondences

A correspondence maps one source individual to one target individual, `mork:mappingFor src:Paperback ; mork:exactABoxMatch tgt:Print`. The correspondences beneath an assertion form a table, which the query joins with `VALUES`, so `src:format src:Paperback` becomes `tgt:medium tgt:Print`. A value with no row is not asserted, and the check `UnmappedValue` names it. A broad correspondence compiles, with a warning. A correspondence that is not beneath an assertion is unused and reported (`CorrespondenceUnused`).

This is how a source's controlled values, such as ODRL's actions, become a target's, with every row reviewable as one mapping node.

### 7.3 Lookups

A lookup (Case 6) finds the target value in reference data, by matching the source value against a property of the reference nodes:

```turtle
mm:Map_Genre a mork:DataMapping , mork:Lookup ;
    mork:exactRBoxMatch tgt:genre ;        # the property asserted
    mork:exactTBoxMatch skos:Concept ;     # the class of the reference nodes
    mork:referenceDataPath skos:notation ; # the property matched
    mork:dataRef "src:genre" .             # the source value
```

A parent names its lookup either as a child, with `mork:compositeNarrowerMapping`, or with `mork:referenceDataMapping`, as MORK's own example does. `referenceDataMapping` is a subproperty of `mork:templateMapping`, but the lookup is a child whose focus is its parent's, never a template merged into the parent.

The lookup matches the source value in one of three ways, as `mork:referenceDataMapping`'s definition allows:

| The lookup gives | It matches |
|---|---|
| `mork:referenceDataPath p` | the reference node's value of `p` |
| neither of the others | the reference node's own `mork:dataInline` |
| `mork:dataInline ""` | the reference node's name, its IRI after the last `/` or `#` |

Any other `mork:dataInline` on the lookup is refused (`LookupInline`), because a constant needs no lookup.

The reference nodes are read only from the reference graph, which the runner keeps in its own named graph (§12), so source data cannot answer a lookup by declaring its own codes (§13). When the lookup's `mork:exactTBoxMatch` yields the outcome of another mapping (§7.5), the reference nodes are instead what that mapping made in an earlier stratum, read from the graph the runner keeps for it.

`mork:lookupComparison` says how the source value and the reference value are compared (MR-Q2):

| Comparison | The match | Cost |
|---|---|---|
| `mork:CastComparison`, the default | the source value is cast to `mork:lookupDatatype` with `STRDT`, then joined as the same RDF term. An IRI is joined as it is | the records and the reference nodes are each read once and joined on the cast term (§14.1) |
| `mork:LexicalComparison` | the lexical forms are equal, `STR(a) = STR(b)`, whatever the datatypes | each side's lexical form is read once and the two are joined on it (§14.1) |
| `mork:TermComparison` | the same RDF term with no cast, so a string never matches an integer and is reported unresolved, as the author chose | each side is read once and joined on the term (§14.1) |

Name the reference data's own datatype. Oxigraph joins any integer-derived types alike and rdflib does not, and both join numbers by value, so `"007"` cast to `xsd:integer` finds 7 (TSD-64). A cast comparison with no `mork:lookupDatatype` falls back to the lexical comparison, reported as info (`LookupLexical`), since the compiler never sees the reference data and cannot guess its type. A match on the reference node's name always compares text. A value no reference node matches is not asserted (`LookupUnresolved`), and a value several match is asserted with each and reported (`LookupAmbiguous`).

### 7.4 Template expressions

MORK's template expression algebra (Foundations §3.9) compiles to SPARQL string expressions:

| Expression | SPARQL |
|---|---|
| `mork:LiteralExpression`, `mork:dataInline "…"` | the string |
| `mork:RefExpression`, `mork:dataRef "path"` | `STR(?v)`, the path bound to `?v`, encoded inside an IRI |
| `mork:ConcatExpression`, `concatLeft`, `concatRight` | `CONCAT(left, right)` |
| `mork:InterpolationExpression`, `templateString "…{p}…"`, `hasBinding` | `CONCAT` of the template's fixed text and each placeholder's binding |
| `mork:LookupExpression`, `lookupScheme`, `lookupProperty`, `lookupSource` | `STR(?concept)`, for the concept of the scheme whose property equals the source expression |

An expression missing an operand, a binding or a placeholder's binding is refused (`ExpressionIncomplete`), and a node that is not an expression (`ExpressionUnknown`). Template expressions evaluate to strings. A number is the value of a value expression (§7.8).

### 7.5 Deferred references

A mapping may refer to something another mapping creates, before it exists, through MORK's deferred references. Wherever a T-Box, R-Box or A-Box match, or an axiom's domain or range, names one, the compiler resolves it as follows:

| The match names | It stands for |
|---|---|
| `mork:DeferredConceptIRI` | the IRI the mapping's own `mork:conceptName`, `mork:individualName` or `mork:individualIRI` gives |
| `mork:DeferredClassDefinition` | the class created by the mapping that `mork:deferredMapping` names |
| a `mork:DeferredContext` that yields `mork:DeferredConceptIRI` | the IRI the context's own name gives, or its name template evaluated over the referring mapping's focus node |
| a `mork:DeferredContext` that yields a mapping, or that a mapping yields to | the outcome of that mapping |
| a mapping | its outcome |

The outcome of a mapping on the referrer's chain of contexts is that mapping's target node. The outcome of a named class or property creation is its IRI. The outcome of a class creation whose name template reads source data is evaluated over the referrer's own focus node, which gives the same class when the referrer's record carries the same values, the common case of a record that makes both a class and a member of it. When the referrer's record names the class some other way, a lookup whose `mork:exactTBoxMatch` yields the creation finds the class among those it made (§7.3), for example an animal record naming its species by text. Any other outcome off the chain is refused (`DeferredOutcome`), since nothing states the join to it.

A name is resolved as `mork:conceptName` is everywhere: `#name` under the base, a prefixed name the scheme declares, or an absolute IRI.

### 7.6 Domain and range axioms

A mapping that creates a property with a broad R-Box match may ask for its domain and range with `mork:assertsPropertyDomains` and `mork:assertsPropertyRanges` (MR-Q4). On a mapping whose R-Box match names an existing property they are refused (`AxiomsOnExistingProperty`), since an axiom about another vocabulary's property would change that vocabulary.

`mork:axiomForm` names the form, and may be given more than once:

| Form | Writes, for domains D and ranges R |
|---|---|
| `mork:GlobalAxioms`, the default | `p rdfs:domain D` and `p rdfs:range R` |
| `mork:UniversalRestriction` | `D ⊑ ∀p.R` |
| `mork:ExistentialRestriction` | `D ⊑ ∃p.R`, so every member of D has such a value |
| `mork:DefiningRestriction` | `D ≡ ∃p.R`, so anything with such a value is classified into D |

Under OWL's open-world semantics every form entails and none constrains. Whether data observes a domain or range is a closed-world question, which a `mork:ShapeMapping` answers. A restriction with no range has `owl:Thing` as its filler, and one with no domain is refused (`NoDomain`).

Several domains, or several ranges, are combined by `mork:classCombination`, `mork:UnionOfClasses` by default or `mork:IntersectionOfClasses`. A union of subjects of a subclass restriction is written as one restriction per class, since `(D1 ⊔ D2) ⊑ X` holds exactly when each `Di ⊑ X` does.

A domain or range that yields classes created from data is known only once those creations have run. A global axiom over them is written at the closure of the DAG: a `closure` query selects the members once the creations' strata are done, and the runner writes the one class, or the combination as an OWL list in IRI order. A subclass restriction over them is written once per created class in a later stratum. A restriction whose range, or whose combined subject, is made from data is refused (`RangeFromData`, `CombinationFromData`) until a closure that writes restrictions is needed.

### 7.7 Guards

`mork:appliesWhen` names a SHACL node shape a mapping's focus node must conform to: a datum's own focus node, or, for an assertion or a lookup, the parent's focus node it asserts on. The guard is a `FILTER` on that frame, so every query beneath the mapping inherits it. A guard on a root that names one individual is refused, since there is no focus node to test.

| Shape | Compiled to |
|---|---|
| a property shape's `sh:path` | one property, or the `sh:inversePath` of one |
| `sh:minCount 1`, `sh:maxCount 0`, `sh:maxCount 1` | `EXISTS`, `NOT EXISTS`, and `NOT EXISTS` two distinct values |
| `sh:hasValue` | on a property shape the path having the value, on a node shape the node being it, by `sameTerm` |
| `sh:in`, `sh:class`, `sh:datatype`, `sh:nodeKind` | each value meeting it, so a node with no value conforms, as in SHACL. `sh:in` compares by RDF term, never by value, and `sh:class` reads `rdf:type/rdfs:subClassOf*` in the source |
| `sh:not`, `sh:and`, `sh:or` | `!`, `&&` and `\|\|` of the inner shapes |

Any other SHACL feature, such as `sh:pattern`, a sequence path or a count beyond one, refuses the mapping (`GuardUnsupported`), since a guard compiled in part would admit nodes the shape does not. Names, messages and severities are ignored. The guard runs on the skolemised source (§12), so `sh:nodeKind sh:BlankNode` matches nothing.

Guarded siblings on one path divide its nodes. When two or more datums share a path and all are guarded, a check names each node none of them admits (`Unguarded`).

The tests take pySHACL as the oracle. For each of fifteen shapes over one fixture graph, one validation targets every node and the compiled guard runs over the same graph, and the two must agree node for node.

### 7.8 Value expressions

A `mork:valueExpression` on an assertion is a number computed from what the focus node holds, which MORK keeps apart from the template expressions so that its strings stay a monoid. The assertion writes the result property on its parent's target node. Beneath a source-node datum (§6) that is the carrier itself, so the derived value lands beside the values it was computed from and nothing is minted. One `CONSTRUCT` writes it, over the root's iteration and the pattern of each path the expression reads, the expression in a `BIND`.

```sparql
BASE <http://example.org/out/>
CONSTRUCT { ?f1 <http://example.org/tgt#annualRecurringRevenue> ?value4 . }
WHERE {
  ?f1 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/src#Subscription> .
  ?f1 <http://example.org/src#monthlyPrice> ?v2 .
  ?f1 <http://example.org/src#periodsPerYear> ?v3 .
  BIND (<http://www.w3.org/2001/XMLSchema#decimal>(?v2 * ?v3) AS ?value4)
}
```

That is a subscription's annual recurring revenue, the product of its monthly price and its periods per year. Each node compiles as follows, and the whole expression is cast to its root's `mork:resultDatatype` when that is `xsd:integer`, `xsd:decimal`, `xsd:float` or `xsd:double`.

| Expression | SPARQL |
|---|---|
| `mork:TypedRefExpression`, `mork:dataRef` | the variable its path is bound to. A path two operands share is bound once. The value is not cast, so a value that is no number leaves the expression undefined |
| `mork:TypedLiteralExpression`, `mork:typedValue` | the literal, written by rdflib with its datatype, so its text cannot end the string it is in (PRI-55) |
| `mork:SumExpression`, `mork:DifferenceExpression`, `mork:ProductExpression`, `mork:QuotientExpression` | `(left + right)`, `-`, `*` and `/`, with SPARQL's numeric promotion. A quotient is a decimal at least, since SPARQL divides integers into a decimal |
| `mork:RoundingExpression`, `mork:roundingScale` | at scale 0 `ROUND(x)`. At a positive scale `(ROUND(x * 10^scale) / 10^scale)`, and at a negative scale `(ROUND(x / 10^-scale) * 10^-scale)`, so 1250 at scale -2 is 1300 and a tie goes toward positive infinity as `ROUND` does. A scale beyond 18 places is refused (`ScaleOutOfRange`), since a power of ten past that does not fit an engine's integer |
| `mork:ChoiceExpression` | `IF(left op right, whenTrue, whenFalse)`, with the six comparison operators as `<`, `<=`, `=`, `!=`, `>=` and `>`. Only the branch taken is evaluated, so a division by zero in the branch not taken does not undefine the value |

**Where a value is undefined, nothing is written.** A `BIND` whose expression raises leaves its variable unbound, and a `CONSTRUCT` template with an unbound variable writes no triple. So a carrier missing an operand gets no value, a quotient by zero gets none, and a derived property is never half written. XPath divides a float or a double by zero to INF or NaN where it divides a decimal or an integer to an error, and a quotient is undefined at zero whatever its datatype, so a quotient whose datatype is float or double divides by `IF(divisor != 0, divisor, ?undefined)`, a variable no pattern binds. The divisor is then written twice, which is a cost only for a quotient nested in a divisor.

Two checks report what was not written, each over the same iteration as the construct.

| Code | A row means |
|---|---|
| `OperandMissing` | the focus node has no value at a path the expression reads. The value names the path, as the compiler wrote it, one check for each distinct path |
| `ValueUndefined` | the focus node has every value, and the expression is still unbound, as for a quotient by zero or a value that is no number. The value names the property that was not written |

A path that yields several values gives several results, one for each combination, and no check reports it.

**A derivation takes an engineering review, recorded as `DerivationReview`.** The finding is a warning on the assertion, naming the property it writes. It says that the value is computed by an expression and a reviewer should confirm the expression and the datatype of its result (ADR-A41). It is raised for every derivation. The findings are named by the kind of mapping they review, `DerivationReview` here, `ExpansionReview` for an expansion (§7.11) and `MappingReview` for a merge (§7.9) and a join (§7.10).

**What the engines do differently.** The compiled query gives Oxigraph and rdflib the same values on every case the tests cover, and two things differ. A decimal product keeps its operands' scale on rdflib and is canonical on Oxigraph, so 29.50 times 12 is `"354.00"` there and `"354"` here, the same value and two terms. A reader of a result compares values, never lexical forms, and a test that joins on the term does not. A double divided by zero is INF on Oxigraph and an error on rdflib, which the quotient's guard above removes. Nothing here is yet an entry in the record of store behaviour, which the maintainer adds the domain's findings to.

### 7.9 A node made for each instance

A source-node datum (§6) with a contextual datum beneath it writes a node of its own for each instance. That is a graph construction, and it needs no case beyond the ones above. The root iterates the class and is each instance itself. The contextual datum mints and types the node and is glued to the instance by an R-Box match. An assertion beneath it writes each value. For an order that gives a supplier keyed by a supplier code, with the code a required value and the name optional, the compiled query that writes the node and the link is

```sparql
BASE <http://example.org/out/>
CONSTRUCT { ?t3 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/tgt#Supplier> . ?f1 <http://example.org/tgt#suppliedBy> ?t3 . }
WHERE {
  ?f1 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/src#Order> .
  FILTER (((EXISTS { ?f1 <http://example.org/src#supplierCode> ?any2 . })))
  ?f1 <http://example.org/src#supplierCode> ?v4 .
  BIND (IRI(CONCAT("order-supplier/Supplier/", ENCODE_FOR_URI(STR(?v4)))) AS ?t3)
}
```

**The guard sits on the node, so an instance contributes whole or not at all.** A guard (§7.7) is a `FILTER` on its frame, and every query beneath inherits the frame. The assertions for the code and the name each repeat the guard and the identity, whole, so an instance the guard excludes writes no type, no link and no value, even where another instance has made the same node. The node's identity is formed from the key, here `order-supplier/Supplier/` and the code, so every order with one code reaches one node. A node for each instance names `mork:conceptName` and no key, and takes the default hash of the instance's identifier, so no two instances reach one node.

**An optional value is not in the guard.** An order with no name still gives its supplier and its link, and the assertion for the name writes nothing for it. A value is required when the guard has a property shape with `sh:minCount 1` at its path.

Two checks report what the compiled queries leave out or merge. They are emitted only for a contextual datum beneath a source-node datum that follows no path of its own, and the second only where the node's identity is read from the source.

| Code | A row means |
|---|---|
| `InstanceExcluded` | the guard excluded the focus node, which contributed nothing. The value names the path of a required value it lacks, one row for each. A guard condition that is not a required value, such as `sh:hasValue`, excludes without a row |
| `ValueDisagrees` | the node is made from several instances and they give it different values at the assertion's path. One row for each value, with the node as the focus, and the assertion names the property. Each value was written. A value the identity itself reads is the same for every instance, so it has no check |

Where a keyed node merges instances, the compiler also reports `MappingReview`, a warning on the datum, since a merge is where a reviewer should confirm that the instances which share a key are one thing (ADR-A41). A node for each instance merges nothing and gets none. Values are compared as RDF terms, so `1.0` and `1` disagree. An instance with several values at an assertion's path gives several values to its node, which also disagree.

A key is spelled into the node's identifier, so the compiler cannot tell a key that may be personal or may change from one that may not. Choosing one is the author's, and the Surface contract that lowers into this case states the boundary.

### 7.10 A node of a second class, found by equality

A source-node datum (§6) can have a second datum beneath it that takes a node of another class of the source, the node whose values equal the instance's. That is a join, and it is the case a lookup (§7.3) is not, since a lookup reads reference data and a join reads the source. The datum states the class it iterates with `mork:mappingFor`, takes `mork:SourceNodeIdentity` so the node it finds is its target and nothing is minted or typed, and is glued to its parent by an R-Box match, which writes the link from the parent and nothing else. Each `mork:joinsOn` states one equality, the value at `mork:parentRef` from the parent's node and the value at `mork:ownRef` from the node found, with one condition for each part of a composite key. A parent's value is the values of its conditions taken together, so a parent with two codes has two values. For an order that names its customer by a code, with the code a required value and a code naming at most one customer, the compiled query that writes the link is

```sparql
BASE <http://example.org/out/>
CONSTRUCT { ?f1 <http://example.org/tgt#placedFor> ?f2 . }
WHERE {
  ?f1 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/src#Order> .
  ?f1 <http://example.org/src#customerCode> ?v3 .
  FILTER (((EXISTS { ?f1 <http://example.org/src#customerCode> ?any4 . })))
  ?f2 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/src#Customer> .
  ?f2 <http://example.org/src#code> ?v3 .
  { SELECT ?f1 ?v3 WHERE { ?f1 <http://example.org/src#customerCode> ?v3 . FILTER (((EXISTS { ?f1 <http://example.org/src#customerCode> ?any6 . }))) ?f5 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/src#Customer> . ?f5 <http://example.org/src#code> ?v3 . } GROUP BY ?f1 ?v3 HAVING (COUNT(DISTINCT ?f5) = 1) }
}
```

**The guard is the parent's.** A guard (§7.7) on a join datum is a `FILTER` on the parent's node, since it says which parents join and the node found is not the one it tests. The query repeats it, so a parent that lacks a required value writes no link even where a node matches its other values. The guard holds the parent's required values and never the node found's, beyond the key the node was matched on, so a required value of the second class other than the key goes unchecked. The mapping that needs one states it where the node is read, and nothing here checks it.

**Each condition compares its two values as a lookup's do.** A condition states `mork:lookupComparison` and `mork:lookupDatatype` for itself, with the three comparisons and the lexical fallback of §7.3, and a condition that states no comparison is a term comparison, never read from the datum or from a lookup's default, since a join datum states neither property and the compiler refuses one that does (`JoinDatumComparison`). So one key may compare a string pair as the same term and an integer pair by a cast, and a condition may cast its parent's value to the type the node found holds, such as the string `"42"` to the integer `42`. A term comparison shares one variable between the two patterns, as the query above does, and a cast comparison binds the parent's value cast to the datatype first and shares that, so an engine can serve either from an index and the cost of a join is one probe for each parent value. A lexical comparison binds the text of each side and shares that, so each side is read once and the two are joined on it, the nodes' side in a sub-select of its own (§14.1). The compiler never uses SPARQL's value equality, which the two engines read differently across datatypes that derive from integer (TSD-64). A cast with no datatype is read as lexical for that condition alone.

**Two limits are stated, never implied.** `mork:joinCardinality` counts for each value of a parent. Under `mork:AtMostOneMatch` the query above is limited to the values that find exactly one node, so an order with two codes that each name one customer has two links, and a code that names two customers writes no link for it and is reported with each. `mork:AnyNumberOfMatches` writes a link for each match and adds no such limit. `mork:linkCardinality` counts for the parent in all and means `mork:AnyNumberOfMatches` where the datum states none. Under `mork:AtMostOneMatch` the query is also limited to the parents whose values together find exactly one node, so the same order with two codes writes no link and is reported with both customers. Each count is a sub-select over the join again. It names the node it counts with a variable of its own and shares with the outer query only what it projects, the parent and, for a value, the compared values, since a variable the outer query has bound and the sub-select does not project is bound inside it too on rdflib (TSD-79).

Four checks report what the compiled queries leave out. `InstanceExcluded` is §7.9's and names each parent the guard excludes with the value it lacks, and the others are emitted for a join datum only.

| Code | A row means |
|---|---|
| `JoinUnmatched` | the parent holds every value the join compares and no node of the class has them, so no link was written. The value is the parent's value, or the values joined by a slash for a composite key. Emitted only where `mork:reportsUnmatched` is true, as a warning or, where `mork:unmatchedSeverity` is `mork:InfoFinding`, as information, which a join on candidate evidence states |
| `JoinAmbiguous` | one value of the parent finds several nodes where `mork:joinCardinality` is `mork:AtMostOneMatch`, so no link was written for it. One row for each match, the match as the value. Emitted only under `mork:AtMostOneMatch` |
| `JoinManyMatches` | the values of the parent together find several nodes where `mork:linkCardinality` is `mork:AtMostOneMatch`, so no link was written. One row for each match, the match as the value. Emitted only under `mork:AtMostOneMatch` |

A parent that lacks a value the join compares, and is not excluded by a guard, has no pair to compare and is neither matched nor unmatched, so it says nothing, on required and on candidate evidence alike. A join takes a mapping review (ADR-A41), so the compiler reports `MappingReview` on the join datum every time, since the condition and the number of matches it allows are where a reviewer's judgement is needed.

**A join reads source data.** The nodes it finds are the source's own, so a node in the reference data is never one of them, and source data can add nodes to a join where it cannot add codes to a lookup. A join writes only the link and refuses a mapping beneath it (`JoinWrites`). A value from the node found is reached through the link by a read path.

### 7.11 An expansion, one statement for each node a path reaches

An assertion directly beneath a source-node datum (§6) writes on the node the datum iterates, so an assertion whose `mork:dataRef` is a path that reaches several nodes restates one relation as one statement for each of them. That is an expansion, and it needs no case of its own beyond the assertion's. A path is SPARQL's (§4.2), so the members of an RDF list are `src:items/rdf:rest*/rdf:first` and the ancestors of a node by a relation are `src:broader+`. For a bundle that holds a list of items, with the list a required value, the compiled query that writes each member is

```sparql
BASE <http://example.org/out/>
CONSTRUCT { ?f1 <http://example.org/tgt#contains> ?v3 . }
WHERE {
  ?f1 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/src#Bundle> .
  FILTER (((EXISTS { ?f1 <http://example.org/src#items> ?any2 . })))
  ?f1 <http://example.org/src#items>/(<http://www.w3.org/1999/02/22-rdf-syntax-ns#rest>*)/<http://www.w3.org/1999/02/22-rdf-syntax-ns#first> ?v3 .
}
```

**Nothing is minted and a node that reaches nothing writes nothing.** A member is the value as the source gives it, a node or a literal, written as the object of the statement, so no identity is formed. The `CONSTRUCT` writes a set, so a member a list holds twice is one statement. A bundle whose list is empty, or a category with no ancestor, has no solution and writes nothing. The guard (§7.7) on the assertion is tested on the node it asserts on, so a node that lacks a required value writes no statement.

Three checks report what the compiled query leaves out. They are emitted only for an assertion with a `mork:dataRef` directly beneath a source-node datum, and neither applies to an assertion that writes on a node the mapping minted.

| Code | A row means |
|---|---|
| `InstanceExcluded` | the guard on the assertion excluded the focus node, which contributed nothing. The value names the path of a required value it lacks, one row for each. It is the check of §7.9, emitted here for an assertion that carries the guard |
| `CollectionEmpty` | the focus node, admitted by the guard, holds a value at the first step of the path and reaches no node by the whole path, so the expansion wrote no statement for it. The value is the path as the compiler wrote it. It is information and not a warning, since an empty list is not a defect. A node that lacks the property the path starts from has no collection and is silent, as a join's parent that lacks the values it compares is, so on candidate evidence only an empty collection is reported. A path that starts with an alternative asks for any of its parts, an inverse for the inverse property, and a sequence for its first part and for the part after one that may take no step |
| `ClosureCycle` | a node that reaches itself through a closure the path walks, `*` or `+`, among the nodes the focus node reaches before the closure and the nodes the closure reaches. The focus is that node and the value is the closure as the compiler wrote it, `<broader>+` or the `rest` of a list. It is a warning, since a node that is its own ancestor or a list that never ends is not what a hierarchy or a list holds, and the expansion still writes what the path reaches |

**The number of statements depends on the data, so the compiler records an expansion review.** The finding `ExpansionReview` is a warning on the assertion, naming the path. It says that one node may give as many statements as the path reaches and a reviewer should confirm that the target can take them (ADR-A41). It is raised for every expansion, whatever the path, and has no limit to compare with, since a contract that bounds the count is a decision of its own. A closure over a deep hierarchy writes a statement for each ancestor of each node, and a cycle in the relation makes a node its own ancestor, which SPARQL's path semantics allow and `ClosureCycle` reports. The check is a query of its own for each closure the path walks, so a list's members, which walk the list's cells with `rdf:rest*`, take one more walk of each list.

### 7.12 A node made for each member

A contextual datum that states `mork:memberRef`, beneath a source-node root, is made once for each node its path reaches from the root's node. That combines an expansion (§7.11) with a graph construction (§7.9), and the one thing it needs beyond them is to bind the member once, so that the datum's identity, its link to the root's node and every value beneath it read the same one. A reference reads one value for each solution, so an identity and a value that each read the collection would pair every member with every other. The datum keeps the root's focus node, so its guard is tested on the instance as in §7.9. It binds the member as a variable of its own frame, which every query beneath it inherits.

```sparql
BASE <http://example.org/out/>
CONSTRUCT { ?t6 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/tgt#Line> . ?f1 <http://example.org/tgt#hasLine> ?t6 . }
WHERE {
  ?f1 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/src#Bundle> .
  FILTER (((EXISTS { ?f1 <http://example.org/src#bundleCode> ?any2 . })) && ((EXISTS { ?f1 <http://example.org/src#items> ?any3 . })))
  ?f1 <http://example.org/src#items>/(<http://www.w3.org/1999/02/22-rdf-syntax-ns#rest>*)/<http://www.w3.org/1999/02/22-rdf-syntax-ns#first> ?m4 .
  FILTER (!(isBlank(?m4) || STRSTARTS(STR(?m4), "urn:mork-rdf:skolem:v1:")))
  BIND (IF(isLiteral(?m4) && DATATYPE(?m4) != <http://www.w3.org/2001/XMLSchema#string>, CONCAT(STR(?m4), "^^", STR(DATATYPE(?m4))), STR(?m4)) AS ?s5)
  ?f1 <http://example.org/src#bundleCode> ?v7 .
  BIND (IRI(CONCAT("bundle-line/Line/", CONCAT(ENCODE_FOR_URI(STR(?v7)), CONCAT("/", ENCODE_FOR_URI(?s5))))) AS ?t6)
}
```

**Three things read the member.** A `mork:MemberExpression` in the identity template is the member spelled, and encoded where it is inside a concatenation. An assertion beneath the datum that states `mork:dataMember true` writes the member itself as its value, a node or a literal as it is. A datum that states no identity has one node for each focus node and member, the base, the name and the SHA-256 of the focus node's IRI, then `/` and the member spelled and encoded. The author's identity template decides what a node merges, so a template that omits the focus node's own values and reads the member alone gives one node for each member wherever it occurs, and `ValueDisagrees` reports the values two instances give such a node.

**A member is spelled as a node or a literal.** A node is its IRI. A literal is its lexical form, and the datatype follows after two carets where it is not `xsd:string`, so the integer 7 and the string "7" are two names and a plain string stays plain. `mork:memberName` names a property of the members whose value is unique for them, and the datum then spells that value, in the same way, in place of the member. A name may belong to a blank node, and the run names the source's blank nodes by the skolem rule (§12.2), so a blank node reaches the query as a skolem IRI there and as itself on an engine given the source as it is. The compiler treats both as blank, by the skolem prefix. An assertion that states `mork:dataMember` writes a member that is a blank node and has a stable name as the value of that name, and never as a blank node, so the run's skolem IRI does not reach the output. A member that is not blank is written as it is.

**The member as the node.** `mork:identityRule mork:MemberIdentity` makes the member the datum's target node. Nothing is minted, and the type, the link and the values beneath are written on the member. The member is required to be a node of the source, an IRI that is no skolem IRI, so a literal or a blank member is left out and reported. The datum states no template, no name and no member name.

**A member the datum is not made for is reported, and the instance's other members are written.** The datum's own frame leaves such a member out, so the other members of the same focus node reach every query beneath it.

| Code | A row means |
|---|---|
| `MemberUnnamed` | the focus node holds a member that has no name to spell, a blank node where no `mork:memberName` is stated or a member without a value of it. The focus is the focus node and the value is the member. No node was made for it |
| `MemberNotIri` | the focus node holds a member that is a literal or a blank node, where the member itself is the node. The focus is the focus node and the value is the member. Nothing was written on it |

The datum also takes `InstanceExcluded` (§7.9), for the focus nodes its guard excludes, and `CollectionEmpty` and `ClosureCycle` (§7.11), for the path to the members, where a focus node that holds the property its path starts from and reaches no member is reported as information. `IdentityAmbiguous` groups by the focus node and the member, since a focus node has one node for each member and is ambiguous only where one member gives it two, as a name that is stated twice does.

**Two findings, as the datum is an expansion and may be a merge.** The number of nodes for one focus node depends on the data, so the datum records `ExpansionReview` (§10.1), naming the path. A datum whose identity reads the member without the focus node, or the member as the node, merges the focus nodes that share a member, which is where `MappingReview` (§7.9) is recorded. A node for each focus node and member merges nothing and takes the first alone. A key of the focus node's values and the member takes both, since it merges the focus nodes that share the values.

**The compiler refuses a datum that is no datum made for each member.** `MemberIncomplete` is raised where the datum sits beneath no root with `mork:SourceNodeIdentity` or states, with `mork:MemberIdentity`, an identity template, a name or a member name. `MemberOutside` is raised for a member expression, or an assertion that states `mork:dataMember`, that is not beneath such a datum. `MemberValueIncomplete` is raised for an assertion with `mork:dataMember` that lacks an R-Box match or a parent, or states another value.

## 8. Templates

An instantiation (`mork:templateMapping`) is merged with its template before classification: the instantiation's own values first, the template's where it gives none. Its children are its own, followed by the template's children that none of its own children stands for. A child that stands for a template's child is merged with it as an instantiation is merged with its template, its own values first and the template child's where it gives none, at every level, so a template states the matches and the instantiation gives the paths. A template's children are classified only as part of each instantiation, never on their own. Each of the template's children is compiled under every instantiation, in that instantiation's context, and a query's `path` names the instantiation, so a reviewer sees which one it came from.

A template child that no child of the instantiation stands for and that states a path is taken as it is. One that states no path, which is to say a property assertion with no value or a lookup with no `mork:dataRef`, has nothing to write, so the compiler writes nothing for it and warns (`TemplateChildNotBound`), naming the instantiation and the child. That lets a template offer parts that a source may lack.

A template that is neither a root (it iterates nothing) nor a child is abstract, and is compiled only through its instantiations. A template that is itself a full mapping also compiles on its own.

**Which child stands for which.** MORK's README section 5.5 states the rule, and the reader follows it. There are three ways, in this order of precedence.

1. A child of the instantiation that names a child of the template with `mork:templateBinding` stands for it.
2. Where the children of both are given as one `skos:OrderedCollection` each, as the `mork:compositeNarrowerMapping` of the mapping, the children in the same position stand for each other, up to the length of the shorter collection. A template child that a binding names is left to it.
3. Where children state `mork:mappingIndex`, those with the same index stand for each other.

A child stands for at most one template child, and a stronger way wins. Several children of the instantiation can stand for one template child, by a binding or by stating its index, and each takes the template child's values where it gives none and writes them. Positions and indexes count from 0, where XPath counts from 1. Where one side is a collection and the other states indexes, the position of a child in the collection is its index. Children given as a collection are children of the mapping, as direct ones are. A mapping whose children are a collection and also another narrower mapping, or two collections, is not read as ordered.

A template states an index once. Two of its children that state one are an error (`TemplateIndexRepeated`) that names the template and both children, reported once however many instantiations read the template. An instantiation of it is refused, wherever the template is read, so nothing of it is merged or compiled.

### 8.1 Libraries

A scheme may instantiate a template that is a mapping of a `mork:MappingLibrary` it names with `mork:readsLibrary`, which ADR-A156 (Proposed) decides and README section 5.5 of MORK describes. The compiler is given the scheme and the libraries as its input. A library's mappings are templates, so the compiler never compiles one on its own.

- **Which template.** A template is resolved from the scheme or from a library the scheme names, and a library's own templates from the libraries it names. Reading is not transitive. A mapping that names a template of any other scheme is refused by name (`TemplateNotRead`), with the template and the schemes it belongs to, and so is a mapping whose template is refused. A library the scheme names that is not a `mork:MappingLibrary` of the input is `LibraryNotGiven`. A library given and not named is never read, and a member of a library that no instantiation reaches writes nothing.
- **How it is read.** The template is merged as one of the scheme is (§8), and compiled under each instantiation. Its children keep their IRIs, a child of the instantiation stands for one as within a scheme, and a template that instantiates another is merged whole whatever order the IRIs sort in. Its paths and names are read with the prefixes its library declares, whoever instantiates it, and an expression of its identity or value is read with them too, so a scheme need not declare the prefixes a library uses.
- **Equal to a copy.** A scheme that instantiates from a library compiles to the same queries as the same scheme with the templates copied in, each under its own IRI, which a test holds on the examples of MORK's `examples/Library`.
- **A library alone.** Compiling a library writes no query and reports `LibraryNotCompiled`, as information in every mode.
- **Validation.** MORK's shapes read the libraries with the scheme, so a library with a cycle in what it reads is an error and a template without a label or a definition is a warning.
- **Digest.** The mapping digest is that of every graph given, the libraries a scheme does not name included.

### 8.2 A scheme with its templates merged in

`merge_templates(g, scheme, libraries, at=None, target_vocabulary=None)` of `mork_rdf.merge` returns the scheme as an equivalent MORK graph, with its findings, in which every template it instantiates, from its own part or a library, is merged into its instantiations. No `mork:templateMapping`, `mork:templateBinding` or `mork:readsLibrary` is left, and the library and the templates are not in it. It is a step on the source, MORK in and MORK out, which a compiler for a source of any format takes first, so `mork2rml` compiles this graph in place of reading templates itself. It is pure and deterministic, and makes no choice that belongs to a backend. It decides nothing of its own. The reader decides what stands for what and which values an instantiation takes, and the function writes those decisions as triples, so a template is resolved once.

- **Equal to the scheme.** Compiling the merged graph gives the queries of compiling the scheme with its templates, up to the names of the template children, which a test holds on the examples of MORK's `examples/Library`.
- **A template child copied in.** A child no child of the instantiation stands for becomes a node of its own in each instantiation, with its own children copied under it. It is named from the instantiation's IRI, a part of its library's IRI and the child's local name, joined with `_`, for example `https://example.org/shop#Thing_common_Name` for the child `Name` of the library `https://example.org/library/common`, so the name stays whole when it is read after its last `#` or `/`. The part of a library's IRI is its last segment after a `#` or a `/`, a separator that ends the IRI dropped. A child of a copy is named from the copy, as in `https://example.org/shop#Thing_common_Name_common_First`. A child of the scheme's own part has no library, so it is named from the instantiation and its local name alone, `https://example.org/shop#Thing_Name`. A datum that is named by its node's name has the name written out with `mork:conceptName`, since the copy's name is no longer the child's. A node that a template child was merged into keeps its own IRI. Two copies with one name, and a copy named as a node the merged graph already holds, are the error `CopyNameClash`, which names both, and the copy is left out.
- **Provenance.** A node that took values from a template, or is a copy of a template's child, says so with `prov:wasDerivedFrom` and the template or child, and, for a child, with `prov:wasInfluencedBy` and the instantiation it is under. A node that took values from a template that itself took values from another is derived from both.
- **Paths and prefixes.** A path or a name a library wrote is read with the library's prefixes, so the merge declares the prefixes of each library it reads on the scheme with `sh:declare`. A prefix that the scheme, or a library whose IRI sorts before, declares with another namespace is renamed deterministically, `src` of the library `https://example.org/library/common` becoming `src_common`, from the prefix, `_` and the part of the library's IRI. Every path and name copied from that library, and each expression of its identity or value and each join condition, is then written with the new prefix. Only the prefix is rewritten, where a prefixed name stands outside an IRI in angle brackets and outside a quotation, so a path stays readable and a scheme stays one MCN can write. A renamed prefix that clashes again, with the scheme's or another library's, is the error `PrefixRenameClash`, which names both declarations. The prefix is then not declared, and the scheme is not to be compiled from the merged graph.
- **What is left out.** The mappings of other schemes, every library and its members, and a scheme's own abstract templates with their children. What is not a mapping of a scheme or a library is kept.
- **Not merged.** A mapping that instantiates a template and belongs to no scheme is not merged, since a merge reads a scheme.

## 9. Time, governance and confidence

### 9.1 In force and superseded

A mapping is in force at `at` when `at` is not before its `mork:effectiveFrom` and is before its `mork:effectiveUntil`. A mapping that a mapping in force supersedes, by `mork:supersedes` or Foundation's `fnd:supersededBy`, is out of force. A mapping out of force is reported (`NotInForce`, `Superseded`) and not compiled, and so are its descendants. So compiling the same graph at two instants gives each instant's mapping, which §15 shows with a status mapping and its successor.

### 9.2 Compilation modes

The scheme's `mork:compilationMode` is draft (the default), review or production (ADR-A22). In every mode the compiler reports what it cannot compile and compiles the rest. In production mode any error refuses the whole compilation with `CompileError`, whose findings say why, since a production mapping must compile whole or not at all. MORK's production gate on generative mappings applies through its shapes (§4.3).

### 9.3 Uncertainty and evidence

A mapping that is a question for review is never compiled, because compiling it would make its answer look decided:

- `a mork:UncertainMapping`, or `mork:incompleteMapping true`, is an error (`Uncertain`).
- A mapping whose only target link is a possible match (`mork:possibleMatch`, `lexicalMatch`, `semanticMatch`, `structuralMatch`, `partialMatch`, `pathMatch`) has no exact, broad or A-Box match, and so classifies as nothing and is refused.
- A hypothesis or weighted match that names no target is evidence for a reviewer, reported as information (`Evidence`).

### 9.4 Confidence

A mapping's effective confidence is its own `mork:weighting` as a fraction of 100, times the least of its children's effective confidences, a mapping with no weighting counting as certain. This is MORK's rule that a chain is only as strong as its weakest link. Every compiled mapping's effective confidence is in the output. With `min_confidence`, a mapping below it is dropped (`BelowConfidence`) and its descendants with it.

## 10. Findings

A finding has a code, the mapping it is about, a message and a severity. Info loses nothing. A warning compiles something a reviewer should know about. An error is a mapping not compiled, which in production mode fails the compilation.

### 10.1 Compile time

| Code | Severity | Meaning |
|---|---|---|
| `MorkShape` | error or warning | the mapping graph violates one of MORK's shapes |
| `EmptyScheme` | error | no mapping node names the scheme |
| `TemplateNotRead` | error | a mapping names a template of a scheme that its scheme does not read with `mork:readsLibrary`, or one whose template is refused (§8.1) |
| `LibraryNotGiven` | error | a scheme names a library that the input does not hold as a `mork:MappingLibrary` (§8.1) |
| `TemplateChildNotBound` | warning | an instantiation gives nothing for a child of its template that states no path, so nothing is written for it (§8) |
| `TemplateIndexRepeated` | error | a template that states one `mork:mappingIndex` on two of its children, which names the template and both, and refuses each instantiation of it (§8) |
| `PrefixRenameClash` | error | a prefix of a library that is renamed because it clashes, and clashes again under its new name (§8.2) |
| `CopyNameClash` | error | a template child copied under a name that another copy has or that a node of the merged graph has, which is not copied (§8.2) |
| `LibraryNotCompiled` | info | the scheme compiled is a library, whose templates are compiled through the schemes that instantiate them (§8.1) |
| `NotInForce`, `Superseded` | info | out of force at `at` |
| `OtherBackend` | info | a generative mapping, for the SHACL, SWRL, projection or RML backend, or a mapping for a concept whose representation scheme's `mork:format` is not `mork:RDF` |
| `Uncertain` | error | an uncertain or incomplete mapping |
| `Evidence` | info | a hypothesis or weighted match with no target |
| `PlaceholderForm` | error | the placeholder forms that predate template expressions |
| `NotCompiled` | error | a property this backend does not compile (§10.2) |
| `BadPath` | error | a path that does not parse or names an undeclared prefix |
| `StratumUnknown` | error | a generic match the target vocabulary does not type |
| `NarrowMatch` | error | a narrow match in any stratum |
| `LookupIncomplete` | error | a lookup missing its R-Box match, reference class or source |
| `LookupInline` | error | a lookup whose own `mork:dataInline` is a constant, not `""` |
| `LookupLexical` | info | a lookup compared lexically, since a cast comparison has no datatype or the match is on a name |
| `LookupComparisonUnknown` | error | a `mork:lookupComparison` that names no comparison |
| `NoGluingProperty` | error | a contextual datum with no R-Box match to join it to its parent |
| `NoParent` | error | an assertion with no parent |
| `NoValue` | error | an assertion with nowhere to take its value from |
| `CorrespondenceSource`, `CorrespondenceUnused` | error, warning | a correspondence with no source individual, or not beneath an assertion |
| `Unclassified` | error | fits no case |
| `NoIterator` | error | a root datum that names no source class |
| `RootPathIgnored` | warning | a root's concept has a `mork:path` |
| `ExpressionIncomplete`, `ExpressionUnknown` | error | a template or value expression that cannot be compiled |
| `DerivationIncomplete` | error | a `mork:valueExpression` with no R-Box match, no parent, or another value beside it (§7.8) |
| `IdentityRuleUnknown` | error | a `mork:identityRule` other than `mork:SourceNodeIdentity` (§6) |
| `ScaleOutOfRange` | error | a rounding to a scale that is no integer within 18 places of the point (§7.8) |
| `DeferredOutcome` | error | a deferred reference to the outcome of a mapping that is off the chain and no named creation (§7.5) |
| `DeferredUnresolved`, `DeferredTemplate` | error | a deferred reference that yields nothing, or a name template with no focus node to read |
| `DeferredCycle` | error | mappings that read each other's output, so no stratum order exists |
| `AxiomsOnExistingProperty` | error | domain or range axioms on a property the mapping does not create |
| `AxiomFormUnknown`, `NoDomain` | error | an axiom form that names no form, or a restriction with no domain |
| `BadIRI` | error | an IRI a mapping names, such as its `mork:individualIRI`, that is not absolute |
| `GuardUnsupported` | error | a guard using SHACL the compiler cannot compile (§7.7) |
| `RangeFromData`, `CombinationFromData` | error | a restriction over classes made from data that would need a combination at the closure (§7.6) |
| `NoName` | error | a broad R-Box match with no name for the property it creates |
| `BroadMatch` | warning | a broad match, compiled |
| `MappingReview` | warning | a contextual datum beneath a source-node datum whose identity is read from the source, so it merges the instances that share the values and a reviewer should confirm the merge (§7.9), and every join datum, whose condition and number of matches a reviewer should confirm (§7.10) |
| `ExpansionReview` | warning | an assertion with a `mork:dataRef` directly beneath a source-node datum, which restates a relation as a statement for each node its path reaches, and a datum made for each member, so the number of statements or nodes for one node depends on the data and a reviewer should confirm the target can take it (§7.11, §7.12) |
| `DerivationReview` | warning | a derivation, which writes a value computed by an expression, so a reviewer should confirm the expression and the datatype of its result (§7.8) |
| `MemberIncomplete` | error | a datum that states `mork:memberRef` beneath no root with the source-node identity, or with the member identity and an identity template, a name or a member name (§7.12) |
| `MemberValueIncomplete` | error | an assertion that states `mork:dataMember` with no R-Box match or no parent, or another value (§7.12) |
| `MemberOutside` | error | a `mork:MemberExpression`, or an assertion with `mork:dataMember`, that is not beneath a datum that states `mork:memberRef` (§7.12) |
| `JoinIncomplete` | error | a datum that states `mork:joinsOn` and lacks a part of a join: the source-node identity, a path in each condition, the class it iterates, a parent, an R-Box match, a cardinality or `mork:reportsUnmatched`, or that states a link cardinality or an unmatched severity the compiler does not know (§7.10) |
| `JoinWrites` | error | a mapping beneath a join datum, which writes its link and nothing else |
| `JoinComparisonUnknown` | error | a `mork:lookupComparison` on a join that names no comparison |
| `JoinDatumComparison` | error | a join datum that states `mork:lookupComparison` or `mork:lookupDatatype`, which belong to its conditions |
| `JoinLexical` | info | a join condition compared lexically, since its cast comparison has no datatype, which the message names |
| `ParentNotCompiled` | warning | the parent was not compiled |
| `BelowConfidence` | error | under `min_confidence` |

### 10.2 Not compiled by this backend

Some of MORK's vocabulary is about something other than moving instance data, and is not this backend's to compile. A mapping that uses one of the first group is refused rather than compiled without it, because the property would change what it writes:

- **Refused (`NotCompiled`).** `mork:propertyMappingAssertions`, the abstract superproperty of the axiom properties, used directly. `mork:egressProjection`, which describes the reverse direction.
- **Another backend's (`OtherBackend`).** Generative mappings (`ShapeMapping`, `RuleMapping`, `TransformMapping`, `ProjectionMapping`), their query templates, targeting, jurisdictions, scopes and constraints.
- **Read for nothing.** The relations between mappings that carry no meaning for instance data (`mork:siblingMapping`, `closeMapping`, `exactMapping`, `relatedMapping`), review annotations and provenance, and the intent layer. They are kept in the mapping graph for reviewers and change no query.
- **Not yet read.** `mork:templateClassMapping`, which names an OWL class whose axioms are a template for a created class's. A class creation that names one is compiled without those axioms, which is a gap, not a choice.

### 10.3 Run time

Each check is a `SELECT` that the compiler emits beside the constructs, and the runner returns its rows as warning findings with the focus node and value.

| Code | Emitted for | A row means |
|---|---|---|
| `IdentityUnbound` | a datum whose identity reads a path | the focus node lacks the value, so it has no target node |
| `IdentityAmbiguous` | the same | the focus node gives several identities |
| `UnmappedValue` | an assertion with correspondences | the value has no row |
| `LookupUnresolved` | a lookup | no reference node matches |
| `LookupAmbiguous` | a lookup | several match, and each was asserted |
| `TermKind` | an assertion whose property the target vocabulary types | a literal for an object property, or an IRI for a datatype property |
| `OperandMissing` | a derivation, for each path its expression reads | the focus node lacks the value, so the property was not written (§7.8) |
| `ValueUndefined` | a derivation | the focus node has every value and the expression is undefined for them, so the property was not written (§7.8) |
| `InstanceExcluded` | a guarded contextual datum beneath a source-node datum, for each required value in its guard | the guard excluded the focus node for want of the value, so it contributed nothing (§7.9) |
| `ValueDisagrees` | an assertion on a node whose identity is read from the source, beneath a source-node datum | the node's instances give it different values, one row for each value (§7.9) |
| `InstanceExcluded` | a join datum with a guard, for each required value in it | the guard excluded the parent, so no link was written (§7.10) |
| `JoinUnmatched` | a join datum that reports unmatched parents | the parent holds the compared values and no node has them (§7.10) |
| `JoinAmbiguous` | a join datum under `mork:AtMostOneMatch` | one value of the parent finds several nodes, so no link was written for it, one row for each (§7.10) |
| `JoinManyMatches` | a join datum with `mork:linkCardinality` `mork:AtMostOneMatch` | the parent's values together find several nodes, so no link was written, one row for each (§7.10) |
| `InstanceExcluded` | an assertion with a guard and a `mork:dataRef` directly beneath a source-node datum, for each required value in its guard | the guard excluded the focus node for want of the value, so no statement was written (§7.11) |
| `CollectionEmpty` | the same, an expansion | the focus node holds a value at the path's first step and reaches no node by the path, so no statement was written. Information (§7.11) |
| `ClosureCycle` | an expansion whose path walks a closure, `*` or `+` | a node reaches itself through the closure. Warning (§7.11) |
| `MemberUnnamed` | a datum made for each member | the focus node holds a member with no name to spell, so no node was made for it and the other members were written (§7.12) |
| `MemberNotIri` | a datum whose node is the member | the focus node holds a member that is a literal or a blank node, so nothing was written on it (§7.12) |
| `Unguarded` | guarded datums sharing a path | a node of the path that no guard admits |
| `Uncovered` | the scheme, when a declared `mork:Entity` has no compiled root iterating it | a source node of that class, from which nothing was made |

The declared entities are the coverage list. A node of a class the mapping graph does not declare is not reported, because a node reached along a path, such as a book's author, need not be declared, and a check over every typed node would report each of them.

## 11. Output

`compile_scheme` returns a `CompiledMapping`:

| Field | Holds |
|---|---|
| `queries` | each a `CompiledQuery` with the mapping it comes from, its path through the DAG, its kind (`construct`, `check` or `closure`), a check's code, its text, its box (`abox` for instance data, `tbox` for created classes, properties and axioms), the mappings whose output it reads, its stratum, and a closure's head |
| `findings` | the compile-time findings, sorted |
| `confidence` | each compiled mapping's effective confidence |
| `mapping_digest` | SHA-256 of the mapping graph's RDFC-1.0 canonical N-Quads, in lowercase hex (ADR-A143) |
| `at`, `base`, `mode`, `scheme`, `compiler` | what it was compiled from and with |

`text()` is the artefact a reviewer reads, every query headed by the mapping it comes from and its path, and `digest` is the SHA-256 of that text. A compiled mapping is a pure function of the mapping graph, `at`, `base`, the target vocabulary, MORK's shapes and the compiler's version, so a cache keyed by the mapping digest, those inputs and the compiler version never goes stale. The same graph in any triple order gives the same text, which the tests check (PRI-58).

### 11.1 The compiled mapping as RDF

`to_rdf(compiled)` describes a compiled mapping as RDF, in a named graph of its own, so a deployment keeps it beside its mapping graph, under version control or in its graph store, and another component can read what will run (MR-Q6). `from_rdf(graph)` reads it back as the same `CompiledMapping`, which runs as the original does. The node and the graph are named `urn:mork-rdf:compiled:` and the compiled text's digest, so one compilation always has one name, and a description whose queries were changed is refused, since it would be a different compilation.

| Node | Typed | Carries |
|---|---|---|
| the compilation | `mork:CompiledMapping`, `prov:Entity` | `prov:wasDerivedFrom` its scheme, `mork:mappingDigest`, `mork:readAt`, `mork:compiledBase`, `mork:compiledInMode`, `mork:compiler`, and its queries, findings and effective confidences |
| each query | `mork:CompiledQuery`, and `sh:SPARQLConstructExecutable` or `sh:SPARQLSelectExecutable` | its text as `sh:construct` or `sh:select`, `mork:queryIndex`, `mork:queryKind`, `mork:compiledFrom` the mapping, `mork:contextPath` the list of mappings from its root, `mork:stratum`, `mork:outputBox` (`mork:InstanceOutput` or `mork:TerminologyOutput`), `mork:readsOutputOf`, a check's `mork:checkCode` and its `sh:severity` (`sh:Info`, `sh:Warning` or `sh:Violation`), which is what each row it returns is reported as and which the text of the compilation records, and a closure's `mork:closureProperty`, `mork:closureAxiom` and `mork:closureCombination` |
| each finding | `mork:CompileFinding` | `mork:findingIndex`, `mork:findingCode`, `mork:findingSeverity` (`mork:ErrorFinding`, `mork:WarningFinding` or `mork:InfoFinding`), `mork:findingMessage`, `mork:findingAbout` the mapping |
| each confidence | none | `mork:confidenceOf` the mapping, `mork:effectiveConfidence` |

The description uses SHACL's executables for the text, so a SHACL-AF processor can read a query, and none of `mork:TransformMapping`'s properties, since `mork:generatesTransformDefinition` would classify the compiled mapping as one. Its MORK terms are in MORK's specification (MR-22), and later the IR of SPARQL's algebra can attach to the same query nodes.

## 12. Running

`run(compiled, source, reference)` runs the queries on Oxigraph, the repository's default engine for generated SPARQL (STD-153):

The source and the reference data may each be an Oxigraph dataset, an RDF file Oxigraph parses by its extension, or an rdflib graph, which is serialised once to reach Oxigraph and is the slowest. Oxigraph holds the triples from then on.

1. **Skolemise.** Each blank node becomes an IRI by the skolem rule of §12.2, so `STR()` of every focus node is defined, and the same node always gives the same IRI, whatever order the triples arrive in and whatever else the source holds. ODRL policies and most JSON-LD hold their rules as blank nodes, which is why this step matters.
2. **Load.** The skolemised source goes in the default graph, and the reference graph in `urn:mork-rdf:reference`.
3. **Run each stratum.** Stratum 0 holds every query that reads only the source and the reference graph, and stratum n+1 every query that reads what a stratum-n mapping made. Within a stratum each construct runs, and its triples are kept in a graph named by the mapping's IRI, added to the store once the stratum is done, so no query reads its own stratum's output. Each check runs in its mapping's stratum, and each closure collects its members.
4. **Return.** The checks' rows as findings, and, when no sink was given, the instance triples and the T-Box triples with each closure's axiom.

A mapping's output enters the store only when a query of a later stratum reads it, and leaves it when the last such query has run, so the store holds no more than the strata still to run need. The input and the mapping reconstruct any intermediate step, so nothing else is kept for traceability.

### 12.1 Sinks

`run(compiled, source, reference, sink=...)` hands each construct's and closure's triples to a sink as the store yields them, with the query, so a sink knows the mapping and whether the triples are instance data or T-Box. A triple two queries write reaches the sink twice, which a store's set semantics absorbs.

| Sink | Does |
|---|---|
| none given | keeps the triples in memory and returns them as two rdflib graphs, as the studio and the tests use |
| `NTriplesSink(abox, tbox=None)` | writes N-Triples lines as they arrive, the T-Box to its own stream when one is given. Standard output keeps the runner's contract to a stream of lines, for a listener that publishes them to a broker |
| any object with `write(query, triples)` and `close()` | whatever a deployment needs, for example a bounded queue to another process |

Benchmark `mise run check:mork-rdf-run-cost` measures a run's peak memory and time at 10,000 and 100,000 records. At 100,000 a streamed run peaks at 1,041 MB in 13.4 s, and a run kept in memory at 1,499 MB in 26.2 s, the difference being the output held as rdflib graphs.

The queries are SPARQL 1.1 with nothing engine-specific. The tests run the same constructs on rdflib and compare (§16), and a deployment can run them in Fuseki with the same dataset layout.

### 12.2 The skolem rule, version 1

A blank node's IRI is an identity: a mapping reads it with `STR()` and mints target IRIs from it, so the rule that names it decides which target nodes are the same across runs. This section is normative, the vectors in [`tests/skolem-vectors`](tests/skolem-vectors) pin it, and a test re-derives one name by hand from the text below. Any change to the IRIs the vectors hold is a new rule with a new version (ADR-A147).

**Why not canonical labels.** RDFC-1.0 numbers a source's blank nodes over the whole source, so adding one unrelated blank node can renumber the rest. A source holding one author gives it `c14n0`, and the same author beside one more record becomes `c14n1`. The IRI and Identity Patterns catalogue (§9.4) warns that such labels change when the graph changes and are not durable identities. Version 1 uses the source-local deterministic skolem pattern (§9.2) wherever it can, and canonical labels only where it cannot, scoped so that they change only with their own part of the source.

**Terms.** Every term written into a hash is in its N-Triples form: an IRI in angle brackets, a literal with its quotes, language tag or datatype. Every hash is SHA-256 of the UTF-8 text, in lowercase hex.

**Tree nodes.** A blank node is a tree node when it, and every blank node connected to it through triples between blank nodes, is the object of exactly one triple, and exactly one of them is reached from a named node. Such a component is a tree with that node as its root.

1. **Description.** A tree node's description hash is the hash of its triples as subject, each written as the predicate, a space and the object, where a blank object is written `_:` and that object's description hash. The lines are sorted by code point and joined by a line feed.
2. **Name.** A tree node's key is the hash of four lines joined by line feeds: `v1`, the node that reaches it (a named node's IRI, or a blank parent's skolem IRI), the predicate that reaches it, and its description hash. Its IRI is `urn:mork-rdf:skolem:v1:` and the key. A parent is named before its children.
3. **Siblings.** Siblings with the same key are identical in parent, predicate and description, so nothing tells them apart. Each gets the key followed by `-1`, `-2` and so on. Since they are interchangeable, any numbering gives the same graph, and their children's keys differ through their parents' IRIs.

So a tree node's IRI does not depend on the order of the triples or on anything else in the source. It changes when its own description, its predicate or its parent's IRI changes, and an edit below a node changes that node's IRI and every IRI above it to its root blank node. That is RDF's own view, in which a blank node is nothing but its description. A mapping that needs an identity to survive edits to a node's content names the node in the source, or reads a natural key from it into its identity template (§6).

**Other nodes.** A blank node in a cycle, reached by several triples, or reached from no named node is named with its component. The component's triples, those with a member as subject or object, are canonicalised with RDFC-1.0, the component digest is the hash of their canonical N-Triples lines, each followed by a line feed, sorted and joined, and each member's IRI is `urn:mork-rdf:skolem:v1:c:`, the digest, a colon and its canonical label. The IRI holds while the component is unchanged, and the run reports each such component as a warning (`SkolemCanonical`), with its digest and size, so an author knows those target IRIs are not durable across edits to it.

**Cost.** Ground triples pass straight to the store. Only the triples that touch a blank node are held, every description is hashed once, and only the other components are canonicalised. On 100,000 records with a blank-node author each, skolemising peaks at 857 MB where canonicalising the whole source peaked at 1,699 MB, and a plain load at 558 MB.

## 13. Security

- **No text from a mapping reaches a query unparsed (PRI-55).** A path is parsed and written back from its tree, IRI by IRI. An IRI is checked absolute and free of the characters SPARQL's IRI production forbids. A literal is written by rdflib, which escapes it. A path such as `src:author } . DROP ALL #` is refused, not written, as the tests show.
- **Lookups read only reference data.** A source cannot add codes to a lookup's scheme, because the lookup's patterns sit inside `GRAPH <urn:mork-rdf:reference>`. A join reads the source instead (§7.10), so the nodes it finds are the source's own, a source can add nodes to it, and a node in the reference data is never one of them.
- **The queries only read.** They are `CONSTRUCT` and `SELECT`, never an update, so running a compiled mapping cannot change the store it runs on.
- **The compiler never reads source data.** A malicious source can make a run return more or fewer triples. It cannot change what is compiled.

## 14. Cost

Costs are in solutions, per query (STD-020). A lookup's and a join's are measured on Oxigraph 0.5.13, the runner's engine, in §14.1. No other query's cost has been measured on any engine.

| Query | Solutions | Rules relied on |
|---|---|---|
| a root's construct | the focus nodes of its classes, times the values its identity reads | the type index |
| a contextual construct | its parent's solutions times the focus nodes its path reaches from each | a forward path is one index lookup per step. `*` and `+` walk the graph |
| an assertion | its parent's solutions times its values | as above |
| correspondences | the same, joined with a table of k rows | a `VALUES` join |
| a lookup | its parent's solutions plus the reference nodes of its class, each read once | a join on one term both sides hold, which a comparison of text and a cast bind for it (§14.1) |
| a join | its parent's solutions plus the nodes of the second class, each read once, joined on the one term both sides hold for each condition, which a cast and a comparison of text bind for it (§14.1) | the join variable the two patterns share (§7.10) |
| an expansion | its parent's solutions times the nodes its path reaches | a forward path is one index lookup per step. `*` and `+` walk the graph, so a closure over a deep hierarchy costs its depth for each node (§7.11) |
| `IdentityAmbiguous`, `LookupAmbiguous` | one grouping pass over the construct's solutions | |
| `JoinAmbiguous`, `JoinManyMatches`, and the limits of `mork:AtMostOneMatch` | one grouping pass over the join for each limit, which the construct repeats | §14.1 |
| `JoinUnmatched` | the parent's solutions less the nodes of the class, one `MINUS` on the terms the conditions join on | §14.1 |
| absence checks | one `FILTER NOT EXISTS` per solution | STD-029 |
| `LookupUnresolved` | the lookup's records less the reference nodes, one `MINUS` on the term the lookup joins on | §14.1 |

A mapping of n writing nodes is n constructs and at most two checks per node. Each query repeats its ancestors' patterns, so a deep DAG reads the same focus nodes once per descendant. That is the price of one independent query per mapping. A single combined query would read them once and lose the per-mapping traceability that §11 relies on.

### 14.1 A lookup and a join, measured

A lookup compiles to a construct, `LookupUnresolved` and `LookupAmbiguous`, and each reads the records' values and the reference nodes once and joins them on one term.

| Comparison | The record's side | The reference nodes' side |
|---|---|---|
| lexical, a cast with no datatype, a lookup expression | `BIND (COALESCE(STR(?key), false) AS ?text)` | `{ SELECT DISTINCT ?found ?text WHERE { GRAPH <urn:mork-rdf:reference> { ?found <p> ?code . ?found a <C> } BIND (COALESCE(STR(?code), true) AS ?text) } }` |
| a match on the reference node's name | the same | the same, with `REPLACE(STR(?found), "^.*[/#]", "")` for the text and no `<p>` |
| a cast with a datatype | `BIND (COALESCE(IF(isIRI(?key), ?key, STRDT(STR(?key), <D>)), ?key) AS ?cast)` | `GRAPH <urn:mork-rdf:reference> { ?found <p> ?cast . ?found a <C> }` |
| a term comparison | the value as it is read | `GRAPH <urn:mork-rdf:reference> { ?found <p> ?key . ?found a <C> }` |

`LookupUnresolved` is the record's side followed by `MINUS { ... }` over the reference nodes' side, which shares the one term with it.

**The form is written for Oxigraph 0.5.13 and rests on one rule of its optimiser.** That version types the result of `STR`, `IF`, `STRDT` or `REPLACE` as possibly unbound, and leaves a possibly unbound variable out of a join's keys, so a join through a variable that `BIND` gave such a value pairs every row of one side with every row of the other. It types a `COALESCE` as bound once one of its arguments is, and then joins on the variable (`lib/sparopt/src/type_inference.rs` and `join_key_variables` in `lib/sparopt/src/optimizer.rs` at tag `v0.5.13`). The second argument is never the value on what a run reads, since `STR` of an IRI or a literal has a value and the runner names every blank node of the source (§12.2). The two sides of a comparison of text take `false` and `true`, which no text equals, so a reference value with no text, a blank node, matches nothing. A join inside `EXISTS` or `NOT EXISTS` has no keys on that version, so two patterns inside one cost their product for each outer row, and a `MINUS` joins on the variables its sides share. The members of a comparison of text are a `DISTINCT` sub-select because rdflib hands a group the outer row and lets a `BIND` inside it overwrite the shared term, and evaluates such a sub-select on its own.

Seconds for one query on Oxigraph 0.5.13 in memory, through pyoxigraph on Python 3.14.7, on a laptop running macOS, 2026-12-09, one run each, with R records and M reference members. `mise run check:mork-rdf-lookup-cost` prints them and fails where a query's rows differ from the rows of the filter forms below the table.

| Lookup | Query | R 500, M 500 | R 2,000, M 2,000 | R 8,000, M 8,000 | R 8,000, M 5 | R 32,000, M 50 |
|---|---|---|---|---|---|---|
| lexical comparison | construct | 0.0017 | 0.0119 | 0.0344 | 0.0363 | 0.0997 |
| | `LookupUnresolved` | 0.0021 | 0.0064 | 0.0273 | 0.0247 | 0.1009 |
| | `LookupAmbiguous` | 0.0015 | 0.0066 | 0.0436 | 0.0214 | 0.0719 |
| the reference node's name | construct | 0.0020 | 0.0092 | 0.0393 | 0.0176 | 0.0817 |
| | `LookupUnresolved` | 0.0015 | 0.0069 | 0.0260 | 0.0184 | 0.0824 |
| | `LookupAmbiguous` | 0.0015 | 0.0124 | 0.0285 | 0.0245 | 0.0682 |
| lookup expression | construct | 0.0013 | 0.0054 | 0.0298 | not run | not run |
| | `IdentityAmbiguous` | 0.0012 | 0.0043 | 0.0331 | not run | not run |
| cast to `xsd:string` | construct | 0.0033 | 0.0055 | 0.0334 | 0.0194 | 0.0699 |
| | `LookupUnresolved` | 0.0016 | 0.0064 | 0.0391 | 0.0202 | 0.0915 |
| | `LookupAmbiguous` | 0.0014 | 0.0053 | 0.0323 | 0.0153 | 0.0704 |
| term comparison | construct | 0.0013 | 0.0047 | 0.0262 | 0.0198 | 0.0911 |
| | `LookupUnresolved` | 0.0016 | 0.0062 | 0.0374 | 0.0202 | 0.0848 |
| | `LookupAmbiguous` | 0.0011 | 0.0044 | 0.0195 | 0.0186 | 0.0873 |

A lookup's three queries together take 0.08 to 0.11 s at 8,000 by 8,000, for every comparison, and grow with the sum of the two sides. A cast with no datatype is the lexical comparison's text. A lookup beneath a contextual datum, one under a guard and an inverse match were measured at the same sizes and cost the same within a run's noise.

Forms that compare in a `FILTER` give the same rows, which the tests and the benchmark hold, and cost more on this engine. A `FILTER (STR(?code) = STR(?key))` over the two patterns took 14.5 s for the construct at 8,000 by 8,000 and 0.90 s at 2,000, the product of the two sides. The same filter inside `FILTER NOT EXISTS`, with the reference node's two patterns, took 6.9 s at 500 by 500, 1.3 s at 8,000 by 50 and 0.07 s at 8,000 by 5, the records times the square of the reference nodes. A cast bound by a bare `BIND` took 2.8 s for the construct at 8,000 by 8,000, and a term comparison's check as `FILTER NOT EXISTS` over its two patterns 2.1 s.

**A join's conditions take the same forms (MLK-3).** A join compiles to a construct, `JoinUnmatched`, `JoinAmbiguous` and `JoinManyMatches`, and each condition binds the term the two sides share as a lookup's comparison does, with the parent's value in the place of the record's and the second class's node in the place of the reference node.

| Comparison | The parent's side | The second class's side |
|---|---|---|
| term | `?parent <p> ?v .` | `?node a <C> . ?node <q> ?v .` |
| cast with a datatype | `BIND (COALESCE(IF(isIRI(?v), ?v, STRDT(STR(?v), <D>)), ?v) AS ?key)` | `?node a <C> . ?node <q> ?key .` |
| lexical, a cast with no datatype | `BIND (COALESCE(STR(?v), false) AS ?text)` | `{ SELECT DISTINCT ?node ?text WHERE { ?node a <C> . ?node <q> ?w . BIND (COALESCE(STR(?w), true) AS ?text) } }` |

`JoinUnmatched` is the parent's side followed by `MINUS { ... }` over the second class's side, which shares each condition's term with it. A key of several conditions has one such term for each, and the `MINUS` removes a parent only where one node holds all of them. The count sub-selects of `mork:AtMostOneMatch` hold the parent's side and the node's side again and project the terms. A node's side of a comparison of text holds the class pattern inside its sub-select, since beside it Oxigraph read the class's pattern and another condition's term first and joined the text last, the product of the two for a key whose other term has few values. The rows are the same as the earlier forms' on the tests' data and the benchmark's, and the cost for each query at 8,000 orders and 8,000 customers is 0.02 to 0.09 s under every comparison where it was 4 to 17 s for a cast, 13 s or more for text and 17 s for the unmatched check of a term comparison (the benchmark's README). A cast takes the parent's value itself where it has no text, a blank node, which the runner never leaves in a source (§12.2).

**What the figures do not cover.** Any Oxigraph version but 0.5.13, and any other engine. On rdflib 7.6.0 the queries give Oxigraph's rows on the tests' data (§16) and their time was not measured. A lookup expression inside a concatenation and memory were not measured. Nothing in MORK's meaning depends on the form, so a backend for another engine writes its own.

## 15. Worked example

The tests' fixtures in [`tests/fixtures/`](tests/fixtures) map a library catalogue into a works vocabulary, one mapping per construct. The mapping graph is [`catalogue-mapping.ttl`](tests/fixtures/catalogue-mapping.ttl), and it maps the four records of [`catalogue-source.ttl`](tests/fixtures/catalogue-source.ttl) as follows:

| Construct | Mapping | Result for `ex:dune` |
|---|---|---|
| a root over two classes, identity a concatenation | `Map_Item` | `<http://example.org/work/978-0441013593>` |
| a class creation the root defers to | `Map_ItemClass` | `a out:CatalogueItem`, itself `rdfs:subClassOf tgt:Work` |
| an assertion through a template | `Map_Title` | `tgt:title "Dune"` |
| correspondences | `Map_Medium` | `tgt:medium tgt:Print` |
| a lookup | `Map_Genre` | `tgt:genre tgt:SF` |
| a mapping and its successor | `Map_StatusV1`, `Map_Status` | `tgt:status "listed"` at 2026-10-29, `"catalogued"` in 2025 |
| a generic match | `Map_Year` | `tgt:year "1965"^^xsd:gYear` |
| a contextual datum with an inverse match and an assertion | `Map_Author`, `Map_AuthorName` | `tgt:creator <out:agent/…>`, named `"Frank Herbert"` |
| a lookup as the whole identity | `Map_Shelf` | `tgt:SF tgt:shelf 3`, for the shelf record |
| an uncertain mapping, and a retired one | `Map_Maybe`, `Map_Retired` | nothing |

The compiled construct for the root reads:

```sparql
BASE <http://example.org/out/>
CONSTRUCT { ?t3 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/out/CatalogueItem> . }
WHERE {
  VALUES ?source2 { <http://example.org/src#Book> <http://example.org/src#Pamphlet> }
  ?f1 <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> ?source2 .
  ?f1 <http://example.org/src#isbn> ?v4 .
  BIND (IRI(CONCAT("http://example.org/work/", ENCODE_FOR_URI(STR(?v4)))) AS ?t3)
}
```

The run reports three focus nodes. `ex:dune-2` has no ISBN (`IdentityUnbound`). `ex:tract`'s genre `"HOR"` matches no reference concept (`LookupUnresolved`), and its format `src:Audiobook` has no correspondence (`UnmappedValue`).

## 16. Tests

`mise run check:mork-rdf` runs [`tests/test_mork_rdf.py`](tests/test_mork_rdf.py), with the graph construction, the join and the expansion in [`test_construction.py`](tests/test_construction.py), [`test_join.py`](tests/test_join.py) and [`test_expansion.py`](tests/test_expansion.py):

- **Paths.** Each form parses and writes back to itself, and an undeclared prefix, trailing text, an IRI with a space, a relative IRI, a dangling step and an unclosed group are refused.
- **The catalogue.** Every construct of §15 maps what its mapping says, the compile-time findings are exactly the four expected, and the checks name exactly the three focus nodes.
- **Determinism (PRI-58).** The mapping graph in three shuffled orders compiles to the same text and digest, and the source in three shuffled orders runs to the same triples and findings.
- **Engines.** The constructs give the same triples on rdflib as on Oxigraph.
- **Time and governance.** In 2025 the superseded mapping is in force. A confidence floor drops a mapping and its descendants. A production scheme with an error does not compile. `at` without a timezone is refused.
- **Refusals.** One small graph per refusal code, each refused by name, and the run-time checks for term kinds, an ambiguous lookup and a source that tries to answer its own lookup.
- **Lookup comparisons.** A string and an integer code against an integer reference value, under each comparison and the lexical fallback. [`tests/test_lookup_rows.py`](tests/test_lookup_rows.py) runs a scheme of each kind of lookup, an inverse match, a lookup under a guard, beneath a contextual datum and into an earlier mapping's output among them, over values that resolve, do not, match several reference nodes, match a node of another class only, and are a blank node, an IRI and an ill-typed literal. Each run writes and reports what the filter forms of §14.1 do, whose text `tests/fixtures/lookup-before.json` holds, and gives the same on rdflib.
- **Deferred references.** A class made from data typing a node made from the same record, a lookup over the classes a creation made two strata earlier, and a context yielding its own name.
- **Axioms.** Each form and combination over named classes, and a union at the closure and per-class restrictions over classes made from data.
- **Derivations.** A subscription scheme compiles to the query of §7.8, and a sample of four gives each product as an exact decimal on Oxigraph and on rdflib, with the subscription missing its price and the one whose price is no number each reported and written nothing for. Each operation, rounding at a positive and a negative scale, each comparison of a choice either way, typed literals, promotion between integer, decimal and double, and a quotient by zero of each datatype give their expected value or write nothing on both engines. A literal with a quote and a brace in it reaches the query escaped. The two differences of §7.8 are pinned, so an engine that changes fails there.
- **Graph construction.** A scheme with a source-node root and a guarded contextual datum compiles to the query of §7.9 and runs on Oxigraph and rdflib. Orders with one code share a node, an order without the code contributes nothing and is reported, and an order with the key and without another required value writes no link even where another order made the node. Orders that disagree on a name are reported by node and value. A node for each instance merges nothing and takes no review, a keyed one takes it, a key of two values is one node for each pair, and the same answer comes whatever the order of the mapping graph and of the source.
- **Join.** A scheme with a source-node root and a join datum compiles to the query of §7.10 and runs on Oxigraph and rdflib. Orders that name one customer link to it, an order with no code contributes nothing, an order whose code no customer holds is reported with the value, and an order whose code two customers hold writes no link and is reported with each. An order with two codes that each name one customer has two links, and with a limit of one link it has none and the checks name both customers. Under any number of matches a code that two customers hold links to both and is not reported as ambiguous, and on candidate evidence an unmatched order that holds the code is reported as information and one with no code is silent. A key of a string pair and an integer pair, with each condition stating its own comparison, joins as each says. A guard on a second required value excludes a parent that a customer matches. A join on two values needs both to hold. A cast, a term and a lexical comparison each join a string code to an integer one as §7.10 says, and a cast with no datatype is lexical with a finding. A node in the reference data is never a match. A join that leaves out a part, or has a mapping beneath it, is refused by name, and the same answer comes whatever the order of the mapping graph and of the source. `tests/test_join.py`.
- **Expansion.** A scheme with a source-node root and a guarded assertion over an RDF list compiles to the query of §7.11 and runs on Oxigraph and rdflib. Each member is a statement on the bundle, a bundle with no list is excluded and reported, an empty list is reported as information, a node without the property is silent where nothing excludes it, a node that reaches itself through a closure is reported by name on each engine, the entry of each form of a path is read from the path, a member held twice is one statement, a transitive closure gives a statement for each ancestor, the expansion review names the source, and an assertion beneath a datum that mints its node is not an expansion.
- **A node for each member.** A scheme with a source-node root and a datum made for each member of a list compiles to the query of §7.12 and runs on Oxigraph and rdflib. A node is made for each focus node and member, by a key of the code and the member with and without the member, and by the member alone, which shares the node of a member two bundles hold and reports the values that differ. A list that repeats a member gives one node, a literal member is spelled with its datatype where it is not a string, a stable name is spelled in place of the member and a member without it is reported and skipped, a blank member is reported and skipped while the other members are written, and the member as the node is typed and written on and mints nothing. The same graph comes back on a repeat, with the source's triples permuted and with the mapping's, and each refusal is named.
- **Guards.** Each of fifteen shapes admits exactly the nodes pySHACL says conform, an unsupported feature refuses its mapping, guarded siblings divide their path, and a node no guard admits is reported.
- **Validation.** Validating against the closed specification finds what full inference finds, on five mapping graphs, one of which breaks a shape.
- **The skolem rule.** The vectors give exactly their expected triples, one name is re-derived by hand from §12.2, names do not depend on the triples' order, survive an unrelated addition and change with their own description, identical siblings stay two, and each irregular component is reported.
- **Sinks.** A run streamed to N-Triples writes what a run in memory returns, on the catalogue and on a stratified run whose lookup reads an earlier stratum's classes.
- **Libraries.** [`tests/test_library.py`](tests/test_library.py) compiles the examples of `ontology/mork/examples/Library`. A scheme that reads a library that reads another compiles to the queries, the findings and the confidence of the same scheme with the templates copied in, and writes the graph the example expects. A template binding across the boundary stands in for a template child, a path is read with its library's prefixes whatever the scheme declares, a template of a library the scheme does not name or one a named library only reads is refused by name, a library named and not given is a finding, a refusal fails a production scheme, a library compiled alone writes nothing and says so, and the shapes' warning and errors reach the findings. The inputs in any order and a repeat compile to the same text and digest.
- **MORK's examples.** `ontology/mork/examples/Zoo/PropertyGeneration.ttl` and `UncertainMappings.ttl` compile to the classes, properties, axioms and typed individuals their notes describe.

## 17. Decisions for ratification

Taken while building, under the maintainer's direction to compile rather than interpret and to cover more of MORK than exact matches. The maintainer ratified MR-1 to MR-22 on 2026-10-29.

| ID | Decision | Why |
|---|---|---|
| MR-1 | A separate package, `tools/mork_rdf`, beside `mork2rml`, rather than a module of `tools/mork` or of `tools/mork_compilers` | `mork_compilers` compiles Eligibility conditions, and `tools/mork` holds the RML compiler and MORK's agents. A package of its own has its own README, tests and check |
| MR-2 | An RDF source's representations are its vocabulary's own terms, a root iterating the classes its concept's `mork:representedAs` names, and `mork:RDF` is the scheme's format (MR-Q1, decided 2026-10-29) | the vocabulary already names every class and property, and the format lets a scheme declare its backend |
| MR-3 | `mork:dataRef` and a contextual concept's `mork:path` are SPARQL 1.1 property paths, with prefixes declared by `sh:declare` | SPARQL's path language is the standard for paths over RDF, and SHACL already declares prefixes as data |
| MR-4 | A contextual datum's focus follows its concept's `mork:path`, and `mork:dataRef` is always a value or identity reference | `dataRef` keeps one meaning in every case, as in `mork2rml` |
| MR-5 | One construct per writing node, its WHERE the chain from the root | each query traces to one mapping, at the cost of repeated ancestor patterns (§14) |
| MR-6 | Failures on data are check queries returned as findings, not silent omissions | a mapping that drops a focus node without saying so is the failure mode §10.3 exists for |
| MR-7 | Classification follows `mork2rml`'s order, and a node that fits no case is an error, with no pass-through | both backends read a graph alike, and a guess is not a mapping |
| MR-8 | Narrow matches are refused, broad matches compile with a warning, uncertain and possible matches never compile | a narrow match over-claims, and a broad one loses detail but claims nothing false |
| MR-9 | Blank nodes are skolemised from the source's RDFC-1.0 canonical form before running | `STR()` of a blank node is undefined, and canonical labels make the target IRIs stable |
| MR-10 | Lookups read only a separate reference graph, or what an earlier mapping made | a source cannot forge a code. How values compare is MR-17 |
| MR-11 | Default identity is the base, the concept name or the mapping's local name, and the SHA-256 of the focus node's IRI | stable, collision-resistant and free of the source's own IRIs |
| MR-12 | A reference inside an IRI template is encoded, one that is the whole identity is not | as RML treats a template and a column |
| MR-13 | Properties that would change what a mapping writes, which this backend does not compile, refuse the mapping (`NotCompiled`) | ignoring them would compile something other than the mapping says |
| MR-15 | `mork:referenceDataMapping` names a lookup child, and a lookup matches on a predicate, the reference node's `mork:dataInline` or, with `dataInline ""`, its name (§7.3) | as the property's definition and MORK's example say |
| MR-16 | Declared `mork:Entity` classes that no compiled root iterates are reported per source node (`Uncovered`, MR-Q3, decided 2026-10-29) | coverage is visible without a list outside the mapping graph |
| MR-14 | Oxigraph runs the queries, and rdflib must agree | STD-153, and the queries are portable SPARQL 1.1 |
| MR-17 | A lookup compares by casting to `mork:lookupDatatype` and joining terms by default, and the author may choose lexical or exact-term comparison (MR-Q2, decided 2026-10-29) | an indexed join scales to large reference schemes, and the author keeps the choice where data is untidy |
| MR-18 | Deferred references resolve as §7.5 says, a name template from a class creation is evaluated over the referrer's focus, and an outcome off the chain is reached with a lookup (decided 2026-10-29) | as MORK's annotations and examples use them, covering the common case and the general join |
| MR-19 | The run is stratified by what each query reads, and each mapping's output is kept in a graph named by its IRI (decided 2026-10-29) | a combination over classes made from data can be written only at the closure of the DAG, by design of `mork:dependentMapping` |
| MR-20 | Domain and range axioms for created properties only, in the form and combination the author names, global by default, into a T-Box graph returned apart (MR-Q4, decided 2026-10-29) | the author chooses global or local scope, and axioms never change another vocabulary |
| MR-21 | A node beneath several parents is compiled in each parent's context, where it was refused before | each path from a root is a context of its own, as MORK's examples use a shared child |
| MR-22 | A compiled mapping is described in RDF by the terms of §11.1, named by its digest, in a graph of its own, with SHACL's executables for its text and no property of `mork:TransformMapping` (MR-Q6, decided 2026-10-29) | a deployment keeps and reads it as data, and the same compilation always has the same name |
| MR-23 | Blank nodes are named by the skolem rule of §12.2, version 1, the source-local deterministic pattern for tree nodes and component-scoped canonical labels for the rest (ADR-A147, Proposed) | identities that survive unrelated changes to a source, which whole-source canonical labels do not |
| MR-24 | A guard is a SHACL node shape named by `mork:appliesWhen`, compiled for a closed subset of SHACL with pySHACL as the oracle, and refused beyond it (decided 2026-10-29) | a guard tests the source's shape, which SHACL is the standard for, and no expression language is added to MORK |
| MR-25 | MORK's specification is closed under RDFS once, and each mapping graph's own entailments are added to it for validation, unless it states schema (2026-10-29) | the closure was nearly all of a compile's time, and the findings are the same |
| MR-26 | A derived value is written on the node a source-node datum iterates, one `CONSTRUCT` per derivation, its result cast to the root's datatype and its references not cast. Where a value is undefined nothing is written and a check says why, it records `DerivationReview` as a finding, and a quotient of floats or doubles is guarded since XPath does not raise at zero (proposed 2026-11-24) | a derived property is never half written, and a reference read without a cast reports a value that is no number instead of changing it |
| MR-27 | A join is a datum with `mork:joinsOn` beneath a source-node datum, which takes the second class's node from the source by equality of the parent's values and its own, writes the link and nothing else, states how many nodes a value finds and, where it limits them, how many a parent finds in all, states whether and as what it reports an unmatched parent, and reads `mork:lookupComparison` for each condition as a lookup does. A lookup is unchanged and still reads reference data only (proposed 2026-11-24) | a join of two classes of the world is not a join to reference data, and a mapping states the meaning, never the compiler |
| MR-28 | An assertion with a `mork:dataRef` directly beneath a source-node datum is an expansion. It writes one statement on the node for each node its path reaches, mints nothing, reports a node its guard excludes and, as information, a node that holds the property its path starts from and reaches none, reports as a warning each node that reaches itself through a closure the path walks, and records `ExpansionReview` as a finding, since the number of statements depends on the data. No mapping kind is added (proposed 2026-11-25) | a collection or a hierarchy is restated by the path the source already has, and a mapping states no bound the data could break |
| MR-29 | A contextual datum that states `mork:memberRef` is made once for each node its path reaches, and binds the node once as the member, which its identity, its link and the assertions beneath it read. A node is spelled by its IRI and a literal by its lexical form, with its datatype after two carets where it is not `xsd:string`, `mork:memberName` spells a property's value in place of the member, a blank member is left out and reported, and `mork:MemberIdentity` makes the member the node. It records `ExpansionReview`, and `MappingReview` where the identity reads the member without the focus node (proposed 2026-11-25) | a node for each member needs the one binding, and what an identifier spells has to be the same on every run |

## 18. Open questions

| ID | Question | Where it stands |
|---|---|---|
| MR-Q1 | Should MORK gain `mork:RDF` as a `mork:SerializationFormat`? | decided 2026-10-29, yes. Added to MORK's specification, and read by the compiler (§4.2) |
| MR-Q2 | Should a lookup offer an exact-term comparison beside lexical equality, for large reference schemes? | decided 2026-10-29, cast then exact by default, lexical or exact without the cast on request (§7.3, MR-17) |
| MR-Q3 | Should a source node that matches no root be reportable? | decided 2026-10-29, yes, as `Uncovered` (§10.3, MR-16) |
| MR-Q4 | Should the compiler emit property axioms for `mork:assertsPropertyDomains` and `assertsPropertyRanges`, rather than refusing them? | decided 2026-10-29, yes, in a form and combination the author chooses (§7.6, MR-20) |
| MR-Q5 | Should `mork2rml` and this compiler share one reader? | decided 2026-10-29, yes, on the roadmap for when `mork2rml` moves to W3C RML (§19) |
| MR-Q6 | Should the compiled mapping be described in RDF, as a `mork:TransformMapping`'s artefact is, rather than as text? | decided 2026-10-29, yes, now. Built as §11.1 (MR-22) |

## 19. Relation to mork2rml, and what comes next

`mork2rml` and this compiler read the same vocabulary for different sources. They agree on classification order, identity by concept name and data reference, template merging and the treatment of generative mappings. They differ where the source differs: RML needs join conditions and a logical source per triples map, and SPARQL needs neither. When `mork2rml` moves to the W3C community group's RML, the reader of `read.py` is the natural shared front end (MR-Q5), leaving each backend only its own writer.

A template of a library (§8.1) is resolved by every backend. `mork_transforms` reads through this reader, and `mork2rml` compiles the scheme with its templates merged in (§8.2), and the three backends agree on the library example, which a test of each holds.

The first user is the contract builder's ODRL import (CB5), which compiles a reviewed ODRL-to-Instrument mapping scheme with this compiler and turns the target graph into proposals for review.
