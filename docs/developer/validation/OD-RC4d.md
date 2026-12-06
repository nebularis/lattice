<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC4d, the licence and the link template from the catalogue

**Builds on:** the [sketch of the literate tools in another project](../sketches/literate-tools-in-other-projects.md), section 5 above all, the brief of OD-RC4d in the `improved-ontology-documentation` plan, the 2026-12-06 addendum of [ADR-A121](../../architecture/decisions/ADR-A121-repository-catalogue.md), and the [Validation Pack of OD-RC4b](OD-RC4b.md), whose licence and links cases this slice turns green.

## Invariant

A project states its licences under `[conventions.licences]` and its link template under `[conventions.links]` in its `repository-catalogue.md`, and the reader refuses a malformed table at load. The extractor writes the catalogue's `data` licence into every `.ttl`, `.thy` and generated `.py`, the XML catalog carries the `data` licence of the root it is generated for, and the release register carries the `documents` licence. A relative link in a README's published prose is the catalogue's `blob` filled with the module's release tag and the path from the root, and the tag rule is written once, in `Catalogue.release_name` and `Catalogue.release_tag`. No licence has a default. A catalogue that states none is named in the error, and a relative link with no template is refused with its line. LATTICE's catalogue states today's values, so no file LATTICE extracts or generates changes by a byte.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC4d-01 | LATTICE's catalogue / `licence`, `link`, `release_tag` / `MPL-2.0` and `CC-BY-SA-4.0`, today's blob address, `surface-v0.23.0` for Surface's version IRI | L3 | + |
| RC4d-02 | a catalogue with an unknown key under `licences`, a missing kind, an identifier that is not SPDX, a `links` with no `blob` or an unknown key, a `blob` without `{path}`, a stray placeholder, or `tag-prefixes` that is not a list of lists of non-empty strings / `load` / `CatalogueError` naming the fault | L3 | - |
| RC4d-03 | a catalogue with no `[conventions.licences]` and no `[conventions.links]` / `licence`, `link` / `CatalogueError` naming the table and the catalogue file, and `blob` is None | L3 | - |
| RC4d-04 | a version IRI / `release_tag` with no `tag-prefixes`, and with two / every segment kept, and the first matching prefix dropped | L3 | + |
| RC4d-05 | a `blob` with `{tag}`, and one without / `link` / the template filled, with and without a tag | L3 | + |
| RC4d-06 | a README in the layout with a relative link, and a template with `{tag}` or without / `compile_layout` / the description holds the filled template | L3 | + |
| RC4d-07 | the same README, and a catalogue with no `[conventions.links]` / `compile_layout` / `GrammarError` starting `line N:` with N the link's line, and an absolute link still passes | L3 | - |
| RC4d-08 | a README whose section 2 names no default spec document / `compile_layout` / a template without `{tag}` fills the link, and one with `{tag}` is refused as before | L3 | +/- |
| RC4d-09 | blocks for a spec, a theory and a reference table / `plan` with `licence="Apache-2.0"` / each output's SPDX header names Apache-2.0, and with no licence LATTICE's `MPL-2.0` | L3 | + |
| RC4d-10 | a catalogue with no licences above a README / `main` / returns 1 with a `CATALOGUE` line naming `[conventions.licences]` | L3 | - |
| RC4d-11 | the invented project, whose catalogue states Apache-2.0 and an `example.org` template / the extractor in the exported tree / the spec starts `# SPDX-License-Identifier: Apache-2.0` and holds `https://example.org/widgets/blob/widget-v0.1.0/repository-catalogue.md`, and never `nebularis` | L5 | + |

RC4d-01 to RC4d-05 are `test_rc4d_01` to `test_rc4d_05` in `tools/test_lattice_repo_catalogue.py`, RC4d-06 to RC4d-08 are `test_rc4d_01` to `test_rc4d_03` in `tools/test_literate_grammar.py`, RC4d-09 and RC4d-10 are `test_rc4d_01` and `test_rc4d_02` in `tools/test_literate_extract.py`, and RC4d-11 is the licence and links cases of `test/literate-outside-checkout/`, which were RC4b's strict expected failures under TD-275. `test_od2_t4` now holds every current version IRI's tag to the catalogue's rule, and the register's tests read the rule from the catalogue. The VER1 fixture in `tools/test_ontology_release.py` states its licences, since the register needs one.

## Commands

Authored, not yet run.

```bash
mise run check:literate-outside-checkout
mise run check:catalogue
mise run check:ontology-catalog
mise exec -- python -m pytest tools/test_ontology_release.py -q
```

The first runs on a tree where this change is committed, since the suite tests the commit. A pass is 8 passed and 2 xfailed, 0 failed, 0 skipped. The 2 xfailed are the version bump and the catalog check, both TD-276. The second passes with the reader's summary line and no problem. The third runs `tools/test_lattice_repo_catalogue.py`, `tools/test_literate_extract.py`, `tools/test_literate_grammar.py`, `tools/test_ontology_catalog.py` and `tools/test_ontology_releases.py` among its suites, then `ontology_catalog.py check`, which passes only if the generated catalogs still carry `MPL-2.0`. The fourth runs the VER1 tests, whose fixture changed, and passes with no failure.

## Deliberately not covered

Where a module lives. `ontology/` stays a convention a project follows (RC4-Q4), and TD-275 is narrowed to it. The root the catalog and register tools default to, the register's path and raw address, and the catalog's known defects are OD-RC4e's (TD-276).

## Artefacts

`repository-catalogue.md`, `tools/lattice_repo_catalogue.py`, `tools/literate_extract.py`, `tools/literate_grammar.py`, `tools/check_formal_freshness.py`, `tools/ontology_releases.py`, `tools/ontology_catalog.py`, their tests, `test/literate-outside-checkout/test_literate_outside_checkout.py` and its `README.md`, the 2026-12-06 addendum of ADR-A121, and TD-275.
