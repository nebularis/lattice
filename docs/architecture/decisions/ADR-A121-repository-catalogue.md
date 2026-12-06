---
published: true
---
<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A121: The repository catalogue

**Status:** Published, 2026-10-19. Accepted 2026-10-17.
**Described in:** [Repository catalogue](../../../repository-catalogue.md)
**Date:** 2026-10-16
**Supersedes:** none
**Related:** [ADR-A01](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A01-layer-dependency-order.md) (layer order),
[ADR-A29](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A29-repository-toolchain-and-environment-boundary.md) (`mise`),
[ADR-A77](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A77-repository-topology-and-documentation-governance.md) (topology),
[ADR-A88](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A88-ontology-import-resolution-for-consumers.md) (the XML catalog),
[ADR-A117](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A117-agent-guidance-and-skill-library.md) (agent guidance),
[ADR-A126](ADR-A126-literate-specification-layout-and-grammar.md) (README layout),
[ADR-A127](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A127-published-architecture-decisions.md) (published decisions and the site)

## Context

Code, tests, `mise` tasks, documents and agent skills each carry their own copy of where things live in
the repository. Each copy is written by hand, and nothing checks that the copies agree or that the paths
still exist. Measured on 2026-10-09, there were 144 Python path constructions naming `ontology` in 50
files, 45 `mise.toml` lines naming an `ontology/` or `tools/` path, and 474 Markdown references of the form
`ontology/<module>/<spec|shapes|vocab|examples>` in 126 files.

Some of this is a contract that lives nowhere authoritative.

- **Extraction contracts.** `literate_extract.py` writes `turtle-shapes` blocks to shape files named on
  its command line, so Instrument's list of three shape files is repeated in four tests.
- **Versioned directories, proof roots and the layer order** are constants in `ontology_version_check.py`,
  `check_formal_freshness.py` and `import_guard.py`.
- **Module layouts differ.** Party has no `examples/`, Vocabulary no `vocab/`, Persistence two spec
  documents and two shape documents, and the applied modules sit two levels below `ontology/applied/`.

Projects built on LATTICE need to find LATTICE's specifications and shapes from outside this repository,
and each would otherwise copy LATTICE's layout into its own code. Both LATTICE and those projects develop in
parallel in several git worktrees, each with its own `.venv`.

The name needs care. ADR-A88's OASIS XML catalog (`ontology/catalog-v001.xml`) maps ontology IRIs to files.
This catalogue answers a different question, where the artefact with a given role lives.

## Decision

