<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-M2a, MORK's template library, with `mork_rdf`

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-M2a, built on 2026-12-01 in autonomous mode, from [section 10.2 of the sketch](../sketches/studio-visual-authoring.md) and the answers to SVA-Q73 to SVA-Q78, each as leaned.

## Invariant

A scheme that instantiates from a template library compiles to the queries of the same scheme with the template copied in. A scheme reads a template only from itself and from the libraries it names with `mork:readsLibrary`, and a library reads only the libraries it names, so what a scheme compiles to never depends on what else the compiler was given. A library's members are never compiled on their own. A template's paths mean what its library's prefixes say, whoever instantiates it. Which version of a library is read is not MORK's to decide.

## What changed

- **The examples**, written first, in `ontology/mork/examples/Library`. `common-library.ttl` holds a label template and a code list lookup, `catalogue-library.ttl` a library that reads it, with a template that instantiates one of the first's, a template with children and a path in the library's own prefix `cat`, `shop-scheme.ttl` the scheme that names the second library, `shop-scheme-copied.ttl` the same scheme with every template copied in, and `shop-source.ttl`, `shop-reference.ttl` and `shop-expected.ttl` the data and the graph both write. The scheme declares the prefix `src` and not `cat`.
- **The terms**, in `ontology/mork/README.md` section 6, which generates `spec/Mork.ttl`. `mork:MappingLibrary` and `mork:readsLibrary`.
- **The README's sections 5.5, 5.14, 7.2, 8 and 12**, with a library, its example and a release note.
- **The shapes**, `mork:LibraryMemberShape`, `mork:LibraryTemplateReadShape`, `mork:LibraryReadingAcyclicityShape` and `mork:LibraryTemplateAnnotationShape` (a warning), in the README's section 7 and `shapes/constraints.ttl`.
- **`mork_rdf`**, `read.py` (resolution, prefixes, the merge in dependency order), `compile.py` (the `libraries` input and the prefixes a path is read with) and `layer.py` (a warning is a finding), with section 8.1 of its README.
- **The decisions**, [ADR-A156](../../architecture/decisions/ADR-A156-mork-template-libraries.md) and an addendum to ADR-A23, both Proposed, and the catalogue row.
- **The version**, MORK 0.21.1 to 0.22.0 and its shapes 0.21.0 to 0.22.0, by `mise run version:bump -- --layer-target mork --increment minor --with-shapes`.
- **Tests.** 18 in `tools/mork/src/test_template_libraries.py` for the shapes and 26 in `tools/mork_rdf/tests/test_library.py` for the compiler.

## The terms

| Term | Definition |
|---|---|
| `mork:MappingLibrary` | A mapping scheme whose mappings are templates for other schemes to instantiate, so a compiler never compiles its members on their own. A scheme names each library it reads with `mork:readsLibrary`, and may name a template of a library it names with `mork:templateMapping`. Which version of a library is read is decided outside MORK, by whoever gives the compiler its input. A subclass of `mork:MappingScheme` |
| `mork:readsLibrary` | Names a library of templates that a mapping scheme reads, by the library's IRI, so that a mapping of the scheme may name a template of that library with `mork:templateMapping`. A library may read other libraries in the same way. Which version of a library is read is decided outside MORK, by whoever gives the compiler its input. Domain `mork:MappingScheme`, range `mork:MappingLibrary` |

## Choices the brief did not settle

