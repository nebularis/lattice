# SPDX-License-Identifier: MPL-2.0
"""An MCP server over standard input and output, so an agent such as Claude Desktop proposes MORK mappings with the
tools of this package: the teaching pack and codebook, cards of LATTICE's layers, of a source vocabulary and of the templates
of template libraries, candidate target terms for a source term, and the check of a proposal. It holds no model, and a proposal it checks is saved
nowhere, so a person reviews whatever the agent keeps.

Run it with `mise run mork:propose-mcp`."""

from __future__ import annotations

import functools
import json
from pathlib import Path
from typing import Optional

from rdflib import Graph

from . import cards as _cards
from .check import check
from .describe import describe_template as _describe_template, describe_term as _describe
from . import translations as _translations
from .rank import candidates as _candidates

LAYERS = ("instrument", "eligibility", "party", "behaviour", "foundation", "quantification", "vocabulary", "wording")


def _mtp() -> Path:
    import lattice_repo_catalogue as reader
    catalogue = reader.load()
    return catalogue.root / catalogue.module("mork").directory("mtp")


def teaching_pack() -> str:
    """MTP's L0 and its doctrine, partition and worked cassettes, the translation table of a source's legal words, and
    MCN's codebook: what a model learns MCN from."""
    mtp = _mtp()
    parts = [(mtp / "out" / "l0.txt").read_text(encoding="utf-8")]
    for name in ("doctrine.yaml", "partition.yaml"):
        parts.append(f"# {name}\n" + (mtp / "data" / name).read_text(encoding="utf-8"))
    for cassette in sorted((mtp / "data" / "cassettes").glob("*.yaml")):
        parts.append(f"# cassette {cassette.stem}\n" + cassette.read_text(encoding="utf-8"))
    parts.append(_translations.card())
    parts.append(_cards.codebook_card())
    return "\n\n".join(parts)


def target_cards(layers: list[str]) -> str:
    """The cards of the named LATTICE layers."""
    unknown = sorted(set(layers) - set(LAYERS))
    if unknown:
        raise ValueError(f"no layer {', '.join(unknown)}: choose from {', '.join(LAYERS)}")
    return "\n".join(_cards.render(m, _cards.layer_card(m)) for m in layers)


def _source(path: str) -> Graph:
    return Graph().parse(path)


def source_cards(path: str, namespace: str = "") -> str:
    """The cards of a source vocabulary in an RDF file, those under `namespace` when it is given."""
    g = _source(path)
    return _cards.render(Path(path).name, _cards.source_card(g, [namespace] if namespace else None))


def _libraries(paths: Optional[list[str]]) -> Graph:
    """The template libraries in the files named, RDF files or MCN files (`.mcn`), merged."""
    g = Graph()
    for path in paths or []:
        if Path(path).suffix == ".mcn":
            import mcn_decoder

            g += mcn_decoder.decode(Path(path).read_text(encoding="utf-8"))
        else:
            g.parse(path)
    return g


def template_cards(libraries: list[str]) -> str:
    """One line per template of the template libraries in the files named by path, each a library a proposal may read: its
    CURIE and library, its label, its definition and when to use it, what it writes, and its slots, which an instantiation
    gives a path each. A template's child is a line of its own, placed as a part of its template."""
    return template_cards_in(_libraries(libraries))


def template_cards_in(libraries: Graph) -> str:
    """The cards of the libraries of a graph the caller holds, such as a workspace's."""
    found = _cards.template_cards(libraries)
    return _cards.render("template libraries", found) if found else "# template libraries\n# no template library can be read, so a proposal instantiates no template\n"


def candidate_terms(path: str, term: str, layers: list[str], k: int = 8, namespace: str = "") -> str:
    """The target terms likeliest to match one source term, a CURIE or IRI of the source file, best first."""
    source = _cards.source_card(_source(path), [namespace] if namespace else None)
    found = [c for c in source if term in (c.curie, str(c.iri))]
    if not found:
        raise ValueError(f"{term} is not a term of {path}")
    targets = [c for m in layers for c in _cards.layer_card(m)]
    ranked = _candidates(found[0], targets, k, aliases=_translations.aliases())
    return "\n".join(f"{score:.2f} | {card.line()}" for card, score in ranked) or "no candidate shares a word with the term"


def describe_term(term: str, libraries: Optional[list[str]] = None) -> str:
    """One LATTICE term in depth, a CURIE such as ins:Permission or an IRI: its comment and utility in full, where it
    sits, the properties of it and to it, its individuals, and the laws its layer's shapes state about it. Read it for
    each term a card leaves unclear, before writing a mapping to it. A template of the libraries in the files named is read
    in depth too: its definition and examples in full, its slots, and the template in MCN."""
    return describe_term_in(term, _libraries(libraries))


def describe_term_in(term: str, libraries: Graph) -> str:
    """`describe_term` over the libraries of a graph the caller holds."""
    described = _describe_template(libraries, term) if len(libraries) else None
    return described if described is not None else _describe(term, LAYERS)


@functools.lru_cache(maxsize=1)
def _target() -> tuple[Graph, Graph]:
    """Every layer's specification and vocabulary, and every layer's shapes, merged, which a proposal's target terms and
    what it writes are checked against."""
    from .describe import _shapes

    vocabulary, shapes = Graph(), Graph()
    for m in LAYERS:
        layer = _cards._layer_graph(m)
        vocabulary += layer
        for prefix, namespace in layer.namespaces():
            vocabulary.bind(prefix, namespace, override=False)
        shapes += _shapes(m)
    return vocabulary, shapes


def check_mapping(mcn: str, sample: str = "", libraries: Optional[list[str]] = None) -> str:
    """Decodes, validates and compiles a proposal in MCN, checks that every target term is declared, and runs it over a
    sample source file when one is given, validating what it writes against the target layers' shapes, as JSON: whether
    it decoded, its schemes, and every finding, a shape's on the mapping that wrote its node. Give a sample whenever
    there is one, since only a run shows whether the meaning written keeps the layers' laws. Give the libraries the
    template cards were read from, as files, when the proposal instantiates a template."""
    return check_mapping_in(mcn, _source(sample) if sample else None, _libraries(libraries))


def check_mapping_in(mcn: str, sample: Optional[Graph], libraries: Graph) -> str:
    """`check_mapping` over a sample and libraries the caller holds as graphs."""
    vocabulary, shapes = _target()
    checked = check(mcn, sample=sample, target_vocabulary=vocabulary, target_shapes=shapes, libraries=libraries if len(libraries) else None)
    return json.dumps(checked.summary(), indent=1)


TOOLS = (teaching_pack, target_cards, source_cards, template_cards, candidate_terms, describe_term, check_mapping)


def build():
    """The MCP server with every tool of this module registered."""
    from mcp.server.mcpserver import MCPServer

    server = MCPServer("lattice-mork-propose", instructions=(
        "Propose MORK mappings from a source vocabulary to LATTICE. Read teaching_pack first, then the cards of the source "
        "and of the target layers, and template_cards where there are template libraries, ask candidate_terms where a source term's "
        "match is unclear, read describe_term for each target term and each template you mean to use, write the mapping scheme in "
        "MCN, and run check_mapping, with the same libraries, until it reports no error. Nothing is saved: a person reviews what you propose."))
    for tool in TOOLS:
        server.tool()(tool)
    return server


def main() -> None:
    build().run("stdio")


if __name__ == "__main__":
    main()
