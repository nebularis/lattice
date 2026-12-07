# SPDX-License-Identifier: MPL-2.0
"""TSD-144 and TSD-145. A tree of n members, a union of two chains, with and without member tests.
Run from the repository root: mise exec -- python spikes/upstream-engine-faults/dn_min.py <engine> <n>[,<n>...] <k>,<k> member|plain
e.g. dn_min.py rdflib 100,200 3,4 member
"""
import os, sys, time
from rdflib import Graph, URIRef
from mork_compilers.engines import run_query
E = "http://example.org/"; P = URIRef(E + "p"); M = URIRef(E + "m"); SCH = URIRef(E + "s")
def tree(n):
    g = Graph()
    for i in range(n):
        g.add((URIRef(f"{E}n{i}"), M, SCH))
        if i: g.add((URIRef(f"{E}n{i}"), P, URIRef(f"{E}n{(i - 1) // 4}")))
    return g
def chain(k, member):
    nodes = ["?r"] + [f"?u{i}" for i in range(1, k)] + [f"<{E}n0>"]
    s = " ".join(f"{nodes[i]} <{P}> {nodes[i+1]} ." for i in range(k))
    if member: s += " " + " ".join(f"{v} <{M}> <{SCH}> ." for v in nodes[1:-1])
    return s
engine = sys.argv[1]
for n in map(int, sys.argv[2].split(",")):
    g = tree(n)
    ks = [int(x) for x in sys.argv[3].split(",")]
    member = sys.argv[4] == "member"
    cases = [(f"chain k{k}", f"SELECT (COUNT(*) AS ?c) WHERE {{ {chain(k, member)} }}") for k in ks]
    cases.append((f"union {ks}", "SELECT (COUNT(*) AS ?c) WHERE { " + " UNION ".join("{ " + chain(k, member) + " }" for k in ks) + " }"))
    if len(ks) == 2:
        renamed = chain(ks[1], member).replace("?u", "?w")
        cases.append((f"union {ks}, right branch renamed", "SELECT (COUNT(*) AS ?c) WHERE { { " + chain(ks[0], member) + " } UNION { " + renamed + " } }"))
        cases.append((f"union {ks}, left branch renamed", "SELECT (COUNT(*) AS ?c) WHERE { { " + chain(ks[0], member).replace("?u", "?w") + " } UNION { " + chain(ks[1], member) + " } }"))
    for label, q in cases:
        t0 = time.perf_counter()
        try: c = list(run_query(g, q, engine=engine))[0]["c"]
        except Exception as e: c = repr(e)[:70]
        print(engine, n, label, f"{time.perf_counter()-t0:.2f}s", c, flush=True)
