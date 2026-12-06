<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# lattice-repo-catalogue (Python)

Reads a [repository catalogue](../../../repository-catalogue.md), as [ADR-A121](../../../docs/architecture/decisions/ADR-A121-repository-catalogue.md) defines it. It finds the repository root, resolves a module's role or a root's name to its directory, states a project's conventions, and checks the catalogue against the tree. Python 3.14 or later, standard library only.

It is not published to a package index. Install it from this directory, or from the same directory of a fetched release, so each environment holds the version its branch pins:

```bash
python -m pip install ./packages/lattice-repo-catalogue/python
```

## Reading

```python
import lattice_repo_catalogue

catalogue = lattice_repo_catalogue.load()
catalogue.area("developer")                          # a root or a documentation area, by name
catalogue.module("instrument").directory("examples") # a module's role
catalogue.module("wording").files("shapes")          # a module's generated files, in order
```

`load()` finds the root from its argument, then the `LATTICE_ROOT` environment variable, then the nearest directory at or above the working directory that holds `repository-catalogue.md`, and never from a file's own location. It keeps what it read for each root until a file it read changes. A `CatalogueError` names the missing key and where to declare it.

A catalogue may extend another, named under `[catalogue.extends]` with the directory its tree is at. `catalogue.module("lattice:instrument")` is then a module of the extended catalogue, with paths that lead into its tree, and `catalogue.upstream("lattice")` is that catalogue. It is read only when asked for.

An installed package that needs a path under a catalogued root asks for the root by name and keeps the rest of the path itself, for example `catalogue.root / catalogue.area("platform") / "sparql-testkit"`.

## From the command line

```bash
lattice-repo-catalogue area developer
lattice-repo-catalogue paths instrument shapes
lattice-repo-catalogue check
lattice-repo-catalogue dump --json
```

## In a script under `tools/`

A script under `tools/` imports `lattice_repo_catalogue` as before. The module of that name beside it loads this package's source from its own tree, so a tool run from a checkout or from a fetched tree reads with that tree's reader and needs no install.

## Tests

`tools/test_lattice_repo_catalogue.py`, run by `mise run check:ontology-catalog`.
