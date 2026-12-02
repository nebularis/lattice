<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A156: A template library in MORK, and its resolution across schemes

**Status:** Proposed
**Date:** 2026-12-01 (proposed)
**Related:** [ADR-A23](ADR-A23-mork-compiler-family-completion-policy.md) (the compiler family, and its addendum of the same date), [ADR-A129](ADR-A129-one-release-for-the-substrate.md) (MORK is released on its own, addendum of 2026-10-26), [ADR-A149](ADR-A149-publication-from-the-studio.md) (a scheme is a unit a workspace publishes and follows or pins), [ADR-A126](ADR-A126-literate-specification-layout-and-grammar.md) (the README is the source of MORK's specification)
**Unit:** [`studio-visual-authoring`](../../developer/plans/studio-visual-authoring.md)

## Context

A template supplies the matches and the children a pattern shares, and an instantiation names it with `mork:templateMapping` and gives the details. MORK's README says so, and the compilers merge a template only where it is a mapping of the scheme being read, so a template is reused within one scheme and never across two. A pattern that many schemes share, such as the label of a catalogue entry or the lookup of a code list, is copied into each, and the copies drift.

Three facts bear on the answer. A mapping is a template only because another mapping names it, so a template that nothing names yet cannot be told from a mapping, and a tool that offers the templates a workspace holds has none to offer before the first use. A mapping scheme is already a unit that a workspace publishes and another follows or pins (ADR-A149), so a set of templates published as a scheme is shared across workspaces with no new mechanism. A scheme declares the prefixes its paths use, with SHACL's `sh:declare`, so a path means what its scheme's declarations say.

MORK is a standalone module released on its own (ADR-A129, addendum of 2026-10-26), so a new term moves MORK's version and no other module's.

## Decision

1. **A class for a library.** `mork:MappingLibrary` is a subclass of `mork:MappingScheme` whose mappings are templates. It is declared, since nothing else tells a template nothing uses yet from a mapping. A compiler never compiles a library's members on their own, and compiling a library alone writes no query and says so with a finding.
2. **A scheme names the libraries it reads.** `mork:readsLibrary` takes a scheme, a library included, to each library it reads, by the library's IRI. A template is resolved from the scheme itself or from a library the scheme names, and from no other, so what a scheme means never depends on what else the compiler was given. Reading is not transitive. A library's own templates are resolved from the libraries it names. Which version of a library is read is decided outside MORK, by whoever gives the compiler its input, and a workspace decides it by the dependency ADR-A149 describes. The term's definition says so, and no version IRI is named.
3. **A template is read as its author wrote it.** Its paths and names are read with the prefixes its library declares, never the instantiating scheme's, so a scheme need not declare what a library's paths use. Its children keep their IRIs and are compiled under each instantiation, and `mork:templateBinding` correlates an instantiation's child with a child of the template across the boundary as it does within a scheme. A scheme that instantiates from a library compiles to the queries of the same scheme with the templates copied in under their own IRIs.
4. **What a library holds and may name.** A library holds templates. A template may name a template of its own library or of a library its library reads, and a lookup through `mork:referenceDataMapping`, and names no template of any other scheme. A template meant for many sources states no path of its own and leaves it to the instantiation. The shapes refuse a mapping of a library that belongs to a scheme that is not a library, a template that names a template outside its library and the libraries it reads, and a library that reads a library that reads it back. The shape that keeps `mork:templateMapping`, `mork:compositeBroaderMapping`, `mork:broaderApplicative` and `mork:dependentMapping` free of cycles reads the same edges across libraries.
5. **Annotations.** A template of a library states `skos:prefLabel` and `skos:definition`, and a shape warns where it does not, so a library can be drafted before it is annotated. `skos:scopeNote`, for when to use it, and `skos:example` are optional. A mapping is a `skos:Concept`, so no term is added for them.
6. **The compilers resolve it.** A compiler is given the scheme and the libraries as its input. A template of a library the scheme does not name is a finding that refuses the mapping that names it, by name, and a library the scheme names that is not in the input is a finding too. Every backend does so (ADR-A23, addendum of the same date). `tools/mork_rdf` resolves it as it reads the scheme, `tools/mork_transforms` reads the scheme through `tools/mork_rdf`'s reader, and `mork2rml` compiles the scheme with its templates merged in, by a function of `tools/mork_rdf`.
7. **The version.** MORK's version moves alone, by a minor version, and its shapes' with it. No substrate module moves.

## Consequences

A pattern is written once and instantiated from many schemes, and a workspace that follows or pins a library shares it with no mechanism of its own. A template in a scheme that is not a library cannot be used from another scheme until it moves into a library, which is the price of a class that marks what is a template. A compiler given a library that no scheme names reads nothing from it.

Every backend resolves a library's template, so a scheme that instantiates from a library gives, over an RDF, XML, JSON or CSV source, what the same scheme with the templates written out by hand gives.

The mapping digest covers every graph the compiler was given, the libraries included, so the digest of a compiled scheme changes when a library it reads changes, which is the intent, and when one it does not read changes too, which is the cost of a digest of the input and not of what was read. A validation runs over the same union, so a library's shapes are checked each time a scheme that reads it compiles.

## Provenance

Proposed on 2026-12-01, with the maintainer's answers to the questions of the studio's visual-authoring sketch on how a library says it is one, how a scheme says which libraries it reads, how a template's paths are read, what a library may hold, which annotations it carries and which decisions it changes. The alternatives weighed were a library marked in the studio's own vocabulary with the templates copied into a compiler's input, which leaves a mapping pack used outside the studio without reuse, any library in the compiler's input, which makes what a scheme means depend on what else is loaded, and the version IRI of a library named in the scheme, which puts into MORK a choice the workspace already makes.
