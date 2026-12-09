<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# An Eligibility conformance corpus another implementation runs as data - Status

**Unit ID:** `eligibility-conformance`
**Status:** building 2026-12-09
**Last updated:** 2026-12-09
**Plan:** [eligibility-conformance.md](../plans/eligibility-conformance.md)
**Sketch:** [eligibility-conformance.md](../sketches/eligibility-conformance.md)

## Current position

The maintainer asked on 2026-12-05 for this work as a unit of its own, on a branch from `main`. A project built on LATTICE evaluates Eligibility in .NET with no Python and needs cases it can run as data. The corpus under `test/conformance/` holds four Eligibility cases and eight decisions today, and the breadth is in Python tests.

**Next action:** the maintainer's review of ECC-1k and ECC-1l, whose two measured reads are now TD-277 and TD-278 for the persistence and MORK units to decide. ECC-Q17, ECC-Q18 and ECC-Q19 are answered (e), (d) and (c), so every hierarchical condition reads a graph of the links among members that Vocabulary defines. Before a slice builds that, the form is measured beside the plain walk and on rdflib, and the slice writes the answers into ADR-A158 as an addendum. How the store SPI sends a query stays open in PDD-27. Then ECC-2, ECC-3a to ECC-3f and ECC-4, which ECC-1b and ECC-1a unblock, with ECC-3c and ECC-3d writing the cases L15 to L18 await, and TD-275's walk of a hierarchical set comparison, which the same graph may answer.

## Slices

| Slice | Deliverable | State | Blocked on |
|---|---|---|---|
| ECC-0 | the sketch, the coverage of every law and rule, and the design questions answered | built 2026-12-05, building 2026-12-05 |  |
| ECC-1c | Foundation's law class, register and discharge record, with the layers' laws typed by them and the layers' own classes deprecated | built 2026-12-05, building 2026-12-05 |  |
| ECC-1a | the decision record, and the layer terms for a reason, a resolution context and Vocabulary's laws | built 2026-12-06, building 2026-12-06 |  |
| ECC-1d | Eligibility's semantic laws for the meaning its README states only in prose, e1, e2 and e4 naming them, and the coverage check both ways | verified 2026-12-07, built 2026-12-06, building 2026-12-06 |  |
| ECC-1b | the corpus vocabulary and its shape, the two-level runner, and e1 to e4 with no decision value in an input | built 2026-12-05, building 2026-12-05 |  |
| ECC-1e | the places where the plan module, the reference evaluator and the compiled SPARQL disagree, verified, put to the maintainer, and each decided one a case and a fix | verified 2026-12-07, built 2026-12-06, building 2026-12-06 |  |
| ECC-1f | the cost of long exception lists on four engines, and how the store SPI sends a query | verified 2026-12-07, built 2026-12-06, building 2026-12-06 |  |
| ECC-1g | the two forms ECC-Q17 keeps, an unrolled walk among members and Surface's closure, measured against the `NOT IN` list on four engines | verified 2026-12-07, built 2026-12-06, building 2026-12-06 |  |
| ECC-1h | ECC-Q18's option (d) on dotNetRDF, the closure among a scheme's members written by a generated update when a version is published, checked by its law and read by the decision | verified 2026-12-07, built 2026-12-07, building 2026-12-07 |  |
| ECC-1i | the scripts behind ECC-1e to ECC-1h and the upstream reproductions kept as spikes, and ECC-1h's proof as a benchmark | verified 2026-12-07, built 2026-12-07, building 2026-12-07 |  |
| ECC-1j | ECC-1h's benchmark run on Oxigraph and Jena as well as dotNetRDF | verified 2026-12-07, built 2026-12-07, building 2026-12-07 |  |
| ECC-1k | ECC-Q17 and ECC-Q18 put again around a graph of the links among a scheme's members, read by a path, with its measurement on three engines and the interval form's kept as a spike | verified 2026-12-09, built 2026-12-07, building 2026-12-07 |  |
| ECC-1l | the audit's two candidates outside Eligibility measured as spikes, the member read under delta membership against the length of the history, and `mork_rdf`'s lexical lookup against the size of the reference | verified 2026-12-09, built 2026-12-08, building 2026-12-08 |  |
| ECC-2 | cases generated from the three differential sweeps, committed, with a check that they regenerate unchanged | built 2026-12-09, building 2026-12-09 |  |
| ECC-3a | hand cases for admission profiles | built 2026-12-09, building 2026-12-09 | ECC-1b |
| ECC-3b | hand cases for evidence bindings and their steps | building 2026-12-09 | ECC-Q20, how an expected file states a decision for a subject bound by an evidence binding |
| ECC-3c | hand cases for readings, negation and closures | building 2026-12-09 | ECC-Q20, for the set readings and closures, L15 and L17. Negation is delivered, with its Validation Pack |
| ECC-3d | hand cases for intervals and set comparison | building 2026-12-09 | ECC-Q20, for set comparison, L18. Intervals are delivered, with their Validation Pack |
| ECC-3e | hand cases for scheme bindings resolved by time and scope | built 2026-12-09, building 2026-12-09 | ECC-1b |
| ECC-3f | hand cases for refusals | building 2026-12-09 | ECC-Q21, for the refusals under a Vocabulary law. The refusals under L1, L2, L4 and L5 are delivered, with their Validation Pack |
| ECC-4 | reasons for Undetermined from the reference evaluator, agreed by two readings | built 2026-12-09, building 2026-12-09 |  |
| ECC-5 | the corpus run through the compiled SPARQL by the .NET kit, with the Python runner's totals | planned | ECC-1b |
| ECC-6 | the index's records for the corpus and the laws it covers | planned | ECC-3a |

