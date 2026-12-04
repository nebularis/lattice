<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-V1, the import dialog on the real stack, and the suites no slice ran

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-V1, run on 2026-12-02 in autonomous mode, on the unit's branch at `437e38a8`, from the SVA-V1 row of [the plan](../plans/studio-visual-authoring.md).

## Invariant

The import dialog does through the real service, worker and store what it does against the fake service. A workspace's baseline names its imports, the list shows each as missing until a fence job has digested its document and the writer has held it, and a reload reads what is held back from the store. The suites that no slice ran are run, and a failure is recorded with what caused it.

## What changed

- **The journey**, `apps/config-studio/e2e-stack/stack.spec.ts`, the test "the imports of a baseline are listed as missing, the plan shows how each resolves, and confirming holds the resolved one in the store". It makes a workspace from the author's own Turtle whose baseline imports two generic ontologies, under IRIs of `example.org` made for the run. Both are listed as missing, with "2 imports are not held.". The dialog is given one ontology file, an unrelated ontology file and a catalog that maps the second import to `b.ttl`, which is not given. The plan has three rows, the first import "from a dropped file" and the second "missing", the problems list names the catalog's mapping to `b.ttl`, and the status reads "1 to hold now, 0 already held, 1 missing.". Nothing is shown as held before confirming. Confirming runs a fence job in the worker and one request to the service, and the dialog closes. The list shows one held and one missing, with "1 import is not held.". A reload shows the same, read from the store. The ontologies and the catalog are made in the test, as the fake-service journey makes them.
- The header comment of the file names the new journey. Nothing else in the app, the service or the harness changed.

## Where the real stack differs from the fake service

- The journey cannot assert what the service received, as the fake journey does with `fake.holds` and `fake.saves`. It asserts what the author sees, and the reload reads the held import back from the store.
- A job is asynchronous on the real stack, so the dialog closing waits up to 60 seconds and the first list up to 30.
- The IRIs carry the run's timestamp, so a store that keeps earlier runs never holds an import under the same IRI, and the row names are matched with a pattern.

## Choices the brief did not settle

1. **The run's Playwright build.** The installed browsers under `/opt/pw-browsers` are build 1243 and the checkout's Playwright asks for 1248, so every fake-service journey failed at once on the first run. `PLAYWRIGHT_BROWSERS_PATH` was set to a folder in the session's scratchpad and `yarn playwright install chromium` was run once there. Nothing in the repository depends on it.
2. **The two failing real-stack tests were left as they are.** See the results. Where the fix belongs is a design decision, and the options are below.

## Results

Each result below is from the full output.

- **`mise run test:config-studio-browser`**, first run, without the browser path set, exit 1. Every fake-service journey failed in milliseconds with `browserType.launch: Executable doesn't exist at /opt/pw-browsers/chromium_headless_shell-1248`. Not counted below.
- **`mise run test:config-studio-browser`**, second run, with the browser path set, exit 1 after 490 seconds.
  - The fake-service suite, 101 passed, 3 skipped, in 6.6 minutes, 0 failed.
  - The real-stack suite, 2 passed and 2 failed in 33.3 seconds, in the order they ran.
    - failed, "an author edits, sees the compiler's refusal, fixes it and compiles"
    - failed, "an author tests an interval condition and reads how a contract resolves, against the real engines"
    - passed, "the broker lets a browser in only as its principal, with the session's key, and onto its own tab's topics only"
    - passed, "the imports of a baseline are listed as missing, the plan shows how each resolves, and confirming holds the resolved one in the store", the journey added, 4.2 seconds.
