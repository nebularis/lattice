# SPDX-License-Identifier: MPL-2.0
"""ECC-1k. Run from the repository root: mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/member_links.py [oxigraph jena dotnetrdf]
Two forms that keep a walk among a scheme's members without storing its closure, on the schemes of benchmark/eligibility-closure-among-members.
(e) a graph of only the links whose two ends are members, written by one update and read by a path of one step or more inside that graph, in three spellings.
(f) interval labels, a pre-order number and a last-descendant number a member, computed in code and read by a range filter. One parent a member only, and no cycle among members."""
import os, statistics, sys, time
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "benchmark", "eligibility-closure-among-members"))
from rdflib import Literal, URIRef
import check
from check import EX, REL, PFX, data_graph, scheme_iri, load, wrong_decisions

LINKS = lambda s: f"{s}/links"
LABELS = lambda s: f"{s}/labels"


def write_links(engine, s):
    engine.update(f"{PFX}INSERT {{ GRAPH <{LINKS(s)}> {{ ?a <{REL}> ?b }} }} WHERE {{ GRAPH <{data_graph(s)}> {{ ?a <{REL}> ?b . "
                  f"?a skos:inScheme <{s}> . ?b skos:inScheme <{s}> }} }}")


def links(engine, s):
    return {(r["a"], r["b"]) for r in engine.select(f"SELECT ?a ?b WHERE {{ GRAPH <{LINKS(s)}> {{ ?a <{REL}> ?b }} }}")}


def single_parent(scheme):
    return all(len(parents) <= 1 for parents in scheme.up().values())


def write_labels(engine, scheme, s):
    up, kids = scheme.up(), defaultdict(list)
    for child, parents in up.items():
        for parent in parents:
            kids[parent].append(child)
    pre, last, n = {}, {}, 0
    for root in sorted(m for m in scheme.members if not up.get(m)):
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if done:
                last[node] = n - 1
                continue
            pre[node] = n
            n += 1
            stack.append((node, True))
            stack += [(k, False) for k in kids[node]]
    if len(pre) != len(scheme.members):
        return False  # a cycle among members has no root, so no numbering
    g = URIRef(LABELS(s))
    engine.load([(m, EX.pre, Literal(pre[m]), g) for m in scheme.members] + [(m, EX.last, Literal(last[m]), g) for m in scheme.members])
    return True


PATHS = {"bound": f"<{REL}>+", "plus": f"<{REL}>+", "step": f"<{REL}>/<{REL}>*", "star": f"<{REL}>*"}


def decide_links(scheme, s, path="bound"):
    """Four spellings. In all but `star` the concept itself is an equality and the path takes one step or more.
    `bound` ends the path at a variable and tests it with `IN`, the form TSD-112 measured right on dotNetRDF. `step` is one step and then any number.
    `star` relies on a zero-length path from a member with no link among members, which is in no triple of the links graph and gets no row on
    Oxigraph (TSD-08). `plus` puts a one-or-more path with a constant end inside `EXISTS`, which dotNetRDF can answer wrongly (TSD-112)."""
    g, hop = LINKS(s), PATHS[path]
    if path == "bound":
        listed = lambda cs: ", ".join(f"<{c}>" for c in cs)
        below = lambda cs: f"?candidate IN ({listed(cs)}) || EXISTS {{ GRAPH <{g}> {{ ?candidate {hop} ?t }} FILTER (?t IN ({listed(cs)})) }}"
        above = lambda cs: f"EXISTS {{ GRAPH <{g}> {{ ?t {hop} ?candidate }} FILTER (?t IN ({listed(cs)}) && ?t != ?candidate) }}"
        return wrap(scheme, s, below, above)
    own = "" if path == "star" else "?candidate = <{c}> || "
    below = lambda cs: " || ".join(own.format(c=c) + f"EXISTS {{ GRAPH <{g}> {{ ?candidate {hop} <{c}> }} }}" for c in cs)
    above = lambda cs: " || ".join(f"(?candidate != <{c}> && EXISTS {{ GRAPH <{g}> {{ <{c}> {hop} ?candidate }} }})" for c in cs)
    return wrap(scheme, s, below, above)


