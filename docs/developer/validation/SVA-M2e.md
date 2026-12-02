<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: SVA-M2e, template cards for the proposer and the MCP servers

**Unit:** [`studio-visual-authoring`](../status/studio-visual-authoring.md), slice SVA-M2e, built on 2026-12-02 in autonomous mode, from [section 10.2 of the sketch](../sketches/studio-visual-authoring.md), the lead-in "What SVA-M2e builds" and the answers to SVA-Q91 to SVA-Q93, each as leaned.

## Invariant

A template card is built from the graph each time and never stored, and the same graph gives the same lines whatever order it was read in. A proposal is checked, compiled and run with the libraries its cards were read from, so a template the cards offer is never refused for want of its library, and a library the proposal names but was not given is still refused (`LibraryNotGiven`). A model is never given a model's own memory of a library, only what the graph states.

## What changed

- **The cards**, `tools/mork/src/mork_propose/cards.py`. `template_cards(g)` gives one `Card` per member of each `mork:MappingLibrary`, and `Card` gains `prefixes`, the prefixes a line uses beyond its own CURIE, which `render` lists. A slot is read as the studio reads it (`statesNoPath`). `_Names` gives the CURIEs.
- **In depth**, `tools/mork/src/mork_propose/describe.py`. `describe_template(g, term)` gives a template's definition, when to use it and examples in full, where it sits, what it writes, its slots and the template in MCN. `template_mcn` writes the template and every mapping beneath it with the codebook's codes.
- **The check**, `mork_propose/check.py`. `check` and `check_graph` take `libraries`, a graph read beside the proposal when a scheme is compiled and run. The schemes checked are the proposal's own.
- **`tools/mork`'s MCP server and command line**, `mork_propose/server.py` and `cli.py`. A tool `template_cards` takes the library files by path, RDF or MCN. `describe_term` and `check_mapping` take the same `libraries`. `build()` returns the server, so a test lists its tools. The graph forms (`template_cards_in`, `describe_term_in`, `check_mapping_in`) are what the studio calls.
- **The teaching pack**, `ontology/mork/mtp/data/cassettes/C-TEMPLATE.yaml` and its source `ontology/mork/examples/Patterns/template-instantiation.ttl`, decoded from the cassette's MCN. The pack's part states, in a `syntax` field the pack prints with the cassette, how a proposal names a library with `mork:readsLibrary` (`rdl`), a template with `mork:templateMapping` (`tp`), and fills a slot with a child that states `mork:templateBinding` (`tb`) and its path. `mise run build:mtp` rebuilt `ontology/mork/mtp/out`, which is ignored by git.
- **The studio's proposer**, `workers/src/lattice_workers/config_studio_mapping_proposer.py`. `template_cards` is offered with a one line description, `describe_term` reads a template of the libraries as well, and `check_mapping` is given the libraries. `template_libraries` merges the graphs a compile reads, less the job's documents.
- **The studio's tool jobs**, `config_studio_mork_tools.py`. `template_cards` is a tool job, and `check_mapping` reads libraries. The worker gives `run_tool` and `propose_mapping` the job's context (`config_studio_worker.py`).
- **The service**, `StudioApi.java` and `StudioMcp.java`. The MCP server lists `mork_template_cards`. A tool job names the saved mapping part and the closure of the workspace's dependencies as its context, and a `mapping-language-model` proposal names the closure, which neither did before. Neither names imports.
- **The READMEs**, `tools/mork/README.md` and `contracts/config-studio/README.md`.

## Choices the brief did not settle