1. **The property is `mork:readsLibrary`.** The terms of MORK that relate one thing to what it reads are verbs (`mork:readsOutputOf`, `mork:compiledFrom`), and `exists` and `find --kind term` found no term for it. `imports` and `uses` were left out, since `owl:imports` names a document and a scheme does not use a library the way a mapping uses a template.
2. **What a non-template is.** The brief does not say what a library mapping that is no template is, and a template is otherwise only a mapping another names. The shape reads a mapping of a library that also belongs to a scheme that is not a library, since the compiler would compile it there and a library's members are not compiled on their own. The alternative is to refuse a library mapping that iterates a source with `mork:mappingFor`, which would stop a library of templates for one published source.
3. **A domain and a range for `mork:readsLibrary`.** The brief says to give them as MORK's other terms do, so a scheme is the domain and a library the range. The range entails that what a scheme names is a library, so a shape cannot tell a named scheme that is no library from one that is. The compiler reads the declared type and refuses a named scheme that is not typed (`LibraryNotGiven`).
4. **The shapes target the libraries and report the member as the value**, as the query rules say for a check that would otherwise run once for each mapping (R5). A library of a thousand templates is one focus node, and the message names the member.
5. **`mork:LibraryTemplateReadShape` ignores a template that is no mapping of any scheme in the input.** The properties `mork:identityTemplateMapping` and `mork:templateClassMapping` are sub-properties of `mork:templateMapping`, which the compiler's validation entails, and their objects are an expression and a class. The compiler's own finding says a template the input does not hold.
6. **All members of a library carry the annotations, children included.** Every mapping of a library is a template under the class, so the warning does not distinguish a root from a child, and the examples annotate each row of a table.
7. **The cycle shape.** `mork:PrecedenceAcyclicityShape` already reads `mork:templateMapping` between schemes, so a cycle of templates across two libraries needed no change, and a test holds that. A new shape refuses a cycle in `mork:readsLibrary` itself, since that relation joins schemes and no mapping.
8. **Reading is not transitive.** A scheme reads the libraries it names and no library those read, as SVA-Q74 says, so a scheme that names a template of the second library is refused even where the first library reads it.
9. **The compiler's input.** `compile_scheme` takes `libraries`, an iterable of graphs, beside the mapping graph, and the libraries may already be in the mapping graph. The mapping digest is the digest of the union of every graph given, so it changes when a library given and not read changes. A library given and not named is never read.
10. **The findings.** `TemplateNotRead` (error) refuses the mapping that names a template of a library the scheme does not read, or whose own template is refused. `LibraryNotGiven` (error) says a named library is not in the input as a `mork:MappingLibrary`. `LibraryNotCompiled` (information) says a library compiled alone writes no query, which is information so no mode fails on it.
11. **Only what an instantiation reaches is read.** A library's template that nothing in the scheme instantiates, and its children, are not read, so they write nothing and add nothing to the confidence list, which keeps the copy comparison exact.
12. **A library's texts are kept with every IRI in full**, which is how a scheme that takes a template in needs none of the library's prefixes. A path, a name template and a concept name are written so at reading. A reference inside an identity or a value expression and a concept's `mork:path` are read at compilation with the library's prefixes, from a table of the nodes each library reaches. A concept name with a prefix the library does not declare and the scheme does is read as the scheme's, which is a case left.
13. **The merge runs in dependency order.** It ran in the order the IRIs sort in, so a template that instantiates another was merged whole only where it sorted after it. A library of templates that instantiate each other made that visible, and the order is now the template's first. A test renames a template so it sorts the other way. A scheme that nests templates in the other order gains the merge it was missing.
14. **Guarded siblings are grouped by the path as written with every IRI in full**, where they were grouped by its text, so two spellings of one path group together.
15. **`layer.validate` reports a warning.** A graph that only warns conforms in pySHACL's terms, and the function returned no finding for it, so a warning a shape raised never reached a finding. It now reports a warning of a graph that conforms. No shape of MORK warned before, so no existing result changes.
16. **MCN has no code for the two terms yet.** The coverage test of the codebook demands a code or a listing in section 8.5 of the notation's specification. A library is written and read in MCN by SVA-M2b, so the two terms are listed there with that reason, until M2b gives them codes.
17. **No row is added to the README's decisions table of `mork_rdf`**, since its rows are identifiers of their own, and the decision is ADR-A156.
18. **The version was moved as the brief says, and not at the merge**, which the skill for ontology authoring says is the usual order. The number clashes with a tag that exists on `main`, which the next section says.

## The version moved

`mise run version:bump -- --layer-target mork --increment minor --with-shapes` printed the following, which was read whole.

```
rewrote ontology/mork/README.md (2)
rewrote ontology/mork/spec/Executable.ttl (1)
rewrote ontology/mork/spec/Mork.ttl (1)
mork: 2 spec document(s) 0.21.1 -> 0.22.0
ontology/mork/README.md: the Unreleased notes are now 0.22.0's
tag each document that moved as <name>-v0.22.0 once merged, as `mise run build:ontology-releases` lists
mork: shapes 0.21.0 -> 0.22.0
extracting ontology/mork/README.md
wrote ontology/mork/shapes/constraints.ttl (612 lines)
wrote ontology/mork/spec/Executable.ttl (233 lines)
wrote ontology/mork/spec/Mork.ttl (2881 lines)
1 catalog file(s) written
docs/architecture/ontology-releases.md: 3 release row(s) added
```

It asked for the tag `mork-shapes-v0.22.0` and named no other. The tags `mork-v0.22.0` and `executable-v0.22.0` already exist, on the commit that released 0.22.0 on `main`, with a Mork of that number that is not this branch's, which is why the tool did not ask for them. The release register gained rows for all three. Before this branch merges, `main` is merged into it and the version is moved again from the number `main` has, which makes it 0.23.0 for the specification and the shapes. `build:mtp` rewrote `ontology/mork/mtp/data/pins.lock.json`, which the maintainer commits with the rest.

## Acceptance

A scheme that instantiates from a library, which reads a second library, compiles to 9 queries, the same as the same scheme with the templates copied in, with the same findings and confidence, and both write the graph of `shop-expected.ttl` over the source, with one finding, the genre code `GOT` of the third book that the code list does not hold. The ebook's medium is the scheme's own row, which stands in for the library's through `mork:templateBinding`. The expected graph was written by hand before either scheme was compiled.

