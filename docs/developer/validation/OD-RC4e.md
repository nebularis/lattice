<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC4e, the root passed through to the catalog and the release register

**Builds on:** the [sketch of the literate tools in another project](../sketches/literate-tools-in-other-projects.md), RC4-Q5 above all, the brief of OD-RC4e in the `improved-ontology-documentation` plan, the 2026-12-06 addendum of [ADR-A121](../../architecture/decisions/ADR-A121-repository-catalogue.md), and the [Validation Pack of OD-RC4d](OD-RC4d.md), whose two remaining expected failures this slice turns green.

## Invariant

`tools/ontology_catalog.py` and `tools/ontology_releases.py` take their default root from the catalogue reader when `main` runs, and `--root` wins. `tools/extract_bumped.py` passes the root it found to both. The release register is written to `path` under `[conventions.register]` in the root's catalogue, and links each file as `raw` filled with the release's tag and the file's path, and the reader refuses a malformed table at load. With no such table, `ontology_releases.py write` and `check` end in one `CATALOGUE` line naming the table and the catalogue file, exit 1, and `extract_bumped.py` fails after it. A root whose catalogue states no licence gets the same one line from `ontology_catalog.py`. The two MORK examples that imported `Mork#` import the Mork ontology IRI, and `KNOWN_DEFECTS` is gone. LATTICE's catalogue states today's register and address, so no file LATTICE generates changes by a byte.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC4e-01 | LATTICE's catalogue, and a project's / `register` / LATTICE's register path and raw template, and the project's | L3 | + |
| RC4e-02 | a `register` table missing `raw`, with an unknown key, a path that is not `.md`, absolute, holds `..` or is not a string, a `raw` without `{tag}` or `{path}`, or with a stray placeholder / `load` / `CatalogueError` naming the fault | L3 | - |
| RC4e-03 | a catalogue with no `[conventions.register]` / `register` / `CatalogueError` naming the table and the catalogue file | L3 | - |
| RC4e-04 | a root whose catalogue names its own register and address / `ontology_releases.main write`, then `check` / the register at that path with the `documents` licence and the filled address, none at LATTICE's path, and the check passes | L3 | + |
| RC4e-05 | a root whose catalogue names no register / `ontology_releases.main write` and `check` / exit 1 and one `CATALOGUE` line naming the table, and no register written | L3 | - |
| RC4e-06 | a root with a catalogue of its own and the working directory inside it / `ontology_catalog.main write`, then `check`, with no `--root` / the catalogs carry that catalogue's `data` licence, and the check passes | L3 | + |
| RC4e-07 | a root whose catalogue states no licence / `ontology_catalog.main write` and `check` / exit 1 and one `CATALOGUE` line naming `[conventions.licences]` | L3 | - |
| RC4e-08 | a root / `extract_bumped.write_args` / the catalog tool, then the register tool, each with `--root` and that root, then `write` | L3 | + |
| RC4e-09 | the invented project, committed after extraction / `extract_bumped.py --layer-target widget --increment patch` from the exported tree / the version moves to 0.1.1, the catalog and one `ontology-releases.md` are inside the project, the register carries `CC-BY-4.0`, no file of the project names `nebularis`, and the tree's catalog and register are unchanged | L5 | + |
| RC4e-10 | the invented project / `ontology_catalog.py --root . write`, then `check`, from the exported tree / the catalog carries `Apache-2.0` and the check passes | L5 | + |

RC4e-01 to RC4e-03 are `test_rc4e_01` to `test_rc4e_03` in `tools/test_lattice_repo_catalogue.py`, RC4e-04 and RC4e-05 the two `test_rc4e_` cases in `tools/test_ontology_releases.py`, RC4e-06 and RC4e-07 the two in `tools/test_ontology_catalog.py`, RC4e-08 the one in `tools/test_bump_version.py`, and RC4e-09 and RC4e-10 the version bump and catalog check cases of `test/literate-outside-checkout/`, which were strict expected failures under TD-276. The catalog's tests read `check` as a list of problems, and its known defect test is gone with the list. The VER1 fixture in `tools/test_ontology_release.py` states a register, since the register needs one.

## Commands

Authored, not yet run.

```bash
mise run check:literate-outside-checkout
mise run check:ontology-catalog
mise run check:catalogue
mise run check:ontology-versioning -- --base-ref main
```

The first runs on a tree where this change is committed, since the suite tests the commit. A pass is 10 passed, 0 xfailed, 0 failed, 0 skipped. The second runs `tools/test_lattice_repo_catalogue.py`, `tools/test_ontology_catalog.py`, `tools/test_ontology_releases.py`, `tools/test_bump_version.py` and the VER1 tests among its suites, then `ontology_catalog.py check`, which passes with `ontology catalog consistent` and no known defect. The third passes with the reader's summary line, 13 known files on the bypass scan now that `tools/ontology_releases.py` reads its register from the catalogue, and no problem. The fourth names nothing, since the two MORK examples carry no version IRI and lie outside every versioned and artefact directory.

## Deliberately not covered

The register's header, which is LATTICE's (TD-278). The catalogue `ontology_version_check.py` loaded at import is OD-RC4g's.

## The proofs and reference roots (added 2026-12-06)

The maintainer answered the open question with a table. `[conventions.formal]` states `proofs` and `reference`, the extractor takes each from the catalogue above the README when its flag is not given, and `extract_bumped.py`, the literate hook and `check_formal_freshness.py` no longer write either path. `check_formal_freshness.py` left the bypass list, which holds 12. `test_rc4e_04` and `test_rc4e_05` in `tools/test_lattice_repo_catalogue.py` hold the table, and the suite outside a checkout extracts Eligibility and Ledger with no flag. By hand, both extracted with `--check` and no flag, and the freshness check reported 3 artefacts consistent.

## Artefacts

`repository-catalogue.md`, `tools/lattice_repo_catalogue.py`, `tools/lattice_repo_catalogue_exceptions.txt`, `tools/ontology_catalog.py`, `tools/ontology_releases.py`, `tools/extract_bumped.py`, their tests, `ontology/mork/examples/Governance/GovernanceAndVersioning.ttl`, `ontology/mork/examples/Zoo/PropertyGeneration.ttl`, `test/literate-outside-checkout/` (the test file, its `README.md` and the project's catalogue), `mise.toml`, `tools/README.md`, the developer guide, CAP-19, the 2026-12-06 addendum of ADR-A121, TD-54 and TD-278.
