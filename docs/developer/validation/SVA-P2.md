<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-P2, edits on the persistence canvas

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-P2, built on 2026-12-01 in autonomous mode, from [section 8.1 of the sketch](../sketches/studio-visual-authoring.md) and the answers to SVA-Q70 to SVA-Q72, each as leaned.

## Invariant

Each gesture on the canvas makes the triples its form field makes, through the same functions, and one undo removes everything it wrote. The canvas draws the latest compilation and nothing else. An edit is shown on the element it was made from as not yet compiled, read from the configuration for that element alone, and the browser moves, adds and removes no place and resolves no precedence. The boundary is not edited here (SVA-Q11).

## What changed

- **The pure part**, `apps/config-studio/src/persistence/canvasEdit.ts`. It holds the table of which dimensions decide which place, the closed choices of each menu read from the shapes through the vocabulary, the deciding nodes of an element, the gestures (a value of a menu, with the shared profile's two choices, and a key claim added, changed and removed) and the pending marks read from the configuration.
- **The form's writer**, `rdf/fieldWrite.ts`. `setValues` is what every field of the form writes through (`ui/Fields.tsx` now calls it) and what the gestures call, so there is no second writer. A node is made with `create` and `classScopeFor` of `rdf/editors.ts`, as the form makes it.
- **What the canvas keeps**, `persistence/canvasStore.ts`. The elements an edit was made from since the compilation drawn, and the element picked. A newer compilation leaves the marks behind.
- **The compiled profile's reading**, `persistence/landing.ts`, gains each target's resolved dimensions (`dal:wonBy`, `dal:wonThrough`), its applied constraints, and the constraint a key claim place serves.
- **The canvas and its menus**, `ui/PersistenceCanvas.tsx`, `ui/PersistenceEdits.tsx` and the dock's `Decided by` list in `ui/Workspace.tsx`. `state.ts` exports its reducer for the test of undo.
- **The fixtures**, `e2e/canvasEdits.ts` and `e2e/fixtures/canvas-edits.json`, the fake service's answers (`e2e/fake-service.ts`), and the Python test `workers/tests/test_config_studio_canvas_edits.py`.
- **Tests.** 36 vitest tests in `canvasEdit.test.ts` (34) and `canvasEdit.journey.test.ts` (2), 3 in `landing.test.ts`, 5 Python tests, and 5 journeys in `e2e/studio.spec.ts`. `e2e/canvasScreenshots.spec.ts` takes the screenshots only where `CANVAS_SCREENSHOTS` names a directory.
- **The samples README**, the persistence section, steps 12 to 15.

## The place to dimension table

The table is `DECIDES` and `MENU` of `canvasEdit.ts`, from the README of the persistence layer, sections 5.2, 5.6 and 5.8.2. A dimension is named as the compiled profile names it, and the properties the compiler reads from the winning node are those of `_DIMENSION_SPEC` of the resolver.

| Place | Dimensions whose winner decides it (listed in the dock) | Menu |
|---|---|---|
| data graph | aggregate boundary (`dal:dataGraph` or `dal:graphIriTemplate`) | the graph, or the template where the profile states one or the boundary is a named graph |
| version, appended versions | aggregate boundary, write discipline | none |
| events | write discipline, ordering, concurrency | none |
| version row | concurrency, epoch guard, meta topology | concurrency strategy, its minimum level, epoch guard scope |
| receipt, patch log added, patch log removed | receipt model | receipt model |
| retention mark | retention | none |
| dataset epoch | epoch guard, epoch authority | none |
| key claim | its `dal:UniquenessConstraint` | its parts, removal |
| transaction claim, key quarantine, key merge record | none, the compiler fixes them | none |

The root and a target are decided by their class scope, and a boundary node by the profile that won the aggregate boundary.

## Choices the brief did not settle

1. **The meta topology is listed in the dock for the version row and not offered in its menu**, since the brief lists three things for it and the README says the topology decides where the row lives.
2. **A dimension no profile states, which the compiler's baseline default decided, is not edited.** The menu says so and the dock names the default. Stating a profile for it is for the node list.
3. **The compiler's cross-axis rules are not the browser's.** The menu offers every value the shapes allow, so it offers receipt only for the facility, and the compiler refuses that for a composite boundary (`CompositeBoundaryReceiptConflict`) and says so in Build. The journey changes the receipt model to no receipt.
4. **The minimum concurrency level is the only value that may be cleared**, since its shape says a family that needs no guarantee declares none. The other values are required.
5. **An override states the properties the compiler reads from the winner as well as the one value.** A dimension's extras are read from the node that wins it, so an override of the minimum level or of the graph also states the strategy and the shape, copied from the shared profile, and an override of a receipt model or an epoch guard states the one value.
6. **An override is looked up before a second one is made.** A second edit before a compilation changes the override that stands, found as a profile of the dimension's class applied through a class scope of the target's class above the shared scope's priority, so no tie at one priority is written. Its scope is a class scope, which matches every deployment of the class.
7. **The other targets are those the compiled profile lists for the profile**, as the profile lens does.
8. **A key claim's defaults** are the first caseless pipeline of the README, `dal:Reject` as the README's baseline, and `dal:Transactional`, which both samples use. The shapes give none. A merge is not offered, since the shapes refuse it without a merge relation, and it is offered for a constraint that states one.
9. **Where a boundary names no shape, as the borrower's, a key's properties are those the baseline declares for the root's class.**
10. **A claim that an identity profile makes or derives a key from (`dal:claimsConstraint`, `dal:keyConstraint`) is not removed.** The claim scheme and digest nodes it names stay, as after the form's Delete. A constraint is changed in place and never overridden, since it is not a dimension, and may apply to other targets.
11. **A mark is read from the profile the edit wrote or the constraint it touched**, kept for the job drawn when the edit was made. A value that loses on precedence stays marked until a compilation, never resolved by the browser. A mark is shown only while the picture is out of date.
12. **The layout reserves room for a mark** on a place and on the root, so a mark never covers the node below. The places are spaced further apart.
13. **The shared profile of the journeys** is a namespace scope on `lending#B`, which matches the borrower and the branch and no other target, at priority 30, and a receipt profile through it. It lives in `canvas-edits.json` and never in the sample's file.
14. **A menu is a dialog**, opened by a button on the place, and a key claim is added in one.
15. **Browser build.** The installed Playwright browsers are build 1243 and the library asks for 1248, so the runs used `PLAYWRIGHT_BROWSERS_PATH` with links to the installed build.

## The fake service's compiled fixtures

`e2e/fixtures/canvas-edits.json` holds, for each gesture of `e2e/canvasEdits.ts` and for the facility sample with a shared profile, the persistence part the gesture writes and the body the browser submits to compile it, which `canvasEdit.journey.test.ts` writes from the browser's own functions, and what the real compiler gave for that body, which `test_config_studio_canvas_edits.py` writes through the studio worker's `compile` job. The compiled profile is kept for the base with the shared profile and the three edits a journey draws. The fake answers a compile whose body is one of them, and each test fails when the fixture is not what the browser or the compiler gives now. No compilation is written by hand. To write it again, run the unit test with `UPDATE_CANVAS_EDITS=1`, then the Python test with `LATTICE_WRITE_CANVAS_EDITS=1`, and repeat until neither changes a file.

## Acceptance

Each gesture makes the triples its form field makes, and one undo removes them. The unit tests compare each gesture's graph with the form's own writes for the same change and list the triples added and removed, and one undo through the state's reducer returns the very graph it started from for each gesture and for an override. The Python test validates all 14 written configurations against the persistence shapes, with no violation, and compiles each with the real compiler. Thirteen compile, the receipt only edit is refused by the compiler as the third choice says, and the facility without a receipt has 4 places in place of 7.

## Results

Each result below is from the full output.

- `yarn workspace @lattice/config-studio run check` passed, 45 files and 816 tests.
- `mise run test:config-studio` ran 101 journeys, 98 passed, 3 skipped (the screenshots, which need `CANVAS_SCREENSHOTS`) and none failed.
- `mise run check:workers` passed, 387 tests.
- `mise run check:config-studio` exited 0, with the app's 816 tests, the authoring domain's 21 and 588 Python tests, and the Java modules.
- `mise run check:identifiers` passed, 0 unresolved. `mise run check:published-decisions` passed, 6 tests.
- The compiler lists the operations of two constraints of one target in an order that differs from one process to the next, so the Python test compares a compiled profile as a graph. The canvas sorts what it reads, so it is not affected. This is worth a technical debt row.

## Placement

T0

## The reviewer's re-run

The reviewer ran the checks again on 2026-12-01, with nothing else running. `check:config-studio` exited 0, with 588 Python tests, the app's 816 tests in 45 files, the authoring domain's 21, and the Java modules' surefire reports showing no failure (config-studio-authoring 9, config-studio-service 254, config-studio-writer 10, config-studio-transforms 80). `check:workers` passed 387, `check:identifiers` and `check:published-decisions` (6) passed, and the writing rules found nothing in this pack and the samples README. A full run of the journeys passed 98, with the 3 screenshot journeys skipped. The reviewer read the compiler's resolution of uniqueness constraints, confirmed that it walks them in the store's order, and recorded it as TD-268. The reviewer read the screenshots of a pending value, the shared-profile choice and the canvas after compiling. After compiling, the dock still names the place it was opened from when that place has gone, which is small and left as it is.
