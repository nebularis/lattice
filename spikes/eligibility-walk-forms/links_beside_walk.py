# SPDX-License-Identifier: MPL-2.0
"""ECC-1m. Run from the repository root: mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/links_beside_walk.py [rdflib oxigraph jena dotnetrdf]
The links graph of ECC-Q17's (e) beside today's plain walk and the `NOT IN` list, in one harness, on rdflib and Oxigraph, which ECC-1k left out, and on
Jena ARQ and dotNetRDF when they are named. With no argument it runs rdflib and Oxigraph.
The scheme's statements sit in the default graph, as the compiled query reads them, and the links among members in the named graph that
`vocabulary.member_links.publication_update` writes, the generated update, whose `WHERE` tests each end's membership in an `EXISTS` filter.
The same update with three triple patterns in its `WHERE` is timed beside it, into a graph of its own. The two `ASK` queries of law V7,
`vocabulary.member_links.law_checks`, must be false for the written graph and true once a triple is put in or taken out.
Each form decides every member of the benchmark's schemes, both versions of each, and is compared with the walk among members computed apart.
Exit 1 if a links graph, a law check or a decision of the links form is wrong. The other two forms are reported, and the plain walk is expected to be wrong
wherever a link runs through a non-member."""
import os, statistics, sys, time
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "benchmark", "eligibility-closure-among-members"))
import rdflib
from rdflib import Dataset, URIRef
from rdflib.namespace import SKOS
import check
from check import EX, REL, PFX, scheme_iri, wrong_decisions
from vocabulary.member_links import law_checks, links_graph, publication_update

LINKS = lambda s: str(links_graph(s))
listed = lambda cs: ", ".join(f"<{c}>" for c in cs)


class RdflibEngine:
    """rdflib's own evaluator over a `Dataset`, the scheme in its default graph."""
    name = "rdflib"

    def __init__(self):
        self.store = Dataset()

    def load(self, triples):
        for triple in triples:
            self.store.default_graph.add(triple)

    def update(self, text):
        self.store.update(text)

    def select(self, text):
        return [{str(k): v for k, v in row.asdict().items()} for row in self.store.query(text)]

    def ask(self, text):
        return bool(self.store.query(text).askAnswer)

    versions = staticmethod(lambda: {"rdflib": rdflib.__version__})


class OxigraphEngine(check.OxigraphEngine):
    def load(self, triples):
        text = "".join(" ".join(term.n3() for term in triple) + " .\n" for triple in triples)
        self.store.load(input=text.encode("utf-8"), format=self.ox.RdfFormat.N_TRIPLES)


class KitLoad:
    def load(self, triples):
        self.store.load("".join(" ".join(term.n3() for term in triple) + " .\n" for triple in triples))


class JenaEngine(KitLoad, check.JenaEngine):
    pass


class DotNetEngine(KitLoad, check.DotNetEngine):
    pass


ENGINES = (RdflibEngine, OxigraphEngine, JenaEngine, DotNetEngine)
DEFAULT = ("rdflib", "oxigraph")


def load(engine, scheme, s):
    engine.load([(m, SKOS.inScheme, s) for m in scheme.members] + [(x, EX.kind, EX.Other) for x in scheme.nonmembers]
                + [(c, REL, p) for c, p in scheme.edges])


def write_links(engine, s, generated=True):
    """Returns the seconds the update took and the graph it wrote. The generated update writes the member links graph. The same
    update with three triple patterns goes to a graph of its own, so the decisions read what the generated one wrote."""
    g = LINKS(s) if generated else LINKS(s) + "-patterns"
    text = publication_update(s) if generated else (
        f"{PFX}INSERT {{ GRAPH <{g}> {{ ?a <{REL}> ?b }} }} WHERE {{ ?a <{REL}> ?b . ?a skos:inScheme <{s}> . ?b skos:inScheme <{s}> }}")
    start = time.perf_counter()
    engine.update(text)
    return time.perf_counter() - start, g


def law(engine, scheme, s, got):
    """Whether V7's two checks are false for the written graph and, on a small scheme, each true for its own break and false again once mended."""
    checks = law_checks(s)
    broken = lambda: {name: engine.ask(text) for name, text in checks.items()}
    start = time.perf_counter()
    holds = broken() == {"too-many": False, "too-few": False}
    seconds = time.perf_counter() - start
    if scheme.timed or not got:
        return holds, "", seconds
    g, (a, b) = LINKS(s), sorted(got)[0]
    stray = f"<{sorted(scheme.members)[0]}> <{REL}> <{sorted(scheme.nonmembers)[0]}>"
    engine.update(f"INSERT DATA {{ GRAPH <{g}> {{ {stray} }} }}")
    caught = broken() == {"too-many": True, "too-few": False}
    engine.update(f"DELETE DATA {{ GRAPH <{g}> {{ {stray} }} }} ; DELETE DATA {{ GRAPH <{g}> {{ <{a}> <{REL}> <{b}> }} }}")
    caught = caught and broken() == {"too-many": False, "too-few": True}
    engine.update(f"INSERT DATA {{ GRAPH <{g}> {{ <{a}> <{REL}> <{b}> }} }}")
    return holds and broken() == {"too-many": False, "too-few": False}, caught, seconds


def links(engine, g):
    return {(r["a"], r["b"]) for r in engine.select(f"SELECT ?a ?b WHERE {{ GRAPH <{g}> {{ ?a <{REL}> ?b }} }}")}


