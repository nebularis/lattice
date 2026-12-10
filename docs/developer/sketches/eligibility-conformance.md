<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Sketch: an Eligibility conformance corpus another implementation runs as data

**Status:** sketch, 2026-12-05, slice ECC-0 of the [eligibility-conformance plan](../plans/eligibility-conformance.md). ECC-Q1 to ECC-Q6 and ECC-Q8 wait on the maintainer.
**Status record:** [eligibility-conformance.md](../status/eligibility-conformance.md)

## 1. The need

Projects built on LATTICE will decide Eligibility without Python. The first evaluates it in .NET, where criteria are authored while the application runs, so nothing is compiled at design time and an evaluator reads the Eligibility individuals from the graph. Later LATTICE may generate such run-time components itself, for several platforms (BL-28). [ADR-A15](../../architecture/decisions/ADR-A15-realisation-strategy-neutrality.md) holds that Eligibility's meaning does not depend on how it is realised, and every such realisation needs cases it can run as data to show it agrees.

What it can run today is thin. Every fact below was read on `main` at `e1828ad9`.

- `test/conformance/manifest.ttl` lists four Eligibility cases, e1 to e4, with eight decisions between them (1, 1, 3 and 3). Their profiles are `elg:E1`, `elg:E2`, `elg:E5` and `elg:E4`. One is hierarchical (e3), and it binds its scheme by `voc:boundScheme`, the fallback with no scope or period.
- `tools/phase8_conformance.py` runs them through `mise run check:python-root`, and from ECC-1b through `mise run check:conformance-corpus`. It compiles each profile with `tools/mork_compilers` and compares the decisions of the compiled SPARQL and of the SHACL shapes, both on rdflib. The reference evaluator does not run them.
- `test/conformance/README.md` compares four things for a decision, the decision, profile, question and value. No reason for Undetermined is compared.
- The inputs of e1 and e2 hold `elg:decisionValue`, the answer the expected file states.
- No case states a resolution time or a scope.
- The vocabulary of the manifest is `https://example.org/lattice/test/conformance/`, an example namespace, so a consumer that reads the manifest depends on terms no ontology declares.

The breadth is in Python. 195 test functions in the 16 files `tools/mork_compilers/src/mork_compilers/test_*.py`, 15 of which touch Eligibility, 81 in `tools/reference/eligibility/tests/`, and 17 in `tools/vocabulary/tests/` for the resolution of scheme bindings. Their inputs are mostly Turtle written inline, with questions and records added in code, and their expectations are Python values. Three sweeps in `tools/reference/eligibility/tests/test_differential.py` generate their inputs as Turtle and have the reference evaluator, the compiled SPARQL and SHACL agree on every decision: concept matching (its generator at about line 296), the hierarchy relation (about line 384) and set comparison (its test at about line 483).

### What already exists as data

Two things the corpus needs are already individuals, which narrows several questions.

- **The laws.** `elg:L1` to `elg:L18` are `elg:Law` individuals in the Eligibility vocabulary, each with `elg:lawRegister`. `elg:SemanticLaw` marks the ones with a run-time meaning, L9 to L12 and L14 to L18. `elg:StaticConstraint` marks the ones a static check discharges, L1 to L8 and L13. A check that every semantic law has a case can read the register and needs no list of its own.
- **The reasons.** MORK's executable vocabulary declares ten `exe:Diagnostic` individuals, "the reason a compiled artefact gives for an Undetermined outcome": `AboveExclusion`, `MissingCandidate`, `NoApplicableBinding`, `NoBoundInUnit`, `NoClosureLicence`, `NoHierarchy`, `OutsideScheme`, `RefusedOperation`, `SeveralCandidates` and `ValueSpaceMismatch`. No property relates a decision to one. The compiled query returns the reason as a column of its rows, and the reference evaluator returns a decision and the closures it relied on, with no reason.

Refusals are not data. `tools/mork_compilers/src/mork_compilers/eligibility_ir.py` raises `IRCompileError` with a message, for example a condition bound by several evidence bindings, a contract with neither a binding nor a bound scheme, or a closure that is not an `elg:Closure`. A cyclic scheme and a conflict between bindings are refused in the same way.

## 2. Coverage today

A first count by test name, to be verified case by case in ECC-3a to ECC-3f. "Corpus" is the four cases, "sweep" the three generated sweeps, "inline" a Python test with its input in code.

| Law or rule | What it decides | Corpus | Sweep | Inline tests by name |
|---|---|---|---|---|
| ExactMatch | the candidate is one of the required concepts | e1 | concept matching | 3 |
| SetMembership | the candidate is in a required set | | concept matching | 2 |
| L9, hierarchical match | at or below a required concept, within the scheme | e3 | concept matching, relation | 16 |
| L10, exclusion precedence | an excluded match denies | e3 | concept matching | 26 by "exclu" |
| L11, above an exclusion | Undetermined, `AboveExclusion` | | concept matching | in the 26 |
| L12, default inclusion | exclusions alone admit every other member | | | in the 26 |
| L14, no hierarchy | Undetermined, `NoHierarchy` | | relation | 5 |
| `elg:hierarchyRelation` with a sub-property | the relation is the condition's | | relation | 19 by "relation" |
| no candidate, several candidates, outside the scheme | Undetermined with each reason | e1 | concept matching | 1, 2, 7 |
| L15, set readings Single, Some, Every | strong Kleene over the values | none, every one reads a bound subject (ECC-Q29) | | 29 by "reading" or a reading's name, verified in ECC-3c, 12 in the compilers' tests, each over a binding, and 17 in the reference evaluator's and the closure tests, from values |
| L16, negation | the outcome swapped, Undetermined kept | three negation cases of ECC-3c | | 14 by "negat", verified in ECC-3c. One decides a negated condition asked by a question, five a negated condition read through a binding or a negated set comparison, and eight are the reference evaluator's, from values |
| L17, closures | completeness licensed in force | no hand case, a closure is named by a binding (ECC-Q29). ECC-2's generated set comparison cases name L17 | set comparison columns | 33 by "closure" or "closed", verified in ECC-3c, two of them no closure, a scheme binding's end and a closed bound. Every other one reads a bound subject or decides from values |
| L18, set comparison | tested values against reference values | no hand case, a comparison reads a subject through two bindings (ECC-Q29). ECC-2's generated set comparison cases name L18 | set comparison | 21 by "comparison" or a comparison's name, verified in ECC-3d, each over two bindings or from values |
| IntervalContainment | a value within the required ranges | e2, and six interval cases of ECC-3d | | verified in ECC-3d. Asked by a question: the units table and its SHACL agreement in `test_alternative_bounds.py`, one profile over the interval example, and two tests of the comparison written for a closed and an open bound, which decide nothing. Read through a binding: four |
| evidence bindings, forward and inverse steps | the value reached from the subject | | | 5 |
| AllRequired, AnySufficient | profiles over several conditions | e4, e3, and four profile cases of ECC-3a | | 16 by "profile", verified in ECC-3a. Two are asked by questions (an interval example, and a condition that does not resolve, where only the plan is tested), seven decide a profile whose conditions are bound by evidence bindings, two are refusals and five test an artefact and no decision. The table of all required and any sufficient is in three tests of `test_profiles.py` the name does not match |
| ADR-A85, binding by scope and period | the most specific binding in force | five binding cases of ECC-3e | | 7 in the resolver's tests, verified in ECC-3e, five of them now a case and two refusals, the conflict and no binding with no fallback (ECC-Q30). None in Eligibility's |
| refusals: binding conflict, cyclic scheme, no contract | compile time | e6 and e7b, and four refusal cases of ECC-3f under L1, L2, L4 and L5 | | 40 test functions of the compilers name a refusal, counted in ECC-3f and not read one by one. The binding conflict and the contract with nothing to resolve to wait on ECC-Q30 |

So the corpus touches seven rows and covers none of them fully, the sweeps cover the concept rows well, and readings, negation, closures, evidence paths, scoped bindings and refusals exist only inline.

```mermaid
flowchart LR
  subgraph today[Today]
    py[Python tests, inline Turtle] --> rdflib[rdflib only]
    sw[three sweeps] --> agree[reference, SPARQL and SHACL agree]
    c4[four cases, eight decisions] --> p8[phase8_conformance on rdflib]
  end
  subgraph target[Target]
    corpus[corpus of input, context, expected decision, reason or refusal] --> run[LATTICE runner: reference, SPARQL, SHACL]
    corpus --> net[.NET kit through the compiled SPARQL]
    corpus --> other[an implementation with no Python]
  end
```

## 3. Questions for the maintainer

**ECC-Q1. How a reason for Undetermined is written as data.** L16 already speaks of an Undetermined outcome "with its reason", so the reason is part of the meaning, and a consumer that shows a decision wants it. The layer order constrains the answer. MORK's executable vocabulary imports Eligibility, so Eligibility cannot name an `exe:` term.

| Option | What it adds | Consequences |
|---|---|---|
| (a) in Eligibility | `elg:UndeterminedReason`, a closed scheme of the reasons that are meaning, and `elg:undeterminedReason` on `elg:EligibilityDecision`. `exe:Diagnostic`'s individuals are related to them, or replaced | every consumer of the layer can read the reason, and the layer's shapes can require one on an Undetermined decision. A minor version of Eligibility and of MORK, and `RefusedOperation` stays in MORK since it is about compiling |
| (b) in MORK | `exe:undeterminedReason` from `elg:EligibilityDecision` to `exe:Diagnostic` | no change to Eligibility, the individuals exist. A consumer that interprets and never compiles depends on the compiler's vocabulary for meaning |
| (c) in the corpus only | a test property on an expected decision | cheapest, and nothing in a running system can carry the reason as data |

Space and time are the same for each, one triple on each Undetermined decision and none on the others. Answered 2026-12-05, (a), now ADR-A158. The reasons are the laws' own words (L11, L14, L15, L17), and a reason that a decision carries belongs to the layer that defines the decision.