- **Why the two failed.** The browser topology starts no run worker (`run_workers` is 0), so the service warns "No worker consumes lattice.studio.runs.interactive" and "No worker consumes lattice.studio.runs", and the page shows the warnings in a `role="status"` banner (`StartWarnings`, from the studio-worker-liveness plan). The first test's `getByRole("status")` then matches the banner and the validation chip, which is a strict mode violation at line 31. The second test's `getByRole("status").first()` is the banner and not the validation's, so `/violation/` is never found, at line 73. Neither failure touches the code of this unit's slices. They are the first run of the two older tests since the banner was added.
- **An experiment, not a fix.** The real-stack suite was run alone against a topology started as the harness's browser topology with `run_workers=1`, from a script outside the repository. All four tests passed, in 32.0 seconds, the two failed tests among them. The banner is the only cause that run found.
- **`mise run studio:liveness`**, exit 0, 5 passed, 13 warnings (a deprecation in `langsmith`), in 90.36 seconds.
- **`mise run studio:integration`**, exit 0, 5 passed, 16 deselected, 13 warnings, in 107.06 seconds.
- **What was left behind.** After each run no studio process, container, port or run folder of the harness remained, and `.build/studio-harness` held only its `_cache` of downloaded jars. Erlang's `epmd` stayed after the runs (PDD-25) and was stopped with `epmd -kill`. There is no Docker daemon in this session, so the `compose` runner was not used.
- `mise run check` was not run, as the brief says. The writing rules were not run as a task.

## The maintainer's choice of 2026-12-02

The maintainer chose options 1 and 2 together.

- **A run worker in the browser topology.** `browser.py` in the studio harness starts `Topology(name="browser", run_workers=1)` and packages `config-studio-transforms` with the service and the writer, so the suite runs on the stack `studio:up` starts and no queue lacks a consumer.
- **The validation pill is named.** `ValidationPill` in `apps/config-studio/src/ui/Workspace.tsx` gives each of its states `aria-label="Validation"`. The two older real-stack tests and the fake-service journey "a field's options and their meanings come from the ontology, and a change is validated unsaved" read it as `getByRole("status", { name: "Validation" })`, so a banner never matches them.

### The runs after the choice

- **`mise run test:config-studio-browser`**, exit 0, in 513.5 seconds. The fake-service suite, 101 passed and 3 skipped, in 5.8 minutes. The real-stack suite, 4 passed in 33.0 seconds:
  - an author edits, sees the compiler's refusal, fixes it and compiles
  - an author tests an interval condition and reads how a contract resolves, against the real engines
  - the broker lets a browser in only as its principal, with the session's key, and onto its own tab's topics only
  - the imports of a baseline are listed as missing, the plan shows how each resolves, and confirming holds the resolved one in the store
- **The fake-service journey whose locator was scoped after that run**, run alone with `yarn playwright test -g`, 1 passed.
- **What was left behind.** No studio process, port or run folder of the harness remained, and `.build/studio-harness` held only its `_cache`. Erlang's `epmd` stayed (PDD-25) and was stopped.
- The vite server printed "ResizeObserver loop completed with undelivered notifications" 8 times during the fake-service suite. No journey failed on it.

## Placement

T0

## `mise run check` on the branch

The reviewer ran `mise run check` on 2026-12-02, alone, with Elixir 1.17.3 installed in the session and `MISE_DISABLE_TOOLS` lifted so `check:spc` runs. mise stops a run at its first failed task, which was `check:knowledge`, so the reviewer then ran each of the 37 tasks `check` depends on, one by one. 34 passed:

- the runtimes: `check:python-root`, `check:workers` 414, `check:java` (build success), `check:frontend`, `check:spc` (which runs no test, TD-271), `check:persistence` 4949, `check:persistence-library` 136, `check:minting` 82
- MORK and the compilers: `check:mork` 506, `check:mork-rdf` 394, `check:mork-transforms` 8, `check:mork-compilers` 195 with 39 subtests, `check:reference-eligibility` 81, `check:wording-assembler` 20, `check:vocabulary` 17
- the ontologies: `check:ontology-catalog` 1326, `check:ontology-versioning`, `check:owl-profile` 5, `check:reasoning-isolation`, `check:import-guard`, `check:formal-freshness`, `build:mtp` and `check:mtp`
- the repository: `check:catalogue`, `check:licences` 4, `check:identifiers`, `check:agent-guidance` 11, `check:published-decisions` 6, `check:site-sections` 6, `check:hooks` 56, `check:vyvid-binding` 32, `check:skills`, `check:testing-requires` 3

Three failed, each on content `main` holds unchanged:

- `check:knowledge`, 4 of 30, naming STD-142, STD-330, STD-335 to STD-337, MEC-107 and MEC-108, rows `main` added or changed and this branch did not.
- `check:tutorial-snippets`, two excerpts of the tutorial that no longer match `ontology/applied/classification` and `ontology/ledger/examples`, each file the same as `main`'s.
- `check:portability`, 10 files without a named encoding, each the same as `main`'s.
