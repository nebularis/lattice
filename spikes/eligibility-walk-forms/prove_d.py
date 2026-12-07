# SPDX-License-Identifier: MPL-2.0
"""ECC-1h: ECC-Q18 option (d) on dotNetRDF 3.5.2.
The closure among a scheme's members is written by a generated SPARQL update into a graph of the scheme version,
checked by its law, compared with a reference, and read by the decision. Run from the repository root:
  mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/prove_d.py --out <dir>/ecc1h.json
"""
import argparse, json, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from measure_long import Case, SCHEME, REL, PFX, EX, small_cases, scale_cases, decisions, wrong, il, N
from lattice_testing_dotnetrdf import DotNetRdfStore, runtime_version
from rdflib import URIRef
from rdflib.namespace import SKOS

W = EX["withinAmongMembers"]

def D(s): return f"{s}/data"

def seed(g, s):
    """Reflexive among members."""
    return f"{PFX}INSERT {{ GRAPH <{g}> {{ ?m <{W}> ?m }} }} WHERE {{ GRAPH <{D(s)}> {{ ?m skos:inScheme <{s}> }} }}"

def step(g, s):
    """One step up among members, adding only what is missing."""
    return (f"{PFX}INSERT {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }} WHERE {{ GRAPH <{g}> {{ ?m <{W}> ?a }} "
            f"GRAPH <{D(s)}> {{ ?a <{REL}> ?b . ?b skos:inScheme <{s}> }} MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }} }}")

# The law, each an ASK that is true when the law is broken.
def laws(g, s):
    return {
        "reflexive": f"{PFX}ASK {{ GRAPH <{D(s)}> {{ ?m skos:inScheme <{s}> }} MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?m }} }} }}",
        "closed": f"{PFX}ASK {{ GRAPH <{g}> {{ ?m <{W}> ?a }} GRAPH <{D(s)}> {{ ?a <{REL}> ?b . ?b skos:inScheme <{s}> }} "
                  f"MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }} }}",
        "members_only": f"{PFX}ASK {{ {{ GRAPH <{g}> {{ ?m <{W}> ?x }} MINUS {{ GRAPH <{D(s)}> {{ ?m skos:inScheme <{s}> }} }} }} "
                        f"UNION {{ GRAPH <{g}> {{ ?x <{W}> ?m }} MINUS {{ GRAPH <{D(s)}> {{ ?m skos:inScheme <{s}> }} }} }} }}",
        "grounded": f"{PFX}ASK {{ GRAPH <{g}> {{ ?m <{W}> ?a }} FILTER (?m != ?a) MINUS {{ "
                    f"GRAPH <{g}> {{ ?m <{W}> ?p }} GRAPH <{D(s)}> {{ ?p <{REL}> ?a . ?p skos:inScheme <{s}> }} }} }}",
    }

def publish(st, g, s):
    """Seed, then steps until one adds nothing. Returns rounds, seconds, triples."""
    cnt = f"SELECT (COUNT(*) AS ?n) WHERE {{ GRAPH <{g}> {{ ?m <{W}> ?a }} }}"
    t0 = time.perf_counter(); st.update(seed(g, s)); rounds, before = 0, -1
    n = int(st.select(cnt)[0]["n"])
    while n != before:
        before = n; st.update(step(g, s)); rounds += 1; n = int(st.select(cnt)[0]["n"])
    return rounds, time.perf_counter() - t0, n

def decide(case, g):
    below = lambda cs: f"EXISTS {{ GRAPH <{g}> {{ ?candidate <{W}> ?t }} FILTER (?t IN ({il(cs)})) }}"
    above = lambda cs: f"EXISTS {{ GRAPH <{g}> {{ ?t <{W}> ?candidate }} FILTER (?t IN ({il(cs)}) && ?t != ?candidate) }}"
    if not case.X: dec = f'IF({below(case.R)}, "Permitted", "Denied")'
    else: dec = f'IF({below(case.X)}, "Denied", IF({below(case.R)}, IF({above(case.X)}, "Undetermined", "Permitted"), "Denied"))'
    return (PFX + f"SELECT ?candidate ?decision WHERE {{ GRAPH <{D(case.scheme)}> {{ ?candidate skos:inScheme <{case.scheme}> }} BIND({dec} AS ?decision) }}")

def reference(case):
    return {(m, a) for m in case.members for a in case._bfs(m, case.adj["mem_f"], True)}