**ECC-Q2. How an expected refusal is written.** Refusals are messages today, with no closed set. An interpreter with no compile step must know that refusing is the conforming answer, and refuses at another moment.

| Option | Consequences |
|---|---|
| (a) a case expects a refusal and names the law or rule the input breaks, for example `elg:L13`, or a rule of ADR-A85 | uses individuals that exist for the Eligibility laws. The binding conflict and the cyclic scheme are rules of the Vocabulary layer, which has no law individuals, so it gains a few, or the case names the decision record |
| (b) a closed scheme of refusal reasons, beside the reasons of ECC-Q1 | precise, and the compiler's messages move onto it, a change to `eligibility_ir.py` |
| (c) refusals stay out of the corpus | an implementation can admit what LATTICE refuses and still pass |
| (d) a case names the law or rule broken, as (a), and may add the `exe:Diagnostic` the refusal gives, where one exists | the law is compared always and the diagnostic only where the case states one, the two levels of ECC-Q4. What one backend cannot compile, such as a set comparison under ADR-A90, breaks no law and so never becomes an expected refusal. Two of the compiler's 47 refusals already name a diagnostic, and others gain one only where a case needs it |

A refusal conforms whenever it happens before a decision is recorded, at compile, at load or at evaluation. Answered 2026-12-05, (d), now ADR-A158. The leaning was (a), which names the reason by the rule broken and adds terms only where a rule has none. (d) keeps that and lets a case compare the finer reason where a diagnostic exists.

**ECC-Q3. How a case states its resolution context.** The instant and the active scopes are arguments in Python today. The studio states them on a question as `cst:resolutionTime` and `cst:resolutionScope`, in the studio's namespace, and the index holds no layer term for them.

| Option | Consequences |
|---|---|
| (a) the studio's two terms | exist and are used, and tie a substrate corpus to an application's namespace |
| (b) two properties of the corpus vocabulary, on the question or on the case | the corpus is self-contained, and a running system states the context its own way |
| (c) two properties of the Vocabulary layer, where ADR-A85 defines resolution | one term for every consumer, the studio included, which then moves onto them. A minor version of Vocabulary |

Answered 2026-12-05, (c), now ADR-A158, since ADR-A85 is the rule that reads them, with the studio's move left to a later change. (b) is the cheaper fallback if the layer is not to grow now.

**ECC-Q4. Whether a reason is compared.** Only the compiled SPARQL gives a reason today.

| Option | Consequences |
|---|---|
| (a) always | every implementation must give reasons from the first case, and LATTICE's reference and SHACL readings fail until they do |
| (b) where a case states one | a case without one passes on any reason, so coverage of reasons depends on the author |
| (c) two levels, decisions at level 1 and reasons at level 2, each case stating both and an implementation declaring its level | an implementation can conform on decisions first. The runner reports the two levels apart |

Answered 2026-12-05, (c), now ADR-A158, with ECC-4 bringing the reference evaluator to level 2 so that two readings agree on a reason before a case states it.

**ECC-Q5. Whether an input may hold a decision.** Answered 2026-12-05, no. An input never holds what the expected file states, and e1 and e2 lose their `elg:decisionValue` in ECC-1b.

**ECC-Q6. Where the corpus lives and how a consumer pins it.** Answered 2026-12-05, now ADR-A158, `test/conformance/` as now, with the manifest as its only index, read at a release tag. The corpus has no version of its own, since a tag names both the semantics and the cases that test them.

**ECC-Q7. Which unit owns the work.** Answered 2026-12-05 by the maintainer, this unit, on its own branch.

**ECC-Q8. Whether the corpus vocabulary gets a declared namespace.** The manifest's terms are under `example.org` and declared nowhere. If a consumer reads them, they are a contract.

| Option | Consequences |
|---|---|
| (a) a small vocabulary under `test/conformance/`, with a namespace of LATTICE's and a shape that checks the manifest | the contract is written down and checked, and no ontology module is added |
| (b) an ontology module | released and documented like the layers, which needs an ADR for a new module and its own version |
| (c) leave it | every consumer copies `example.org` terms |

Answered 2026-12-05, (a), now ADR-A158, decided in the same ADR as ECC-Q1 to ECC-Q4.

**ECC-Q9. Whether MORK's diagnostics are related to the reasons or replaced by them.** Nine of the ten `exe:Diagnostic` individuals state meaning, and `exe:RefusedOperation` is about compiling, so it stays in MORK. Quantification already holds `qnt:NoBoundInUnit` as a `qnt:UnresolvedReason`, and MORK's `exe:NoBoundInUnit` cites it, so one reason has two records today. The studio's fixtures and the compiled SPARQL name the `exe:` individuals.

| Option | What changes | Consequences |
|---|---|---|
| (a) related | Eligibility declares nine reasons, and MORK states one triple per diagnostic naming its reason | the compiled output and the studio are unchanged, and each reason has two records, which a check must keep in step |
| (b) replaced | Eligibility declares the reasons, reusing `qnt:NoBoundInUnit` by typing it an `elg:UndeterminedReason` too. MORK states `elg:UndeterminedReason rdfs:subClassOf exe:Diagnostic` and deprecates its nine individuals | one record per reason, and `exe:Diagnostic` stays the closed set a compiled artefact gives. The compiled SPARQL emits `elg:` IRIs, and the studio's fixtures and the .NET kit's expectations change |

Answered 2026-12-05, (b), now ADR-A158. Two records of one reason diverge, and the change to the compiled output is a rename in one compiler and a few fixtures, made once before an outside implementation depends on the `exe:` names.

**ECC-Q10. How a case names a rule that has no law individual.** ADR-A85's rules, for example the binding conflict and the cyclic scheme, are Vocabulary's, and `elg:Law` is Eligibility's, which Vocabulary cannot use. Surface has a law class of its own.

| Option | Consequences |
|---|---|
| (a) Vocabulary gains a law class and individuals for its resolution rules | the rules become data like Eligibility's, a third law class in the substrate beside Eligibility's and Surface's |
| (b) the corpus vocabulary holds one individual per such rule, citing its decision record | no layer change, and the rule is named only for testing |
| (c) a case names the decision record's IRI | nothing to declare, and a decision holding several rules is named whole, so the case says less than which rule |

| (d) Foundation declares the law class, and each layer adds its own individuals | one law class for the substrate and the modules above it |

The leaning was (b). Answered 2026-12-05, (d), now ADR-A158, at the maintainer's word, since (b) would keep the decision records and the vocabularies in step by hand. Quantification, Eligibility and Surface each declare a law class, a register class, `lawRegister` and the register individuals today, and Quantification and Surface a discharge record as well, so (d) also replaces three copies with one. The laws keep their IRIs, `elg:L9` among them, and are typed by Foundation's class. The layers' own classes are deprecated, `tools/check_formal_freshness.py`, which matches `prefix:Ln a prefix:Law`, reads Foundation's class, and Surface's version moves with Foundation's. This is ECC-1c, and Vocabulary's rules become its first laws in ECC-1a.

**ECC-Q11. Which laws a case names, the same way for every case.** e3 names L9, L10 and L11. e1, e2 and e4 test meaning that no law states. An exact match given no candidate is Undetermined (e1), a value inside the required range set is Permitted (e2), and `AnySufficient` combines its conditions by strong Kleene disjunction (e4). The layer's README states this meaning in prose, and its law register does not. The only laws e1, e2 and e4 touch are static constraints their inputs satisfy, L1, L2, L3, L4, L6, L7 and L8, as every valid input does.

| Option | Consequences |
|---|---|
| (a) a case names the semantic laws its expected outcomes rest on, and only a refusal case names a static constraint, the one its input breaks. The layer gains semantic laws for the meaning stated only in prose, match by equality, interval containment, composition and an absent candidate | the coverage check runs both ways, every semantic law has a case and every case names a law, and a case that names none shows a law the register lacks. A few laws join the register, stating meaning the layer already has, so no law changes |
| (b) a case names every law its input satisfies, static constraints included | e1, e2 and e4 name static constraints that every valid input satisfies, so naming them says nothing about the case |
| (c) a case names the operational profile it uses, E1 to E5 | already in the manifest as `ecc:usesProfile`, and a profile names a family of strategies, not a rule a reader can check |

Answered 2026-12-05, (a), now ADR-A158. It names each case by the meaning it tests, and the check that every case names a law finds the gaps in the register as cases are written. The unit's decision record states it as a rule for every later case.


### Where the Eligibility sources disagree (ECC-1e)

A second implementation read the plan module, the reference evaluator and the compiled SPARQL side by side and found four disagreements and a law the layer does not state. Each was run on 2026-12-06 with a small graph through every source on this branch. All four disagreements hold, the first only where the scheme has a hierarchy among its members elsewhere, and one more turned up while verifying.

| # | Graph | Plan module | Reference evaluator | Compiled SPARQL | SHACL |
|---|---|---|---|---|---|
| 1 | A below B below C, B not a member, C required, candidate A, the scheme with a member link elsewhere | Denied | Denied | Permitted | Denied |
| 2 | exact match, one exclusion, no scheme contract, candidate not excluded | refused at compile | Permitted | (no plan) | (no plan) |
| 3 | hierarchical, no binding applies and no bound scheme, asked with none, one and two candidates | Undetermined | Undetermined, no reason | Undetermined, `NoApplicableBinding` in all three | Undetermined |
| 3b | exact, exclusions only, no binding applies, one candidate | Undetermined | Permitted, since `decide_condition` cannot say the scheme is unresolved | Undetermined | Undetermined |
| 4 | a cycle of two concepts, one exact condition with an exclusion and one hierarchical condition over the scheme | both refused | answers both | (no plan) | the well-foundedness shape reports the hierarchical one only |

**ECC-Q12. How the compiled query keeps its walk among the scheme's members.** L9 already decides the meaning, a closure "restricted to the bound scheme's members", so the plan module and the reference evaluator are right and the compiled query is wrong. Its `skos:broader*` path follows a link through a concept outside the scheme, and a property path cannot test the nodes it passes through. The index holds no store finding on restricting a path to members.