## Choices taken in ECC-2

The five choices ECC-2 took are ECC-Q24 to ECC-Q28 in the [sketch](../sketches/eligibility-conformance.md), section 3, each open with the option taken.

## Questions raised by ECC-3a to ECC-3f

**ECC-Q23. What a record that answers no condition is in the corpus.** The inline table of `test_profiles.py` holds a record with no question at all, Undetermined under both operations. L7 gives every decision at least one question, and ADR-A158 decision 5 has an input hold each decision node with its question.

| Option | Consequences |
|---|---|
| (a) no such case. A record answers at least one condition, and the unanswered one counts as Undetermined | every input satisfies the static constraints, as ECC-Q11 assumes. The record with no question is left to L7's shape |
| (b) a decision node with no question | an input that breaks L7 would expect a decision, against ECC-Q11 |

Taken 2026-12-09, (a), as ECC-Q11 implies. For the maintainer to confirm.

**ECC-Q24. How a case asks one condition at two resolution times.** The runner resolves a profile once, at the time and scopes the first of its questions states, and compiles the profile's conditions at that context.

| Option | Consequences |
|---|---|
| (a) a case declares the condition once for each time, each in its own profile, over the same contract | no change to the runner. A case is a little longer, and an implementation that resolves each question apart reads it the same way |
| (b) the runner resolves each question at its own context | one condition serves both times, and the runner, the plan and both readings change |

Taken 2026-12-09, (a), as case e8 already does. For the maintainer to confirm.

**ECC-Q20. How an expected file states a decision for a subject bound by an evidence binding.** A condition read through an `elg:EvidenceBinding` has no question, and its subjects have no decision node. The compiled SPARQL returns the subject as the record. The runner's SHACL reading lists as records only the nodes with `elg:forProfile`, so for a bound profile it lists none, and a bound case fails level 1 whatever it expects, seen on `ontology/eligibility/examples/evidence-binding.ttl`. The layer has no term that relates an `elg:EligibilityDecision` to a subject, L7 gives every decision at least one question, and ADR-A158 decision 5 has an input hold each decision node with its profile and question. So evidence bindings, set readings (L15), closures (L17) and set comparisons (L18) cannot be stated in the corpus today.

