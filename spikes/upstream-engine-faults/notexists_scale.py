# SPDX-License-Identifier: MPL-2.0
"""TSD-146. Round 2 of the closure step, NOT EXISTS against MINUS, on random trees of n members, dotNetRDF.
Run from the repository root: mise exec dotnet@10.0 -- python spikes/upstream-engine-faults/notexists_scale.py <n>
It reuses the step and the seed of ../eligibility-walk-forms/prove_d.py.
"""
import sys, os, time, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "eligibility-walk-forms"))
import prove_d as P
from rdflib import URIRef
from rdflib.namespace import SKOS
n = int(sys.argv[1]); rnd = random.Random(7)
mem = [P.N(f"c{i}") for i in range(n)]; edges = [(mem[i], mem[rnd.randrange(i)]) for i in range(1, n)]
s = URIRef(f"{P.SCHEME}-t{n}"); g = URIRef(f"{s}/closure"); d = URIRef(P.D(s)); W, REL = P.W, P.REL
with P.DotNetRdfStore() as st:
    st.add_all([(m, SKOS.inScheme, s, d) for m in mem] + [(c, REL, p, d) for c, p in edges])
    st.update(P.seed(g, s)); st.update(P.step(g, s))
    base = f"GRAPH <{g}> {{ ?m <{W}> ?a }} GRAPH <{d}> {{ ?a <{REL}> ?b . ?b skos:inScheme <{s}> }}"
    for k, w in (("MINUS", f"{base} MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }}"),
                 ("NOT EXISTS", f"{base} FILTER NOT EXISTS {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }}"),
                 ("NOT EXISTS, all in the default graph", "DEF")):
        if w == "DEF":
            st.update(f"ADD <{g}> TO DEFAULT ; ADD <{d}> TO DEFAULT")
            w = f"?m <{W}> ?a . ?a <{REL}> ?b . ?b skos:inScheme <{s}> FILTER NOT EXISTS {{ ?m <{W}> ?b }}"
        t = time.perf_counter()
        try: c = st.select(f"{P.PFX}SELECT (COUNT(*) AS ?n) WHERE {{ {w} }}")[0]["n"]
        except Exception: c = "timeout"
        print(f"n={n} {k}: {c} {time.perf_counter() - t:.2f}s", flush=True)