| Option | Cost | Consequences |
|---|---|---|
| (a) the plan, which resolves the scheme at compile time, inlines the member-restricted pairs it needs as `VALUES`, each member below a required or excluded concept | rows in the query grow with the members below the condition's concepts, for example 40 rows for 4 concepts with 10 members below each, and no path is evaluated | the query reads only the candidate's membership and the pairs, so every engine evaluates it alike. A large scheme makes a long query, measured on each engine before it is proposed |
| (b) keep the path and add a check after it that every node between is a member | not expressible, since a SPARQL 1.1 path binds only its ends | none |
| (c) change L9 and both Python sources to follow links through non-members | none at run time | a concept outside the scheme changes what the scheme means, against the reason a contract binds a scheme |
| (d) keep the property path, and have the plan list only the exceptions, the pairs of a member and a condition's concept that the path reaches only through a non-member, which the query then excludes | no rows for a vocabulary whose links stay among its members, and one row for each pair a stray link adds otherwise | the query is today's for a clean vocabulary, and the exceptions are fixed when the plan resolves the scheme, as the plan already fixes whether the scheme has a hierarchy and whether it holds a cycle |

Answered 2026-12-06, (d), now ADR-A158, after a review from the consuming project and the maintainer's agreement. (a) would put the members below a condition's concepts into the query, thousands of rows for a concept near the root of a large vocabulary. Four points settle the form.

- **Both walks have exceptions.** The query asks whether the candidate is at or below a required or excluded concept, and for L11 whether an excluded concept is strictly below the candidate. A stray link can mislead either, so the plan lists the exceptions of each.
- **An exception is an `IN` list, per concept.** The concepts are written into the query, so the exceptions of each are a list of candidate IRIs, tested as `?candidate NOT IN (...)` beside that concept's walk. No `VALUES` and no `NOT EXISTS` are added, which keeps clear of TSD-106 and TSD-123, and `IN` lists are a form the query already uses.
- **A cycle through a non-member reaches the engine.** The plan refuses a cycle among members, while the property path still follows one through a concept outside the scheme, the data on which TSD-104 shows dotNetRDF leaving the start node out of `+`. The measurement holds such a vocabulary on every engine, and where one gets it wrong the plan refuses or warns on such a cycle, from the links it already reads.
- **A handful is the common case, not the bound.** One stray link near the root, for example a bridge to an imported vocabulary through a concept never added to the scheme, makes an exception of every member below it, as large as (a). The plan warns, and the corpus holds such a case so the size is seen.

The measurement runs on rdflib, Oxigraph, Jena and dotNetRDF, with a vocabulary of a few thousand concepts, a stray link near its root and a cycle through a non-member, and what it finds goes into the store-discovery record. The exceptions derive from the same links a second implementation lists as the links leaving the scheme, so the two can be checked against each other on generated vocabularies.

**Measured 2026-12-06, ECC-1e.** One generated tree of 3,000 members, depth 7, with 80 non-members, two required and two excluded concepts, and eleven small cases. Run on rdflib, Oxigraph, Jena and dotNetRDF, as one SELECT over every member, the median of five runs, each engine's load included. The scripts behind this and the measurements of ECC-1f to ECC-1h are in [spikes/eligibility-walk-forms](../../../spikes/eligibility-walk-forms/README.md).

| Graph | Exceptions | Wrong today | Wrong with (d) | rdflib ms, today / (d) | Oxigraph | Jena | dotNetRDF |
|---|---|---|---|---|---|---|---|
| no stray link | 0 | 0 | 0 | 979 / 977 | 44 / 44 | 513 / 516 | 525 / 411 |
| a few stray links | 5 | 3 | 0 | 1000 / 535 | 43 / 47 | 522 / 547 | 418 / 155 |
| 101 exceptions | 101 | 101 | 0 | 1026 / 986 | 43 / 44 | 529 / 504 | 411 / 323 |
| 270 exceptions | 270 | 270 | 0 | 1007 / 1221 | 44 / 47 | 539 / 529 | 410 / 328 |
| one stray link near the root | 1,237 | 716 | 0 | 1147 / 2792 | 48 / 60 | 733 / 680 | 462 / 329 |
| a cycle through a non-member | 518 | 2 | 0 | 1032 / 1765 | 45 / 51 | 611 / 597 | 424 / 311 |

Every engine gave the same answers, and (d) agreed with the walk among members on every candidate of every graph. Today's query agreed with what its property paths should return on every engine, a cycle through a non-member back to the start node included, so no engine walks one wrongly on these forms and the plan neither refuses nor warns on such a cycle. A clean vocabulary compiles to today's text. The cost of (d) crosses today's only on rdflib, between about 100 and 270 exceptions, and is 2.4 times today's at 1,237, so the plan warns above 100. The crossing holds for this shape of tree only. The form writes each concept's IRI into its path, so no variable is unbound inside an `EXISTS`.

**Measured again 2026-12-06, ECC-1f, at the length of a real vocabulary's IRIs.** The peril vocabularies as shipped give no exceptions for any condition over any of their 12 schemes, since none of their 279 `skos:broader` links leaves its scheme. Dropping one member of the cause scheme, its links kept, gives at most 29 exceptions, 2.5 KB of `NOT IN`. A peril IRI averages 85 bytes, so 100 KB of query is about 1,200 exceptions. One generated tree of 9,000 members with IRIs of that length, stray links giving up to 6,266 exceptions, timed as one SELECT over every member, the median of three runs, each engine's load included. Parse is the query with exceptions run on an empty graph.

| Exceptions | Query KB | Wrong today | Wrong with (d) | rdflib ms, today / (d) | Oxigraph | Jena | dotNetRDF | Parse ms, rdflib / Oxigraph / Jena / dotNetRDF |
|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 0 | 0 | 2934 / 2819 | 175 / 157 | 2695 / 2023 | 1450 / 1337 | 11 / 0 / 2 / 0 |
| 1,238 | 114 | 1,238 | 0 | 3086 / 7028 | 159 / 181 | 2233 / 2571 | 1416 / 1275 | 496 / 3 / 28 / 5 |
| 3,197 | 292 | 2,704 | 0 | 3401 / 14157 | 162 / 253 | 2293 / 4133 | 1523 / 1216 | 1356 / 7 / 73 / 11 |
| 6,266 | 571 | 5,773 | 0 | 3967 / 25619 | 200 / 511 | 2697 / 7889 | 1758 / 1987 | 2681 / 16 / 140 / 35 |

Every engine parsed every query and gave the walk among members on every candidate. Past about 1,200 exceptions the cost grows on Oxigraph and Jena too, 2.6 and 2.9 times today's at 571 KB, and rdflib spends 2.7 s parsing alone. dotNetRDF stays near today's. The engines ran in process. Sent over HTTP to an embedded Fuseki 6.2 holding the same data, the 114 KB query was answered by GET, POST form and POST body, and the 571 KB query by both POSTs, while its GET was refused with 414 URI Too Long. Jena's client sends a query longer than 2,048 characters as a POST body by default, read from its 6.2 classes. No other server and no proxy was tried. How the store SPI sends a query, and whether the plan refuses a query above a size rather than warning, are PDD-27.

**ECC-Q17. Which form a hierarchical walk switches to above 100 exceptions.** The maintainer decided on 2026-12-06 that the plan switches form there rather than warning, given what ECC-1f measured. The form must keep L9's walk among members, stay within SPARQL 1.1 Core (PRI-51), and cost no more than the `NOT IN` list where the list is long.

| Option | The query | Size of the text | Consequences |
|---|---|---|---|
| (a) an unrolled walk whose every step is a member. The plan knows the longest chain among the scheme's members, `d`, and writes one branch for each length up to it, `?candidate skos:broader ?a1 . ?a1 skos:inScheme <S> . ?a1 skos:broader <c>` and so on | a `UNION` of `d + 1` branches inside the concept's `EXISTS`, with no property path | about `d²` triple patterns a concept, 20 for the peril vocabularies' depth of 4 and 110 for a depth of 10, whatever the exceptions | exactly L9, since every node between is tested. A link through a non-member breaks the chain, so no list is needed. Its cost per candidate grows with the depth and with the parents a concept has, and no engine has been measured on it. The plan already reads the chains, since it refuses a cycle among members |
| (b) the shorter list. Above 100, the plan lists the members the walk among members reaches and tests `?candidate IN (...)` with no path | one list a concept | the members below the concept, which is long near the root of a large vocabulary | exactly L9, but the cost ECC-1f measured returns wherever the condition's concept sits high, so it only moves the problem. Ruled out by the maintainer, 2026-12-06 |
| (c) a derived closure. Binding the scheme writes the walk among members into a derived graph as one triple a pair, and the query reads that triple | one triple pattern a concept | constant | exactly L9 and the cheapest read, at the cost of a write path, a derived graph kept in step with the vocabulary, and the triples, the members times their depth. It is a new persisted artefact, generated as PRI-60 needs, and rebuildable as PRI-52 needs |
| (e) a graph of the links among members. Publishing a scheme version writes each `skos:broader` link whose two ends are members into a derived graph of the version, and the query walks inside that graph, `GRAPH <links> { ?candidate skos:broader+ ?t } FILTER (?t IN (<c>))`, with the concept itself an equality | one path a condition, its concepts in one `IN` | constant | exactly L9, since no other link is in the graph, with no list and no threshold. One triple a link among members, 8,999 for the measured tree against (c)'s 63,413, written by one update. A new persisted artefact as (c) is, PRI-60 and PRI-52. The read is a path, so it costs what the plain walk does and not one triple pattern, and each engine is sensitive to how the path is spelled (TSD-148) |
| (f) interval labels. Code numbers the members in the order of a walk down, and each member carries its number and the last number below it, so below is a range test | two triple patterns and a filter a concept | constant | L9 only while each member has one parent among members and no cycle joins them, which holds for every vocabulary we ship and is no law of a scheme. Two triples a member, and no SPARQL update can write them. Not taken further |

