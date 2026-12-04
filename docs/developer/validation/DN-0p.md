<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: DN-0p, the design-time compilers outside a checkout

**Builds on:** section 7 of the architecture description sketch, and the `dotnet-services` plan's DN-0p row.

## Invariant

A project that is not LATTICE can install a design-time compiler from LATTICE's tree at a release, into a clean Python environment with the packages the compiler depends on, and run it over a configuration held in a folder with no LATTICE checkout above it. The output is byte-equal to the output of the same compile inside the checkout. Where a compiler or one of its commands cannot do this, the assumption it makes of a checkout is named, with its file and line, and the test records it as a strict expected failure, never a skip. No source under `tools/persistence/src` and no compiler's generated output changes in this slice.

## Test cases

The tree of the current commit stands in for the tree at a tag. `A` is the environment holding the persistence compiler and its caller library with their declared dependencies. `B` is the environment holding every compiler the suite runs, with the persistence compiler's `test` extra.

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| DN0p-01 | the persistence compiler installed in `B`, `baseline-single-class.ttl` and the specification in a folder outside / `persistence compile`, then `instantiate` / both exit 0, SPARQL files are written, and the compiled profile and every `.rq` file are byte-equal to the checkout's | L5 | + |
| DN0p-02 | the same configuration / `persistence hygiene` and `persistence gaps` / both exit 0 | L5 | + |
| DN0p-03 | the identity-minting fixture / `persistence compile`, then `export-recipes` / recipes are written and byte-equal to the checkout's | L5 | + |
| DN0p-04 | `A`, with no extra / `persistence compile` / exits 0 | L5 | - (expected failure, `pyshacl` is imported and not declared) |
| DN0p-05 | `B` / `persistence export-recipes --vectors` / exits 0 | L5 | - (expected failure, `lattice_minting` is imported and not declared) |
| DN0p-06 | `B` / `persistence witness` / exits 0 | L5 | - (expected failure, the checkout is found by counting the parents of `__file__`) |
| DN0p-07 | the vocabulary resolver in `B`, `temporal-handover.ttl` outside / resolve at 2026-08-01 / the scheme is `handover-scheme-v2`, as in the checkout | L5 | + |
| DN0p-08 | the surface compiler in `B`, `employment-job-family.ttl` outside / `surface compile --verify-determinism --parity --now` / exits 0 and every written module is byte-equal to the checkout's | L5 | + |
| DN0p-09 | the MORK compilers in `B`, `interval-containment.ttl` outside / `compile-condition` with the sparql, shacl and swrl backends / the artefact is byte-equal to the checkout's | L5 | + |
| DN0p-10 | `mork_rdf` in `B`, a mapping, a vocabulary and a copy of MORK's specification, shapes and the foundation specification outside / `compile_scheme` given a `MorkLayer` read from the copy / the compiled text is byte-equal to the checkout's, which uses `layer.load()` | L5 | + |
| DN0p-11 | the same inputs and no `MorkLayer` / `compile_scheme` / completes | L5 | - (expected failure, `layer.load()` needs the catalogue reader and a checkout) |

Every test runs with the project's folder checked to have no `repository-catalogue.md` and no `.git` at or above it, and with `LATTICE_ROOT`, `PYTHONPATH` and `VIRTUAL_ENV` removed from the process environment. The tests that pass assert the output is not empty. The suite skips nothing.

## One command

```bash
mise run check:compilers-outside-checkout
```

It needs `git`, the package index for `rdflib`, `pyshacl`, `pyoxigraph` and their dependencies, and a base temporary folder outside the repository. It is on demand and no part of `check`.

## The compilers a consuming project needs

Measured by installing each from the exported tree and by reading its `pyproject.toml` and source. A line reference is to the tree of this commit.

