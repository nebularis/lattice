# SPDX-License-Identifier: MPL-2.0
"""TSD-144. Standalone. On rdflib 7.6.0 the released ordering takes seconds where the patched one takes milliseconds.
Run from this folder: mise exec -- python -m pytest -s test_rdflib_bgp_order.py"""
import collections, time
import pytest
from rdflib import Graph, URIRef, Variable, BNode
import rdflib.plugins.sparql.evaluate as ev

E = "http://example.org/"
P, M, S = URIRef(E + "p"), URIRef(E + "m"), URIRef(E + "s")
# Every node is a member, and n0 is the root of a tree of fan-out 4.
QUERY = f"""SELECT (COUNT(*) AS ?n) WHERE {{
  ?r <{P}> ?u1 . ?u1 <{P}> ?u2 . ?u2 <{P}> ?u3 . ?u3 <{P}> <{E}n0> .
  ?u1 <{M}> <{S}> . ?u2 <{M}> <{S}> . ?u3 <{M}> <{S}> .
}}"""

def tree(n):
    g = Graph()
    for i in range(n):
        g.add((URIRef(f"{E}n{i}"), M, S))
        if i: g.add((URIRef(f"{E}n{i}"), P, URIRef(f"{E}n{(i - 1) // 4}")))
    return g

_released_eval_part = ev.evalPart

def patched_eval_part(ctx, part):
    # As released, but a variable counts as bound once a pattern placed before it binds it.
    if part.name != "BGP":
        return _released_eval_part(ctx, part)
    remaining, ordered, known = list(part.triples), [], set()
    while remaining:
        best = min(remaining, key=lambda t: sum(1 for n in t if ctx[n] is None and n not in known))
        remaining.remove(best); ordered.append(best)
        known.update(n for n in best if ctx[n] is None)
    return ev.evalBGP(ctx, ordered)

@pytest.fixture(params=["as released", "patched"])
def mode(request, monkeypatch):
    if request.param == "patched":
        monkeypatch.setattr(ev, "evalPart", patched_eval_part)
    return request.param

@pytest.mark.parametrize("n", [100, 200])
def test_a_chain_with_member_tests_is_joined_along_the_chain(mode, n):
    t0 = time.perf_counter()
    rows = list(tree(n).query(QUERY))
    took = time.perf_counter() - t0
    print(f"\n{mode} n={n}: {took:.3f}s, {rows[0].n} rows")
    assert int(rows[0].n) == len([i for i in range(n) if _depth(i) == 4])
    assert took < 1.0

def _depth(i):
    d = 0
    while i: i, d = (i - 1) // 4, d + 1
    return d