def decide_labels(scheme, s):
    g = LABELS(s)
    inside = lambda inner, outer: (f"EXISTS {{ GRAPH <{g}> {{ {inner} <{EX.pre}> ?pQQ . {outer} <{EX.pre}> ?lQQ . {outer} <{EX.last}> ?hQQ }} "
                                   f"FILTER (?pQQ >= ?lQQ && ?hQQ >= ?pQQ) }}")
    below = lambda cs: " || ".join(inside("?candidate", f"<{c}>").replace("QQ", str(i)) for i, c in enumerate(cs))
    above = lambda cs: " || ".join(inside(f"<{c}>", "?candidate").replace("FILTER (", f"FILTER (?candidate != <{c}> && ").replace("QQ", str(i))
                                   for i, c in enumerate(cs))
    return wrap(scheme, s, below, above)


def wrap(scheme, s, below, above):
    if scheme.excluded:
        d = (f'IF({below(scheme.excluded)}, "Denied", IF({below(scheme.required)}, '
             f'IF({above(scheme.excluded)}, "Undetermined", "Permitted"), "Denied"))')
    else:
        d = f'IF({below(scheme.required)}, "Permitted", "Denied")'
    return f"{PFX}SELECT ?candidate ?decision WHERE {{ GRAPH <{data_graph(s)}> {{ ?candidate skos:inScheme <{s}> }} BIND({d} AS ?decision) }}"


def timed(engine, query, scheme):
    times = []
    for _ in range(3):
        start = time.perf_counter()
        rows = engine.select(query)
        times.append(time.perf_counter() - start)
    return statistics.median(times), len(wrong_decisions({r["candidate"]: str(r["decision"]) for r in rows}, scheme.decisions()))


def run(engine, scheme, version):
    s = scheme_iri(scheme, version)
    load(engine, scheme, s)
    start = time.perf_counter()
    write_links(engine, s)
    wrote = time.perf_counter() - start
    want = {(c, p) for c, ps in scheme.up().items() for p in ps}
    got = links(engine, s)
    forms = " | ".join("{:.3f} | {}".format(*timed(engine, decide_links(scheme, s, path), scheme)) for path in PATHS)
    wrong = wrong_decisions({r["candidate"]: str(r["decision"]) for r in engine.select(decide_links(scheme, s))}, scheme.decisions())
    labels = "no intervals, a second parent or a cycle among members | |"
    if single_parent(scheme) and write_labels(engine, scheme, s):
        try:
            f_seconds, f_wrong = timed(engine, decide_labels(scheme, s), scheme)
            labels = f"{2 * len(scheme.members):,} | {f_seconds:.3f} | {f_wrong}"
        except Exception as error:
            labels = f"{2 * len(scheme.members):,} | failed | {type(error).__name__}"
    print(f"| {engine.name} | {scheme.name} v{version} | {len(scheme.members):,} | {wrote:.3f} | {len(got):,} | {got == want} | {forms} | {labels} |",
          flush=True)
    return s, got == want and not wrong


def main():
    names = sys.argv[1:] or [e.name for e in check.ENGINES]
    print("| Engine | Scheme | Members | (e) write s | (e) triples | (e) equal to the links among members | (e) `p+` to a variable s | wrong | (e) `p+` s | wrong | (e) `p/p*` s | wrong | (e) `p*` s | wrong | (f) triples | (f) decide s | (f) wrong |")
    print("|" + "---|" * 17)
    right = True
    for engine_class in [e for e in check.ENGINES if e.name in names]:
        for scheme in check.hand_schemes() + check.tree_schemes(check.FULL_TREE):
            engine = engine_class()
            try:
                first, ok = run(engine, scheme, 1)
                before = links(engine, first)
                _, ok2 = run(engine, scheme.second_version(), 2)
                right = right and ok and ok2 and links(engine, first) == before
            finally:
                engine.close()
    print("every (e) graph and decision right, and version 1 unchanged by version 2" if right else "WRONG, see the rows")
    return 0 if right else 1


if __name__ == "__main__":
    sys.exit(main())
