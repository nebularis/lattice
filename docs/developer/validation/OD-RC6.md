<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC6, the XML catalog generated from the repository catalogue

**Builds on:** [ADR-A159](../../architecture/decisions/ADR-A159-xml-catalog-from-the-repository-catalogue.md), which is Proposed, [ADR-A88](../../architecture/decisions/ADR-A88-ontology-import-resolution-for-consumers.md), [ADR-A121](../../architecture/decisions/ADR-A121-repository-catalogue.md), and the maintainer's answers of 2026-12-06 to RC6-Q1 (a), RC6-Q2 (b) with (c) on request, and RC6-Q3 (a) in the `improved-ontology-documentation` plan.

## Invariant

Every input of the XML catalog's generator is the repository catalogue's: the listed modules, the outside ontologies, and the catalogues a project extends. A project's catalog sends an extended catalogue's ontologies to their release tags and names no path of the machine that wrote it, or chains to the extended tree's own catalog where the project asks. LATTICE's XML catalog does not change by a byte.

## Decisions taken alone, for the maintainer's review

| Choice | Taken | Alternative | Cost of what was taken |
|---|---|---|---|
| An ontology document in no listed module (ADR-A159 decision 2) | It gets no entry and the check fails, naming it | It is catalogued anyway, or dropped without a word | A project's umbrella document or a scheme outside a module must join a listed module |
| A catalogue that lists no module | It has no list, and every document under `ontology/` is taken, as with no catalogue | Every document is a stray | A minimal catalogue that states only licences is not held to modules. An earlier test relies on this |
| No default outside ontologies | A root that states none has none | LATTICE's five as a default | A project restates the ones it imports. An extended catalogue's are carried |
| The latest release of an ontology's own IRI | Read from the register by version order | From the extended tree's documents | An unversioned import resolves to the latest released version, never to an unreleased one |
| The release name | `ontologies`, written once in `ontology_releases.py`, for every project | A key of `[conventions.release]` | A project's joint release is tagged `ontologies-vX.Y.Z` |

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC6-01 | a tree given a catalogue that lists its two modules / write and check / the entries are the same, and a document outside both is absent from the catalog and is one problem | L4 | +, - |
| RC6-02 | a document that imports SKOS / check, with and without the table / a problem without it, an entry and a pass with it | L4 | +, - |
| RC6-03 | a project that extends a tree with three releases in its register / write / an entry for each version at its tag, the ontology's own IRI at 1.10.0 and not 1.9.0, the extended catalogue's outside ontology, and no path of the machine. An import of an unreleased version is a problem | L4 | +, - |
| RC6-04 | the same with `next-catalog` / write, check and closure / one `nextCatalog` entry by a relative path, no release address, and the closure loads the extended ontology through the chain | L4 | + |
| RC6-05 | the extended tree absent / write and check from the command line / each exits 1 with one line saying where the tree was expected | L4 | - |
| RC6-06 | LATTICE / a fresh generation / equal to the committed catalog, with five outside ontologies read from the catalogue | L4 | + |

They are `test_rc6_01` to `test_rc6_06` in `tools/test_ontology_catalog.py`. A malformed table is refused by the reader at load, by the same rule as its other tables, and has no case of its own.

## One command

```bash
mise run check:ontology-catalog && mise run check:literate-outside-checkout
```

## Results, 2026-12-06, run by us in autonomous mode

| Command | Result |
|---|---|
| `mise run check:ontology-catalog` | 1396 passed, 1 skipped, and the XML catalog consistent |
| `mise exec -- python tools/ontology_catalog.py write` | 0 catalog files written, so LATTICE's catalog is unchanged |
| `mise run check:catalogue` | 22 modules and 19 tool packages agree, 9 known files |
| `mise run check:literate-outside-checkout` | RESULT-OUTSIDE |

## The two paths

`tools/bump_version.py` left LATTICE's release register out of its search for remaining pins by a path written in code, and now takes the path from the root's `[conventions.register]`. `tools/ontology_release.py` ran the catalog and register writers by a path under the root, which exists only in LATTICE, and now runs the ones beside it over the root it prepared. Neither has a test of its own in this slice. `mise run check:ontology-catalog` runs their existing suites.

## Deliberately not covered

Moving a project's pins when an extended catalogue releases (RC6-Q3, a later slice). A malformed-table case for the two new tables. A trial against Open CBAA, whose umbrella document, schemes, governance shapes and example sit outside any module and would each need a home under ADR-A159 decision 2. The release register's header (TD-278).

## Artefacts

`tools/ontology_catalog.py`, `tools/test_ontology_catalog.py`, `packages/lattice-repo-catalogue/python/src/lattice_repo_catalogue.py`, `repository-catalogue.md`, `tools/bump_version.py`, `tools/ontology_release.py`, ADR-A159, and the developer guide's section for a project that is not LATTICE.
