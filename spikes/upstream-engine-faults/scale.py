# SPDX-License-Identifier: MPL-2.0
"""TSD-143. Run from the repository root: mise exec -- python spikes/upstream-engine-faults/scale.py <engine> <n> [<n> ...]
Minimal shape of ECC-1g's sub-select form: n candidates, a sub-select reached once, joined in an OPTIONAL."""
import os, sys, time
from rdflib import Graph, URIRef
from mork_compilers.engines import run_query
E = "http://example.org/"
def graph(n):
    g = Graph()
    for i in range(n):
        g.add((URIRef(f"{E}c{i}"), URIRef(E + "p"), URIRef(E + "x")))
        if i % 10 == 0: g.add((URIRef(f"{E}c{i}"), URIRef(E + "q"), URIRef(E + "x")))
    return g
Q = {
 "filter": f"SELECT ?c ?hit WHERE {{ ?c <{E}p> <{E}x> . OPTIONAL {{ {{ SELECT DISTINCT ?hit WHERE {{ ?hit <{E}q> <{E}x> }} }} FILTER (?hit = ?c) }} }}",
 "shared": f"SELECT ?c ?hit WHERE {{ ?c <{E}p> <{E}x> . OPTIONAL {{ SELECT DISTINCT ?c (?c AS ?hit) WHERE {{ ?c <{E}q> <{E}x> }} }} }}",
}
def _hit(r):
    try: return r["hit"]
    except (KeyError, IndexError): return None
engine = sys.argv[1]
for n in map(int, sys.argv[2:]):
    g = graph(n)
    for k, q in Q.items():
        t0 = time.perf_counter()
        try: rows = list(run_query(g, q, engine=engine)); hits = sum(1 for r in rows if _hit(r) is not None)
        except Exception as e: rows, hits = [], repr(e)[:80]
        print(engine, n, k, f"{time.perf_counter()-t0:.2f}s", len(rows), "hits", hits, flush=True)