The maintainer ruled out (b) on 2026-12-06 and asked that (a) and (c) both be measured. Our first leaning to (a) undervalued (c). Its write is SPARQL Update or the Graph Store Protocol, both Core, so it is no portability problem. Keeping it in step with the vocabulary is what Surface's index contracts already do, since `srf:ClosureRelation` with `srf:closureBasis skos:broader` relates a carrier to every ancestor of its value, `srf:closureScope` keeps the closure inside a population boundary, the generator discharges well-foundedness, and the section on maintenance says a change to the bound scheme's membership recomputes the closure. Its triples, members times their ancestors among members, are stored once for a version of the scheme, about 25,000 for a vocabulary of 6,000 concepts four deep, where (a) stores nothing and sends `d²` patterns a concept with every query, so the two costs fall on different axes and neither is worse outright. What (c) still costs is a staleness window, since `surface.maintenance` refuses an index contract and such a contract is rebuilt by a job (TD-138), a closure per version of the scheme where a binding resolves by time and scope, and a conformance case that must carry the closure or have the runner derive it. Whether `srf:closureScope` keeps the walk among members as L9 needs, or only trims its ends, is read from the generator in ECC-1g before anything is measured.

**Measured 2026-12-06, ECC-1g.** The same tree as ECC-1f, 9,000 members seven deep, with 0 to 6,266 exceptions, each form decided on every member and compared with the walk among members. (c) was a graph of 63,413 closure triples among members, written beside the data in 0.02 to 0.5 seconds of Python, and read with one triple pattern a concept. (a) was first an `EXISTS` a candidate holding the unrolled chains, which did not answer in 90 seconds on Oxigraph whether its target was filtered, bound by `VALUES` or written as a constant, and was then a sub-select that walks down from the concepts once, joined to each candidate in an `OPTIONAL`.

| Exceptions | Query, `NOT IN` / (a) / (c) | `NOT IN`, rdflib / Oxigraph / Jena / dotNetRDF | (a) | (c) |
|---|---|---|---|---|
| 0 | 1 / 28 / 1 KB | 2.8 / 0.15 / 1.7 / 1.4 s | not run on rdflib / 1.7 / 4.6 s / over 300 s | 2.6 / 0.38 / 2.2 / 1.8 s |
| 1,238 | 114 / 28 / 1 KB | 7.1 / 0.17 / 2.4 / 1.3 s | the same | 2.6 / 0.35 / 2.1 / 1.6 s |
| 3,197 | 292 / 28 / 1 KB | 14.2 / 0.24 / 3.7 / 1.4 s | the same | 2.6 / 0.33 / 2.0 / 1.7 s |
| 6,266 | 571 / 28 / 1 KB | 25.0 / 0.49 / 8.2 / 2.0 s | the same | 2.7 / 0.34 / 2.1 / 1.8 s |

(c) was right on every member on every engine, and its time does not move with the exceptions. On rdflib and Jena it is faster than the list from about 1,200 exceptions, and on Oxigraph and dotNetRDF it costs about what the plain walk does. (a) was right on Oxigraph and Jena and slower than (c) on both. On dotNetRDF it did not answer in 300 seconds, and on rdflib it was wrong in every small case, since rdflib drops an `OPTIONAL` match of a sub-select filtered on an outer variable (TSD-143), and its run on the large tree was stopped after nine hours. A form of (a) that every engine evaluates well may exist, but none of three did, so (a) has no standing over (c).

Our leaning was (c), the closure among members, for a walk above 100 exceptions. On 2026-12-07 the maintainer asked whether any form avoids its triples, about seven a member on the measured tree, and (e) and (f) were added and measured in ECC-1k, below. Our leaning was then (e), at one triple a link. Answered 2026-12-08, (e), now ADR-A158's addendum of 2026-12-09, decisions 14 and 17, built by ECC-1m. ECC-Q18 asks where its graph is defined, and ECC-Q19 from how many exceptions it is read.

**ECC-Q18. Where the closure among members lives, and what it relates.** Surface's index contract already derives a closure within a scope, discharges well-foundedness and recomputes the closure when the scheme's membership changes, but it relates a record to its value's ancestors, its rule form ignores the scope (TD-276), and its maintenance refuses an index contract, so it is rebuilt by a job (TD-138).

| Option | Triples | Consequences |
|---|---|---|
| (a) a Surface index contract over the records, as it stands | records times their value's ancestors, moving with every record | no new mechanism. A write of a record writes its closure, the rule form must be fixed first, and a conformance case carries the contract |
| (b) a closure of the scheme itself, concept to ancestor among members, derived by Surface with a population of the scheme's members as its carrier | members times their ancestors, 63,413 for the measured tree, moving only with the scheme | one closure for every condition over the scheme, read by one triple pattern. Surface gains a carrier that is the population itself, and the same staleness and rule-form debts |
| (c) the same closure, written by Eligibility's own generated write path when a scheme version is bound | as (b) | no dependency of Eligibility on Surface, and a second mechanism beside Surface's for the same derivation |
| (d) the same closure as Vocabulary's, a derived relation among a scheme's members that Vocabulary defines with its law, written when a scheme version is published, read by Eligibility, and the source Surface's index computes its record closure from | as (b) | the closure is a fact about the scheme, so it sits in the layer that defines schemes, below both readers. Eligibility stays within the substrate's order, and another implementation conforms to Eligibility without Surface. Vocabulary gains a derived term and a write path, PRI-60 |

Our first leaning was (b), since it keeps one mechanism for a derived closure. It makes Eligibility, a layer in the substrate's order, depend for its decisions on Surface, which sits outside that order and is imported by nothing in the substrate (ADR-A01, ADR-A16), so a second implementation of Eligibility would need Surface's generator to conform. Our leaning is now (d), the closure defined where schemes are, with Surface reading it rather than deriving its own. A conformance case then carries the scheme and the runner derives the closure, so a case stays data another implementation reads.

**Put again 2026-12-07, with ECC-Q17's (e).** What options (b), (c) and (d) derive becomes the graph of the links among members in place of the closure, at one triple a link, and (a) is unchanged, since a Surface index over the records is still a closure a record. The layering argument does not move, so our leaning stays (d). Vocabulary then defines no new property. It defines the derived graph of a scheme version and its law, that the graph holds a link exactly when the version's statements hold it and both its ends are members. Two `ASK` queries can state that, one for a link too many and one for a link too few, where the closure needed four. The write is one generated update with no rounds, so nothing is staged, and a reader sees no graph or all of it wherever one update is atomic. Surface's record closure could be computed from the same graph, which is not designed here. A conformance case still carries the scheme, and the runner derives the graph. Answered 2026-12-08, (d), with the links graph as what Vocabulary defines, now ADR-A158's addendum of 2026-12-09, decisions 15 and 16, and Vocabulary's law V7, built by ECC-1m.

**Measured 2026-12-07, ECC-1h.** Option (d)'s write path on dotNetRDF 3.5.2, the engine the .NET implementation reads with. Each scheme version's statements sit in a graph of the version, and its closure is written into a graph of its own by two generated updates in Core SPARQL 1.1. The first writes each member to itself, and the second adds one step up among members, `MINUS` the pairs already written, repeated until a round adds nothing. Four `ASK` queries state the law, one for each of reflexive, closed under a step among members, members only, and grounded, each pair beyond a member itself reached by a step from a pair already held. The closure was compared with a walk among members computed apart, and the decision read it.

| Scheme | Rounds | Publish | Closure | Decision |
|---|---|---|---|---|
| eleven small schemes, cycles and stray links among them, two versions each | 2 to 5 | under 0.07 s | equal to the walk, laws held | right for every member |
| 9,000 members, seven deep, eight variants with stray links and cycles through non-members | 8 | 8.2 to 9.2 s | 63,413 triples, equal | right, 0.44 to 0.56 s |
| the same, version 2, a member removed and a link moved | 8 | 8.2 to 8.9 s | 57,023 triples, equal | right, and version 1's closure and decisions unchanged |

Each law's `ASK` caught a pair taken out or put in for it. Writing the rounds into a staging graph and then `MOVE` into the version's graph gave the same closure and left no staging graph, so a reader sees no closure or all of it, given TSD-135's isolation of one SPARQL request from another. The step written with `FILTER NOT EXISTS` instead of `MINUS` did not answer in 300 s, quadratic in the solutions on dotNetRDF (TSD-146), so the write path and its checks use `MINUS`, which gives the same pairs here since the exclusion's variables are both bound. The publish time includes a copy of the dataset by the test kit at each update, so a store that updates in place pays less. The proof now runs on demand as `mise run check:eligibility-closure-among-members` ([benchmark](../../../benchmark/eligibility-closure-among-members/README.md)).

**Measured 2026-12-07, ECC-1j.** The same benchmark on pyoxigraph 0.5.13 and Jena ARQ 5.1.0, both in memory, gave the same closure, laws and decisions as on dotNetRDF for every scheme and version. Publishing the 9,000-member tree took 0.39 to 0.53 s on Oxigraph and 26.8 to 27.6 s on Jena, against 9.0 to 10.9 s on dotNetRDF in the same run, and a decision 0.09 to 0.11 s and 0.67 to 0.73 s. Jena's publish time was not broken down between the kit's transport and the `MINUS` step.

**Measured 2026-12-07, ECC-1k.** ECC-Q17's (e) and (f) on the benchmark's schemes, both versions of each, 28 scheme versions on pyoxigraph 0.5.13, Jena ARQ 5.1.0 and dotNetRDF 3.5.2, by `spikes/eligibility-walk-forms/member_links.py`. rdflib was not run. Each links graph was compared with the links among members computed apart, each decision with the walk among members, and version 1's graph was read again after version 2 was written. Every graph was equal and unchanged. The times are for the six versions of the 9,000-member tree, a decision being all its members, and (c)'s are ECC-1j's.

