# SPDX-License-Identifier: MPL-2.0
"""ECC-1g: the NOT IN list against (a) an unrolled walk among members and (c) a derived closure among members.
Run from the repository root, one engine per run:
  mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/measure_forms.py --engine oxigraph --out <dir>/oxigraph.json
Then: mise exec -- python spikes/eligibility-walk-forms/measure_forms.py --report <dir>
"""
import argparse, json, statistics, sys, time, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure_long import (Case, SCHEME, REL, PFX, EX, small_cases, scale_cases, render, decisions, wrong, il, fmt)
from collections import defaultdict
from rdflib import Graph
from rdflib.namespace import SKOS

WITHIN = EX["withinAmongMembers"]  # stands for a Surface closure relation

def depth(case):
    """Longest chain among members, in edges. None if the members hold a cycle."""
    par = case.adj["mem_f"]; memo, onstack = {}, set()
    def go(u):
        if u in memo: return memo[u]
        if u in onstack: raise ValueError
        onstack.add(u); d = max((1 + go(p) for p in par[u]), default=0); onstack.discard(u)
        memo[u] = d; return d
    try: return max((go(m) for m in case.members), default=0)
    except ValueError: return None

# ---------- (a) unrolled ----------
def chain(a, b, k):
    """a reaches b in exactly k steps, every node between a member."""
    if k == 1: return f"{a} <{REL}> {b} ."
    mids = [f"?u{i}" for i in range(1, k)]
    nodes = [a] + mids + [b]
    steps = " ".join(f"{nodes[i]} <{REL}> {nodes[i + 1]} ." for i in range(k))
    member = " ".join(f"{m} skos:inScheme <{SCHEME}> ." for m in mids)
    return steps + " " + member
def reached_set(cs, d, var, up):
    """Members reached among members from the concepts, computed once: up=False walks down to candidates, up=True walks above."""
    br = []
    for c in cs:
        if not up: br.append(f"{{ BIND(<{c}> AS {var}) }}")
        for k in range(1, d + 1):
            br.append("{ " + (chain(var, f"<{c}>", k) if not up else chain(f"<{c}>", var, k)) + " }")
    return f"{{ SELECT DISTINCT {var} WHERE {{ {' UNION '.join(br)} }} }}"
def decide_sub(case, d):
    R = reached_set(case.R, d, "?r", False)
    body = f"  OPTIONAL {{ {R} FILTER (?r = ?candidate) }}\n"
    if not case.X:
        dec = 'IF(BOUND(?r), "Permitted", "Denied")'
    else:
        body += f"  OPTIONAL {{ {reached_set(case.X, d, '?x', False)} FILTER (?x = ?candidate) }}\n"
        body += f"  OPTIONAL {{ {reached_set(case.X, d, '?a', True)} FILTER (?a = ?candidate) }}\n"
        dec = 'IF(BOUND(?x), "Denied", IF(BOUND(?r), IF(BOUND(?a), "Undetermined", "Permitted"), "Denied"))'
    return (PFX + "SELECT ?candidate ?decision WHERE {\n  ?candidate skos:inScheme <" + str(SCHEME) + "> .\n" + body +
            f"  BIND({dec} AS ?decision)\n}}\n")
# ---------- (c) closure ----------
def closure_triples(case):
    out = []
    for m in case.members:
        for a in case.below_inv(m): out.append((m, WITHIN, a))
    return out
def closed_below(cs): return f"EXISTS {{ ?candidate <{WITHIN}> ?target . FILTER (?target IN ({il(cs)})) }}"
def closed_above(cs): return f"EXISTS {{ ?target <{WITHIN}> ?candidate . FILTER (?target IN ({il(cs)}) && ?target != ?candidate) }}"

def decide(case, below, above):
    bel_r = below(case.R)
    if not case.X: dec = f'IF({bel_r}, "Permitted", "Denied")'
    else: dec = f'IF({below(case.X)}, "Denied", IF({bel_r}, IF({above(case.X)}, "Undetermined", "Permitted"), "Denied"))'
    return (PFX + "SELECT ?candidate ?decision WHERE {\n  ?candidate skos:inScheme <" + str(SCHEME) + "> .\n"
            f"  BIND({dec} AS ?decision)\n}}\n")

def _below_inv(self, m):  # members m reaches among members, itself included
    return self._bfs(m, self.adj["mem_f"], True)
Case.below_inv = _below_inv

def run_query(g, q, engine):
    from mork_compilers.engines import run_query as rq
    t0 = time.perf_counter(); r = list(rq(g, q, engine=engine)); return time.perf_counter() - t0, r
def main_engine(engine, out):
    results = []
    cases = small_cases() + [c for c in scale_cases() if c.name.startswith(("S0", "W_"))]
    for case in cases:
        d = depth(case)
        if d is None: continue
        eb, ea = case.exceptions(); truth = case.truth()
        t0 = time.perf_counter(); clo = closure_triples(case); t_clo = time.perf_counter() - t0
        gc = Graph()
        for t in case.g: gc.add(t)
        for t in clo: gc.add(t)
        texts = {
            "notin": (render(case, eb, ea), case.g),
            "unrolled": (decide_sub(case, d), case.g),
            "closure": (decide(case, closed_below, closed_above), gc),
        }
        row = dict(case=case.name, engine=engine, members=len(case.members), depth=d,
                   E_total=sum(len(v) for v in eb.values()) + sum(len(v) for v in ea.values()),
                   closure_triples=len(clo), closure_build_s=t_clo, data_triples=len(case.g))
        if os.environ.get("SKIP_UNROLLED_TIMED") and case.timed: texts.pop("unrolled")
        for label, (text, gg) in texts.items():
            row["len_" + label] = len(text.encode())
            times, res, err = [], None, None
            for _ in range(3 if case.timed else 1):
                try: el, res = run_query(gg, text, engine=engine)
                except Exception as e: err = repr(e)[:400]; break
                times.append(el)
            if err: row[label + "_error"] = err; continue
            row[label + "_median_s"] = statistics.median(times) if case.timed else None
            dd = decisions(res); row[label + "_wrong"] = wrong(dd, truth)
            if row[label + "_wrong"]:
                row[label + "_ex"] = [(str(m).split("#")[-1], truth[m], dd.get(m)) for m in truth if dd.get(m) != truth[m]][:5]
        print(json.dumps(row), flush=True)
        results.append(row)
    json.dump(results, open(out, "w"), indent=1)

def report(dirn):
    allr = {}
    for f in sorted(glob.glob(os.path.join(dirn, "*.json"))):
        for r in json.load(open(f)): allr.setdefault(r["case"], {})[r["engine"]] = r
    for case, per in allr.items():
        a = next(iter(per.values()))
        print(f"\n## {case} members={a['members']} depth={a['depth']} E={a['E_total']} closure={a['closure_triples']} "
              f"build={a['closure_build_s']:.3f}s len notin/unrolled/closure={a['len_notin']}/{a['len_unrolled']}/{a['len_closure']}")
        for e in ("rdflib", "oxigraph", "jena", "dotnetrdf"):
            r = per.get(e)
            if not r: continue
            print(f"  {e:10s} " + "  ".join(
                f"{l}: wrong={r.get(l + '_wrong', r.get(l + '_error'))} t={fmt(r.get(l + '_median_s'))}" for l in ("notin", "unrolled", "closure"))
                + "".join(f"  {l}_ex={r[l + '_ex']}" for l in ("notin", "unrolled", "closure") if l + "_ex" in r))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--engine"); ap.add_argument("--out"); ap.add_argument("--report")
    a = ap.parse_args()
    report(a.report) if a.report else main_engine(a.engine, a.out)
