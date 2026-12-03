<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-S3, the surface simulator pane

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-S3, built on 2026-11-28 in autonomous mode, from [sections 8.2 and 9 of the sketch](../sketches/studio-visual-authoring.md) and the answers to SVA-Q64 to SVA-Q69, each as leaned, and the maintainer's choice of 2026-11-28 that the facility sample's persistence part gains a target for the branch.

## Invariant

One edit in the persistence simulator shows the rows it retracts and asserts in the surface simulator. The two panes read and move one sample world, which is the tab's. A step is a function of the compile job and the body, the world before the edit and the edit as the contract's section "A surface step" states it, and the same body is sent to the `surface` run and the `projection` run. The browser judges nothing of a write. Every row, count and mark shown is a worker's.

## What changed

- **The pure part**, `apps/config-studio/src/surface/simulator.ts`. It builds the step body from a world and an edit, reads the edit of a persistence step's delta and of a hand edit, reads a world from TriG, reads each run's parts into one list by contract, gives the rows of a target after a step, marks a compilation stale and plans whether a step sends.
- **What sends the runs**, `surface/simulatorRunner.ts` and `surface/simulatorPrefs.ts`. A lane sends one run at a time for each run kind and keeps the rest in order, since a controller keeps only the newest request waiting. The runner is made by the Workspace, so a persistence step made in the persistence view sends its runs whichever pane is open.
- **The store**, `persistence/simulatorStore.ts` gains the surface results of each step, the step picked and the target listed, `loadWorld`, `applyHandEdit` and `setStepResults`, and `stepBack` takes a step's results with it. `StepRecord` gains the quads the step added and removed, and a mark for an edit by hand.
- **The pane**, `ui/SurfaceSimulatorPane.tsx`, the Simulator tab of the dock in the surface view. `ui/Workspace.tsx` mounts it and the runner, and `ui/SimulatorPane.tsx` sends each applied step, lists an edit by hand and offers **Load a world from TriG**, which the surface pane offers as well.
- **The canvas**, `ui/SurfaceCanvas.tsx`. Where the picked step has results, a target says how many rows it holds with the numbers asserted and retracted, the nodes of a touched contract are lit, and a click on a target lists its rows in the pane.
- **The facility sample.** `facility-persistence.ttl` gains the branch target, and `facility-world.trig` is new. The fixtures `compiled-profile-facility.ttl`, its paths and `platform/config-studio-transforms/src/test/resources/facility-job/Branch` are written again by `workers/tests/test_config_studio_compiled_fixture.py`.
- **The fake service's fixture**, `e2e/fixtures/surface-simulator-journey.json`, with `e2e/surfaceJourney.ts` for the journeys. Each entry is a request body the browser builds and the frames a worker gave for it. `simulator.journey.test.ts` writes the bodies from the browser's own functions, `SurfaceSimulatorJourneyTest` runs the persistence and surface bodies through the run worker and `test_config_studio_surface_simulator_journey.py` the projection bodies through the studio worker, and each fails when its frames differ. No frame is written by hand.
- **Tests.** 50 vitest tests in `surface/simulator.test.ts` (34), `simulatorRunner.test.ts` (11) and `simulator.journey.test.ts` (5), a test of the branch target in `landing.test.ts`, `BranchStepTest.java`, a world file test in Python, and 7 journeys in `e2e/studio.spec.ts`.

## The branch target

A branch is built as a borrower is, a named-graph aggregate. Its scope is `ex:BranchEntity`, its access profile `ex:BranchAccessProfile` has the template `urn:g:branch/{id}`, optimistic concurrency, receipts only and a shared sharded meta topology, and its epoch profile is the dataset-level guard the facility has. It has no identity claim, no key and no privacy profile. The compiler warned of `RowLevelGuardOnly` without the epoch profile, so that is what a branch needs. Its places are the data graph `urn:g:branch/{root}`, the version row in `urn:g:meta/1`, the receipt and the transaction claim.

Changed because of it: `compiled-profile-facility.ttl` and `.paths.txt` (8 more paths, `Branch/`), the facility-job fixture (`Branch/*.rq`, the compiler test keeps groups Facility and Branch), `landing.test.ts` (three targets, three transaction claims, the profile and scope pickers, the new test of the branch), `simulator.test.ts` (the shared place has three targets), two journeys of `studio.spec.ts` (the target, profile and scope pickers) and the samples README. The Python tests state the third aggregate and that a branch claims no key. The count of places of a facility, 7, and of a borrower, 5, stand, and a branch has 4.

