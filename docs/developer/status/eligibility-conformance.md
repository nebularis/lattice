<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# An Eligibility conformance corpus another implementation runs as data - Status

**Unit ID:** `eligibility-conformance`
**Status:** built 2026-12-09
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
| ECC-1k | ECC-Q17 and ECC-Q18 put again around a graph of the links among a scheme's members, read by a path, with its measurement on three engines and the interval form's kept as a spike | built 2026-12-07, building 2026-12-07 |  |
| ECC-1l | the audit's two candidates outside Eligibility measured as spikes, the member read under delta membership against the length of the history, and `mork_rdf`'s lexical lookup against the size of the reference | built 2026-12-08, building 2026-12-08 |  |
| ECC-2 | cases generated from the three differential sweeps, committed, with a check that they regenerate unchanged | built 2026-12-09, building 2026-12-09 |  |
| ECC-3a | hand cases for admission profiles | planned | ECC-1b |
| ECC-3b | hand cases for evidence bindings and their steps | planned | ECC-1b |
| ECC-3c | hand cases for readings, negation and closures | planned | ECC-1b |
| ECC-3d | hand cases for intervals and set comparison | planned | ECC-1b |
| ECC-3e | hand cases for scheme bindings resolved by time and scope | planned | ECC-1b |
| ECC-3f | hand cases for refusals | planned | ECC-1b |
| ECC-4 | reasons for Undetermined from the reference evaluator, agreed by two readings | planned | ECC-1a |
| ECC-5 | the corpus run through the compiled SPARQL by the .NET kit, with the Python runner's totals | planned | ECC-1b |
| ECC-6 | the index's records for the corpus and the laws it covers | planned | ECC-3a |

## Choices taken in ECC-2

The sketch's answers and ADR-A158 did not settle these. Each was taken as the answers imply so the slice could be built, and each waits on the maintainer. The cases are generated, so another answer is a change to `tools/conformance_cases.py` and one run of `mise run build:conformance-cases`.

**ECC2-Q1. Where the generated cases live and how the manifest lists them.** ECC-Q6 makes the manifest the corpus's only index, and its format has no way for one manifest to include another.

| Option | Consequences |
|---|---|
| (a) the same two folders, each file named `eligibility-g<sweep>-...`, and one block at the end of `manifest.ttl` between two comments, written by the generator | no change to the format and no new kind of directory. The manifest grows by 724 lines, and a hand case may not take a name that starts `eligibility-g` |
| (b) a `generated/` folder under `cases/` and `expected/` | the hand cases stay easy to list, and a new kind of directory needs a decision record |
| (c) a second manifest that the first includes | the hand manifest stays short, and the format gains an include every consumer must follow, which changes ADR-A158 decision 4's contract |

Taken 2026-12-09, (a).

**ECC2-Q2. How a case states the expected decision of a bound subject.** A set comparison reads its values through two evidence bindings, so the compiled readings decide each instance of the subject class and key their rows by the subject, with no question and no decision node. ADR-A158 decision 5 has an input hold decision nodes, each with its profile and question. ADR-A91 decision 3 has questions and decisions produced through a binding name their subject with `elg:aboutSubject`, and its implementation notes say the term has no producer and is not declared.

| Option | Consequences |
|---|---|
| (a) the input holds a question and a decision node for each subject, each naming it with `elg:aboutSubject`, and the runner keys a bound reading by the decision node that names the subject | the expected file reads as it does for a question, and ADR-A91's own term is used. 48 cases and the runner use a term Eligibility does not declare, so no shape checks it until the layer declares it |
| (b) the expected file states `elg:decisionValue` on the subject | nothing new, and a subject is then typed a decision by the property's domain |
| (c) a property of the corpus vocabulary | declared and checked now, and a second name for what ADR-A91 already names |
| (d) the set comparison sweep waits until the layer declares the term | 55 cases now, and L16 to L18 keep waiting for cases |

Taken 2026-12-09, (a). Declaring `elg:aboutSubject` is a change to Eligibility that no slice holds yet, and this slice edits no ontology. No debt row was added for it, since three other branches of this unit add register rows now and the numbers would collide.

**ECC2-Q3. Whether a generated case keeps the sweep's IRIs.** The 28 concept matching inputs all name their condition `ex:gen-condition`, with a different meaning in each.

| Option | Consequences |
|---|---|
| (a) each case's nodes move into a namespace of its own, `https://example.org/lattice/test/conformance/<name>/` | two cases loaded into one graph share no node, as the hand cases already ensure by their names. Every compiled query text differs between cases |
| (b) the sweep's IRIs as they are | a consumer that loads the corpus into one graph gets 28 conditions merged into one |

Taken 2026-12-09, (a).

**ECC2-Q4. Which laws a set comparison case names.** L18's text cites L15 for its readings, L16 for disjoint and L17 for the closures.

| Option | Consequences |
|---|---|
| (a) L18, and a cited law only where the input states that law's own subject, L16 for a negated condition and L17 for a closure a binding names, and L9 under hierarchical match | L15 keeps awaiting ECC-3c, since no comparison holds a binding with a value reading. L16, L17 and L18 leave `AWAITING_CASES` |
| (b) every law L18 cites, on every case | L15 leaves `AWAITING_CASES` with no case that states a value reading, so the coverage check stops asking for one |

Taken 2026-12-09, (a).

**ECC2-Q5. What the regeneration check runs.** Generating with every reading takes 37 s, most of it rdflib parsing each case's queries, and the runner runs the same compiled readings over the same cases in the same task.

| Option | Consequences |
|---|---|
| (a) the check generates from the sweeps, the plan module and the reference evaluator and compares bytes, and the runner compares the compiled readings with the same expected files | under a second. A compiled reading that comes to disagree fails the runner, not the regeneration check, and `mise run build:conformance-cases` then drops the case and lists it |
| (b) the check runs every reading again | one check says everything, at 37 s more a run |

Taken 2026-12-09, (a).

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
- 2026-12-09: ECC-2 marked building at the maintainer's word, the cases generated from the three differential sweeps.
- 2026-12-09: ECC-2 built. `tools/conformance_cases.py` turns the 28, 27 and 48 inputs of the three differential sweeps into 103 cases and 460 decisions at level 1, none left out, since the plan module's table, the reference evaluator, the compiled SPARQL on rdflib and on Oxigraph and the compiled SHACL agreed on every decision. `mise run check:conformance-corpus` fails where a committed case differs from the generated one, and takes about 77 s where it took seven, after the SHACL reading was made to parse each query once. L16, L17 and L18 have cases, and L15 still awaits ECC-3c. ECC2-Q1 to ECC2-Q5 record the choices taken, above all that a bound subject's decision names it with `elg:aboutSubject`, which Eligibility does not declare yet.