| Form | Triples | Write, Oxigraph / Jena / dotNetRDF | Decision, Oxigraph / Jena / dotNetRDF | Right |
|---|---|---|---|---|
| (c) the closure among members | 63,413 and 57,023 | 0.39 to 0.53 / 26.8 to 27.6 / 9.0 to 10.9 s, eight rounds | 0.09 to 0.11 / 0.67 to 0.73 / 0.41 to 0.58 s | every version |
| (e), the path ending at a variable tested by `IN` | 8,999 and 8,987 | 0.02 to 0.10 / 0.13 to 0.14 / 0.24 to 0.33 s, one update | 0.09 to 0.11 / 1.64 to 1.80 / 0.96 to 1.14 s | every version |
| (e), `skos:broader+ <c>` | the same | the same | 0.10 to 0.13 / 1.57 to 1.69 / 0.35 to 0.41 s | every version, though TSD-112 records this spelling as wrong on dotNetRDF where nothing leads to the concept |
| (e), `skos:broader/skos:broader* <c>` | the same | the same | 0.92 to 1.02 / 22.1 to 22.4 / 0.31 to 0.37 s | every version |
| (e), `skos:broader* <c>` with no equality | the same | the same | 0.10 to 0.12 / 1.53 to 1.82 / 0.34 to 0.39 s | wrong on Oxigraph for the concept itself in two small versions, right elsewhere |
| (f) interval labels | 18,000 and 17,998 | computed in code | 0.10 to 0.12 / 1.39 to 1.45 / 0.56 to 0.63 s | every version it can label, which leaves out two small versions where a member has a second parent or a cycle joins members |

The spelling decides whether (e) is right and fast on every engine. A member with no link among members is in no triple of the links graph, and Oxigraph gives a zero-length path from such a term no row (TSD-08), so the concept itself is an equality and the path takes at least one step. One step and then any number, the spelling TSD-112 advises for dotNetRDF, takes 13 times as long on Jena and 9 times on Oxigraph. A path that ends at the constant was right here on dotNetRDF, in two versions too where nothing leads to the required concept, but what separates it from TSD-112's wrong forms is not known (TSD-Q41). So the form we would generate ends the path at a variable tested by `IN`, which no finding faults and no engine is slow on, at about three times the constant end on dotNetRDF. TSD-148 records the four. (f) first failed to parse on dotNetRDF, which refuses a `;` inside an `EXISTS` that sits in a function's argument (TSD-147), and ran once the pattern was written in full.

Against (c), (e) stores a seventh of the triples on this tree and writes in one update, 4 to 200 times faster by engine. Its decision takes the same time on Oxigraph, about 2.4 times on Jena and about twice on dotNetRDF. Not measured: (e) beside today's plain walk and the `NOT IN` list in one harness, rdflib, and a large scheme whose members have several parents.

The vocabularies we ship hold 95 schemes and 1,086 members in 9,766 triples. Two schemes have a hierarchy, the causes of loss with 287 members four deep and the asset classes with 92 members five deep, 369 links in all. No link leaves its scheme and no member has two parents, so every condition over them has no exception today. For all of them the closure would be 1,955 triples, or 869 without each member's pair with itself, and the links graphs 369.

**ECC-Q19. From how many exceptions a hierarchical walk reads the links graph.** The maintainer's answer of 2026-12-06 in PDD-27 switches form above 100 exceptions. It was given when the other form was the closure, at about seven triples a member.

| Option | A scheme version's derived triples | Consequences |
|---|---|---|
| (a) above 100 exceptions, as decided, with the `NOT IN` list below | none up to 100 exceptions, then its links among members | a vocabulary with few stray links writes nothing. Two forms are compiled, covered by the corpus and written by every implementation, the plan counts exceptions to choose, and a query still carries up to 100 IRIs a concept |
| (b) from the first exception, with today's plain walk where there is none | none for a scheme no link leaves, which is each one we ship | the list and the threshold go. Two forms remain, and the plan still reads the data to choose, as it does today |
| (c) always, for every hierarchical condition | its links among members, 369 triples for all we ship, about 4% of their triples | one form to compile, test and implement, with no list, no threshold and no count, and Eligibility's queries no longer bear on the size PDD-27 asks about. A hierarchical decision cannot be made before the graph is written, so publishing a scheme version writes it, and a scheme no link leaves pays for a graph the plain walk did not need |

Answered 2026-12-08, (c), now ADR-A158's addendum of 2026-12-09, decision 14, built by ECC-1m. The graph grows by one triple for each link among members, so by a member's count of parents in the scheme, 369 links over the 379 members of the two shipped schemes with a hierarchy, and each published version of a scheme writes its own graph whole. The closure grows by a member's depth as well, 2.3 pairs a member as shipped and 7 on the measured tree. Our leaning was (c), as a hypothesis. One form is less for two implementations to get differently wrong, which is what this unit exists to prevent, and its cost is one triple a link, written once a version. The same graph would keep a hierarchical set comparison's walk among members, TD-275, with no list of pairs, which is not measured. Before a slice builds (c), (e) is measured beside the plain walk and on rdflib, since the Python tests run the compiled query there.

**Measured 2026-12-09, ECC-1m.** What ECC-1k left out, before a tool changed. `spikes/eligibility-walk-forms/links_beside_walk.py` puts each of the benchmark's 28 scheme versions in a default graph, as the compiled query reads it, writes the links graph with the generated update of `vocabulary.member_links`, runs law V7's two `ASK` queries, and decides every member in one query three ways, by the plain walk compiled where the plan lists no exception, by the `NOT IN` list, and by the walk inside the links graph in the one spelling. It ran on rdflib 7.6.0, pyoxigraph 0.5.13, Jena ARQ 5.1.0 and dotNetRDF 3.5.2 on .NET 10.0.15, in memory, on macOS arm64 with Python 3.14, with `mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/links_beside_walk.py oxigraph jena dotnetrdf rdflib`. On all 112 rows the links graph equalled the links among members, both law checks were false, and every decision read from the links graph was right, on rdflib as on the others. On each of the 22 small scheme versions an engine's law checks caught a triple put in and a link taken out. The plain walk was wrong on every scheme with a link through a non-member, and the `NOT IN` list on none.

| Engine | Generated write s | Law checks s | Plain walk s | `NOT IN` list s | Links graph s |
|---|---|---|---|---|---|
| rdflib | 0.67 to 0.87 | 43 to 54 | 3.25 to 3.55 | 1.37 to 2.23 | 3.25 to 4.04 |
| Oxigraph | 0.018 to 0.023 | 0.016 to 0.025 | 0.106 to 0.122 | 0.115 to 0.134 | 0.097 to 0.113 |
| Jena ARQ | 0.12 to 0.16 | 0.17 to 0.22, once 1.2 | 1.37 to 1.92 | 1.31 to 1.74 | 1.83 to 2.24 |
| dotNetRDF | 0.21 to 0.36 | 2.0 to 2.7 | 1.21 to 1.53 | 0.43 to 0.60 | 1.13 to 1.30 |

The table is the range over the six versions of the tree of 9,000 members, each decision one query over every member. Reading the links graph costs about what the plain walk costs on rdflib, Oxigraph and dotNetRDF and about 1.4 times it on Jena, so rdflib is neither wrong nor slow on the generated spelling. The `NOT IN` list is faster on rdflib and dotNetRDF at these one to five exceptions, and ECC-1g measured where it stops being so. Two costs showed in the update and the law. The same update with three triple patterns in its `WHERE` took 524 s on rdflib for 9,000 members, a cross product (TSD-144), where the generated one, with each end's membership an `EXISTS` filter, took 0.83 s and wrote the same graph. The `too-many` check written with `NOT EXISTS` took 5.1 s on dotNetRDF at 900 members (TSD-146) and 0.08 s with `MINUS`, which is what is generated. On rdflib `MINUS` is the slower of the two, 0.46 s against 0.10 s at 900 members, and the two checks together take 43 to 54 s at 9,000, which a check run once a publication bears and a test over a large scheme would not.

**ECC-1m's nine questions, 2026-12-09.** The answers to ECC-Q17, ECC-Q18 and ECC-Q19 leave ECC-Q36 to ECC-Q44 open. ECC-1m built each at our leaning, which the maintainer has not ratified, and ADR-A158's addendum of 2026-12-09 states them as built.

**ECC-Q36. What Vocabulary gains for the graph.**

- (a) Law V7 and a section that defines the member links graph of a scheme version, with no class and no property
- (b) A property from a scheme version to its links graph, stated in data
- (c) A class of such graphs and that property

Our leaning is (a), which ECC-1m built. ECC-Q18's answer says Vocabulary defines no new property. Nothing would read (b)'s statement, since a compiled query names the graph as a constant, so it would be a term no query answers differently for. The cost is that a dataset does not say which graph is a version's links graph (PDD-12).

**ECC-Q37. Which register V7 is in.**

- (a) `fnd:StaticConstraint`, discharged by two `ASK` queries over a published version
- (b) `fnd:RuntimeConformance`, discharged by an executed run
- (c) `fnd:SemanticLaw`

Our leaning is (a), which ECC-1m built. The law compares a derived graph with the statements it is derived from, which a query checks with no run of a decision. As a semantic law it would need a proof and a corpus case, and it states no meaning of a decision.

**ECC-Q38. Which links the graph holds, since a condition may walk a declared sub-property of `skos:broader`.** The condition names it with `elg:hierarchyRelation` (L9).

- (a) `skos:broader` and every declared sub-property of it, each link keeping its predicate, in one graph a scheme version
- (b) `skos:broader` only, as the answers word it
- (c) One graph for each scheme version and relation

Our leaning is (a), which ECC-1m built. Under (b) a condition that names a relation would find no link, which breaks L9 and the tests of `test_hierarchy_relation.py`. (c) writes as many triples as (a) in more graphs. The update takes its relations as an argument, and `relations(graph)` reads the declared ones.

