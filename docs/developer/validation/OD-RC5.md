<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC5, the catalogue reader as a package

**Builds on:** [ADR-A121](../../architecture/decisions/ADR-A121-repository-catalogue.md) decisions 4, 5 and 8, the brief of OD-RC5 in the `improved-ontology-documentation` plan, and TD-54.

## Invariant

There is one source of the catalogue reader, the package `lattice-repo-catalogue` under `packages/`. A script under `tools/` reads with the reader of its own tree and needs no install, so the tools still run from a fetched tree (CAP-111). An installed package depends on the reader, asks it for a root by name, and writes no walk to the root and no catalogued root's path of its own. The reader's behaviour does not change, shown by its existing suite passing unchanged.

## Decisions taken alone, accepted 2026-12-06

The plan left three questions to the maintainer. The slice was built autonomously at the maintainer's word of 2026-12-06, and the maintainer accepted each answer below on 2026-12-06.

| Question | Taken | Why | Cost |
|---|---|---|---|
| How a package asks for its harness | The package asks the reader for the root by name, `catalogue.area("platform")`, and keeps the rest of the path itself. No catalogue entry for a harness | Four other packages already do this, the bypass scan already allows it, and a harness's build output is the package's own knowledge | The catalogue cannot say where a harness is. Its `reaches` entry still names the directory |
| What the tools under `tools/` import | A thin module stays, `tools/lattice_repo_catalogue.py`, which runs the package's source from its own tree. No importer changes | A tool run from a fetched tree must read with that tree's reader and with no install. An installed copy could be another checkout's or another version | The thin module finds the package's source from its own location, which is how it finds code in its own tree and never how it finds the repository root. It stays until the tools are themselves a package |
| Order | OD-RC5 before OD-RC4's `extends` chain | Nothing here needs it | None |

Two further choices. The source moved with `git mv`, so its history follows it. The package's version is 0.1.0, apart from the catalogue's `schema` number.

## What the slice found

The test of each tool package's declared reaches (RC3-T17) derived them from path literals, so a path built from `area(name)` was invisible to it. It now reads an `area` lookup as the root it names. Four packages then showed reaches their entries did not declare, which the catalogue now states: `testing/studio_harness` (`apps/config-studio`, `deployment/compose`, `workers/src`), `wording_assembler` (`contracts/document`), `mork_rdf` (`contracts/config-studio`) and `v_rig` (`contracts/v-rig`, `spikes/isabelle-layers`).

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC5-01 | the module under `tools/` / imported / its functions are compiled from the package's source in the same tree | L1 | + |
| RC5-02 | the module under `tools/` / run as a script with `area developer` / prints `docs/developer` | L4 | + |
| RC5-03 | this environment / `import lattice_repo_catalogue` from outside `tools/` / the file is this checkout's package source | L0 | + |
| RC5-04 | each of the Jena kit, the dotNetRDF kit and the transform engines, with no override / its harness lookup / the path is under the root the catalogue calls `platform`. Outside a repository, `available()` is false and the lookup raises the reader's error | L1 | +, - |
| RC5-05 | the bypass scan / its known list / names none of the three packages | L1 | + |
| RC3-T17 | every tool package / reaches derived from its code, `area` lookups included / equal its catalogue entry | L1 | + |

RC5-04 skips the dotNetRDF case where that kit's package is not installed, which is so in an environment bootstrapped without `bootstrap:testing-dotnetrdf`.

## One command

```bash
mise run check:ontology-catalog
```

It runs `tools/test_lattice_repo_catalogue.py` among the catalogue's suites. `mise run check:catalogue` reports nine known files on the bypass scan.

## Results, 2026-12-06, run by us in autonomous mode

| Command | Result |
|---|---|
| `mise run bootstrap:python`'s install of the new package, by `pip install -e ./packages/lattice-repo-catalogue/python -e "./tools/testing/jena[test]" -e "./tools/mork_transforms[test]"` | installed |
| `mise exec -- python -m pytest tools/test_lattice_repo_catalogue.py tools/test_hooks.py -q` | 219 passed, 1 skipped (RC5-04 for dotNetRDF, not installed here) |
| `mise run check:catalogue` | 22 modules and 19 tool packages agree, 9 known files |
| `mise run check:ontology-catalog` | 1383 passed, 1 skipped, before the thin module's last change. Its own two suites were rerun after it |
| `mise run check:import-guard`, `check:python-root`, `check:licences`, `check:workers` | each passed |
| `mise exec -- python -m pytest tools/mork_transforms tools/testing/jena/tests -q` | 5 passed, 17 skipped, since neither jar is built in this checkout |

Not run: the Jena, dotNetRDF and transform suites against a built kit, and `mise run check:portability`, which fails on four test files of `tools/v_rig` that this slice does not touch.

## Deliberately not covered

The four packages that reach the reader by putting `tools/` on the path, `v_rig`, `mork_rdf`, `wording_assembler` and `testing/studio_harness`, which can now name the package as a dependency. The workers' and a spike's own walks to the reader's file. The remaining nine files of TD-54. Publishing the package to an index.

## Artefacts

`packages/lattice-repo-catalogue/python/` (`pyproject.toml`, `README.md`, `src/lattice_repo_catalogue.py`), `tools/lattice_repo_catalogue.py`, the three packages' harness lookups and `pyproject.toml` files, `mise.toml`, `repository-catalogue.md`, `tools/lattice_repo_catalogue_exceptions.txt`, TD-54.