1. **One catalogue in two kinds of file.** A root file, `repository-catalogue.md`, holds the repository's
   roots, the conventional layout of an ontology module and of a tool package, the layer import order,
   tool packages, documentation areas, generated outputs and the site's sections. Each module's own entry
   sits in section 3 of its README (ADR-A126), beside the specification it describes. A module that is not
   literate has an entry too. Prose explains, and fenced blocks tagged `` ```toml repository-catalogue ``
   carry the data. Blocks merge in a fixed order, the root file first and then the modules in the order the
   root file lists them. A key defined twice, or a key the schema does not know, is an error.
2. **What an entry describes.** A module entry states its path, its kind, the artefact roles it has, any
   departure from the conventional layout, its extraction contract (its spec documents, vocab document and
   shape files in extraction order), which of its roles are versioned, and which modules it may import. The
   import rules are flexible enough for any mix of imports an applied ontology needs. The substrate's order
   is still decided by ADR-A01. The catalogue is where tools read it, and a change to the substrate's order
   there needs an amendment to ADR-A01.
3. **Roles and directories, not inventories.** The catalogue names a module's spec, its shapes in order and
   its examples directory. It does not list each example or fixture. A test that needs one names the file
   inside the directory the catalogue gives it. Where a module departs from the convention, the entry names
   the extra role, for example a second spec document.
4. **One reader.** `tools/lattice_repo_catalogue.py`, using the standard library only (`tomllib`), is the
   only code that finds the repository root and reads the catalogue. It resolves a role to a path, or to an
   ordered tuple of paths, and fails with an error that names the missing key and where to declare it. It
   also offers a command line (`path`, `paths`, `check`, `dump --json`) for `mise` tasks, continuous
   integration and other runtimes. It finds the root, first match winning, from an explicit argument, the
   `LATTICE_ROOT` environment variable, or the nearest directory at or above the working directory holding
   `repository-catalogue.md`. It never counts parents of `__file__` and never asks git. Each checkout runs it
   with its own interpreter against its own tree, so parallel worktrees, each with its own `.venv`, read
   their own catalogues.
5. **A check.** `mise run check:catalogue`, part of `mise run check`, fails when a block does not parse or
   breaks the schema, when a declared path does not exist (unless it is marked generated), when a directory
   under `ontology/` that holds a module is not declared, when a tool package is not declared, and when code
   outside the reader builds a path to a catalogued root. That last scan starts in report-only mode with a
   list of known exceptions, each with a reason. The check fails on a listed exception that no longer
   occurs, so the list only shrinks, and the scan fails rather than reports once the tools have moved to the
   reader.
6. **Generated from it.** The "Where things are" table in `AGENTS.md` is generated from the root file's
   roots by `mise run build:agent-guidance`.
7. **Downstream projects can extend it.** A downstream project's catalogue declares that it extends
   LATTICE's, and entries are then qualified by catalogue, for example `lattice:instrument`. The schema
   rejects unknown top-level keys from the start, so the extension key can be added without ambiguity.
8. **The reader becomes a package when a downstream project needs it.** It is promoted to a package,
   `lattice-repo-catalogue` (module `lattice_repo_catalogue`), installable into any worktree's own `.venv`
   and pinned to a version, so different branches of a downstream project can use different versions at
   once.
9. **The name.** Documents say "repository catalogue" in full, and "XML catalog" for ADR-A88's.

## Consequences

- `literate_extract.py` reads its extraction contract from the module's entry, so its `--shapes` argument
  and the copies of shape lists in tests go away. The per-layer `--check` tests keep testing the same
  property.
- `import_guard.py`, `ontology_version_check.py` and `check_formal_freshness.py` read their constants from
  the reader.
- A module is added, moved or removed by editing its README's section 3 and, for a new module, the root
  file's list. The design, ontology authoring, toolchain, architecture and lifecycle skills say so when the
  catalogue lands.
- Other runtimes read `dump --json` until one needs a native reader. That is a deferral, not a decision
  against one.
- The XML catalog is unchanged by this decision. Release and version management may later be read from the
  repository catalogue, and the XML catalog folded into it, by a decision that supersedes the relevant parts
  of ADR-A88.
- Root discovery assumes callers run from the repository root or below it, as `mise`, pytest and continuous
  integration do. A tool started elsewhere sets `LATTICE_ROOT`, and the reader's error says so.

## Addendum (2026-10-19): what the bypass scan covers

Agreed by the maintainer. The scan of decision 5 covers the Python of the tools, and not their tests, until
downstream projects extend the catalogue (decision 7). A test (`test_*.py`, a `tests/` directory or `conftest.py`) may still build a path to a
catalogued root. Its paths move to the reader when the tools have, and the scan then widens to cover tests.
The known exceptions are listed in `tools/lattice_repo_catalogue_exceptions.txt`, one file per line with a
reason, and the scan fails on a file that builds such a path and is not listed.

## Addendum (2026-10-21): what a standalone module may import

Decided by the maintainer. A standalone module (MORK, SPC, Surface, Persistence) declares `imports` too,
naming the substrate layers its documents import, for example Persistence, whose `persistent-foundation`
document imports Foundation. Decision 2 already says an entry names the modules it may import. The import
guard now holds every `owl:imports` of a standalone module's documents to the module itself and that list,
where before it judged only the substrate. The substrate's order is unchanged and still ADR-A01's.

## Addendum (2026-10-26): roots and documentation areas are found by name

Decision 4 resolves a module's role to a directory, but a root or a documentation area had only its path, so a tool that needed the directory of the developer registers either wrote `docs/developer` itself or compared that string with the catalogue's list, which keeps the written path while passing the scan of decision 5. A `[[roots]]` or `[[docs]]` entry now takes a `name`, a lower-case word unique across both, and the reader resolves it with `Catalogue.area(name)` in Python and `area <name>` on its command line. Like `Module.directory`, the lookup returns a directory relative to the root, and a name the catalogue lacks fails with an error naming where to declare it. Every root and documentation area has one, so code never needs to write a catalogued path.

## Addendum (2026-12-06): a project's licences, link template, release register and formal roots

**Status:** Accepted 2026-12-06.

The tools that extract and generate files wrote LATTICE's licence into every file and published a relative link in a README as an address under LATTICE's repository, so a project that is not LATTICE got LATTICE's values on its files. The release register was LATTICE's own file at LATTICE's address. A README with an `isabelle-spec` block was written to LATTICE's proofs and reference directories, named in three tools. `[conventions]` takes four more tables, and the reader checks each when it loads the catalogue.

- `[conventions.licences]` holds exactly `data`, the SPDX identifier of extracted and generated data such as Turtle, Isabelle theories, generated Python and the XML catalog, and `documents`, that of generated documents such as the release register. Each identifier is letters, digits, `.`, `+` and `-`.
- `[conventions.links]` holds `blob`, the template of a link into the repository, and may hold `tag-prefixes`, a list of IRI path prefixes, each a list of non-empty segments. `blob` holds `{path}`, the path from the root, may hold `{tag}`, the module's release tag, and holds no other placeholder. A `blob` without `{tag}` publishes links that follow a branch, which needs no version in the README.
- `[conventions.register]` holds exactly `path`, the release register's file from the root, a relative `.md` path with no `..`, and `raw`, the template of a file's address at a release tag, holding `{tag}` and `{path}` and no other placeholder.
- `[conventions.formal]` holds `proofs`, `reference` or both, each a relative path from the root with no `..`. `proofs` is where an `isabelle-spec` block's theory is written, and `reference` where the Python rendered from its tables is.

Any of the tables may be absent. There is no default licence or register, so a tool that needs one the catalogue does not state fails with an error naming the table and the catalogue file. With no `[conventions.links]`, a relative link in a README's published prose is refused with its line, and a README without one extracts as before. With no `proofs` or `reference` stated, a README whose blocks need one is refused with the block's line and the table's name, unless the extractor is given the directory on its command line. The release tag rule is written once, in the reader (`Catalogue.release_tag`), as the version IRI's path without its version, the first `tag-prefixes` entry it starts with dropped, the segments joined by hyphens in lower case, then `-v` and the version. The extractor's links and the release register's tags both use it, so a published link names a tag the register lists. LATTICE's catalogue states the values its tools held before, so no file it extracts or generates changes. A module stays under `ontology/`, a convention a project follows and not a key.

## Addendum (2026-12-06): how a catalogue extends another

**Status:** Accepted 2026-12-06.

Decision 7 said that a downstream project's catalogue declares that it extends LATTICE's and that entries are then qualified. It did not say how the extended catalogue is found or what a qualified name is. `[catalogue]` takes one more table, and the extractor holds a README to its entry.

- `[catalogue.extends]` holds one key for each catalogue this one extends. The key is the qualifier, lowercase letters, digits and hyphens, and its value is the directory that holds the extended catalogue's root, relative to this root or absolute. A project places a fetched tree there, or a link to one, and the tools never fetch it.
- A qualified name is the qualifier, a colon and a module's name in the extended catalogue, for example `lattice:instrument`. A module's `imports` may hold qualified names, and the reader answers one as it answers a module of its own, with paths that lead into the extended tree.
- A qualifier is declared by the catalogue that uses it. Where the extended catalogue itself extends another, a name is qualified once for each step, for example `cbaa:lattice:instrument`.
- The extended catalogue is read when a qualified name is asked for, never when this catalogue loads, so a project's own tools run where the extended tree has not been fetched. The check fails on a qualifier no `[catalogue.extends]` key declares, and, where the extended tree is present, on a qualified import the extended catalogue does not hold.
- The extractor reads the catalogue above the README for every extraction (the implementation choice RC2-C2, option b). It refuses a README whose generated spec, vocabulary and shape files differ from its module's `extract` entry, and one extracted under a name the catalogue does not list. A README with no catalogue above it has no entry and is extracted as before.

Not decided here: an extended catalogue's conventions, roots and tool packages are not inherited, a tool reads only the modules of an extended catalogue, and the version an extended tree must be at is not stated in the catalogue.

## Provenance

**Unit:** [`improved-ontology-documentation`](../../developer/plans/improved-ontology-documentation.md) (plan)

Proposed in the [repository catalogue sketch](../../developer/sketches/repository-catalogue.md), whose
questions RC-Q1 to RC-Q8 were answered on 2026-10-16, and planned in the
[`improved-ontology-documentation` plan](../../developer/plans/improved-ontology-documentation.md)
(slices OD-RC1 to OD-RC6, decisions OD-D14, OD-D16 and the RC rows). The 2026-10-19 addendum answers question RC3-Q3, and "until downstream projects extend the catalogue" is the plan's slice RC4.

The 2026-10-26 addendum was asked for by the maintainer on that date, after the knowledge-index unit found its tools comparing a written path with the catalogue's list to pass the scan.

The 2026-12-06 addendum answers questions RC4-Q1 to RC4-Q4 of the [sketch of the literate tools in another project](../../developer/sketches/literate-tools-in-other-projects.md), answered on 2026-12-05, and is built by slice OD-RC4d. Its release register table, from the register's root and address the maintainer placed in scope on 2026-12-05, is built by slice OD-RC4e. Its formal roots table is the maintainer's answer of 2026-12-06 to the question OD-RC4e left open, and the maintainer accepted the addendum on the same day.

The second 2026-12-06 addendum, on extension, is built by slice OD-RC4 and was written while that slice was built autonomously, so its choices wait for the maintainer.