## Results

Each result below is from the full output.

- `mise run check:mork-rdf` passed, 360 tests, 334 before and 26 added.
- `mise run check:mork` passed, 482 tests, 18 of them added. Its first run failed 2 tests of the notation's codebook, which choice 16 settles.
- `mise run check:mork-compilers` passed, 195 tests and 39 subtests. `mise run check:mork-transforms` passed, 6.
- `mise run check:owl-profile` passed, 5. `mise run check:import-guard`, `check:catalogue` and `check:licences` passed, the last with 4 tests. `mise run check:mtp` passed, after `build:mtp`.
- `mise run check:ontology-versioning -- --base-ref main` lists no file of MORK. It reports Persistence and Surface as unbumped, which this change did not touch, and prints the tag above.
- `mise exec -- python tools/literate_extract.py ontology/mork/README.md --layer mork --root . --check` reports 3 artefacts consistent.
- `mise run check:identifiers` passed, 2418 identifiers in 1013 files, 0 unresolved. `mise run check:published-decisions` passed, 6 tests. `mise run check:agent-guidance` passed, 11, `check:site-sections` 6, `check:vocabulary` 17 and `check:testing-requires` 3, and `check:python-root` passed its conformance of 3 Surface parity cases and 4 Eligibility cases.
- The writing rules found 0 failures and 0 warnings in each markdown file this change wrote or edited, except the decisions' catalogue, where the new row is not flagged and 1 failure and 14 warnings on older lines are.
- `mise run check:ontology-catalog` ran 1319 tests, 1317 passed and 2 failed, `test_rc3_t1` and `test_rc3_t5` of `tools/test_lattice_repo_catalogue.py`. Both count the roots of the catalogue and miss `LICENSES/`, which ADR-A155 added, so neither is this change's.
- `mise run check:knowledge` failed 3 tests of 30. Two fail on the tree this change started from, which a stash of the whole change showed, the governed quantum and the notes the build reports. The third counts the decisions that git tracks, and ADR-A156 is not tracked until it is committed.
- `check:tutorial-snippets` reports a drift in the classification excerpt, `check:portability` 11 files of tools this change did not touch and `topology:links` 5 broken links of the tutorial, none of them in a file of this change.
- Three probes broke the implementation and each test group failed, then the file was put back. Reading a library's paths with the scheme's prefixes failed 8 tests of the compiler's. Resolving a template from any library given failed 4. A shape's pattern changed to name no property failed 3 of the shapes'.

## Placement

T0

## What was not run

`mise run check:full-sweep` and `mise run check`, which run the checks above and the rest, `mise run check:mork-compilers-conformance`, which runs the compilers' tests on rdflib, and the browser suites, which this change does not reach. The studio stack was not started.

## The reviewer's re-run

The reviewer ran the checks again on 2026-12-01, with nothing else running: `check:mork-rdf` 360 passed, `check:mork` 482, `check:mork-compilers` 195 with 39 subtests, `check:mork-transforms` 6, `check:owl-profile` 5, `check:mtp` passed, `check:workers` 387, and `check:config-studio` exited 0 with 588 Python tests and the app's 816, since `mork_rdf` also compiles the studio's projections. `check:ontology-catalog` failed 2 tests, which pinned the repository's roots before ADR-A155 added `LICENSES/`, a defect of SVA-D1's change and not of this slice. The reviewer updated the two pins, and the check then passed 1319. ADR-A155 had no row in the decisions catalogue, which the reviewer added. `check:portability` reported 11 files, of which 4 had changed on this branch (`tools/config_studio_stack.py`, `tools/test_config_studio_stage.py`, `tools/test_secret_read_guard.py` and the studio harness's `tab.py`), each a subprocess call without an encoding. The reviewer named `encoding="utf-8"` in each, and the 7 left are files this branch has not changed. `check:ontology-versioning -- --base-ref main` names Surface and Persistence as changed on this branch without a bump, from the unit's earlier slices, which is left for the merge. MORK's 0.22.0 is a number `main` has already released with other content, which waits on the maintainer.

## MORK's version, as the maintainer decided

The maintainer chose on 2026-12-01 that the bump waits for the merge. MORK's documents are back at 0.21.1, its shapes at 0.21.0, and its release notes lead with **Unreleased**, and the release register, the XML catalog and the teaching pack's pins are as they were before the bump. When `main` is merged in, MORK, Surface and Persistence each move from `main`'s number by `mise run version:bump -- --layer-target <module>`, and no tag is made for 0.22.0. `check:mork` 482, `check:mtp`, `check:ontology-catalog` 1319 and `check:owl-profile` 5 passed after the revert, and the literate extraction check found MORK's files consistent.