| Compiler | Lives in | Package and command | Declared dependencies | What it assumes of a LATTICE checkout | Result |
|---|---|---|---|---|---|
| Persistence | `tools/persistence`, with `packages/persistence/python` | `lattice-persistence-compiler`, command `persistence` (`compile`, `instantiate`, `export-recipes`, `hygiene`, `gaps`, `witness`) | `lattice-persistence`, `rdflib>=7,<8` | (1) `witness.py:47` imports `pyshacl` at the top and `cli.py:54` imports `witness`, so every subcommand fails to start where `pyshacl` is missing. `pyproject.toml` declares `pyshacl` in the `test` extra only. (2) `persistence witness` reads the specification, shapes, examples and witness folders of the checkout (`witness.py:60-66`), from `PACKAGE_DIR.parents[3]`. (3) `export-recipes --vectors` imports `lattice_minting` (`recipes.py:279-282`), which `packages/minting/python` provides and no `pyproject.toml` declares. (4) `lattice-persistence` is a bare name, so it resolves only where its folder is named in the same `pip install` command, and from no index | compile, instantiate, export-recipes, hygiene and gaps pass outside, byte-equal. Blocked: the command with declared dependencies only (1), `witness` (2), `--vectors` (3) |
| Vocabulary | `tools/vocabulary` | `lattice-vocabulary-resolver`, a library with no command, `vocabulary.resolver.resolve` | `rdflib>=7,<8` | None found. The sources read no file of the checkout | passes, same scheme as the checkout |
| Eligibility (the MORK compilers) | `tools/mork_compilers` | `mork-compilers`, no console script, run as `python -m mork_compilers.cli compile-condition` or `check-classes` | `rdflib>=7,<8`, `lattice-vocabulary-resolver>=0.1,<0.2` (a bare name, as for Persistence) | (1) `engines.py:37` imports `pyoxigraph`, which no dependency list names. Nothing the command line reaches imports `engines`, so `compile-condition` runs without it. (2) `check-classes` asks a JVM jar whose default path is the parents of `__file__` plus `platform/reasoning-testkit/target` (`reasoning.py:46-49`), and `LATTICE_REASONING_TESTKIT` overrides it. The jar is built from the checkout's `platform/`, so a project has no way to get it | `compile-condition` passes, byte-equal. `check-classes` not run, it needs the jar (2) |
| Surface | `tools/surface` | `lattice-surface-compiler`, command `surface` (`compile`, `check`, `parity`, `mork`, `lower`, `maintenance`) | `rdflib>=7,<8`, `lattice-vocabulary-resolver>=0.1,<0.2`, `lattice-persistence-compiler` (all bare names) | `parity --shared-corpus` reads each contract file under `--root`, default `.` (`parity.py:258-265`, `cli.py:421-422`), so it needs the corpus's layout. `compile --parity` needs nothing. The package also ships its two test modules inside `src` (`test_surface.py:76`, `test_maintenance.py:193` count the parents of `__file__`), which are never imported by the command | compile with `--verify-determinism --parity` passes, byte-equal. `check`, `mork`, `lower`, `maintenance` and `parity --shared-corpus` not run |
| MORK RDF mappings | `tools/mork_rdf` | `lattice-mork-rdf`, a library, `mork_rdf.compile_scheme` | `rdflib`, `pyshacl`, `pyoxigraph` | `compile_scheme` validates against MORK's shapes through `layer.load()` unless given a `MorkLayer` (`compile.py:1083-1085`). `load()` imports `lattice_repo_catalogue`, a module of the checkout's `tools/` folder that no package provides, then reads the checkout's `ontology/mork` and `ontology/foundation` (`layer.py:26-48`) | passes given a `MorkLayer` built from the project's own copy of those files, byte-equal. Blocked without one (DN0p-11) |
| MORK XML and JSON transforms | `tools/mork_transforms` | `lattice-mork-transforms`, a library | `rdflib`, `lattice-mork-rdf` | Inherits the `mork_rdf` assumption through its compile. Running a transform needs `java` and a jar built from the checkout's `platform/mork-transforms`, found from `LATTICE_MORK_TRANSFORMS`, `LATTICE_ROOT` or the nearest folder with the catalogue file (`engine.py:12-28`) | not run |
| Wording assembler | `tools/wording_assembler` | `lattice-wording-assembler`, a library | `rdflib`, `pyshacl`, `mork-compilers` | Loads its specification and shapes through the catalogue reader by default (`layer.py:26-48`, `assemble.py:255`). Each entry point takes a `Layer` to use instead (`assemble.py:277`, `:286`), as `mork_rdf` takes a `MorkLayer` | not run. It would pass given a `Layer` and be blocked without one, as `mork_rdf` is |
| SPC toolchain | `tools/spc/python` | `spc-toolchain`, command `spc` (`parse`, `compile`, `verify`, `pipeline` and others), built with `hatchling` | `rdflib`, `parsimonious`, `requests`, `click`, `pyyaml`, `isodate`, `jsonschema`, `pyrml` | `verify` and `pipeline` need a Fuseki server, and `--tbox` defaults to `ontologies/spc_core.ttl` under the working directory (`cli.py:96`, `cli.py:197`), a file the package does not ship (it holds `spc/ontologies/spc.owl.ttl`). The repository holds no ProcessLE source to run it over | installs from the exported tree and `spc --help` lists its commands. No compile was run, for want of an input |
| MORK community tooling | `tools/mork` | `mork-communities` | `pyshacl`, `numpy`, `networkx`, `langchain-core` and others | A tool for discovery and projection, not a compiler of a project's configuration | not read further |
| Reference semantics of Eligibility | `tools/reference/eligibility` | `lattice-reference-eligibility`, no dependency | none | Hand-written reference for differential tests, not a compiler | not applicable |

