<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC4b, a fixture project and a test outside a checkout

**Builds on:** the [sketch of the literate tools in another project](../sketches/literate-tools-in-other-projects.md), and the brief of OD-RC4b in the `improved-ontology-documentation` plan.

## Invariant

LATTICE's literate and versioning tools, run from the exported tree of a commit over an invented project with a catalogue of its own, are held to what the sketch's "done" says: the project's licences, its link template, its catalog and release register in its own root, and a line for every authoring error. What they do not yet do is a strict expected failure naming its debt row, never a skip. Every literate module of LATTICE extracts unchanged from the same tree. No tool changes in this slice.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC4b-01 | the tree, every module of LATTICE's catalogue with an `extract` entry / the extractor with `--check` / each exits 0 | L5 | + |
| RC4b-02 | the project / the extractor / `spec/widget.ttl` begins with the project's data licence, Apache-2.0 | L5 | - (expected failure, TD-275) |
| RC4b-03 | the project, whose section 1 links `../../repository-catalogue.md` / the extractor / the link is `https://example.org/widgets/blob/widget-v0.1.0/repository-catalogue.md` and nothing names LATTICE's repository | L5 | - (expected failure, TD-275) |
| RC4b-04 | the project, extracted and committed / `extract_bumped.py --layer-target widget --increment patch` / the spec is at 0.1.1, the catalog and one register are in the project's root, the register carries CC-BY-4.0, no file names LATTICE's repository, and the tree's catalog and register are unchanged | L5 | - (expected failure, TD-276, TD-275, and the catalogue keys until OD-RC4d) |
| RC4b-05 | the project, extracted / `ontology_catalog.py --root . write`, then `check` / the catalog carries Apache-2.0 and the check exits 0 | L5 | - (expected failure, TD-276, TD-275, and the catalogue keys until OD-RC4d) |
| RC4b-06 | a marker that does not parse / the extractor / exits non-zero, names line 94, no traceback | L5 | - (expected failure, TD-277) |
| RC4b-07 | a region never closed / the same / names line 94, where it opens | L5 | - (expected failure, TD-277) |
| RC4b-08 | a fence never closed / the same / names line 130 | L5 | - (expected failure, TD-277) |
| RC4b-09 | a block to a document section 2 does not name / the same / names line 90, the block's fence | L5 | - (expected failure, TD-277, and the message names no line) |
| RC4b-10 | a section not in the layout / the same / names line 130 | L5 | + |

Each case of RC4b-06 to RC4b-10 was run by hand against the tools of this commit while the fixture was written, and each failed, or passed, as its row says. The maintainer ran the suite on `5477421e`, 2026-12-05, and it passed.

## One command

```bash
mise run check:literate-outside-checkout
```

A pass is 2 passed and 8 xfailed, 0 failed, 0 skipped: RC4b-01 and RC4b-10 pass, and every other case is an expected failure. The tree is the commit's, so commit the fixture and the suite first.

## What the run found that the sketch did not

- `ontology_version_check.py` loads the catalogue at import, from the working directory, so `ontology_releases.py` run from the project's root already writes the register there, under LATTICE's path, address and header. `ontology_catalog.py` takes its root from `__file__`, so its `write` goes to the tool's own tree. Both are TD-276's.
- `bump_version.py` reads the extracted spec documents, so a project commits its extracted files before a bump, as LATTICE does.
- Until OD-RC4d's addendum, the catalogue reader refuses the fixture's `[conventions.licences]` and `[conventions.links]`, so RC4b-04 and RC4b-05 fail on that first. The extractor reads the catalogue only for a shape block that names no file, so RC4b-02, RC4b-03 and RC4b-06 to RC4b-10 are not affected. The key names under `[conventions.licences]`, `data` and `documents`, are the fixture's and are settled by the addendum.

## Deliberately not covered

Shapes, vocabulary documents, imports between modules and an `isabelle-spec` block in the project, which the tools treat as they treat LATTICE's. A project's tags, which only a person creates.

## Artefacts

`test/literate-outside-checkout/` (`README.md`, `conftest.py`, `literate_support.py`, `test_literate_outside_checkout.py`, `project/`) and `mise.toml` (the task `check:literate-outside-checkout`).