1. **The columns.** Every template, a child included, has kind `template`. The placement column holds, in this order, `library X` for each name of its library, `part of X`, `instantiates X`, `writes class|property|inverse property|individual X`, `path given by the instantiation` where a template writes a property and states no path, and `slot X writes Y with the path given by the instantiation`. When to use it follows the definition as `When to use: ...`.
2. **What a slot is.** The rule of the studio's `statesNoPath`: a child that states no `mork:dataRef`, `dataInline`, `dataMember`, A-Box match, value expression, member reference or join, and writes a property or makes no class. What a template takes from the template it instantiates counts, so `mork:templateMapping` is followed for values, writes and slots. Only the children one level beneath a template are its slots.
3. **Names.** A library's own prefixes (`sh:declare`) come first, then the graph's, then MCN's predeclared ones, and then the last word of a namespace nothing names, since the studio's store gives no prefixes and a card of full IRIs is long. A prefix another namespace holds takes a number, a number rdflib added when parsing is dropped first so the order of reading does not show, and an IRI with no local name stays an IRI.
4. **A library named twice.** A draft that follows a lineage reads the library under its lineage and under its version, and a template lists each, since a proposal may name either.
5. **`describe_term` on a template** finds it by the CURIE its card gives or by IRI, before the LATTICE layers. A term no library holds is read as before. The MCN is the template and the mappings beneath it. A template that gives its children as a collection has the collection left out and its members written, and a blank node is left out.
6. **Library files** of `tools/mork` are RDF files, or `.mcn` files read with the decoder, so a library can be given as either, as the sketch says.
7. **What the check reports.** The libraries are merged with the proposal when it is compiled, so MORK's shapes report on a library's own mappings too, such as a template with no label, on that mapping. These are the findings a compile of the workspace gives.
8. **No library readable.** `template_cards` answers one line saying so.
9. **The dependencies' closure for a proposal and for a tool job** is read as a compile reads it, so the library of a lineage is offered under its lineage and its version. The service's own `mork_describe_term` stays staged and does not describe a template.
10. **Where the part lives.** The pack's part is a cassette with a `syntax` field, since the doctrine's invariants are held to a budget of 900 tokens and a cassette is the pack's unit for a worked example. Its example is its own and generic. `L-TPL` still names `C-LOAN`.
11. **A command line.** `template-cards` and a `--library` option for `describe` and `check`, which the brief did not name.

## Acceptance

Over the sample source, the scripted model calls `template_cards` and `describe_term`, checks a scheme in MCN that reads the library with `rdl`, instantiates `PersonTemplate` with `tp` and fills the name and email slots with children that state `tb` and a path, and answers with it. `check_mapping` reports no error and the run writes six triples. The job's `proposal.ttl` holds `mork:readsLibrary`, `mork:templateMapping` and `mork:templateBinding` and no library. It is run twice, once with the library in the mapping part and once with it among the dependencies' graphs, which the worker names as context. A third case with no library reads `LibraryNotGiven`.

## Results

Each result below is from the full output.

- `mise run build:mtp` then `mise run check:mtp`: MTP structural checks passed.
- `mise run check:mork`: 506 passed, 14 of them new.
- `mise run check:mork-rdf`: 394 passed.
- `mise run check:workers`: 414 passed, 410 before. 3 are the proposer's and 1 the tool jobs'.
- `mise run check:config-studio` exited 0, with nothing else running: 588 Python tests, the authoring domain's 21, the app's 842, and the Java modules with no failure and no error, config-studio-authoring 9, config-studio-core 26, config-studio-service 264, config-studio-writer 10 and config-studio-transforms 87. The service's 264 hold 2 new ones, one in `DependenciesTest` and one in `McpMorkTest`, and `McpTest` counts 12 tools where it counted 11.
- `mise run check:identifiers` passed, 0 unresolved. `mise run check:published-decisions` passed, 6 tests.
- The writing rules found nothing in this pack and the two READMEs.
- The app was not changed, so its own check ran only as a part of `check:config-studio`, and the browser journeys were not run.

## Placement

T0

## The reviewer's re-run

Not done.

## The reviewer's re-run

The reviewer ran the checks again on 2026-12-02, with nothing else running: `check:mork` 506 passed, `check:mork-rdf` 394, `check:mtp` passed, `check:ontology-catalog` 1326, `check:ontology-versioning -- --base-ref main` naming no unbumped change, `check:workers` 414, `check:config-studio` exit 0 with 588 Python tests, the app's 842 and the authoring domain's 21 and the Java modules' surefire reports showing no failure (config-studio-authoring 9, config-studio-core 26, config-studio-service 264, config-studio-writer 10, config-studio-transforms 80), `mise run studio:integration` 5 passed in 128 seconds with nothing left behind but Erlang's `epmd` (PDD-25), and `check:identifiers` and `check:published-decisions` (6) passed. The reviewer read the teaching pack's new cassette `C-TEMPLATE`, which states MORK's syntax for instantiating a template with a generic example and nothing beyond it. The service's tool jobs and language-model proposals now read the dependency closure, which they did not before, so that a card offers only what a proposal's scheme can read.
