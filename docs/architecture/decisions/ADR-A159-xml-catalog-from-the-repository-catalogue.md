<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A159: the XML catalog generated from the repository catalogue

**Status:** Proposed, 2026-12-06
**Date:** 2026-12-06
**Related:** [ADR-A88](ADR-A88-ontology-import-resolution-for-consumers.md) (the XML catalog, whose decisions 1, 3 and 4 this record amends), [ADR-A121](ADR-A121-repository-catalogue.md) (the repository catalogue, its `extends` table and its release register table), [ADR-A86](ADR-A86-ontology-semantic-versioning.md) (version IRIs and release tags)
**Unit:** [`improved-ontology-documentation`](../../developer/plans/improved-ontology-documentation.md), slice OD-RC6

## Context

ADR-A88 gave the repository one generated XML catalog, `ontology/catalog-v001.xml`, which maps each ontology IRI and version IRI to its file so that an editor or a tool resolves `owl:imports` without the network. Its generator walked `ontology/` for every document that declares an ontology, and held the ontologies kept outside the repository, such as PROV-O and SKOS, as a list in its own code.

ADR-A121 then stated where things are in one repository catalogue, and its consequences foresaw the XML catalog being read from it by a later decision. Since then a project that is not LATTICE can run the generator over its own root, and a project's catalogue can name the catalogues it extends. Two gaps remained for such a project. It could not name an outside ontology of its own without editing LATTICE's tool. And its XML catalog held nothing for the ontologies of the catalogue it extends, so each project wrote a generator of its own that read LATTICE's release register.

ADR-A88 decision 4 described one pattern for a consumer, a `nextCatalog` entry chained to LATTICE's own catalog in a pinned copy of its tree. That needs the tree on every machine that opens a document.

## Decision

1. **The XML catalog stays a generated file, and every input of its generator is the repository catalogue's.** The documents are those of the modules the catalogue lists. The outside ontologies are a table of the catalogue. The ontologies of an extended catalogue come through `[catalogue.extends]`. A version is still stated once, by the document that declares it, and is read from there.
2. **A document under `ontology/` that declares an ontology and belongs to no listed module fails the check.** It gets no catalog entry, and the check names it. A root with no repository catalogue of its own, or one whose catalogue lists no module, has no list, and every document under `ontology/` is catalogued as before.
3. **`[conventions.external-ontologies]` names each ontology held outside the repository.** A key is the ontology's IRI and its value the address a tool loads it from. An import of an IRI that no listed document declares, no extended catalogue provides and this table does not name fails the check. There is no default list.
4. **An extended catalogue's ontologies are sent to their files at their release tags.** For each catalogue under `[catalogue.extends]`, the generator reads that catalogue's release register and writes an entry for every released version IRI, and one for each ontology's own IRI at its latest release, each pointing at the address the register gives for the document at its tag. The extended catalogue's outside ontologies are carried too, and the project's own entries win where a name is in both. The catalog that results names no path of the machine it was written on.
5. **A project may ask for a chain in place of release tags.** With `extended = "next-catalog"` under `[conventions.xml-catalog]`, the generator writes one `nextCatalog` entry for each extended catalogue, pointing at that tree's own XML catalog by a path relative to the project's. This is ADR-A88 decision 4's pattern, written by the tool, and it resolves a version that has no release tag yet.
6. **Writing and checking a catalog with extended entries reads the extended tree.** Where the tree is absent, both end in one line that says where it was expected. The committed catalog is used without the tree.
7. **Moving a project's pins when an extended catalogue releases is not decided here.** The upgrade procedure of ADR-A88 decision 4 stands until a later decision gives it a tool.

## Consequences

- LATTICE's XML catalog does not change. All of its documents already belong to a listed module, and its five outside ontologies move from the tool's code to its catalogue, which a test holds to the byte.
- A project that extends LATTICE no longer keeps a generator of its own. It lists its modules, names the tree under `[catalogue.extends]`, and runs LATTICE's.
- A document kept outside any module, such as an umbrella ontology at the top of `ontology/` or a scheme in a directory with no README entry, must join a listed module before the check passes. This is the cost of the catalogue being the one list.
- The release register's row, with its version IRI and the address of the document as its first file, becomes something another project's tools read. A change to the row's form is from now a change other projects feel.
- With release tags, an editor that opens a project's document needs the network for the extended ontologies, and a version not yet released does not resolve. `next-catalog` answers both where the tree is present.
- ADR-A88 decision 1's "every ontology IRI declared under `ontology/`" becomes "declared by a document of a listed module", its decision 3's explicit list of external imports is the catalogue's table, and its decision 4 gains a written form. Its decisions 2 and 5 are unchanged.

## Alternatives considered

- **The repository catalogue states every document's IRI and version, and the XML catalog, the release register and the version check are generated from it.** One place would hold every version. It moves the source of a version out of the document that declares it, adds keys to every module's entry and makes a bump rewrite READMEs, and it bears on how releases are bundled, which is not yet decided. It stays open for a later decision.
- **Nothing changes, and the list of outside ontologies becomes a debt row.** Each project that extends LATTICE keeps a generator of its own.
- **An extended ontology sent to its file in the extended tree.** It works without the network, and the committed catalog then holds a path that is true of one machine wherever the tree is a link.

## Provenance

The maintainer answered questions RC6-Q1 to RC6-Q3 of the [`improved-ontology-documentation` plan](../../developer/plans/improved-ontology-documentation.md) on 2026-12-06, which are decisions 1, 4 and 5, and 7. Decision 2 was taken while slice OD-RC6 was built and waits for the maintainer with the rest of this record.