Of the four kinds the slice named, only Persistence has a command that fails on a fresh install, and the cause is an undeclared dependency (A1). Its compile, instantiate, export-recipes, hygiene and gaps commands read nothing of the checkout. Vocabulary, Eligibility and Surface compile without a checkout. The wording assembler and `mork_rdf` need a layer passed in, or the checkout.

## Assumptions found

| ID | Assumption | Where | Effect outside a checkout | Possible fix, not made here |
|---|---|---|---|---|
| A1 | `pyshacl` is a runtime import, declared in the test extra | `tools/persistence/src/persistence/witness.py:47`, `cli.py:54`, `tools/persistence/pyproject.toml` | the `persistence` command exits 1 on any subcommand with `ModuleNotFoundError` | declare `pyshacl` as a dependency, or import `witness` where `cmd_witness` runs |
| A2 | the checkout's folders are found by counting the parents of `__file__` | `witness.py:60-66` | `persistence witness` raises `FileNotFoundError` for a path above the environment | find the root as the catalogue reader does, or take the paths as arguments. The command checks LATTICE's own witnesses, so it may be meant for a checkout only |
| A3 | the minting library is imported on demand and declared nowhere | `recipes.py:279-282`, `packages/minting/python/pyproject.toml` | `export-recipes --vectors` raises `RuntimeError` naming a bootstrap task | declare the library as an extra of the compiler |
| A4 | a sibling package is named, with no version source | `tools/persistence/pyproject.toml`, `tools/surface/pyproject.toml`, `tools/mork_compilers/pyproject.toml`, `tools/wording_assembler/pyproject.toml` | each installs only where the sibling's folder is named in the same command, and never from an index | a decision of the maintainer, since it needs a place the packages are published or a stated install recipe |
| A5 | an import with no declared dependency | `tools/mork_compilers/src/mork_compilers/engines.py:37` (`pyoxigraph`) | none for the command line, since nothing it reaches imports the module | declare it in the `test` extra |
| A6 | a JVM jar is looked for in the checkout's `platform/` | `tools/mork_compilers/src/mork_compilers/reasoning.py:46-49`, `tools/mork_transforms/src/mork_transforms/engine.py:12-28` | `check-classes` and the transform engines cannot run | publish the jars or let the project name them. `LATTICE_REASONING_TESTKIT` and `LATTICE_MORK_TRANSFORMS` exist already |
| A7 | the repository catalogue reader is used as a library and no package provides it | `tools/mork_rdf/src/mork_rdf/layer.py:26-48`, `tools/wording_assembler/src/wording_assembler/layer.py:26-48` | `compile_scheme` without a `MorkLayer` raises `RuntimeError`, and the wording assembler does the same without a `Layer` | give the layer a way to be read from a path, or ship the files as package data. A project can pass its own `MorkLayer` today |
| A8 | the default `--tbox` is a path relative to the working directory | `tools/spc/python/src/spc/cli.py:96`, `:197` | `spc verify` and `spc pipeline` look for a file the package does not ship | ship `spc.owl.ttl` as package data and default to it |