def written(st, g):
    return {(r["m"], r["a"]) for r in st.select(f"SELECT ?m ?a WHERE {{ GRAPH <{g}> {{ ?m <{W}> ?a }} }}")}

def load(st, case, s):
    d = URIRef(D(s))
    st.add_all([(m, SKOS.inScheme, s, d) for m in case.members] + [(n, EX.kind, EX.Other, d) for n in case.nonmembers]
               + [(c, REL, p, d) for c, p in case.edges])

def prove(st, case, version, timed):
    s = URIRef(f"{SCHEME}-{case.name}-v{version}"); g = URIRef(f"{s}/closure"); case.scheme = s
    load(st, case, s)
    rounds, secs, n = publish(st, g, s)
    broken = [k for k, q in laws(g, s).items() if st.ask(q)]
    ref = reference(case); got = written(st, g)
    q = decide(case, g); times = []
    for _ in range(3 if timed else 1):
        t0 = time.perf_counter(); res = st.select(q); times.append(time.perf_counter() - t0)
    dd = {r["candidate"]: str(r["decision"]) for r in res}
    return dict(case=case.name, version=version, members=len(case.members), rounds=rounds, publish_s=secs, triples=n,
                laws_broken=broken, missing=len(ref - got), extra=len(got - ref), decide_s=statistics.median(times),
                wrong=wrong(dd, case.truth()), graph=str(g))

def probes(st, case, g, s):
    """Each law must catch its own break: a triple taken out or put in, then put back."""
    ref = sorted(reference(case), key=str); out = {}
    refl = next((m, a) for m, a in ref if m == a)
    step_ = next(((m, a) for m, a in ref if m != a), None)
    non = next(iter(case.nonmembers))
    unrel = next(((m, a) for m in sorted(case.members, key=str) for a in sorted(case.members, key=str) if (m, a) not in set(ref)), None)
    trials = {"reflexive": ("DELETE", refl), "members_only": ("INSERT", (refl[0], non))}
    if step_: trials["closed"] = ("DELETE", step_)
    if unrel: trials["grounded"] = ("INSERT", unrel)
    L = laws(g, s)
    for law, (op, (m, a)) in trials.items():
        st.update(f"{op} DATA {{ GRAPH <{g}> {{ <{m}> <{W}> <{a}> }} }}")
        out[law] = st.ask(L[law])
        st.update(f"{'INSERT' if op == 'DELETE' else 'DELETE'} DATA {{ GRAPH <{g}> {{ <{m}> <{W}> <{a}> }} }}")
    out["restored"] = not any(st.ask(q) for q in L.values())
    return out

def v2(case):
    """A second version of the scheme: one member leaves (its links now pass a non-member), one link moves."""
    ms = sorted(case.members, key=str)
    gone = next((m for m in ms if case.adj["mem_r"][m] and case.adj["mem_f"][m] and m not in case.R + case.X), None)
    edges = list(case.edges)
    mover = next(((c, p) for c, p in edges if gone not in (c, p) and c in case.members and c not in case.R + case.X), None)
    if mover:
        ok = [m for m in ms if m not in (mover[0], mover[1], gone)]
        other = next((m for m in ok if mover[0] not in case._bfs(m, case.adj["full_f"], True)), ok[0])  # a cycle if no other
        edges = [e for e in edges if e != mover] + [(mover[0], other)]
    return Case(case.name, case.members - {gone}, (case.nonmembers | {gone}) - {None}, edges, case.R, case.X, timed=case.timed)

def main(out):
    rows = []
    print("dotNetRDF", runtime_version(), flush=True)
    with DotNetRdfStore() as st:
        for case in small_cases() + scale_cases():
            st.reset()
            r1 = prove(st, case, 1, case.timed)
            c2 = v2(case)
            before = written(st, URIRef(r1["graph"]))
            r2 = prove(st, c2, 2, case.timed)
            r2["v1_unchanged"] = written(st, URIRef(r1["graph"])) == before
            # v1 decided again after v2 is published
            case.scheme = URIRef(f"{SCHEME}-{case.name}-v1")
            dd = {r["candidate"]: str(r["decision"]) for r in st.select(decide(case, URIRef(r1["graph"])))}
            r2["v1_wrong_after_v2"] = wrong(dd, case.truth())
            if not case.timed: r1["probes"] = probes(st, case, URIRef(r1["graph"]), case.scheme)
            for r in (r1, r2): print(json.dumps(r), flush=True); rows.append(r)
    json.dump(rows, open(out, "w"), indent=1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); main(ap.parse_args().out)
