<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-M2b, a template's children through their instantiation, and libraries in every backend and in MCN

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-M2b, built on 2026-12-01 and 2026-12-02 in autonomous mode, from [section 12 of the sketch](../sketches/studio-visual-authoring.md), the lead-in "What SVA-M2b builds" and the answers to SVA-Q83 to SVA-Q86, each as written.

## Invariant

A template's children are read only through an instantiation. A child that stands for a template's child takes what it states, a template child that states no path and that nothing stands for writes nothing and is reported, and the three ways of correlating children of MORK's README section 5.5 are decided in one place, `mork_rdf`'s merge. Every backend resolves a library's template, from the same decisions, so a scheme that instantiates from a library gives, in each backend, what the same scheme with its templates written out by hand gives. A scheme with no template compiles to the RML it compiled to before.

## What changed

- **The merge**, `tools/mork_rdf/src/mork_rdf/read.py`. `combine` merges an instantiation with its template and then, recursively, each child that stands for a template child with it. `_correlate` decides which, by `mork:templateBinding`, then the order of a `skos:OrderedCollection`, then `mork:mappingIndex`. Children given as a collection are children of the mapping. A template's children are pieces, classified as part of an instantiation. A piece that is refused for want of a path (`NoValue`, or a lookup with no `mork:dataRef`) is dropped from each instantiation that carries it, with the warning `TemplateChildNotBound`, and `ChildCorrelationOpen` reports the two cases the definition leaves open. `read` gained a `trace` for `merge.py`, and takes `at` and `source_format` as None.
- **The merged scheme**, `tools/mork_rdf/src/mork_rdf/merge.py`. `merge_templates(g, scheme, libraries, at=None, target_vocabulary=None)` returns a `MergedScheme` (graph and findings), and `merge_all` does it for every scheme of a graph. The graph has no `mork:templateMapping`, `mork:templateBinding` or `mork:readsLibrary`, and no library or abstract template. It writes the decisions `read` made and decides none.
- **`mork2rml`**, `tools/mork/src/mork2rml.py`. It reads a graph that instantiates a template or reads a library through `merge_all`. Its `_merge_specs` and `_merge_children` are gone, and a node that names a template and belongs to no scheme is compiled as a pass-through with a warning.
- **`mork_transforms`**, `plan.py`. It already planned through `mork_rdf`'s reader. Two things did not work for a library and are fixed: an identity expression of a library is read with the library's prefixes, and `source_formats` follows `mork:templateMapping`, so a scheme whose source concept a template gives is found.
- **The studio**, `workers/src/lattice_workers/config_studio_jobs.py` and the contract README. `LibraryNotResolvedByBackend`, `_waiting_for_backends` and `_without_schemes` are gone. The backends read the draft as publication would pin it, by the same single call of `follow` as the SPARQL form.
- **MCN**, `tools/mork/src/mcn_codebook.py` and `docs/architecture/mork-compact-notation.md`. `SL` is `mork:MappingLibrary`, `pl` is `skos:prefLabel` and `rdl` is `mork:readsLibrary`. Section 8.5 lists no term now.
- **The text.** MORK's README section 5.5 and its release notes under 0.23.0 with no new bump, `mork_rdf`'s README sections 8, 8.1 and the new 8.2 and its findings table, ADR-A156 and the ADR-A23 addendum, both left Proposed.
- **Examples**, `ontology/mork/examples/Library/profile-*`. A library of one template whose two children state no path, two schemes over RDF and two over JSON that give the paths, the same written out by hand, a source and the expected graph.
- **Tests.** `tools/mork_rdf/tests/test_template_children.py` (20), `tools/mork/src/test_mork2rml_templates.py` (2), three in `test_mcn_decoder.py`, two in `tools/mork_transforms/tests/test_transforms.py`, and the two tests of `workers/tests/test_config_studio_library.py` that expected the finding, rewritten.

## Choices the brief did not settle