**ECC-Q39. How the graph is named.**

- (a) By a rule of the tool, `urn:lattice:vocabulary:member-links:` and the scheme's IRI percent-encoded, the form ADR-A122 decision 8 gives a named graph's IRI
- (b) By a statement in the data
- (c) By the caller, passed to the compiler and to the publication

Our leaning is (a), which ECC-1m built. It is in `vocabulary.member_links.links_graph`, the one place both the update and the compiled query take it from. Vocabulary's README says the publisher names the graph, so the rule is the tool's and no part of the layer. A deployment that names graphs otherwise needs (c), which waits on PDD-12.

**ECC-Q40. Where the update is generated.**

- (a) `tools/vocabulary`, beside the resolver, as text
- (b) `tools/mork_compilers`
- (c) The persistence compiler, under a profile (PRI-60)

Our leaning is (a), which ECC-1m built. The graph is Vocabulary's and MORK's compilers already depend on the resolver. No persistence profile governs a vocabulary's graphs today, so (c) is a design of its own, and TD-281 records that nothing runs the update where a store publishes a scheme. It reads the statements from the default graph, where the compiled queries read them.

**ECC-Q41. How the runner and the tests get the graph.**

- (a) `mork_compilers.engines.run_query` runs the publication update of each scheme version whose links graph the query names, before the query
- (b) Each caller passes the updates
- (c) A case carries the graph

Our leaning is (a), which ECC-1m built. ECC-Q18's answer has the runner derive the graph and a case carry only the scheme. One place serves the tests, the corpus runner, the studio's runs and the wording assembler, which all pass a graph in memory. `published=False` leaves the updates out.

**ECC-Q42. How the update's `WHERE` is spelled, and whether it clears the graph first.**

- (a) The link, with each end's membership an `EXISTS` filter, and `INSERT` only
- (b) Three triple patterns
- (c) Either, after a `DROP` of the graph

Our leaning is (a), which ECC-1m built. Both spellings wrote the same graph on every engine. (b) is a cross product on rdflib (TSD-144) and took minutes for 9,000 members. No `DROP`, since a later edition is another version with a graph of its own, and V7's checks catch a graph that no longer matches its version's statements (ECC-Q43).

**ECC-Q43. What a reader gets before the graph is written.**

- (a) Nothing in the query. A decision below a required concept is Denied, and V7's `too-few` check says the graph is missing
- (b) The query tests that the graph exists and answers Undetermined with a new reason

Our leaning is (a), which ECC-1m built. (b) adds a reason to Eligibility's closed scheme, which changes the layer's published meaning beyond the graph and its law, so it is put to the maintainer and not built. The risk is a wrong decision, Denied or Permitted, on a store that publishes a scheme without the update or changes a version after it (TD-281), as measured below.

Measured 2026-12-09 on pyoxigraph 0.5.13 with `mise exec -- python spikes/eligibility-walk-forms/links_missing_or_stale.py`, what a caller sees today. A scheme version holds `t`, `r` below it, `k` and `x` below `r`, `m` below `k` and `y` below `x`, and a hierarchical condition requires `r` and excludes `x`. The compiled query was run as compiled, and beside it the same query with its walks outside the links graph, the decision a plain walk gives. `n` is no member until the third case adds it.

| Case | Reading | k | m | n | r | V7 `too-many` | V7 `too-few` |
|---|---|---|---|---|---|---|---|
| the links graph never written | reference evaluator | Permitted | Permitted | Undetermined | Undetermined | false | true |
| | compiled, from the links graph | **Denied** | **Denied** | Undetermined | **Permitted** | | |
| | plain walk | Permitted | Permitted | Undetermined | Undetermined | | |
| written, nothing changed since | all three | Permitted | Permitted | Undetermined | Undetermined | false | false |
| stale, a member `n` added below `k` | reference evaluator | Permitted | Permitted | Permitted | Undetermined | false | true |
| | compiled, from the links graph | Permitted | Permitted | **Denied** | Undetermined | | |
| | plain walk | Permitted | Permitted | Permitted | Undetermined | | |
| stale, `m` moved from below `k` to below the excluded `x` | reference evaluator | Permitted | Denied | Undetermined | Undetermined | true | true |
| | compiled, from the links graph | Permitted | **Permitted** | Undetermined | Undetermined | | |
| | plain walk | Permitted | Denied | Undetermined | Undetermined | | |
| stale, `k` no longer a member | reference evaluator | Undetermined | Denied | Undetermined | Undetermined | true | false |
| | compiled, from the links graph | Undetermined | **Permitted** | Undetermined | Undetermined | | |
| | plain walk | Undetermined | **Permitted** | Undetermined | Undetermined | | |

A cell in bold differs from the reference evaluator. `t`, `x`, `y` and a concept outside the scheme were decided rightly in every case and are left out. With no graph the query denies every member below the required concept, and it permits the required concept itself where the reference evaluator finds it above an exclusion and Undetermined, since the walk up from the exclusion finds no link either. A stale graph errs both ways. It denies a member added since, and it permits a member that has since moved below an exclusion, the error that admits what the contract excludes. The plain walk reads the statements, so it is right wherever no link runs through a non-member, and wrong in the last case with the stale graph, which is L9's own failure. The query raises nothing in any of these cases and returns a decision for every question.

V7's two checks catch each case, at least one of them true wherever a decision was wrong. Nothing runs them today outside the tests and the measurement. Vocabulary treats a later edition of a scheme as another version with a graph of its own, and we found no shape or check that refuses an edit of a version's statements in place, so a stale graph needs only such an edit with no update after it. A graph never written needs only a publication that skips the update, which is what a store does today (TD-281). We expect the publisher of a scheme version to run the update and both checks in the publication's own transaction, and a deployment that cannot trust its publisher to run the checks before it decides.

**ECC-Q44. How a SHACL reading decides a hierarchical condition inside a profile, or under a set reading or negation.** There the shape wraps the SPARQL decision. A SHACL-SPARQL constraint reads one data graph and cannot name another.

- (a) The wrapped decision enumerates the plan's expansion, as the concept shapes already do
- (b) pySHACL validates a dataset
- (c) The wrapped decision keeps the plain walk and its `NOT IN` lists

Our leaning is (a), which ECC-1m built. It is exact under L9 with no walk and no list of exceptions, and the SHACL backend already never walks a hierarchy. Its text grows with the scheme's members, the cost ECC-Q17 ruled out for the query, in shapes only. (c) keeps the form the answers remove.

**ECC-Q13. Whether a condition with exclusions only and no scheme contract is well formed.** The plan module refuses it, the reference evaluator admits every candidate not excluded, and the README describes the refusal only for hierarchical conditions.

| Option | Consequences |
|---|---|
| (a) not well formed. A shape refuses a condition with no required concept and no contract at authoring, and the reference evaluator refuses it too | the plan module is right. A misspelled or unknown candidate cannot pass as Permitted, since there is always a scheme to say what a member is |
| (b) well formed, with an open reading. The plan module admits it and L12 says a member is any concept when there is no scheme | drafting such as "any occupation except X" maps directly, and any IRI offered as a candidate, a typo included, is Permitted |

Answered 2026-12-06, (a), now ADR-A158. L12 defines default inclusion over "every member of its bound scheme", and without a scheme the condition has no members to include.

**ECC-Q14. Which reason a decision carries when several apply.** The compiled query tests the resolution of the scheme first, then the candidates. The reference evaluator gives no reason anywhere, and its `decide_condition` cannot say a scheme is unresolved, which gives row 3b.

| Option | Consequences |
|---|---|
| (a) one reason, by a stated order, scheme resolution before the candidates, as the compiled query does today. The README states the order beside the decision table | one reason per decision, as L16's "with its reason" reads. Every implementation follows the order, and a case compares one value |
| (b) every reason that applies, compared as a set | no order to state, and every implementation must test every check, even after one has decided the outcome |

Answered 2026-12-06, (a), now ADR-A158. A candidate cannot be judged against a scheme that did not resolve, so the order follows the dependency. The reference evaluator gains reasons and the unresolved case in ECC-4.

ECC-4 gave the reference evaluator its reasons from the order above and from each reason's definition, and four points arose that the order does not settle. Each is open. ECC-4 took the option marked, so that the reference evaluator gives one reason everywhere, and no corpus case states a reason that rests on ECC-Q20.

**ECC-Q20. Which reason a profile's decision gives when several of its conditions are Undetermined.** The layer states the order for one condition, and ADR-A158 decision 11 speaks of a decision, which is made for a profile. Two profiles were run through both readings on 2026-12-09. With one condition Undetermined for a candidate outside its scheme and another whose question offers no candidate, the compiled SPARQL gave `elg:OutsideScheme` and the reference evaluator `elg:MissingCandidate`. With one condition whose contract has no binding in force and another that no question answers, the compiled SPARQL gave `elg:MissingCandidate` and the reference evaluator `elg:NoApplicableBinding`.

| Option | Consequences |
|---|---|
| (a) the first of the stated order among the reasons of the profile's Undetermined conditions | one order for a condition and a profile, as decision 11 reads. The compiled profile query changes, since it gives `elg:MissingCandidate` wherever a condition has no question and otherwise the reason whose IRI sorts last |
| (b) no reason unless the Undetermined conditions give the same one | nothing to state, and a profile over several conditions often gives no reason, which a consumer showing the decision then lacks |
| (c) the compiled query's rule as it stands | no code changes, and the rule rests on the spelling of the reasons' IRIs, so a renamed reason changes an outcome |

Our leaning is (a). ECC-4 took (a) in the reference evaluator's `decide_profile`, and changed no compiled query. Every case from e1 to e10b has at most one Undetermined condition a decision, where the options agree.

**ECC-Q21. Which reason a condition gives that no question of the decision answers.** A decision names at least one question, and a profile's other conditions may have none, as in case e4. The compiled query counts such a condition as Undetermined with `elg:MissingCandidate`.