## Decided by the maintainer, 2026-12-04

- `persistence witness` is an internal check of the compiler's own fixtures. It runs in a LATTICE checkout alone, and its expected failure outside one is a limit we keep.
- The witness module is to be imported only when that subcommand runs, so the command starts with its declared dependencies. That fix changes the compiler's source and is proposed to the `multi-store-architecture` unit. When it lands, the expected failure of the bare install passes and its mark is removed.
- How `mork_rdf` and the wording assembler find their layer outside a checkout waits until a project needs them there.

## Artefacts

`test/compilers-outside-checkout/` (`README.md`, `conftest.py`, `outside_support.py`, `test_compilers_outside_checkout.py`) and `mise.toml` (the task `check:compilers-outside-checkout`). `docs/developer/status/dotnet-services.md` for the row. No source under `tools/` and no generated output changes.

## Deliberate non-coverage

The test installs `mork_transforms` and the wording assembler in no environment and runs neither, since the first needs a JVM jar the checkout builds and the second has no fixture in this slice and needs a `Layer` built from the project's copy of the wording, MORK and foundation files, as `mork_rdf` does. SPC has no input in the repository to compile, and its `verify` and `pipeline` need a Fuseki server. `check-classes` needs the reasoning jar. The Surface commands other than `compile` are not run outside. The test does not export a tag, only the current commit, so the pin of a release is not tested. It does not run the compilers' own test suites against the installed copies. It does not run on Windows. A mutation probe of the byte comparison, which the validation gate asks the maintainer to name, has not been run.

## Handoff

**Built and run on 2026-12-04 in a cloud session** on `claude/dn-0p-compilers-outside-checkout`, from commit `307ab0d0`, Python 3.14.10, rdflib 7.6.0 and pyshacl 0.40.2 in the installed environments. Autonomous mode. Nothing is committed.

| Command | Result |
|---|---|
| `mise run check:compilers-outside-checkout` | 7 passed, 4 xfailed, 0 failed, 0 skipped, about 35 s. The two environments take about 23 s of it |
| the four expected failures with `--runxfail` | each fails with the error its reason names. DN0p-04 `ModuleNotFoundError: No module named 'pyshacl'`, DN0p-05 `RuntimeError: vector generation needs packages/minting/python installed`, DN0p-06 `FileNotFoundError` for `ontology/persistence/shapes/constraints.ttl` under the environment folder, DN0p-11 `RuntimeError: the repository catalogue reader is not importable` |
| `mise run check:licences` | 4 passed |
| `mise run check:catalogue` | passed, 22 modules and 19 tool packages agree with the tree |
| `mise run check:python-root` | 356 tests OK, then the phase 8 conformance passed |
| `mise run check:portability` | fails with 11 problems, all in files this slice does not touch (`tools/v_rig`, `benchmark/ledger-credit-kinds-jvm`, `tools/bootstrap_erlang.py`, `tools/test_hooks.py` and others). It reports the same 11 with this slice's files set aside |

The first manual run of the persistence command from an installed copy failed with `ModuleNotFoundError: No module named 'pyshacl'`, which is A1, and it passed after the `test` extra was installed. The compiled profile and the 11 `.rq` files of `baseline-single-class.ttl` were identical to the checkout's by `diff -r`.

Not run: `mise run check`, the persistence suites, and the knowledge, roadmap and agent-guidance tasks. The index answered the question of installing a compiler outside a checkout only with CAP-50, CAP-52 and CAP-62, so no entry says what a project outside the checkout may assume. That is a register gap for the maintainer to place.

## Results

Maintainer to fill at verification.