def exceptions(scheme):
    """The plan's lists (ADR-A158 decision 9): the members the plain walk places below a concept, or above an excluded one, only through a non-member."""
    up_all, down_all = defaultdict(set), defaultdict(set)
    for child, parent in scheme.edges:
        up_all[child].add(parent)
        down_all[parent].add(child)
    up = scheme.up()
    down = defaultdict(set)
    for child, parents in up.items():
        for parent in parents:
            down[parent].add(child)
    below = {c: sorted((scheme.reaches(c, down_all) & scheme.members) - scheme.reaches(c, down), key=str) for c in scheme.required + scheme.excluded}
    above = {c: sorted(((scheme.reaches(c, up_all) - {c}) & scheme.members) - (scheme.reaches(c, up) - {c}), key=str) for c in scheme.excluded}
    return below, above


def decide(scheme, s, below, above):
    if scheme.excluded:
        d = (f'IF({below(scheme.excluded)}, "Denied", IF({below(scheme.required)}, '
             f'IF({above(scheme.excluded)}, "Undetermined", "Permitted"), "Denied"))')
    else:
        d = f'IF({below(scheme.required)}, "Permitted", "Denied")'
    return f"{PFX}SELECT ?candidate ?decision WHERE {{ ?candidate skos:inScheme <{s}> . BIND({d} AS ?decision) }}"


def plain(scheme, s):
    """Today's compiled spelling where the plan lists no exception."""
    return decide(scheme, s, lambda cs: f"EXISTS {{ ?candidate <{REL}>* ?target . FILTER (?target IN ({listed(cs)})) }}",
                  lambda cs: f"EXISTS {{ ?target <{REL}>+ ?candidate . FILTER (?target IN ({listed(cs)})) }}")


def not_in(scheme, s):
    """Today's compiled spelling with the plan's lists, a concept that has exceptions walked on its own."""
    eb, ea = exceptions(scheme)

    def walk(cs, path, found):
        return "(" + " || ".join(f"(EXISTS {{ {path(c)} }} && ?candidate NOT IN ({listed(found[c])}))" if found[c] else f"EXISTS {{ {path(c)} }}" for c in cs) + ")"

    return (decide(scheme, s, lambda cs: walk(cs, lambda c: f"?candidate <{REL}>* <{c}>", eb), lambda cs: walk(cs, lambda c: f"<{c}> <{REL}>+ ?candidate", ea)),
            sum(map(len, eb.values())) + sum(map(len, ea.values())))


def from_links(scheme, s):
    """The spelling TSD-148 advises. The concept itself is an equality, and the path takes one step or more and ends at a variable tested by `IN`."""
    g = LINKS(s)
    return decide(scheme, s, lambda cs: f"?candidate IN ({listed(cs)}) || EXISTS {{ GRAPH <{g}> {{ ?candidate <{REL}>+ ?t }} FILTER (?t IN ({listed(cs)})) }}",
                  lambda cs: f"EXISTS {{ GRAPH <{g}> {{ ?t <{REL}>+ ?candidate }} FILTER (?t IN ({listed(cs)}) && ?t != ?candidate) }}")


def timed(engine, query, scheme):
    times = []
    for _ in range(3 if scheme.timed else 1):
        start = time.perf_counter()
        rows = engine.select(query)
        times.append(time.perf_counter() - start)
    return statistics.median(times), len(wrong_decisions({r["candidate"]: str(r["decision"]) for r in rows}, scheme.decisions()))


def run(engine, scheme, version):
    s = scheme_iri(scheme, version)
    load(engine, scheme, s)
    want = {(c, p) for c, ps in scheme.up().items() for p in ps}
    wrote_patterns, same = float("nan"), True
    # rdflib runs the three patterns as a cross product (TSD-144), minutes at 9,000 members, so it writes one large version that way and no more
    if not (engine.name == "rdflib" and scheme.timed and len(scheme.members) > 1000 and (scheme.name, version) != ("tree", 1)):
        wrote_patterns, g = write_links(engine, s, generated=False)
        same = links(engine, g) == want
    wrote, g = write_links(engine, s)
    got = links(engine, g)
    holds, caught, law_s = law(engine, scheme, s, got)
    listing, count = not_in(scheme, s)
    plain_s, plain_wrong = timed(engine, plain(scheme, s), scheme)
    list_s, list_wrong = timed(engine, listing, scheme)
    links_s, links_wrong = timed(engine, from_links(scheme, s), scheme)
    print(f"| {engine.name} | {scheme.name} v{version} | {len(scheme.members):,} | {count:,} | {len(listing) // 1024} | {wrote_patterns:.3f} | {same} | {wrote:.3f} | {len(got):,} | {got == want} | {holds} | {caught} | {law_s:.3f} | "
          f"{plain_s:.3f} | {plain_wrong} | {list_s:.3f} | {list_wrong} | {links_s:.3f} | {links_wrong} |", flush=True)
    if hasattr(engine, "close"):
        engine.close()
    return same and got == want and holds and caught != False and not links_wrong


def main():
    names = sys.argv[1:] or DEFAULT
    chosen = [e for e in ENGINES if e.name in names]
    print("versions:", {k: v for e in chosen for k, v in e.versions().items()}, flush=True)
    print("| Engine | Scheme | Members | Exceptions | `NOT IN` query KB | Write by patterns s | equal | Generated write s | Links triples | Links equal to the links among members | Law holds | Law catches each break | Law checks s | Plain walk s | wrong | `NOT IN` s | wrong | Links graph s | wrong |")
    print("|" + "---|" * 19)
    right = True
    for engine_class in chosen:
        for scheme in check.hand_schemes() + check.tree_schemes(check.QUICK_TREE if os.environ.get("ECC_CLOSURE_QUICK") else check.FULL_TREE):
            for version, each in ((1, scheme), (2, scheme.second_version())):
                right = run(engine_class(), each, version) and right
    print("every links graph, every law check and every decision read from the links graph right" if right else "WRONG, see the rows")
    return 0 if right else 1


if __name__ == "__main__":
    sys.exit(main())