| Option | The layer | The corpus and its shape | The two readings and the runner | A second implementation |
|---|---|---|---|---|
| (a) a decision node for each bound subject, related to the subject by a new term of Eligibility | a property from `elg:EligibilityDecision` to the subject, and L7 restated as at least one question or one subject, a minor version | none. An input holds a decision node for each subject it expects a decision for, and the expected file states its value as for a question | each reading maps the subject it decided to the decision node through the term, and a subject of the class with no decision node needs a rule, ignored or a failure | reads the same graph a running system writes, since a system that records a decision about a bound subject needs the term anyway. ADR-A105 already has the evaluator copy the closures relied on into "the decision record" |
| (b) an expected outcome keyed by profile and subject, with no decision node | none | two or three corpus terms, for example an expected outcome with its profile, subject and value, and a shape for them. The expected file is no longer a graph of Eligibility decisions | the runner compares by profile and subject, and its SHACL reading takes its records from the plan's subject class | compares by profile and subject, and learns nothing about how a decision for a bound subject is recorded |
| (c) the expected file states `elg:decisionValue` on the subject itself | none in terms, though the value sits on a node that is no decision | none | only the runner's SHACL reading changes, to list the subject class | simplest to run, wrong as data, and it cannot hold two profiles over one subject class in one case |

Our leaning is (a), as a hypothesis, since the corpus then holds what a system records and the gap is the layer's, not the corpus's. (b) is the fallback if the layer is not to grow now. Not taken. ECC-3b, and the cases for L15, L17 and L18 in ECC-3c and ECC-3d, wait on the maintainer.

**ECC-Q21. How a case expects a refusal under a law of another layer.** The runner's coverage check fails a refusal whose `ecc:expectsRefusal` is no law of Eligibility. A binding conflict breaks `voc:V3`, and the compiler refuses it.

| Option | Consequences |
|---|---|
| (a) the coverage check accepts a law of any layer Eligibility imports, reading that layer's register as it reads Eligibility's | a few lines in the runner, and Vocabulary's laws gain cases as ECC-Q10 meant them to |
| (b) the case names the Eligibility law nearest to it | L9 speaks of a scheme that does not resolve as Undetermined, so naming it for a refusal says the wrong thing |
| (c) no such case | an implementation can pick one of two conflicting bindings and still pass |

Our leaning is (a). Not taken, since it changes the runner. The cases that wait are a binding conflict (V3), and a contract with no binding and no bound scheme, which the compiler refuses while a contract whose bindings do not apply is Undetermined, so V4 needs the maintainer's reading first.

**ECC-Q22. Whether more than one case may name L25.** `test_ecc1d_03` takes L25 out of e1 and expects exactly one failure, so it holds only while e1 is the one case naming L25.

| Option | Consequences |
|---|---|
| (a) the test proves the same thing on a law of its own, as `test_ecc1d_05` now does with its own list | further cases can rest on L25: a question with several candidates, an interval question with no candidate, a negated condition with no candidate |
| (b) the test stays, and L25 keeps one case | the three outcomes above stay out of the corpus |

Our leaning is (a). Not taken, since it changes an earlier slice's test beyond what ECC-3c needed.

**ECC-Q25. Who refuses an input that breaks a static constraint the compiler admits.** The compiler decides inputs that break L1 with two match strategies, L2 with two composition operations or one on a condition, L3 with no wildcard policy or two, and L13, and both readings record a decision for each, listed in ECC-3f's Validation Pack. The layer's shapes may report each at authoring, which this slice did not run.

| Option | Consequences |
|---|---|
| (a) the runner validates each input against the layer's shapes before compiling, and a violation of a law's shape is the refusal | a refusal at load conforms as ADR-A158 has it, each static constraint with a shape gains a case, and the runner's time grows by one validation for each case |
| (b) the compiler refuses each | every reading refuses alike with no shapes at hand, and `eligibility_ir.py` gains a check for each constraint |
| (c) no such case | an implementation may decide such an input any way and still pass |

Our leaning is (a), as a hypothesis, since a second implementation validates what it receives anyway. Not taken.