| Option | Consequences |
|---|---|
| (a) `elg:MissingCandidate`, the condition being decided over no candidate as L25 decides a question that offers none | no new term. The reason's definition speaks of a question that offers no candidate, so it is stretched to a condition with no question |
| (b) a reason of its own | a consumer can tell an unasked condition from an empty answer, at the cost of a ninth reason in Eligibility |
| (c) no reason | a profile left Undetermined by an unasked condition alone gives none |

Our leaning is (a). ECC-4 took (a), and case e4 states `elg:MissingCandidate` on it, where both readings agree.

**ECC-Q22. Which value's reason a set reading gives when its values give different reasons.** The layer says a set reading gives the reason of an Undetermined value it read.

| Option | Consequences |
|---|---|
| (a) the first of the stated order among its values' reasons | one order again. The compiled query takes the reason whose IRI sorts last, which is the same reason for every pair a concept condition's values can give, `elg:OutsideScheme` with `elg:NoHierarchy`, `elg:AboveExclusion` or `elg:NoClosureLicence`, and would differ for an interval's `elg:ValueSpaceMismatch` and `qnt:NoBoundInUnit` |
| (b) any one of them | no order to keep, and two implementations may differ on a case |

Our leaning is (a). ECC-4 took (a). The reference evaluator decides no interval, so no run shows the difference yet.

**ECC-Q23. Whether a closed reading of no value decides when the scheme did not resolve.** L15 lets a closed reading decide the empty case, and L9 and L12 leave a condition that needs its scheme undetermined for every candidate when no binding applies, as L18 says of every subject of a set comparison.

| Option | Consequences |
|---|---|
| (a) Undetermined with `elg:NoApplicableBinding`, whatever the reading and the values | the scheme comes before the candidates in every case, as the compiled query already answers |
| (b) the empty case decides, Denied under some value and Permitted under every value | L15 read alone. A subject with no value would be admitted or refused under a contract that names no scheme |

Our leaning is (a). ECC-4 took (a) in `decide_condition`, which until then could not be told that a scheme was unresolved.

ECC-2 generated cases from the three differential sweeps, and five points arose that the answers above and ADR-A158 do not settle. Each is open. ECC-2 took the option marked so the slice could be built. The cases are generated, so another answer is a change to `tools/conformance_cases.py` and one run of `mise run build:conformance-cases`.

**ECC-Q24. Where the generated cases live and how the manifest lists them.** ECC-Q6 makes the manifest the corpus's only index, and its format has no way for one manifest to include another.

| Option | Consequences |
|---|---|
| (a) the same two folders, each file named `eligibility-g<sweep>-...`, and one block at the end of `manifest.ttl` between two comments, written by the generator | no change to the format and no new kind of directory. The manifest grows by 724 lines, and a hand case may not take a name that starts `eligibility-g` |
| (b) a `generated/` folder under `cases/` and `expected/` | the hand cases stay easy to list, and a new kind of directory needs a decision record |
| (c) a second manifest that the first includes | the hand manifest stays short, and the format gains an include every consumer must follow, which changes ADR-A158 decision 4's contract |

Our leaning is (a). ECC-2 took (a).

**ECC-Q25. How a case states the expected decision of a bound subject.** A set comparison reads its values through two evidence bindings, so the compiled readings decide each instance of the subject class and key their rows by the subject, with no question and no decision node. ADR-A158 decision 5 has an input hold decision nodes, each with its profile and question. ADR-A91 decision 3 has questions and decisions produced through a binding name their subject with `elg:aboutSubject`, and its implementation notes say the term has no producer and is not declared.

| Option | Consequences |
|---|---|
| (a) the input holds a question and a decision node for each subject, each naming it with `elg:aboutSubject`, and the runner keys a bound reading by the decision node that names the subject | the expected file reads as it does for a question, and ADR-A91's own term is used. 48 cases and the runner use a term Eligibility does not declare, so no shape checks it until the layer declares it |
| (b) the expected file states `elg:decisionValue` on the subject | nothing new, and a subject is then typed a decision by the property's domain |
| (c) a property of the corpus vocabulary | declared and checked now, and a second name for what ADR-A91 already names |
| (d) the set comparison sweep waits until the layer declares the term | 55 cases now, and L16 to L18 keep waiting for cases |

Answered 2026-12-10, (a). The maintainer accepted `elg:aboutSubject`, so Eligibility declares it, in ECC-1n. Our leaning was (a), and ECC-2 took (a). When ECC-2 was built, declaring `elg:aboutSubject` was a change to Eligibility that no slice held, and this slice edits no ontology. No debt row was added for it, since three other branches of this unit add register rows now and the numbers would collide.

ECC-3a to ECC-3f met the same question from the runner's side and put it as ECC-Q29. For a bound profile the compiled SPARQL returns the subject as the record and the runner's SHACL reading listed none, so no hand case could state a bound subject's decision. It put three options, which fall on those above. Its first, a decision node for each bound subject related to the subject by a term of Eligibility, is (a), and adds that the layer then declares the term and restates L7 as at least one question or one subject, a minor version, and that a second implementation reads the graph a running system writes. Its second, an expected outcome keyed by profile and subject with two or three corpus terms and a shape, is (c), from which a second implementation learns nothing about how such a decision is recorded. Its third is (b), which also cannot hold two profiles over one subject class in one case. the hand cases\x27 leaning was (a) as a hypothesis, with (c) the fallback if the layer is not to grow now. ECC-3a to ECC-3f wrote no case for a bound subject.

**ECC-Q26. Whether a generated case keeps the sweep's IRIs.** The 28 concept matching inputs all name their condition `ex:gen-condition`, with a different meaning in each.

| Option | Consequences |
|---|---|
| (a) each case's nodes move into a namespace of its own, `https://example.org/lattice/test/conformance/<name>/` | two cases loaded into one graph share no node, as the hand cases already ensure by their names. Every compiled query text differs between cases |
| (b) the sweep's IRIs as they are | a consumer that loads the corpus into one graph gets 28 conditions merged into one |

Our leaning is (a). ECC-2 took (a).

**ECC-Q27. Which laws a set comparison case names.** L18's text cites L15 for its readings, L16 for disjoint and L17 for the closures.

| Option | Consequences |
|---|---|
| (a) L18, and a cited law only where the input states that law's own subject, L16 for a negated condition and L17 for a closure a binding names, and L9 under hierarchical match | L15 keeps awaiting ECC-3c, since no comparison holds a binding with a value reading. L16, L17 and L18 leave `AWAITING_CASES` |
| (b) every law L18 cites, on every case | L15 leaves `AWAITING_CASES` with no case that states a value reading, so the coverage check stops asking for one |

Our leaning is (a). ECC-2 took (a).

**ECC-Q28. What the regeneration check runs.** Generating with every reading takes 37 s, most of it rdflib parsing each case's queries, and the runner runs the same compiled readings over the same cases in the same task.

| Option | Consequences |
|---|---|
| (a) the check generates from the sweeps, the plan module and the reference evaluator and compares bytes, and the runner compares the compiled readings with the same expected files | under a second. A compiled reading that comes to disagree fails the runner, not the regeneration check, and `mise run build:conformance-cases` then drops the case and lists it |
| (b) the check runs every reading again | one check says everything, at 37 s more a run |

Our leaning is (a). ECC-2 took (a).

ECC-3a to ECC-3f wrote the hand cases, and seven points arose that the answers above and ADR-A158 do not settle. Each is open, and each says what the slices took. They were first numbered ECC-Q20 to ECC-Q26 in the status record, on a branch cut before ECC-4 and ECC-2 took those numbers.

**ECC-Q29. How an expected file states a decision for a subject bound by an evidence binding.** Answered 2026-12-10 with ECC-Q25, (a). The same question as ECC-Q25, which states it once and holds the options and the leaning ECC-3a to ECC-3f brought. Not taken by ECC-3a to ECC-3f.

**ECC-Q30. How a case expects a refusal under a law of another layer.** The runner's coverage check fails a refusal whose `ecc:expectsRefusal` is no law of Eligibility. A binding conflict breaks `voc:V3`, and the compiler refuses it.

| Option | Consequences |
|---|---|
| (a) the coverage check accepts a law of any layer Eligibility imports, reading that layer's register as it reads Eligibility's | a few lines in the runner, and Vocabulary's laws gain cases as ECC-Q10 meant them to |
| (b) the case names the Eligibility law nearest to it | L9 speaks of a scheme that does not resolve as Undetermined, so naming it for a refusal says the wrong thing |
| (c) no such case | an implementation can pick one of two conflicting bindings and still pass |

Our leaning is (a). Not taken, since it changes the runner. The cases that wait are a binding conflict (V3), and a contract with no binding and no bound scheme, which the compiler refuses while a contract whose bindings do not apply is Undetermined, so V4 needs the maintainer's reading first.

**ECC-Q31. Whether more than one case may name L25.** `test_ecc1d_03` takes L25 out of e1 and expects exactly one failure, so it holds only while e1 is the one case naming L25.

| Option | Consequences |
|---|---|
| (a) the test proves the same thing on a law of its own, as `test_ecc1d_05` now does with its own list | further cases can rest on L25: a question with several candidates, an interval question with no candidate, a negated condition with no candidate |
| (b) the test stays, and L25 keeps one case | the three outcomes above stay out of the corpus |

Our leaning is (a). Not taken, since it changes an earlier slice's test beyond what ECC-3c needed.

**ECC-Q32. Who refuses an input that breaks a static constraint the compiler admits.** The compiler decides inputs that break L1 with two match strategies, L2 with two composition operations or one on a condition, L3 with no wildcard policy or two, and L13, and both readings record a decision for each, listed in ECC-3f's Validation Pack. The layer's shapes may report each at authoring, which this slice did not run.

| Option | Consequences |
|---|---|
| (a) the runner validates each input against the layer's shapes before compiling, and a violation of a law's shape is the refusal | a refusal at load conforms as ADR-A158 has it, each static constraint with a shape gains a case, and the runner's time grows by one validation for each case |
| (b) the compiler refuses each | every reading refuses alike with no shapes at hand, and `eligibility_ir.py` gains a check for each constraint |
| (c) no such case | an implementation may decide such an input any way and still pass |