1. **Definition 3.7 is the scope note of `mork:templateMapping`.** No other text of it is in the repository. It names `skos:OrderedCollection`, where the brief names `mork:OrderedCollection`, a class of a source's representation that holds no mappings. The scope note is followed. The collection is the one object of a mapping's `mork:compositeNarrowerMapping`, its order the `skos:memberList`. A mapping with a collection and another narrower mapping, or two collections, is not read as ordered.
2. **How the three ways combine.** A binding comes first for the child it names. The order and then the index pair the remaining children, each child and each template child once, and a template child a binding names is left to it. The positions are those of the collections, and the shorter collection bounds them.
3. **Cases the definition leaves open, stopped and reported (`ChildCorrelationOpen`).** An index on one side against a collection on the other, since it does not say whether the first position is 0 or 1. An index that two children of one side state. Neither is correlated.
4. **What "states no path" means.** A template child that would be refused as `NoValue`, a property assertion with no `mork:dataRef`, `mork:dataInline`, member, A-Box match or correspondences beneath it, or a lookup with no `mork:dataRef`. A child with no path that needs none, such as a correspondence or a class reference, is taken as it is. The warning is made for an instantiation that is not abstract, once for each child.
5. **A child that is a piece is classified in place, and an error in it other than the path is reported once, as before.** A template child never carried is therefore not a finding. A template no instantiation reaches is no longer validated beyond the shapes.
6. **A DAG child that stands for a template child in two instantiations** is merged with the first pairing by IRI.
7. **The merge function's signature.** It returns a `MergedScheme` with the graph and the findings, since findings cannot be part of a graph. `at` and `target_vocabulary` are keywords, since which mappings are in force and which stratum a generic match is in decide what a template child is.
8. **Naming a copy.** ADR-A147 names the blank nodes of a source and does not govern a mapping node. Its shape is followed: a versioned prefix, `urn:mork-rdf:merged:v1:`, and a hash of the node that reaches it and of the thing itself, here the SHA-256 of the IRI of the node it is placed under, a line feed and the IRI of the child. The child's own name is left out, since `mork2rml` names a triples map from a node's local name and two copies would collide. A datum named by its node's name has `mork:conceptName` written. Options if this does not fit: name by the instantiation and the child's name, or by a hash of the child's description.
9. **Provenance.** `prov:wasDerivedFrom` the template or the template's child, and `prov:wasInfluencedBy` the instantiation, on each node that took values and each copy. PROV has no term that distinguishes the two roles of a derivation more directly without a qualified form.
10. **The libraries' prefixes are declared on the scheme**, since a path cannot be rewritten without knowing its format. Two libraries that declare one prefix differently give the error `PrefixClash`, and the scheme's declaration is kept.
11. **A template's `rdf:type` is not merged.** A template typed `mork:Datum` gives its instantiation no type, as before. The example's instantiations state it.
12. **`mork2rml` cannot classify an assertion whose value is `mork:dataInline`**, a limit older than this slice. The example's library therefore has no such child.
13. **Where the examples are.** `ontology/mork/examples/Library`, in MORK's README text, with no version moved.
14. **MCN has no block header for a library.** It is written in `%X` with `ms` on each member. A prefix declaration decodes to a node with an IRI and a type, where Turtle has a blank node, so the test compares them apart.
15. **The backends read the followed draft**, so `_compile_mapping` follows once and passes it on (`followed=True`), keeping the one call the existing test holds.

## Acceptance

The library example `profile-library.ttl` with a scheme over RDF and one over JSON, each instantiating its person template and giving its paths in children that stand for the template's with `mork:templateBinding`. `test_the_schemes_write_the_graph_the_example_expects_and_equal_the_templates_written_out_by_hand` (`mork_rdf`) holds the queries, apart from the names of the template children, and the graph the run writes. `test_a_scheme_over_json_that_reads_a_library_compiles_to_the_rml_of_the_scheme_with_the_templates_written_out_by_hand` holds the RML as isomorphic graphs. The two tests of `mork_transforms` hold the JOLT chain and the graph its run writes on the engine.

## RML of a scheme with no template

Every graph the repository tracks with a mapping scheme, no `mork:templateMapping` and no `mork:readsLibrary` was compiled with `mork2rml` before the change and after, with two sets of arguments each, 40 outputs of 20 files. The output is canonical N-Triples sorted, since blank node labels are random in a run, and an error is its type, since the message holds a set. 34 outputs of 17 files are identical, 10 of them the same error. The other 6 outputs are 3 library files, which are no longer compiled as mappings, as intended. The script is not kept in the repository.

## Results

Each result is from the full output, run after the last change except where noted.