**ECC-Q26. Whether a refusal that breaks no law is a case.** The compiler refuses inputs no law of Eligibility names, by its messages a wildcard policy other than no wildcard, an unknown composition operation, a hierarchy relation that is neither `skos:broader` nor a sub-property of it, a range with no bound, a range set with no ranges or on no value space, a bound with no value, and a profile that mixes asked and bound conditions.

| Option | Consequences |
|---|---|
| (a) each is given a law, or placed under one that exists, before it is a case | the register says what is refused, and decision 8's coverage check keeps its meaning |
| (b) a case may expect a refusal with no law | the corpus records what one compiler does, and a refusal becomes conformance by accident |
| (c) no such case, and what one compiler cannot compile stays its own business | an implementation that supports more, such as another wildcard policy, still conforms |

Our leaning is (c) for what the compiler cannot yet do and (a) for what is malformed, such as a range with no bound, which is Quantification's to say. Not taken.

## History

- 2026-12-05: unit opened at the maintainer's word, on its own branch from `main`, after a handover from a project that evaluates Eligibility in .NET. ECC-0 marked building. ECC-Q7, which unit owns the work, is answered by opening this one.
- 2026-12-05: the sketch is written. Its facts were read on `main` at `e1828ad9`. Two differ from the handover. Ten reasons for Undetermined already exist as `exe:Diagnostic` individuals, though no property relates a decision to one, and the laws are `elg:Law` individuals with a register that marks the ones with a run-time meaning. The corpus runs through `check:python-root` on rdflib alone, and its vocabulary is in an example namespace, which raises ECC-Q8.
- 2026-12-05: the maintainer answered ECC-Q1 to ECC-Q6 and ECC-Q8 with the leanings, except ECC-Q2, answered (d), a case names the law or rule broken and may add the `exe:Diagnostic` the refusal gives. The decision record of ECC-1a promotes the answers.
- 2026-12-05: the first slice after the sketch split by the slice sizing rule, since it touched the substrate, MORK, the corpus and two runners. ECC-1a holds the decision record and the layer terms, ECC-1b the corpus format and the runner. Briefing ECC-1a raised ECC-Q9 and ECC-Q10.
- 2026-12-05: ECC-0 built, its questions answered but ECC-Q9 and ECC-Q10. ECC-1b marked building.
- 2026-12-05: ECC-1b built. The manifest's terms are declared under `test/conformance/` and checked by a shape, the runner compares decisions and reasons apart, and no input holds a decision value. Case e3 names L9, L10 and L11. Its Validation Pack records the checks run.
- 2026-12-05: the maintainer answered ECC-Q9 (b), the reasons replace MORK's diagnostics, and ECC-Q10 with a new option (d), a law class in Foundation with each layer's laws as individuals, which became ECC-1c. Asked that every case name its laws the same way, which raised ECC-Q11. The corpus moved into its own task, `check:conformance-corpus`, part of `check`, about seven seconds.
- 2026-12-05: the maintainer answered ECC-Q11 (a). A case names the semantic laws its outcomes rest on, and only a refusal case names a static constraint. The laws the register lacks for e1, e2 and e4 are ECC-1d.
- 2026-12-05: ECC-1c marked building.
- 2026-12-05: ADR-A158 drafted, Proposed, with the unit's eight decisions. ECC-1c built. Quantification's, Eligibility's and Surface's laws are typed `fnd:Law`, the layers' copies are deprecated, and Quantification's discharge subclasses and `srf:LawDischarge` stay as subclasses of `fnd:LawDischarge`. `check:ontology-catalog`'s one failure, `test_rc3_t16`, was on `main` since `e2083c86`, and the test now counts the 14 exceptions.
- 2026-12-05: at the maintainer's word, the eleven files `check:portability` reported on `main` name `utf-8` for every text read, write and subprocess call (STD-322), 18 lines with no other change, so the full check fails only on the versions that move at the merge.
- 2026-12-06: ECC-1a and ECC-1e marked building at the maintainer's word. ECC-1e takes a second handover from the project that evaluates Eligibility in .NET, which names four places where the plan module, the reference evaluator and the compiled SPARQL disagree, a hierarchy link through a non-member, exclusions only with no contract, the order of reasons, and how far a cycle's refusal reaches, and asks whether a law covers removing a fact.
- 2026-12-06: the handover's five points verified on this branch with a graph through every source. All four disagreements hold, the first where the scheme has a hierarchy among members elsewhere, the narrowed removal law is false as proposed and true with the link on no route to an exclusion, and the reference evaluator cannot say a scheme is unresolved and has no cycle check. Raised as ECC-Q12 to ECC-Q16. ECC-1a built. The reasons are Eligibility's, MORK's nine are deprecated, the compilers emit the Eligibility reasons, the resolution time and scopes are Vocabulary's, and Vocabulary states laws V1 to V6.
- 2026-12-06: ECC-Q12 to ECC-Q16 answered, (d) with exceptions in both directions as `NOT IN` lists, (a), (a), (b) and (a), recorded as ADR-A158 decisions 9 to 13. Three answers of the vyvid-migration sketch, unpromoted for 30 days, now name the entries that hold their rules, VM-Q1 and VM-Q4 ADR-A152 and VM-Q3 PRI-79.
- 2026-12-06: ECC-1d marked building. ECC-1c, which it waited on, is built.
- 2026-12-06: ECC-1b and ECC-1c moved to built 2026-12-05 on the board, which their commits had left at building.
- 2026-12-06: ECC-1e built. Option (d) of ECC-Q12 measured on rdflib, Oxigraph, Jena and dotNetRDF, right on every candidate, the plain walk wrong wherever a link runs through a non-member, and no engine wrong on a cycle through one. The plan lists the exceptions of both walks and warns above 100. The plan refuses a cycle only for hierarchical match. The reference evaluator refuses exclusions only with no contract (L19) and a cyclic hierarchical scheme. L19 to L21, the order of reasons and cases e5 to e10 added. TD-275 records the set comparison's walk.
- 2026-12-06: ECC-1d built. L22 to L25 state match by equality, interval containment, composition and an absent candidate. e1, e2 and e4 name their laws, and the corpus check fails a semantic law with no case unless a planned slice is named for it, L15 to L17 for ECC-3c and L18 for ECC-3d.
- 2026-12-06: ECC-1d and ECC-1e committed. ECC-1f marked building at the maintainer's word, a short measurement of exception lists near 100 KB of query text on rdflib, Oxigraph, Jena and dotNetRDF, and a read of how the store SPI sends a query, whose findings may steer the SPI's design.
- 2026-12-06: ECC-1f built. The peril vocabularies give no exceptions as shipped. With IRIs of their length, 1,238 to 6,266 exceptions made queries of 114 to 571 KB, which every engine parsed and decided right, Oxigraph and Jena slowing past about 1,200 as rdflib does. Fuseki 6.2 refused the 571 KB query by GET and answered it by POST. The SPI has no query operation yet, so PDD-27 records how it sends one and whether the plan bounds a query's size.
- 2026-12-06: ECC-1f committed. The maintainer decided that the plan switches form above 100 exceptions rather than warning, recorded in PDD-27, and ECC-Q17 puts the forms. MEC-121 records the walk kept among members, and the triple-stores domain gains TSD-141 and TSD-142, so the index answers a question about restricting a path to a set's members.
- 2026-12-06: the maintainer ruled out (b) of ECC-Q17 and asked that (a) and (c) both be measured, which is ECC-1g. Surface's index contracts already derive a closure over `skos:broader` within a population and recompute it when the scheme's membership changes.
- 2026-12-06: ECC-1g marked building at the maintainer's word.
- 2026-12-06: ECC-1g built. The closure among members was right on every engine, and its time did not move with the exceptions, faster than the list on rdflib and Jena from about 1,200. The unrolled walk was slower than the closure where it was right, did not answer on dotNetRDF, and was wrong on rdflib, which drops an `OPTIONAL` match of a sub-select filtered on an outer variable (TSD-143). ECC-Q18 asks where the closure lives, and TD-276 records that Surface's rule form of a closure ignores its scope.
- 2026-12-06: at the maintainer's word, the engine faults behind ECC-1g's failed runs are reported. rdflib drops an `OPTIONAL` match of a sub-select filtered on an outer variable (TSD-143) and orders a basic graph pattern by the bindings it starts with, so tests on a chain's nodes run as a cross product (TSD-144). dotNetRDF orders a `UNION`'s right branch without joins (TSD-145). The rdflib patches were tested on 7.6.0, and the dotNetRDF one was read from the source and not built.
- 2026-12-07: the maintainer leans to ECC-Q18's option (d) and asked for proof that its derived relation and write path work on dotNetRDF, which is ECC-1h. ECC-1h marked building.
- 2026-12-07: ECC-1h built. On dotNetRDF 3.5.2 a generated update in Core SPARQL 1.1, a step among members repeated until it adds nothing, wrote the closure equal to the walk among members on every scheme, 63,413 triples in eight rounds and about 9 s for 9,000 members, its four laws held and each caught its own break, decisions read from it were right in about 0.5 s, and a second version left the first unchanged. The step needs `MINUS`, since dotNetRDF takes quadratic time for the same exclusion written `FILTER NOT EXISTS` (TSD-146). One `MOVE` from a staging graph publishes the closure whole.
- 2026-12-07: ECC-1h committed and the branch pushed. The maintainer asked that the measuring scripts and the upstream reproductions be kept in the repository as spikes, and ECC-1h's proof as a benchmark, which is ECC-1i. ECC-1i marked building.
- 2026-12-07: ECC-1i built. The scripts behind ECC-1e to ECC-1h are in `spikes/eligibility-walk-forms/`, the reproductions and patches behind TSD-143 to TSD-146 in `spikes/upstream-engine-faults/`, and ECC-1h's proof runs on demand as `mise run check:eligibility-closure-among-members`, which passed in 106 s.
- 2026-12-07: ECC-1j marked building at the maintainer's word, the closure benchmark on Oxigraph and Jena as well as dotNetRDF, with rdflib left out.
- 2026-12-07: ECC-1j built. The closure benchmark runs on dotNetRDF, Oxigraph and Jena ARQ and every scheme is right on each, in 349 s. Publishing the 9,000-member tree took about 0.4 s on Oxigraph, 10 s on dotNetRDF and 27 s on Jena. BL-32 holds a monthly run of the benchmarks on each engine's latest release.
- 2026-12-07: the maintainer approved ECC-1d to ECC-1j as they are, so they are verified.
- 2026-12-07: the maintainer asked whether any form gives the walk among members without the closure's triples, about seven for each member of the measured tree. A graph holding only the links among members, read by a path, was right on Oxigraph, Jena and dotNetRDF at one triple a link, and the maintainer asked that ECC-Q17 and ECC-Q18 be put again around it. ECC-1k marked building.
- 2026-12-07: ECC-1k built. The links graph equalled the links among members in all 84 runs, 8,999 triples for the tree against the closure's 63,413, written by one update. A path ending at a variable tested by `IN` decided every member rightly on Oxigraph, Jena and dotNetRDF. `skos:broader*` to a constant is wrong on Oxigraph for a member with no link (TSD-08), and one step then any number takes 13 times as long on Jena, recorded as TSD-148. dotNetRDF refuses a `;` inside an `EXISTS` in a function's argument, TSD-147. ECC-Q17 gains (e) and (f), ECC-Q18 is put again, and ECC-Q19 asks from how many exceptions the graph is read. rdflib was not run.
- 2026-12-07: at the maintainer's word, every query LATTICE writes or generates was read for the same kind of gain. Three candidates are worth a measured spike, the set comparison's walk, which is TD-275, the member read under `dal:DeltaMembership`, and the lexical lookups of `mork_rdf`. None is built or measured at scale, and they are put to the maintainer in chat.
- 2026-12-08: the maintainer took the leanings of ECC-Q17, ECC-Q18 and ECC-Q19, and asked that the audit's two candidates outside Eligibility be measured, which is ECC-1l. ECC-1l marked building.
- 2026-12-08: ECC-1l built. The generated `members` read grows with the whole history, 6.8 s at 3,199 versions on Oxigraph, and rdflib cannot evaluate it past about 990 (TSD-149), where a read over a nearest checkpoint and a position on each version stays at 2 ms with no fork. `mork_rdf`'s text lookups grow with the square of N, 11 to 16 s at 8,000 on Oxigraph, where a join on a derived key gave the same rows in 2.5 s. TD-277 and TD-278 hold them for their units. rdflib does not give a filter inside a `GRAPH` block inside `NOT EXISTS` its outer variables (TSD-150).
- 2026-12-09: the two reads ECC-1l measured were briefed on branches cut from this one and merged back, at the maintainer's word, since this branch reaches `main` first. TD-277 is FMH-2.13 of `formal-methods-track-h`, briefed in the [members read sketch](../sketches/persistence-members-read.md) with FMH-Q1 to FMH-Q8 open, and it raised TD-280. TD-278 has no home unit, so it is the sketch [mork-lookup-keys](../sketches/mork-lookup-keys.md) with MLK-Q1 to MLK-Q6 open, a placeholder prefix until MLK-Q1 names the unit. Neither changed a tool.
- 2026-12-09: ECC-1k and ECC-1l verified at the maintainer's word, neither holding a decision beyond ECC-Q17 to ECC-Q19, which the maintainer answered. The maintainer asked that the compiler generate only the path spelling ECC-1k found right on every engine, which the slice that builds the links graph holds by test. MLK-Q1 is answered (d), a new unit, and MLK-Q2 with the leaning.
- 2026-12-09: ECC-4 marked building at the maintainer's word. ECC-1a, which it waited on, is built.
- 2026-12-09: ECC-4 built. The reference evaluator gives the one reason of an Undetermined decision, in the layer's order, for a single candidate, a reading, a set comparison and a profile, and `decide_condition` can be told a scheme is unresolved, which mends ECC-1e's row 3b. The runner reads each case's concept conditions from the case's own statements for the reference evaluator and compares its reason at level 2 beside the compiled SPARQL's. The two readings agree on all twelve Undetermined decisions of e1 to e10b, so e1, e3 and e4 now state theirs. Four points the order does not settle are ECC-Q20 to ECC-Q23 in the sketch, each open, with (a) taken in each. A profile gives the first reason of the order among its Undetermined conditions, where the compiled SPARQL gave another on two profiles run through both (ECC-Q20). A condition no question answers gives `elg:MissingCandidate` (ECC-Q21). A set reading gives the first of the order among its values' reasons (ECC-Q22). No reading decides over an unresolved scheme (ECC-Q23). The cycle check and L19's refusal were ECC-1e's, so this slice adds none. Two probes, each restored. With the scheme tested after the candidates, three reason tests failed and the runner failed on e8 by the reference evaluator alone. With the order reversed, four reason tests failed.
- 2026-12-09: ECC-2 marked building at the maintainer's word, the cases generated from the three differential sweeps.
- 2026-12-09: ECC-2 built. `tools/conformance_cases.py` turns the 28, 27 and 48 inputs of the three differential sweeps into 103 cases and 460 decisions at level 1, none left out, since the plan module's table, the reference evaluator, the compiled SPARQL on rdflib and on Oxigraph and the compiled SHACL agreed on every decision. `mise run check:conformance-corpus` fails where a committed case differs from the generated one, and takes about 77 s where it took seven, after the SHACL reading was made to parse each query once. L16, L17 and L18 have cases, and L15 still awaits ECC-3c. ECC2-Q1 to ECC2-Q5 record the choices taken, above all that a bound subject's decision names it with `elg:aboutSubject`, which Eligibility does not declare yet.
- 2026-12-09: the unit branch with ECC-4 merged into ECC-2's branch. The runner compares level 2 on three readings over every case, the 103 generated cases state no reason, and they regenerate to the same bytes. ECC2-Q1 to ECC2-Q5 moved to the sketch as ECC-Q24 to ECC-Q28.
- 2026-12-09: ECC-3a to ECC-3f marked building, the hand cases picked up together on a branch cut from this one, one slice a family.
- 2026-12-09: ECC-3a built. Four cases and 29 decisions state L24 as data, the table of two conditions under all required and under any sufficient, a profile over a condition whose scheme does not resolve, and a profile over an interval and a concept condition. Both readings hold every decision. Probe: `decision-pa-r4` changed from Denied to Undetermined failed level 1 on both readings, restored. The runner cannot read a decision for a subject bound by an evidence binding, which stops ECC-3b and the set readings, closures and set comparisons, and ECC-Q23 and ECC-Q24 record two choices taken.
- 2026-12-09: ECC-3b stopped before any case, its row left at building. Every case of the family reads a subject through an evidence binding, and the runner has no decision to compare for one, ECC-Q20. The same question stops the cases for L15, L17 and L18. ECC-Q21 and ECC-Q22 record two smaller limits of the runner, a refusal under a Vocabulary law and a second case naming L25.
- 2026-12-09: ECC-3c delivered for negation, and its row stays at building. Three cases and 11 decisions state L16 as data, a negated set membership condition, a negated hierarchical condition with an exclusion, whose two Undetermined outcomes stay Undetermined, and a negated condition inside a profile. L16 left the runner's list of awaited laws, and `test_ecc1d_05` now proves the list on a list of its own, recorded under non-weakening in the Validation Pack. Probes: an input with its negation taken out failed level 1 on both readings, and L16 put back into the list failed the coverage check, both restored. Set readings and closures have no case, since both are stated on an evidence binding (ECC-Q20), so L15 and L17 stay awaited.
- 2026-12-09: ECC-3d delivered for intervals, and its row stays at building. Six cases and 30 decisions state L23 as data, closed and open bounds, a range with one bound, a range set of two ranges, a candidate that is a range, and a limit stated in two units. Probe: an open lower bound closed in one input failed level 1 on both readings, restored. Four inputs are kept out and listed in the Validation Pack, where both readings agree and the law may mean otherwise: an open candidate range against the same open required range is Denied, a candidate on another value space is Permitted, a candidate range with one end is Undetermined, and a candidate set of two ranges is Denied. Set comparison has no case, since it reads a subject through two bindings (ECC-Q20), so L18 stays awaited.
- 2026-12-09: ECC-3e built. Five cases and 28 decisions state the resolution of a scheme contract as data, a handover between two editions at an instant, a binding with no end, precedence of the binding naming more scopes, the bound scheme as fallback, and exclusions only where no binding applies. Each names a Vocabulary law beside the Eligibility law, V1, V2 or V4. Probe: a resolution time moved before the handover failed level 1 on both readings, restored. Not covered: the conflict of V3 and a contract with nothing to resolve to, both refusals (ECC-Q21), and V6, which no reading reads.
- 2026-12-09: ECC-3f delivered for the refusals under a law of Eligibility, and its row stays at building. Four cases, a condition with no match strategy (L1), a profile with no composition operation (L2), an interval condition with no required range set (L4) and a condition matching by interval overlap (L5). Probe: a match strategy added to the first failed the runner, since the case compiled and ran, restored. Eight inputs that break L1, L2, L3 or L13 are decided by the compiler and both readings, listed in the Validation Pack and raised as ECC-Q25. ECC-Q26 asks whether a refusal that breaks no law is a case. The refusals under a Vocabulary law wait on ECC-Q21.
- 2026-12-09: ECC-4 merged back. The unit `mork-lookup-keys` was opened for TD-278 at the maintainer's word and its first slice MLK-1 merged back, with the cause of the cost read from Oxigraph's source at the maintainer's request. A `BIND` of an expression types its variable as possibly unbound, which drops it from a join's keys, and `COALESCE` with a bound fallback restores it, so every lookup's three queries take about 0.1 s at 8,000 by 8,000 with no key.
