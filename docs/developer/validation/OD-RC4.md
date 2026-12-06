<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC4, a catalogue that extends another

**Builds on:** [ADR-A121](../../architecture/decisions/ADR-A121-repository-catalogue.md) decision 7 and its second addendum of 2026-12-06, accepted 2026-12-06, the implementation choice RC2-C2 in OD-RC2's Validation Pack, and OD-RC4's row in the `improved-ontology-documentation` plan.

## Invariant

A project's catalogue names the catalogues it extends, and a module of one of them is asked for by a qualified name and answered as a module of the project's own is. The project's catalogue loads and checks where an extended tree is absent. The extractor refuses a README whose generated spec, vocabulary and shape files differ from its catalogue entry. LATTICE's catalogue extends none, and every module of LATTICE still extracts unchanged.

## Decisions taken alone, accepted 2026-12-06

The slice was built autonomously at the maintainer's word of 2026-12-06. Each choice is stated in the addendum, which the maintainer accepted with these choices on 2026-12-06.

| Choice | Taken | Alternative | Cost of what was taken |
|---|---|---|---|
| How the extended catalogue is found | A directory named in `[catalogue.extends]`, relative to the root or absolute | An environment variable for each qualifier, or the tools fetching a tag | A project places the tree, or a link to it, itself. One machine's path is kept out of the catalogue by a link at a relative path |
| When it is read | When a qualified name is asked for | At load | A wrong directory is found late. The check finds a wrong qualifier at once and a wrong module only where the tree is present |
| A chain | A qualifier is declared by the catalogue that uses it, and a name is qualified once for each step | Qualifiers inherited from the extended catalogue | A long name for a module two steps away, and no clash between two catalogues' qualifiers |
| What is inherited | Nothing. Only an extended catalogue's modules are read | Conventions, roots or kinds inherited | A project restates the conventions it shares, as it does today |
| A README with no catalogue above it | Extracted as before, with no entry to hold it to | Refused | A loose README is not held to an entry. Every README in a repository with a catalogue is |
| The entry check's reach | The spec, vocabulary and shape files a README generates | Every file it writes | Examples, proofs and generated Python are not the entry's to list |

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC4-01 | two repositories, one extending the other / a qualified name / the extended module, under its qualified name, with paths into the extended tree. An unqualified name is the catalogue's own module, and the check passes | L1 | + |
| RC4-02 | imports under an undeclared qualifier and of a module the extended catalogue lacks / the check / one problem for each, and none for the import that resolves | L1 | - |
| RC4-03 | an extended tree that is absent / load and check / both pass. A qualified name asked for raises an error naming where the tree was expected, and an unknown qualifier one naming the known ones | L1 | +, - |
| RC4-04 | three repositories in a chain / a name qualified twice / the module two steps away. The inner qualifier alone is refused | L1 | +, - |
| RC4-05 | a qualifier in capitals, a directory that is not a string / load / refused, naming the table | L1 | - |
| RC4-06 | a project with modules of spec, vocabulary and shapes that extends this checkout / qualified imports of two of LATTICE's modules, one under `applied/` / the check passes, the paths exist, the dump names what it extends, and LATTICE's own catalogue extends none | L4 | + |
| RC4-07 | the fixture project from an exported tree, its entry listing a file its README does not generate / the extractor / exits non-zero with `CATALOGUE`, the README and the file, and writes nothing | L5 | - |
| RC4-08 | the same, its entry listing no file / the extractor / refused, naming the file generated and not listed | L5 | - |
| RC4-09 | the fixture project extracted under a name its catalogue does not list / the extractor / refused with `CATALOGUE` and the name | L5 | - |
| RC4b-01 | every literate module of LATTICE / the extractor with `--check` / unchanged | L5 | + |

RC4-01 to RC4-06 are `test_rc4_01` to `test_rc4_06` in `tools/test_lattice_repo_catalogue.py`. RC4-07 to RC4-09 are the last two tests of `test/literate-outside-checkout/test_literate_outside_checkout.py`.

## One command

```bash
mise run check:ontology-catalog && mise run check:literate-outside-checkout
```

The second runs the tree of the commit, so commit first.

## Tried against a downstream layout

A copy of Open CBAA's `ontology/` directory, with a catalogue written for its four modules of spec, vocabulary and shapes, `lattice` as a link to this checkout, and qualified imports of four LATTICE modules. `check` reported 4 modules agreeing with the tree, and `paths lattice:instrument shapes` printed the shape files under `lattice/ontology/instrument/shapes/`. The trial was made in a scratch directory and nothing was written to that project.

## Results, 2026-12-06, run by us in autonomous mode

| Command | Result |
|---|---|
| `mise run check:ontology-catalog` | 1390 passed, 1 skipped, and the XML catalog consistent |
| `mise run check:catalogue` | 22 modules and 19 tool packages agree, 9 known files |
| `mise run check:hooks` | 56 passed |
| the extractor with `--check` over all 22 modules of LATTICE's catalogue | none refused |
| `mise run check:literate-outside-checkout` | 13 passed |

## An earlier test changed

`test_rc4e_06` (OD-RC4e) extracted a README beside a catalogue that listed no module, under a name the catalogue did not hold. That input is now refused before the block is read, so the test's fixture became a listed module with the same block, and it asserts the same refusal, naming `[conventions.formal]` and the block's line, which is now line 10. Nothing it held is loosened.

## Deliberately not covered

The XML catalog's resolution of an extended catalogue's ontologies, which is OD-RC6's. The import guard over a project's qualified imports, since the guard reads LATTICE's substrate order. The bypass scan of tests, which the 2026-10-19 addendum left until after this slice and which stays with TD-54. A written catalogue in Open CBAA itself, which is that project's change to make.

## Artefacts

`packages/lattice-repo-catalogue/python/src/lattice_repo_catalogue.py`, `tools/literate_extract.py`, the two test files above, ADR-A121's second addendum of 2026-12-06, the developer guide's section for a project that is not LATTICE, and the package's README.