- `mise run check:mork-rdf` 380 passed (360 before, 20 added). `check:mork` 487 passed (482 before, 5 added). `check:mork-transforms` 8 passed (6 before, 2 added). `check:mork-compilers` 195 passed, 39 subtests.
- `mise run check:ontology-catalog` failed once, 1 of 1,326, on `test_rc3_t17` because a new test of `mork_transforms` named the path of `ontology/mork` in code. The test now finds the examples through the catalogue reader, and `tools/test_lattice_repo_catalogue.py` passes, 138. The task was not run again whole. `check:owl-profile` 5 passed, `check:mtp` passed, `check:published-decisions` 6 passed, `check:identifiers` 0 unresolved.
- `mise run check:ontology-versioning -- --base-ref main`: "no unbumped changes", and it prints the tags of the branch's unreleased 0.23.0 versions, MORK's among them, which were pending before this slice. No MORK file is named as needing a bump.
- `mise run check:workers` 405 passed, as before, since the two tests that expected the finding were rewritten in place.
- `mise run check:config-studio` exit 0 with nothing else running: 588 Python tests, the authoring domain's 21, the app's 816 in 45 files, and surefire reports of config-studio-authoring 9, config-studio-core 26, config-studio-service 262, config-studio-transforms 87 and config-studio-writer 10, none failing or in error.
- `mise run studio:integration` 5 passed in 103 s. Erlang's `epmd` daemon outlived it and was stopped by hand.
- The literate check of MORK's README passes. The writing rules found nothing on the lines changed in the six markdown files edited, and 14 findings of other lines of MORK's README that this slice did not touch.
- Not run: `check:full-sweep`, and the reviewer's re-run.

## Unsure

- Two cases of a generic match, an instantiation's generic `mork:broadCategoryMatch`-style term that the target vocabulary types, against the template's specific one in the same stratum, are merged as the reader merges them, and the merged graph states the result as specific properties. A case where a generic and a specific match of one stratum and degree sit on both sides was not tested.
- The merge was tested on the examples and the new scenarios, not on every graph of the repository.
- A template child's `mork:supersedes` or time bounds are copied with the child into each instantiation, which reads the same, and was not tested.
- An identity expression of a library read by `mork_transforms` with the library's prefixes has no test of its own.

## Placement

T0

## The reviewer's re-run

The reviewer ran the checks again on 2026-12-02, with nothing else running: `check:mork-rdf` 380 passed, `check:mork` 487, `check:mork-transforms` 8, `check:mork-compilers` 195 with 39 subtests, `check:ontology-catalog` 1326 run whole, `check:owl-profile` 5, `check:mtp` passed, `check:workers` 405, `check:config-studio` exit 0 with 588 Python tests, the app's 816 and the authoring domain's 21 and the Java modules' surefire reports showing no failure (config-studio-authoring 9, config-studio-core 26, config-studio-service 262, config-studio-writer 10, config-studio-transforms 80), `mise run studio:integration` 5 passed in 104 seconds with nothing left behind but Erlang's `epmd` (PDD-25), `check:ontology-versioning -- --base-ref main` naming no unbumped change, the literate extraction check of MORK's README consistent, and `check:identifiers` and `check:published-decisions` (6) passed.

Three of the choices above wait on the maintainer. The merge declares each library's prefixes on the scheme and refuses with `PrefixClash` where a library and the scheme, or two libraries, give one prefix two namespaces, although SVA-Q75 reads a template's paths with its library's prefixes whatever the scheme declares, and MORK's path syntax takes a full IRI (`<...>`), with which the merge would need no prefix. A copied child is named `urn:mork-rdf:merged:v1:` and a hash, by analogy with ADR-A147, which governs a source's blank nodes. Definition 3.7 leaves open the base of `mork:mappingIndex` against a collection's position and an index two children of one side state, and both are refused with `ChildCorrelationOpen`.

## The maintainer's choices of 2026-12-02

- **Prefixes in a merged scheme.** A library's prefix that clashes with the scheme's, or with another library's, is renamed deterministically, for example `src` of the library `.../common` becoming `src_common`, and only that library's paths are rewritten. A renamed prefix that clashes again is an error. Paths stay prefixed names, so a merged scheme stays readable in MCN.
- **The names of copied children.** A copy is named from the instantiation's IRI, a part of the library's IRI and the child's local name, joined with `_` so that a name read after its last `#` or `/` stays whole, for example `https://example.org/shop#Thing_common_Name`. Two copies with one name, or a copy named as a node the scheme holds, is an error that names both.
- **An index against a list.** `mork:mappingIndex` counts the positions of an ordered collection from 0, as an RDF list and JSON do, and MORK's README says this differs from XPath, which counts from 1.
- **An index that two children of one side state.** Both complete the template's child, as two children that bind it by name already do, and each writes its values. The maintainer agreed after the reviewer showed that two children binding one template child each write theirs.
- **An index that two children of a template state.** An error that names the template and both children, since a template cannot declare one index twice. The maintainer decided it while the follow-up was being built.
- **The text.** MORK's README states the whole rule for correlating children, the README of `mork_rdf` cites it in place of Definition 3.7, which no document of the repository holds, and the READMEs of `mork_transforms` and `tools/mork` say how each reads templates and libraries.