Our leaning is (a), as a hypothesis, since a second implementation validates what it receives anyway. Not taken.

**ECC-Q33. Whether a refusal that breaks no law is a case.** The compiler refuses inputs no law of Eligibility names, by its messages a wildcard policy other than no wildcard, an unknown composition operation, a hierarchy relation that is neither `skos:broader` nor a sub-property of it, a range with no bound, a range set with no ranges or on no value space, a bound with no value, and a profile that mixes asked and bound conditions.

| Option | Consequences |
|---|---|
| (a) each is given a law, or placed under one that exists, before it is a case | the register says what is refused, and decision 8's coverage check keeps its meaning |
| (b) a case may expect a refusal with no law | the corpus records what one compiler does, and a refusal becomes conformance by accident |
| (c) no such case, and what one compiler cannot compile stays its own business | an implementation that supports more, such as another wildcard policy, still conforms |

Our leaning is (c) for what the compiler cannot yet do and (a) for what is malformed, such as a range with no bound, which is Quantification's to say. Not taken.

**ECC-Q34. What a record that answers no condition is in the corpus.** The inline table of `test_profiles.py` holds a record with no question at all, Undetermined under both operations. L7 gives every decision at least one question, and ADR-A158 decision 5 has an input hold each decision node with its question.

| Option | Consequences |
|---|---|
| (a) no such case. A record answers at least one condition, and the unanswered one counts as Undetermined | every input satisfies the static constraints, as ECC-Q11 assumes. The record with no question is left to L7's shape |
| (b) a decision node with no question | an input that breaks L7 would expect a decision, against ECC-Q11 |

Taken 2026-12-09, (a), as ECC-Q11 implies. For the maintainer to confirm.

**ECC-Q35. How a case asks one condition at two resolution times.** The runner resolves a profile once, at the time and scopes the first of its questions states, and compiles the profile's conditions at that context.

| Option | Consequences |
|---|---|
| (a) a case declares the condition once for each time, each in its own profile, over the same contract | no change to the runner. A case is a little longer, and an implementation that resolves each question apart reads it the same way |
| (b) the runner resolves each question at its own context | one condition serves both times, and the runner, the plan and both readings change |

Taken 2026-12-09, (a), as case e8 already does. For the maintainer to confirm.

**ECC-Q15. How far the refusal of a cyclic scheme reaches.** The plan module refuses a cyclic scheme for every condition that needs the scheme, an exact condition with exclusions only included, while L9 and the well-foundedness shape speak of hierarchical match only. The reference evaluator has no cycle check at all, and its walk only stops safely on one. A cycle that passes through a concept outside the scheme is refused by no source, which L9 supports, since the walk restricted to members never closes it.

| Option | Consequences |
|---|---|
| (a) the shape widens to every condition that needs the scheme | one rule for every condition over a scheme, and a deployment whose vocabulary gains a cycle loses its exact-match criteria too |
| (b) the plan module refuses only conditions that walk the relation, and the reference evaluator refuses those | matches L9, which gives a cycle no truth condition under hierarchical match only. An exact match never reads the relation, and nothing extra runs |

Answered 2026-12-06, (b), now ADR-A158. Membership does not depend on the relation, so an exact condition with exclusions only decides on a cyclic scheme as on any other, and the corpus holds that case beside the refused hierarchical one.

**ECC-Q16. What the layer says about removing a fact.** No law says removing a fact never moves a decision to Permitted, and it is false. Removing an exclusion, a link towards an exclusion, the only required concept, one of two candidates, or a link under negation each can. The narrowed form the handover proposed is also false as stated: removing a link towards a required concept can give Permitted when the same link leads to an exclusion. A search of every removal over five concepts, 495,700 of them on the reference evaluator, found none that gives Permitted when the link is on no route to an exclusion. Removing the fact that offers the one candidate, or that places it in the scheme, never gave Permitted.

| Option | Consequences |
|---|---|
| (a) two semantic laws in the README, under a condition that is not negated. Removing the fact that offers the one candidate or places it in the scheme never moves a decision to Permitted. Removing a link on no route from the candidate to an excluded concept never moves it to Permitted | an implementer finds the law, each law has a case, and a property test over generated schemes holds it |
| (b) one sentence saying a decision is not monotone under removal, with the examples | nothing to test, and an implementer learns what does not hold but not what does |

Answered 2026-12-06, (a), now ADR-A158, with the sentence of (b) placed before the laws.

## 4. The case format, proposed

One worked case under the leanings, a hierarchical condition whose scheme is bound by period, asked at a time where the narrower binding is in force. The input holds the declarations, the scheme, the bindings and the question, and no decision.

```turtle
# cases/eligibility-h1-binding-in-force.ttl
ex:sectors-2025 a voc:ConceptScheme .
ex:sectors-2026 a voc:ConceptScheme .
ex:energy a skos:Concept ; skos:inScheme ex:sectors-2025, ex:sectors-2026 .
ex:wind a skos:Concept ; skos:inScheme ex:sectors-2026 ; skos:broader ex:energy .

ex:sector-contract a voc:SchemeContract .
ex:b2025 a voc:SchemeBinding ; voc:forContract ex:sector-contract ; voc:bindsScheme ex:sectors-2025 ;
    fnd:hasTemporalScope [ a fnd:TemporalScope ; fnd:validFrom "2025-01-01T00:00:00Z"^^xsd:dateTime ; fnd:validTo "2026-01-01T00:00:00Z"^^xsd:dateTime ] .
ex:b2026 a voc:SchemeBinding ; voc:forContract ex:sector-contract ; voc:bindsScheme ex:sectors-2026 ;
    fnd:hasTemporalScope [ a fnd:TemporalScope ; fnd:validFrom "2026-01-01T00:00:00Z"^^xsd:dateTime ] .

ex:energy-condition a elg:Condition ; elg:matchStrategy elg:HierarchicalMatch ; elg:wildcardSemantics elg:NoWildcard ;
    elg:constrainedByContract ex:sector-contract ; elg:requiredConcept ex:energy .

ex:q1 a elg:Question ; elg:forCondition ex:energy-condition ; elg:candidateConcept ex:wind ; voc:resolutionTime "2026-03-01T00:00:00Z"^^xsd:dateTime .
ex:q2 a elg:Question ; elg:forCondition ex:energy-condition ; elg:candidateConcept ex:wind ; voc:resolutionTime "2025-06-01T00:00:00Z"^^xsd:dateTime .
```

```turtle
# expected/eligibility-h1-binding-in-force.ttl
ex:d1 elg:hasQuestion ex:q1 ; elg:decisionValue elg:Permitted .
ex:d2 elg:hasQuestion ex:q2 ; elg:decisionValue elg:Undetermined ; elg:undeterminedReason elg:OutsideScheme .
```

```turtle
# manifest.ttl, the entry
ecc:eligibility-h1 a ecc:Case ; ecc:tests elg:L9, adr:A85 ; ecc:caseFile "cases/eligibility-h1-binding-in-force.ttl" ; ecc:expectedFile "expected/eligibility-h1-binding-in-force.ttl" .
```

A refusal case states its expectation in the manifest and has no expected file.

```turtle
ecc:eligibility-r1 a ecc:Case ; ecc:tests elg:L13 ; ecc:caseFile "cases/eligibility-r1-unreachable-exclusion.ttl" ; ecc:expectsRefusal elg:L13 .
```

The terms of Foundation, Vocabulary and Eligibility in the example are the layers' own, as `ontology/vocabulary/examples/temporal-handover.ttl` and case e3 use them. `voc:resolutionTime`, `elg:undeterminedReason`, `elg:OutsideScheme` and the `ecc:` terms are placeholders for the answers to ECC-Q1, ECC-Q3 and ECC-Q8, and `adr:A85` for however a case names a rule that has no law individual (ECC-Q2). The four inputs of today also hold the decision nodes, with their profile and question and no value, which the format moves to the expected file with the value.

## 5. Two routes to cases

| Route | Gives | Does not give | Cost |
|---|---|---|---|
| generation from the three sweeps | about 100 cases, by the handover's count of 28, 27 and 48, to be counted in ECC-2, with decisions three readings agree on | reasons from more than one reading, profiles, evidence paths, readings, intervals, bindings, refusals | one task and a check that regenerates the files unchanged |
| cases written by hand from the inline tests | every row the sweeps miss | breadth | 60 to 90 cases, one slice a family (ECC-3a to ECC-3f) |

Every case is invented and domain-neutral with `example.org` IRIs, and never states one engine's behaviour. Where engines differ, that is a finding of the triple-stores domain and not an expected value. The .NET kit runs the compiled SPARQL on dotNetRDF, where the domain's findings TSD-81 to TSD-122 bear on what it can read.

## 6. Out of scope

Behaviour and Surface cases, the persistence suites, any change to a law, and any implementation outside LATTICE. A project that implements Eligibility does not wait for the corpus and takes it at the release that carries it.

**ECC-Q45. What `elg:aboutSubject` is declared on.** ADR-A91 decision 3 has questions and decisions produced through a binding name their subject with it, and the generated cases state it on both.

| Option | Consequences |
|---|---|
| (a) no `rdfs:domain`, and a shape allows it on `elg:Question` and `elg:EligibilityDecision` only | nothing is inferred from its use, and the shape is the one check. The first property of the layer with no domain |
| (b) a domain that is the union of the two classes | every property keeps a domain, and the layer gains its first `owl:unionOf` |
| (c) domain `elg:Question`, and a decision reaches its subject through its question | one statement a subject, as `elg:subjectRoleOccupancy` does it. The 48 generated cases drop the statement on the decision and the runner reads through the question |

Our leaning is (c), as a hypothesis, since L7 already gives every decision a question and a subject stated twice can disagree.
