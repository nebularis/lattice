<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC4g, the version check reads the catalogue of the root it checks

**Builds on:** [OD-RC4e](OD-RC4e.md), which passed the root to the catalog and the release register, and the catalogue reader's kept load.

## Invariant

`ontology_version_check.py` reads no catalogue at import. Which directories hold versioned documents, and which hold artefacts with a `.version`, come from the catalogue of the root being checked, wherever the tool is run from. A root with no catalogue, or one whose catalogue leaves a key out, gets the directories of the one README layout, `spec` and `vocab`, `shapes` and `projection`. With no `--root` and no catalogue above the working directory, the check ends in one `CATALOGUE` line.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC4g-01 | LATTICE's root / `conventions(root)` / the catalogue's `versioned` and `artefact-directories` | L1 | + |
| RC4g-02 | a root with no catalogue, run from LATTICE's root / `conventions(root)` / the README layout's directories, never LATTICE's catalogue | L1 | + |
| RC4g-03 | a root whose catalogue states `versioned = ["model"]` and no artefact directories / `requires_version_iri` / true under `model/`, false under `spec/`, and still true under `spec/` for LATTICE's root | L1 | + |
| RC4g-04 | a folder with no catalogue above it / `import ontology_version_check` in a new process / exits 0 | L1 | + |

RC4g-01 to RC4g-03 are `test_rc2_t4_the_versioning_check_reads_its_directories_from_the_conventions_of_the_root_it_checks`, and RC4g-04 is `test_rc4g_the_versioning_check_imports_with_no_catalogue_above_the_working_directory`, both in `tools/test_lattice_repo_catalogue.py`.

## Commands

```bash
mise run check:catalogue
mise run check:ontology-catalog
mise run check:ontology-versioning -- --base-ref main
mise run check:literate-outside-checkout
mise exec -- python -m pytest tools/test_ontology_release.py -q
```

A pass is no failure in each, and 10 passed for the suite outside a checkout, which tests the commit.

## What ran

Authored, not yet run as suites. By hand, from a folder with no catalogue above it, the module imported, `check_unversioned` and `check_release` over LATTICE returned nothing in 0.39 s, `main` over LATTICE with `--base-ref HEAD` exited 0 over 55 documents, `ontology_catalog.py check` and `ontology_releases.py check` over LATTICE exited 0, and `main` with no root printed one `CATALOGUE` line and exited 1.

## Deliberately not covered

A root with no catalogue still has no release and is told nothing about how a module is released, as before. The default directories are written in the tool, a choice the maintainer may replace with a refusal.

## Artefacts

`tools/ontology_version_check.py`, `tools/ontology_catalog.py`, `tools/ontology_release.py`, `tools/ontology_releases.py`, `tools/test_lattice_repo_catalogue.py`, `tools/test_ontology_version_check.py`.
