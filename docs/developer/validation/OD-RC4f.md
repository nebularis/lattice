<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: OD-RC4f, the guides and the index entry for a project that is not LATTICE

**Builds on:** the [sketch of the literate tools in another project](../sketches/literate-tools-in-other-projects.md), the brief of OD-RC4f in the `improved-ontology-documentation` plan, the 2026-12-06 addendum of [ADR-A121](../../architecture/decisions/ADR-A121-repository-catalogue.md), and the Validation Packs of [OD-RC4b](OD-RC4b.md), [OD-RC4c](OD-RC4c.md), [OD-RC4d](OD-RC4d.md) and [OD-RC4e](OD-RC4e.md).

## Invariant

The developer guide states how a project that is not LATTICE runs the literate and versioning tools, in the section "A project that is not LATTICE". Its example catalogue, its commands and its list of what is not done agree with the code and with `test/literate-outside-checkout/`. The getting-started guide points at that section. The capability register holds CAP-111, which a question about another project's use of the extractor finds. TD-277 is removed, since OD-RC4c closed it. The documents cite no sketch, plan, status record or Validation Pack.

## Test cases

| ID | Given / When / Then | Level | +/- |
|---|---|---|---|
| RC4f-01 | the registers after this change / `mise run check:knowledge` / passes, CAP-111 is read with its edges to ADR-A121, CAP-26, CAP-19 and CAP-105, and TD-277 is reported as removed and not as a failure | L3 | + |
| RC4f-02 | the working documents after this change / `mise run check:identifiers` / every mention of TD-277 is reported as a rehoming and none fails | L3 | + |
| RC4f-03 | the catalogue after this change / `mise run check:catalogue` / passes, the guide's example block is not read as a catalogue | L3 | + |
| RC4f-04 | the knowledge index built / `mise run graph:ask -- find how does another project use the literate extractor` / CAP-111 is among the top five | L3 | + |

## Commands

Authored, not yet run.

```bash
mise run check:knowledge
mise run check:identifiers
mise run check:catalogue
```

A pass is each task ending without a finding, with the identifiers check naming TD-277 only among the rehomings.

## Deliberately not covered

TD-275 and TD-276 stay open, and the answers of the sketch are not promoted. They wait on OD-RC4d's and OD-RC4e's suites passing, and on the maintainer's answer to the open question of OD-RC4e, that the proofs and reference roots are still LATTICE's paths. TD-278 stays open. The guide does not describe a bump over a project that has not committed its extracted files.

## Artefacts

`docs/developer/developer-guide.md`, `docs/developer/getting-started.md`, `docs/developer/capabilities.md` (CAP-111) and `docs/developer/technical-debt.md` (TD-277 removed).
