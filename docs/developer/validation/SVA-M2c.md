<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-M2c, a template library as a unit of the studio

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-M2c, built on 2026-12-01 in autonomous mode, from [section 10.2 of the sketch](../sketches/studio-visual-authoring.md), the lead-in "What SVA-M2c builds" and the answers to SVA-Q79 to SVA-Q82, each as written.

## Invariant

A draft that follows a library compiles as its published version would, because compilation and publication rewrite a followed lineage with one function. A job reads every version its workspace's dependencies reach by pins, each once, so a library that reads another compiles from a dependency on the first alone. A backend that resolves no library's template writes nothing for a scheme that reads one, and says so. The saved part is never rewritten by a compile. A template library is a unit of its own and never also a mapping scheme.

## What changed

- **The unit**, `contracts/config-studio/publication-units.ttl`. `cst:MappingLibraryUnit`, labelled "Template library", authored in the `mapping` part, with `mork:MappingLibrary` as its root class and `mork:mappingScheme` as its member property.
- **One function for pinning**, `workers/src/lattice_workers/config_studio_publish.py`. `follow(content, root, context, registry, refuse)` rewrites each reference to a lineage to the version the context holds of it, or the registry gives, keeps a reference to a member of a version, and returns the versions it reached. `pin` is `follow` with the registry and with the refusal of a reference to an unpublished unit, and adds `cst:pins` for what it reached.
- **The compile**, `workers/src/lattice_workers/config_studio_jobs.py`. `_mapping_findings`, which a validation, a compilation and a dry run of a mapping all use, reads a copy of the part rewritten by `follow` over the job's context. `_waiting_for_backends` finds the schemes that read a library over an XML, JSON, CSV or YAML source, and `_compile_mapping` records one `LibraryNotResolvedByBackend` warning on each. `_compile_rml` and `_compile_transforms` write nothing for them, and `_compile_rml` leaves every library's templates out of what it compiles.
- **The closure**, `platform/config-studio-service`, `api/PinClosure.java` and `StudioApi.jobDescription`. A validation, compilation, dry run or publish job names each version reachable from the dependencies by `cst:pins`. `publishJob` fails a job whose description carries a failure message, as it fails one it could not hand to a worker.
- **The sample library**, `workers/tests/fixtures/template-library`. `library.ttl`, two schemes over two RDF sources the library does not name, their sources and the graphs they write.
- **The contract README**, a Template libraries section, the closure in Publication and a note under mapping compilation.
- **Tests.** 18 in `workers/tests/test_config_studio_library.py`, 4 in `PinClosureTest.java` and 3 new in `DependenciesTest.java`.

## Choices the brief did not settle

1. **How a library is kept from matching as a mapping scheme unit.** A root matches a unit when one of its stated types is one of the unit's root classes, in the worker (`unit_of`) and in the browser (`unitsIn`). A library is typed `mork:MappingLibrary` and not `mork:MappingScheme`, and no reasoning is done, so the two units' root classes share no member and a library matches the one unit. A test holds this for the library and for a scheme. A root a person types as both would match both units, and `unit_of` would take the first by IRI, which is the library's. The shapes of MORK do not forbid that and nothing here does.
2. **The rewrite is in `_mapping_findings`**, so a validation and a dry run read a followed library as a compilation does. The brief names only the compile, and a validation that disagreed with the compile that follows it would be a second reading.
3. **The rewrite reads the merged baseline as its context.** `run_job` and the worker's dry run already merge the context into the baseline, so `follow` reads the versions from there and no signature of a job function changed.
4. **A pin the registry does not hold is left out of the closure** and not an error, since a version is published only after what it pins, and the compile then says `LibraryNotGiven`. A pin of anything but a version is left out, as the bundle leaves it out.
5. **The bound on the depth is 32 versions, counting the dependency.** A chain longer than that is a job written and failed at once, with a `cst:failureMessage` and no worker. A cycle is not an error, since each graph is read once. The bound is `PinClosure.MAX_DEPTH`.
6. **The finding's code is `LibraryNotResolvedByBackend`**, a warning on the scheme. It is made once for each scheme, whichever of RML, XSLT and JOLT would have been written. A scheme over an RDF source is not held back, and a scheme that reads no library is compiled as before.
7. **A scheme is "over" XML, JSON, CSV or YAML** when a mapping of it, or a template one of its mappings instantiates, is `mork:mappingFor` a concept in a representation scheme of that format. YAML is included since `mork2rml` compiles it.
8. **A library's templates are left out of the RML** whenever a library is in the input, since `mork2rml` compiles every mapping that names a scheme and would write a template with no path as its own triples map. This changes what a part that holds both a library and a scheme over JSON writes, which it could not before.
9. **The sample library's templates are leaves.** The brief asks for children that stand in for the template's through `mork:templateBinding`. A child of a library's template that states no path is classified on its own and refused with `NoValue`, so a placeholder child cannot be left without a path, and `mork_rdf` is not this slice's to change. The library holds a root template with no path and a template each for the name and the note, and a scheme gives its paths in children of its own that instantiate those with `mork:templateMapping`. The options are in the report.
10. **The scheme's source concept is named under the scheme's IRI** in both sample schemes, so a published version of the scheme holds it. A concept named elsewhere is not part of the scheme's aggregate, and the published version then compiles without it. This is how the mapping scheme unit already reads, and it is noted for the Libraries section.
11. **The fixtures are under the worker's tests**, as MPL-2.0 test data, and not in `ontology/mork/examples`, so MORK's version does not move.
12. **The acceptance is in the worker's tests**, through the worker over an in-memory store, with the closure the service gives written out as the job's context. The service's side is tested in Java, and no test runs both.
13. **The Maven proxy.** `~/.m2/settings.xml` named port 34095 and `HTTPS_PROXY` 33483, so the port in the settings was changed to 33483. This is in the user's home and not in the repository.