## The follow-up, as built

Built on 2026-12-02 in autonomous mode, from the maintainer's choices above and the case of a template that states one index twice, which the maintainer decided while it was being built.

### Each item as built

1. **Prefixes renamed on a clash**, `tools/mork_rdf/src/mork_rdf/merge.py`. A library is taken after the scheme and after each library whose IRI sorts before it. A prefix it declares that is already declared with another namespace becomes the prefix, `_` and the part of the library's IRI (`part_of`), for example `src_common`. Every `mork:dataRef`, `mork:memberRef`, `mork:parentRef` and `mork:ownRef` copied from the library, each `mork:conceptName` and `mork:individualName`, and the placeholders of `mork:conceptFQNameTemplate` and `mork:conceptNameTemplate`, are written with the new prefix, and so are the identity and value expressions of the library and its join conditions, which are not copied and are written with the new prefix where they stand. Only a prefix outside an IRI in angle brackets and outside a quotation is rewritten. A renamed prefix that clashes again is the error `PrefixRenameClash`, naming both declarations. `PrefixClash` is gone.
2. **Readable names for copied children**, `merge.py`. `copy_iri(parent, child, library)` gives the parent's IRI, the part of the child's library and the child's local name, joined with `_`. A child of a copy is named from the copy. A template of the scheme's own part, which has no library, is named from the parent and the local name alone, `.../shop#Thing_Name`. Two copies with one name, or a copy named as a node the merged graph holds, are the error `CopyNameClash`, naming both, and the second is not copied. The provenance is as it was.
3. **An index against a list**, `tools/mork_rdf/src/mork_rdf/read.py` (`_correlate`). Where one side is a collection and the other states indexes, the position of a child in the collection, from 0, is its index. An index past the end stands for nothing.
4. **An index that two children of one side state.** Each of them completes the template's child and writes its values, as two children that bind it do. A test compares the queries of the two forms and finds them equal.
5. **The text.** MORK's README section 5.5, the definitions of `mork:mappingIndex` and `mork:IndexedMapping`, the scope note of `mork:templateMapping` and a release note under 0.23.0, with no new bump. `mork_rdf`'s README (sections 8 and 8.2, and the findings table) cites MORK's README section 5.5. The READMEs of `mork_transforms` and `tools/mork` say how each reads templates and libraries. The remaining citations of "Definition 3.7" were in the plan, the sketch and the status record of this unit and in this pack, and are replaced. The two left are in this pack, as the history of the first build (choice 1 above and the reviewer's re-run).
6. **A template that states one index twice** (decided while building). `ChildCorrelationOpen` is gone with its two cases. The new error `TemplateIndexRepeated` names the template and both children, is reported once for a template whatever the number of instantiations, and refuses each instantiation of it, so it is neither read nor merged. The shape `mork:TemplateIndexShape` in `ontology/mork/shapes/constraints.ttl`, generated from MORK's README, refuses it for any object of `mork:templateMapping`, with the children given directly, as members of a collection or by `mork:compositeBroaderMapping`. Section 5.5 states the rule beside the other three.

### Choices the brief did not settle

- **The name of a copy from the scheme's own part** leaves the library part out. The other option is the part of the scheme's IRI.
- **The part of an IRI** is its last segment after `#` or `/`, a separator that ends the IRI dropped, with a character a prefix cannot hold written `_`. Two libraries whose IRIs end alike therefore clash on the renamed prefix, which is the error.
- **Where a collection's child also states an index**, its position is used, as for two collections.
- **Codes of the new findings:** `TemplateIndexRepeated`, `PrefixRenameClash` and `CopyNameClash`, all errors, listed in `mork_rdf`'s README section 10.1.
- **A refused instantiation is left out of the merged graph**, with the children it would have taken. The merge keeps `TemplateIndexRepeated` among its findings.
- **The shape targets the templates that are read**, the objects of `mork:templateMapping`, so a template of a library that nothing instantiates is not checked until something does.
- **The written-out examples** did not name a copy by the old hashed names, so none changed.

