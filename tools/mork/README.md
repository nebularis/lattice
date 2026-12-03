<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# MORK Python Toolchain

Install the editable package from the repository root with:

```bash
mise exec -- python -m pip install -e ./tools/mork
```

The package provides the MORK decoder, codebook, community tooling, and MTP generator. Source code lives under `src/` using the standard Python package layout.

## Compiling a scheme to RML

`mork2rml` (`src/mork2rml.py`) compiles a scheme that instantiates a template or reads a library from the merged scheme that `mork_rdf.merge.merge_all` gives, so a template is resolved as the other backends resolve it, from the scheme's own part or from a library it names with `mork:readsLibrary`. Each instantiation takes its template's values and children by the rule of [MORK's README section 5.5](../../ontology/mork/README.md), and a library is never compiled on its own. A graph that instantiates no template and holds no library is read as it is, and compiles to what it always did. What the merge reports, for example a template child that states no path and that nothing stands for, a template that states an index twice or a prefix that still clashes, is logged as a warning. A node that names a template and belongs to no scheme is compiled as a pass-through, with a warning.

## Proposing mappings

`mork_propose` is what an agent needs to propose a MORK mapping from a source vocabulary to LATTICE, and `mise run mork:propose-mcp` serves it over MCP on standard input and output, for a host such as Claude Desktop. The server holds no model and saves nothing, so a person reviews what the agent keeps.

| Tool | Gives |
|---|---|
| `teaching_pack` | MTP's L0, doctrine, partition and worked cassettes, and MCN's codebook, about 4,500 tokens |
| `teaching_pack` translation card | MTP's `data/translations.yaml` as a card: the words a source vocabulary uses for legal relations and contract parts, such as right, duty, bearer, condition and rule, each with the LATTICE terms it may mean and when each reading holds. `candidate_terms` indexes each word under every term it may mean, so a source's Right finds `ins:Permission`, `ins:Power`, `ins:Exclusion` and `ins:Obligation` |
| `lessons` (CLI) | the rules a proposal history teaches, as `mork:propose -- lessons <history.ttl> [--reference <pack.ttl>]`: corrections grouped by what they changed, or by the reviewer's note where no correcting mapping is named, rejections grouped by the term written, the most frequent first, each with the mappings it covers and one note. A written term that is a subclass of the kept one is marked, and a rule that recurs is marked as a candidate minimal pair for MTP, which a person promotes. `--ledger` gives the older one line per mapping |
| `baseline` (`mise run mork:communities-baseline`) | a communities baseline from reviewed mappings: each root mapping and everything beneath it observed as a section of the source terms it reads, `mork_communities`' discovery over those observations, and each community's projection and DAG templates through shadow individuals, the same for the same reviews |
| `describe_term` | one term of a LATTICE layer, or a template of the libraries it is given, in depth. For a template that is its definition, when to use it and examples in full, what it writes, its slots and the template in MCN. For a term of a layer: its comment and utility in full, its place, the properties of it and to it, its individuals, and the message of every shape that names it, which carries the laws a mapping must keep. An agent reads it for each target term a card leaves unclear |
| `target_cards` | one line per term of each named LATTICE layer: its CURIE, kind, label, its `rdfs:comment` or its `fnd:utility`, whichever is longer, in full, and its superclass, domain or range. The deontic layers, Instrument, Eligibility, Party and Behaviour, are about 17,800 tokens together, where their READMEs are about 120,000 |
| `source_cards` | the same for a source vocabulary in an RDF file, for example ODRL's 206 terms in about 7,000 tokens |
| `template_cards` | one line per template of the template libraries in the files the caller names by path, RDF or MCN, as `source_cards` names a source: its CURIE and library, its label, its definition and when to use it, what it writes, and its slots, which an instantiation gives a path each. A template's child is a template, so it has a line of its own, placed as a part of its template. The same libraries go to `describe_term` and `check_mapping` |
| `candidate_terms` | the target terms likeliest to match one source term, ranked by BM25 over labels, names and definitions among terms of a compatible kind, so the agent chooses among a few |
| `check_mapping` | a proposal in MCN decoded by the reference decoder, validated against MORK's shapes, its target terms checked against the layers and compiled by `tools/mork_rdf`, and run over a sample source when one is given, what it writes validated against the layers' shapes with OWL RL entailment and each result reported on the mapping that wrote its node. A result about what the context supplies, a persisted identity or a stated term's clause, is information. Every failure is a finding the agent can act on. Given the libraries the template cards were read from, a proposal that instantiates a template of one is checked, compiled and run with it, and one that names a library it was not given is told so (`LibraryNotGiven`) |

Cards are generated from the specifications each time, in milliseconds, and never stored, so they cannot drift from what they describe.