## Acceptance

A scheme compiles against a library held as a dependency, pinned when it is published. `test_a_scheme_compiles_against_a_library_held_as_a_dependency_pinned_when_it_is_published` publishes the library from one workspace. A second workspace holds it as a dependency on its lineage and compiles `scheme-a.ttl`, which instantiates the library's templates, with no finding, and each compiled artefact names the library's version it was derived from. The second workspace publishes the scheme. Its version names the library's version where the draft named the lineage, and states it with `cst:pins`. A compile of the published version, with the library's version as the closure gives it, writes the very queries the draft's compile wrote, and the same compile without the library says `LibraryNotGiven`. A dependency on the version itself reads the same graph, which the test compares, and `DependenciesTest` holds that the service names the version and the versions it pins.

## Results

Each result below is from the full output.

- `mise run check:workers`: 405 passed in 173.93 s (387 before, 18 added).
- `mise run check:config-studio` exited 0 on its second run, after the first failed one of the new Java tests, which submitted a dry run with the wrong target and was corrected. It ran 588 Python tests, the authoring domain's 21, the app's 816 in 45 files (the app's own `check`, which the task runs last), and the Java modules. The surefire reports of that run show no failure and no error: config-studio-authoring 9, config-studio-core 26, config-studio-service 261, config-studio-transforms 87 and config-studio-writer 10.
- `mise run check:mork-rdf` passed, 360 tests. `mise run check:mork` passed, 482.
- `mise run check:identifiers` passed, 0 unresolved. `mise run check:published-decisions` passed, 6 tests.
- The writing rules found nothing in this pack and the contract README.
- The reviewer's re-run is not done.

## Placement

T0

## The reviewer's re-run

The reviewer ran the checks again on 2026-12-01, with nothing else running: `check:workers` 405 passed, `check:mork-rdf` 360, `check:mork` 482, and `check:config-studio` exited 0 with 588 Python tests, the app's 816 and the authoring domain's 21, the Java modules' surefire reports showing no failure (config-studio-authoring 9, config-studio-core 26, config-studio-service 261, config-studio-writer 10, config-studio-transforms 80). `check:identifiers` and `check:published-decisions` (6) passed, and the writing rules found nothing in this pack and the contract README.

The reviewer confirmed with a probe that a child of a template that states no path is refused by `mork_rdf` with `NoValue`, and that the mappings instantiating it are then left unclassified. The same shape fails within one scheme with no library, so the limit is older than libraries. MORK's README section 5.5 and ADR-A156 describe a template whose instantiation supplies its paths, so the compiler falls short of what the vocabulary says. The slice's templates for inputs not yet seen are therefore leaf templates, each instantiated with `mork:templateMapping` and given its path, and the fix waits on the maintainer.

## The follow-up, built on 2026-12-01 in autonomous mode

### The closure has no bound

`MAX_DEPTH`, the failure message it gave and the path that carried it into `publishJob` are removed. A published version is immutable and named by a digest of its content, its pins included, so it can pin only versions that existed before it, and a cycle can be written only by editing the store outside the writer. `PinClosure.of` visits each graph once and keeps the order of the names, so it ends without a bound even for a cycle, and the class's comment says so. This replaces choice 5 above. `PinClosureTest` holds a chain read whole in order, a version reached twice given once, a cycle written by hand that ends, a version that pins itself, and a chain of 100 versions read whole. `DependenciesTest` reads a chain of 40 into a queued job. The contract README no longer states a bound.

### The integration test

`test/studio-integration/test_libraries.py`, marker `studio_integration`, on the `single` topology, through the HTTP API alone as one principal. It reads fixtures that are new beside the existing ones in `workers/tests/fixtures/template-library`: `base.ttl` (a library of two leaf templates), `chain.ttl` (a library that reads it and instantiates its templates, with no path), and `chain-scheme.ttl` (a scheme that reads the chained library alone). The existing source and expected output are reused. The scenario:

1. Workspace A holds both libraries in its mapping part and publishes the base library and then the chained one, each by a publish job and a publication. The chained library's version pins the base library's.
2. Workspace B depends on the chained library's lineage alone, and compiles the scheme. The compile conforms, reports nothing, and its queries hold the templates of both libraries. Each artefact is derived from both versions, though B depends on one. A workspace C that holds the scheme and both libraries in its own part, with no dependency, writes the same queries.
3. A dry run of B's draft over the sample source writes the expected triples.
4. B publishes the scheme. Its version pins the chained library's version, and a compile of it with `version=` writes the same queries as the draft.
5. A publishes a new version of the chained library, which names its entry differently. B's draft compiles against it, with the queries and the dry run's triples under the new name, and each artefact derived from the new version and the base version.
6. A compile of B's published scheme version, with the lineage now moved, is a second test, `xfail(strict=True)`, because it fails (see below).

### What it found

A compile with `version=` reads its input from the registry, but its context is the closure of the workspace's dependencies, not of the version's own pins. B follows the chained library's lineage, so after step 5 the context holds the new version and the version the scheme pinned is not in it. The compile reports `LibraryNotGiven` and three `TemplateNotRead`. The service builds a job's context in `StudioApi.jobDescription` from `workspace.dependencies()` alone. Nothing was changed for it, since the brief's final step needs a decision it does not make. The options are in the report.

### Result and time

`mise run studio:integration` ran 5 tests, 4 passed and 1 expected failure, in 104.06 s of pytest and about 114 s of the task, which builds the staged assets first. The new scenario alone takes about 30 s, 14 s of which is the studio starting. The run left no process, container, port or run folder, which `test_smoke.py` asserts for each topology and the new test asserts for its own.

`mise run check:config-studio` exited 0, with 588 Python tests, the authoring domain's 21, the app's 816, and the surefire reports showing no failure and no error: config-studio-authoring 9, config-studio-core 26, config-studio-service 261, config-studio-writer 10, config-studio-transforms 87. `check:workers` 405 passed, `check:identifiers` and `check:published-decisions` (6) passed.

### Unsure

The harness's certificate for the broker needs `erl` on the path, and a cloud session's setup disables Erlang in mise, so `mise run studio:integration` fails there with "making the broker's certificate needs Erlang" until `MISE_DISABLE_TOOLS=elixir` is set for the run. The task does not depend on `bootstrap:erlang` as `studio:up` does.

The reviewer ran the follow-up's checks again on 2026-12-01, with nothing else running. `check:config-studio` exited 0 with 588 Python tests, the app's 816 and the authoring domain's 21, `PinClosureTest` 4 and `DependenciesTest` 9 with none failing. `mise run studio:integration`, with Erlang installed by `mise run bootstrap:erlang` and `MISE_DISABLE_TOOLS=elixir`, gave 4 passed and 1 expected failure in 105 seconds, and left no studio process, port or run folder. Erlang's `epmd` daemon outlived the suite and was stopped by hand. The reviewer read in `StudioApi` that a compile of a version takes the version's content as its configuration and the workspace's dependencies as its context, which is the cause the expected failure states, and the choice of fix waits on the maintainer.

## A version compiles against what it pinned, as the maintainer chose

The maintainer chose on 2026-12-01 that a compile of a published version reads the versions it pins and what they pin, and nothing of the workspace but its baseline, so it compiles as it was published wherever and whenever it is compiled. `StudioApi.jobDescription` takes the version, and for it reads the closure of the version's own pins in place of the workspace's other parts, held imports and dependencies. `DependenciesTest` gains a test that a compile of a version whose pins run two deep reads both pinned versions and not itself, the workspace's dependency or its parts, while a draft's compile in the same workspace still reads the dependency. The contract README says so. The integration test's last step, an expected failure until now, passes, and its marker is gone.

The maintainer also chose that `studio:integration`, `studio:liveness` and `studio:runs` depend on `bootstrap:erlang`, as `studio:up` does. That alone did not reach the harness, which looked for `erl` on the path only, while a cloud session's setup disables Erlang in mise. The harness now finds the pinned Erlang as the stack's own RabbitMQ does, through `bootstrap_erlang.find`, so the three suites run with no variable set by hand.

The reviewer ran, with nothing else running: `check:config-studio` exit 0, with 588 Python tests, the app's 816, the authoring domain's 21 and `DependenciesTest` 10 and `PinClosureTest` 4 with none failing, `mise run studio:integration` 5 passed in 111 seconds, `mise run studio:liveness` 5 passed in 88 seconds, `mise run studio:runs` 11 passed in 195 seconds, and the harness's own tests 43 passed. No studio process, port or run folder remained after the suites, and Erlang's `epmd` daemon, which outlives them, was stopped by hand.