### Results

Each result is from the full output, run after the last change except where noted.

- `mise run check:mork-rdf` 394 passed (380 before, 14 added net, in `test_template_children.py`, with the two tests of the open cases replaced). `check:mork` 491 passed (487 before, 4 added, the shape's). `check:mork-compilers` 195 passed, 39 subtests. `check:mork-transforms` 8 passed.
- `mise run check:ontology-catalog` 1,326 passed and the catalogue check consistent, reporting its 2 known defects. `check:owl-profile` 5 passed. `check:mtp` passed, and `build:mtp` rewrote the ontology hash in `ontology/mork/mtp/data/pins.lock.json`, which is part of the change. `check:ontology-versioning -- --base-ref main` "55 in-scope ontology document(s) checked against main: no unbumped changes", with the unreleased 0.23.0 tags it always prints. `check:identifiers` 0 unresolved, `check:published-decisions` 6 passed.
- The literate extraction check of MORK's README: "3 extracted artefact(s) consistent". The README was extracted once to write the shape and the three terms into `shapes/constraints.ttl` and `spec/Mork.ttl`.
- `mise run check:workers` 405 passed. `mise run check:config-studio` exit 0 with nothing else running, 588 Python tests, the authoring domain's 21, the app's 816 in 45 files, and surefire reports of config-studio-authoring 9, config-studio-core 26, config-studio-service 262, config-studio-transforms 87 and config-studio-writer 10, none failing or in error. `mise run studio:integration` 5 passed in 107 s. Erlang's `epmd` outlived it and was stopped by hand.
- The writing rules on the markdown files changed found nothing on a line this follow-up wrote, and 14 findings of other lines of MORK's README, the same 14 as in the first build.
- Not run: `check:full-sweep`, and the reviewer's re-run.

### Unsure

- A renamed prefix that clashes again leaves the merged graph with paths written with the new name, which the scheme's own declaration of that name may read as another namespace. The finding is an error, and `mork2rml` logs it as a warning and goes on. Nothing then refuses the compile.
- The rewrite is lexical. A path of a source format that writes `prefix:` for something that is not a prefix, for example an XPath axis `child::x` where a prefix is named `child`, would be rewritten. No such path was tried. XML paths of `mork_transforms` read prefixes as RDF paths do, and were not tested with a renamed one.
- A guard (`mork:appliesWhen`) and a concept's `mork:path` are not rewritten, and nothing tried holds a library's prefix there.
- The merge was tested on the examples and on the scenarios of the new tests, not on every graph of the repository.
- A collection of a template whose members state the same index is refused as a template that states an index twice, although the positions decide the correlation.

## The reviewer's re-run of the follow-up

The developer reported that a merge error did not stop `mork2rml`, which logged every finding of the merge as a warning. The merge leaves a refused instantiation out of its graph for most errors, but after `PrefixRenameClash` its paths carry a prefix that the scheme reads as another namespace, so RML written from it would read the wrong data. The maintainer chose that a renamed prefix clashing again is an error, so the reviewer made `mork2rml` refuse a merge that reports any error, with a `ValueError` that names each, and the studio's RML step turn that refusal into `RmlNotCompiled`, a violation on the scheme, with no RML and the other artefacts standing. A test of each holds it, and the contract README says so.

Left as the developer found them: a prefix is rewritten lexically, so one named like an XPath axis, such as `child`, would be misread, and a library's guards (`mork:appliesWhen`) and its concepts' `mork:path` are not rewritten.

The reviewer ran, with nothing else running on 2026-12-02: `check:mork-rdf` 394 passed, `check:mork` 492, `check:mork-transforms` 8, `check:mork-compilers` 195 with 39 subtests, `check:ontology-catalog` 1326, `check:owl-profile` 5, `check:mtp` passed, `check:workers` 406, `check:config-studio` exit 0 with 588 Python tests, the app's 816 and the authoring domain's 21 and the Java modules' surefire reports showing no failure, `mise run studio:integration` 5 passed in 111 seconds, `check:ontology-versioning -- --base-ref main` naming no unbumped change, the literate extraction check of MORK's README consistent, and `check:identifiers` and `check:published-decisions` (6) passed.