## Choices the brief did not settle

1. **The branch's graph is a graph for each branch**, `urn:g:branch/{root}`, as the borrower's is, since a named-graph boundary requires `{id}` once in its template. The step samples that hold `urn:g:branches` are self-contained worlds and are unchanged.
2. **The world file holds more than the brief lists.** It holds the dataset's epoch graph, which the facility's guard reads, so a facility created after loading it is not refused, and a version row at position 1 for each borrower and branch, so a replace of one finds its position. Its borrowers and branches are in the graphs their targets place them in, with the root percent-encoded, where the older step samples use the local name.
3. **A hand edit before the world has started** is refused with a note. The surface pane starts the world as the persistence pane does when it reads the persistence compilation.
4. **A hand edit and Run again do not wait on the switch.** They are the author's own action in the surface pane. The switch stops only the sending for a persistence step. All three need a finished compilation, whether or not it is stale.
5. **A projection run says nothing of a read set**, so a projection is marked touched where its rows changed, and the chip says so in its title.
6. **A click on a target lists its rows** where the picked step holds results, and goes to the baseline as before where it holds none. The pane has a button to the baseline.
7. **The rows of a target are the rows whose predicate it is**, or that type a node with it, across every contract's rows after the step, counted once for each partition they are kept in. A promotion keeps a row in the partition of each source that holds the carrier, so the facility create's sector row counts 2, the facilities graph and the patch log's add graph, as the worker's own outcome counts it.
8. **The hand edit's graph is required** and is an IRI. A blank node is refused, since a removal could never match it, and a quad in both lists is refused as the contract refuses it.
9. **The first chain of journeys gives the facility as Turtle.** The form the facility's boundary shape gives has no `drawnUnder` for its drawdown and no booking branch code, which the promotion's path and the join read. The persistence journeys keep the form.
10. **Contract rows are ordered by key and then by run**, and a run that fails leaves the other's contracts whole and its own message in the status line.
11. **A world file is refused over the request limit the persistence pane checks**, 5 MiB as TriG, and for a reserved graph, a graph named by a blank node, a file with no quad, and a file that is not TriG.
12. **Browser build.** The installed Playwright browsers are build 1243 and the library asks for 1248. The runs here used links under `PLAYWRIGHT_BROWSERS_PATH` to the installed build, since a download was refused.

## Acceptance

One edit in the persistence simulator shows the rows it retracts and asserts in the surface simulator. The first journey loads the world file, creates a facility in the persistence pane, opens the surface pane and finds a result already held. It lists the 8 contracts, `drawdown-sector` asserts 2 rows, `facility-branch` links the facility to `branch-london`, the index is not kept, the canvas lights the touched contracts, and a click on the target `drawdown sector` lists its 2 rows. The request bodies the fake service received equal the fixture's, which the browser's own functions wrote and the workers answered.

## Results

Each result below is from the full output.

- `yarn workspace @lattice/config-studio run check` passed, 43 files and 777 tests.
- `mise run check:workers` passed, 382 tests.
- `mise run check:config-studio` exited 0, with 588 Python tests, the Java modules and the same 777 browser-code tests. The transform module ran 87 Java tests with none failing.
- `mise run check:identifiers` passed, 0 unresolved. `mise run check:published-decisions` passed.
- `mise run test:config-studio` ran 93 journeys. The first run failed 4. Two were the picker lists the branch changes, corrected here and passed. The expression editor journey passed alone. The column handle journey, TD-257, failed in the full run and once alone, and passed twice alone after.

## Placement

T0 for the app, its pure part, the fake service and its fixture. T1 for the facility sample's branch target and the world file, both generic lending content under `example.org`.

## The reviewer's re-run

The reviewer ran the checks again on 2026-11-28, with nothing else running. `check:config-studio` exited 0, with 588 Python tests, the app's 777 tests in 43 files, the authoring domain's 21, and the Java modules' surefire reports showing no failure (config-studio-authoring 9, config-studio-service 254, config-studio-writer 10, config-studio-transforms 80, including `BranchStepTest` and `SurfaceSimulatorJourneyTest`). `check:workers` passed 382, `check:identifiers` and `check:published-decisions` (6) passed, and the writing rules found nothing in this pack and the samples README. A full run of the journeys passed 92 of 93, the one failure the column handle's test that TD-257 records, which has now failed in each of the last four full runs. The reviewer read the screenshots of the pane, the lit canvas and the join after a branch is created, and removed a phrase from the placement above that did not belong in public text.
