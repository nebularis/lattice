<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC4c, an authoring error names its README and its line

**Builds on:** the [sketch of the literate tools in another project](../sketches/literate-tools-in-other-projects.md), the brief of OD-RC4c in the `improved-ontology-documentation` plan, and the [Validation Pack of OD-RC4b](OD-RC4b.md), whose five broken READMEs this slice turns green.

## Invariant

An author's mistake in a README is reported as one line, `AUTHORING <README path>: <message>`, with exit 1 and no traceback. The message names the line of the block, marker or row that caused it. A fault in the tool, such as a missing file, still raises. Every mistake `scan()`, `plan()`, `_target()` and `resolve_truth_table()` refuse is an `AuthoringError`, and `main()` catches it around `scan()` and around `plan()`. In a README in the layout of ADR-A126, differing versions among a module's spec documents, or among its vocabulary documents, are named by `literate_grammar.read_section_2` at the row of section 2 that states the second version.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC4c-01 | a README whose marker JSON does not parse / `main` / returns 1, stderr is one line starting `AUTHORING <path>: line N:` with N the marker's line, and no exception escapes | L3 | - |
| RC4c-02 | a README not in the layout, whose two spec documents carry different versions / `main` / returns 1 with an `AUTHORING` line naming the fence of the block that states the second version, and "in unison" | L3 | - |
| RC4c-03 | a block with `output-file` in both forms / `plan` / raises `AuthoringError` naming the line of the block's fence | L3 | - |
| RC4c-04 | a `turtle-shapes` block naming no file, and no shape file in the extraction contract / `plan` / raises `AuthoringError` starting `line N:` with N the block's fence | L3 | - |
| RC4c-05 | a path that does not exist / `main` / raises `FileNotFoundError`, which is a fault and not an authoring error | L3 | - |
| RC4c-06 | a README in the layout whose section 2 gives a second spec document another version / `read_section_2` / raises `GrammarError` starting `line N: document 'spec/x-runtime.ttl' carries version 0.3.0 and 'spec/x.ttl' carries 0.2.0`, N the row's line | L3 | - |
| RC4c-07 to RC4c-11 | the five broken READMEs of the OD-RC4b fixture (RC4b-06 to RC4b-10) / the extractor in the exported tree / each exits non-zero, prints no traceback and names the line of its culprit | L5 | + |

RC4c-07 to RC4c-11 replace RC4b-06 to RC4b-10, which were expected failures under TD-277 and now pass. The five broken READMEs and a section 2 version mismatch were run by hand against the changed tool, and each printed an `AUTHORING` line with the expected line number and exit 1. The maintainer ran both suites below on `2cb34c38`, 2026-12-06.

## Commands

```bash
mise run check:literate-outside-checkout
mise run check:ontology-catalog
```

The first runs on a tree where this change is committed, since the suite tests the commit. A pass is 6 passed and 4 xfailed, 0 failed, 0 skipped. The 4 xfailed are the cases of TD-275 and TD-276. The maintainer ran it on `2cb34c38`, 2026-12-06, with that result. The second runs `tools/test_literate_extract.py` and `tools/test_literate_grammar.py` among its suites, where RC4c-01 to RC4c-06 live, as `test_rc4c_01` to `test_rc4c_05` in the first file and `test_rc4c_01` in the second.

`mise run check:ontology-catalog` gave 1252 passed, 79 skipped and 1 failed, with every `needs_reasoner` test among the skips. The failure, `test_rc3_t16`, was on `main` and not this slice's. DN-0k listed a fourteenth exception of the bypass scan and the test still expected 13. The same commit as this record removes the test's copy of the count, which the scan checks against TD-54's row, and that test has not been rerun.

## Deliberately not covered

The count mismatch between the shape blocks of a README and the shape files of its extraction contract, when the README has no block that names no file, names no line, since no block caused it. It is reported as `AUTHORING <path>: <message>`.

## Artefacts

`tools/literate_extract.py` and `tools/literate_grammar.py`, `tools/test_literate_extract.py` and `tools/test_literate_grammar.py`, `test/literate-outside-checkout/test_literate_outside_checkout.py` and `test/literate-outside-checkout/README.md`.
