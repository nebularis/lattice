<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-M2d, the template libraries of mapping mode

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-M2d, built on 2026-12-02 in autonomous mode, from [section 10 of the sketch](../sketches/studio-visual-authoring.md), the lead-in "What SVA-M2d builds" and the answers to SVA-Q87 to SVA-Q90, each as written.

## Invariant

A template library is never counted as a scheme, and every edit of one is one `model.edit`, so one undo removes it. The editor correlates the children of an instantiation with a template's by `mork:templateBinding` alone and never writes a position or an index, and it reads and draws both. A slot is read as `mork_rdf` correlates it, so the studio and the compile agree on which slot is filled.

## What changed

- **The model**, `apps/config-studio/src/rdf/mapping.ts`. `librariesOf` and `listLibraries` read `mork:MappingLibrary`, the part's own and each dependency's, and `schemesOf` leaves a library out even where it is also typed a scheme. `slotsOf` and `correlate` port `_correlate` of `mork_rdf`, a binding before a position before an index. `statesNoPath`, `templateChoices`, `useTemplate`, `newLibrary`, `newTemplate`, `addMapping`, `givePath`, `addPrefix` and `removePrefix` are the edits. A child given in a collection has its parent.
- **The list and the views**, `ui/MappingView.tsx` and `ui/MappingCanvas.tsx`. The group "Template libraries", **New template library**, **Add a template**, **Use a template**, the slots in the tree and on the canvas, **Give a path**, and a read only card for a dependency's template.
- **The forms**, `rdf/editors.ts`, `rdf/vocabulary.ts`, `ui/ConfigView.tsx`, `ui/Fields.tsx` and `ui/Prefixes.tsx`. A form for the library with its prefixes, a section "About the template" for a template, and a field that holds several text values for the examples.
- **The state**, `state.ts` gives the version each dependency was read at.
- **The fake service and the fixture**, `e2e/fake-service.ts`, `e2e/libraries.ts`, `e2e/libraryJourney.ts` and `e2e/fixtures/libraries.json`. The fixture is made as the sample runs' is. `libraries.journey.test.ts` writes the bodies the browser submits from the browser's own functions, and `workers/tests/test_config_studio_libraries.py` writes what the worker's validation and compile gave for each.
- **Tests.** 23 in `rdf/library.test.ts`, 3 in `libraries.journey.test.ts`, 4 in the worker's test and 3 journeys in `e2e/libraries.spec.ts`.
- **The samples README**, a section on making and using a template library.

## Choices the brief did not settle

1. **What states no path.** A template's child is a slot when it states no `mork:dataRef`, `mork:dataInline`, `mork:dataMember`, A-Box match, value expression, member reference or join, and either writes a property or makes no class. A child that only makes or names a class is no slot, since the compile asks nothing of it. This approximates `NoValue` of `mork_rdf` without classifying.
2. **One level of slots.** An instantiation shows the children of its template and of the template that one uses, and not the children of a filled slot. A bound child that itself instantiates a template with path-less children shows none.
3. **The compile's warning for a template with no label or definition.** The finding has the library as its focus and the template only in its message, so the studio matches the finding to the template by its IRI in the message and to the field by `skos:prefLabel` or `skos:definition` in it. The options are the worker naming the template as the focus, or a result value that the report carries. Nothing is changed in the worker. `check_graph` compiles schemes only, so a workspace with a library and no scheme shows no such warning until a scheme exists.
4. **Giving a path asks for it in a prompt**, as naming a mapping does, and the child is minted from the instantiation's label and the slot's, labelled with the slot's, linked with `mork:compositeBroaderMapping` as the existing child buttons link, and opened.
5. **A library's mappings are labelled with `skos:prefLabel`**, which the shape asks for, and a scheme's with `rdfs:label` as before. The label read is `rdfs:label` and then `skos:prefLabel`.
6. **Where a new library is minted.** In the namespace of the first scheme, or the baseline's where there is none. The library's form has the label and the libraries it reads, and the form of a mapping that is no template is as it was.
7. **"Use a template" in a library** offers the library's own templates and those of the libraries it reads (SVA-Q76), and in a scheme every library of the part and of the dependencies. It never offers the mapping itself or a template that uses it.
8. **A dependency's library is named by the IRI the workspace names**, the lineage for a followed one and the version for a pinned one, which is what a draft that follows a library names (SVA-Q80).
9. **The list shows a "Template libraries" group always**, with a note where it is empty, and **New template library** sits below the list, outside the navigation that counts the rows.
10. **The fake service answers a validation or compile of the journey's states** by the statements of the body and not its text, so the order of prefixes and the names of blank nodes do not matter. It also serves a lineage's current version.
11. **Found and left.** The mapping's "Label" field (`rdfs:label`) is drawn as a list of IRIs, since the vocabulary declares no range for it. It is older than this slice and the library's form avoids it.

## Acceptance

The journey builds a library, adds a template with two path-less children, annotates it, and from another scheme uses the template, gives one slot a path and leaves the other empty. `e2e/libraries.spec.ts` types it. The compile it reaches is what the worker gave for the body the browser submits. The build view lists `TemplateChildNotBound` for the email slot and none for the name slot, one undo removes the path, and the saved part names the library once, binds the slot with `mork:templateBinding` and holds no position or index. A second journey lists a dependency's library read only with the version it follows, opens its templates read only, and uses one from a scheme.

## Results

Each result below is from the full output.

- `mise exec -- yarn workspace @lattice/config-studio run check`: 47 files and 842 tests passed, 816 before. Types check.
- `mise run test:config-studio`, with `PLAYWRIGHT_BROWSERS_PATH` set to a folder holding the matching browser build: 101 passed and 3 skipped, in 5.8 minutes. The 3 skipped are older than this change, the canvas screenshots that name no directory among them.
- `mise run check:workers`: 410 passed in 169 s.
- `mise run check:config-studio` exited 0: 588 Python tests, the authoring domain's 21, the app's 842, and the Java modules with no failure and no error, config-studio-authoring 9, config-studio-core 26, config-studio-service 262, config-studio-writer 10 and config-studio-transforms 87.
- `mise run check:identifiers` passed, 0 unresolved. `mise run check:published-decisions` passed, 6 tests.
- The writing rules found nothing in this pack and the samples README.
- The reviewer's re-run is not done.

## Placement

T0

## The reviewer's re-run

The reviewer ran the checks again on 2026-12-02, with nothing else running: `check:config-studio` exit 0 with 588 Python tests, the app's 842 and the authoring domain's 21, and the Java modules' surefire reports showing no failure (config-studio-authoring 9, config-studio-core 26, config-studio-service 262, config-studio-writer 10, config-studio-transforms 80), `mise run test:config-studio` 101 passed and 3 skipped, the screenshot journeys, `check:workers` 410, `check:mork-rdf` 394, and `check:identifiers` and `check:published-decisions` (6) passed. The reviewer read the screenshots of the list, a template's form with its annotations, "Use a template" and an instantiation with one slot filled and one empty.

Two debts were recorded. TD-269: the mapping view places a template's missing label or definition by reading the finding's message, since the proposer's check passes the worker the focus, the library, and not the value, the template. TD-270: the mapping form's Label field, `rdfs:label`, asks for an IRI, which is older than this slice. "Use a template" lists every member of a library, its templates' children among them, which is right since each is a template, and grouping a template's children under it would read better.
