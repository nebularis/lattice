# SPDX-License-Identifier: MPL-2.0
"""ECC-1f: today's hierarchical-decision query against the NOT IN exception form, with long exception lists.
Also holds the Case class and the small and scale cases that measure_forms.py and prove_d.py import.
Run from the repository root, one engine per run:
  mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/measure_long.py --engine oxigraph --out <dir>/oxigraph.json
Then: mise exec -- python spikes/eligibility-walk-forms/measure_long.py --report <dir>
"""
import argparse, json, random, statistics, sys, time, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
from collections import defaultdict, deque
from rdflib import Graph, URIRef, Namespace
from rdflib.namespace import SKOS

EX = Namespace("https://www.example.org/neuro-semantic/lattice/insurance/peril/vocab-long-measure#")
SCHEME = EX["scheme"]
REL = SKOS.broader
PFX = "PREFIX skos: <http://www.w3.org/2004/02/skos/core#>\n"

# ---------- graph + ground truth ----------
class Case:
    def __init__(self, name, members, nonmembers, edges, R, X, timed=False):
        self.name, self.R, self.X, self.timed = name, list(R), list(X), timed
        self.members = set(members); self.nonmembers = set(nonmembers)
        self.edges = list(edges)  # (child, parent)
        self.g = Graph()
        for m in self.members: self.g.add((m, SKOS.inScheme, SCHEME))
        for n in self.nonmembers: self.g.add((n, EX.kind, EX.Other))
        for c, p in self.edges: self.g.add((c, REL, p))
        full_f = defaultdict(set); full_r = defaultdict(set)
        mem_f = defaultdict(set); mem_r = defaultdict(set)
        for c, p in self.edges:
            full_f[c].add(p); full_r[p].add(c)
            if c in self.members and p in self.members:
                mem_f[c].add(p); mem_r[p].add(c)
        self.adj = dict(full_f=full_f, full_r=full_r, mem_f=mem_f, mem_r=mem_r)

    def _bfs(self, start, adj, zero):
        seen = set([start]) if zero else set(); q = deque([start]); 
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in seen: seen.add(v); q.append(v)
        return seen
    def below(self, c, kind):  # candidates m with m rel* c
        return self._bfs(c, self.adj[kind + "_r"], True)
    def above(self, c, kind):  # nodes m with c rel+ m
        return self._bfs(c, self.adj[kind + "_f"], False)
    def exceptions(self):
        eb = {c: sorted((self.below(c, "full") & self.members) - self.below(c, "mem")) for c in self.R + self.X}
        ea = {c: sorted((self.above(c, "full") & self.members) - self.above(c, "mem")) for c in self.X}
        return eb, ea
    def truth(self):
        bx = set().union(*[self.below(x, "mem") for x in self.X]) if self.X else set()
        br = set().union(*[self.below(r, "mem") for r in self.R])
        ax = set().union(*[self.above(x, "mem") for x in self.X]) if self.X else set()
        out = {}
        for m in self.members:
            if m in bx: out[m] = "Denied"
            elif m in br: out[m] = "Undetermined" if m in ax else "Permitted"
            else: out[m] = "Denied"
        return out

# ---------- query text ----------
def il(cs): return ", ".join(f"<{c}>" for c in cs)
def below_today(cs): return f"EXISTS {{ ?candidate <{REL}>* ?target . FILTER (?target IN ({il(cs)})) }}"
def above_today(cs): return f"EXISTS {{ ?target <{REL}>+ ?candidate . FILTER (?target IN ({il(cs)})) }}"
def per_concept(cs, E, tmpl):
    terms = []
    for c in cs:
        t = tmpl.format(c=c)
        terms.append(f"({t} && ?candidate NOT IN ({il(E[c])}))" if E[c] else t)
    return "(" + " || ".join(terms) + ")"
def below_new(cs, E):
    if not any(E[c] for c in cs): return below_today(cs)
    return per_concept(cs, E, "EXISTS {{ ?candidate <" + str(REL) + ">* <{c}> }}")
def above_new(cs, E):
    if not any(E[c] for c in cs): return above_today(cs)
    return per_concept(cs, E, "EXISTS {{ <{c}> <" + str(REL) + ">+ ?candidate }}")

def render(case, eb=None, ea=None):
    """eb/ea None gives today's query."""
    bel_r = below_today(case.R) if eb is None else below_new(case.R, eb)
    if not case.X:
        dec = f'IF({bel_r}, "Permitted", "Denied")'
    else:
        bel_x = below_today(case.X) if eb is None else below_new(case.X, eb)
        abv_x = above_today(case.X) if ea is None else above_new(case.X, ea)
        dec = f'IF({bel_x}, "Denied", IF({bel_r}, IF({abv_x}, "Undetermined", "Permitted"), "Denied"))'
    return (PFX + "SELECT ?candidate ?decision WHERE {\n  ?candidate skos:inScheme <" + str(SCHEME) + "> .\n"
            f"  BIND({dec} AS ?decision)\n}}\n")
BASE = PFX + "SELECT (COUNT(*) AS ?n) WHERE { ?candidate skos:inScheme <" + str(SCHEME) + "> }\n"

# ---------- cases ----------
def N(s): return EX[s]
def small_cases():
    cs = []
    # (a) stray link
    m = [N(x) for x in ("r", "m1", "m2", "m3", "top")]
    cs.append(Case("a_stray_link", m, [N("n")],
        [(N("m1"), N("n")), (N("n"), N("r")), (N("m2"), N("r")), (N("m3"), N("m1")), (N("r"), N("top"))], [N("r")], []))
    cs.append(Case("a_stray_link_with_X", m + [N("x")], [N("n")],
        [(N("m1"), N("n")), (N("n"), N("r")), (N("m2"), N("r")), (N("m3"), N("m1")), (N("r"), N("top")), (N("x"), N("r"))],
        [N("r")], [N("x")]))
    # (b) cycles through a non-member, including the start node
    m = [N(x) for x in ("r", "r2", "m", "k")]
    cs.append(Case("b_cycle_R", m, [N("n")],
        [(N("r"), N("n")), (N("n"), N("r2")), (N("r2"), N("r")), (N("m"), N("r")), (N("k"), N("r2"))], [N("r")], []))
    cs.append(Case("b_cycle_R2", m, [N("n")],
        [(N("r"), N("n")), (N("n"), N("r2")), (N("r2"), N("r")), (N("m"), N("r")), (N("k"), N("r2"))], [N("r2")], []))
    m = [N(x) for x in ("top", "x", "x2", "m", "k")]
    cs.append(Case("b_cycle_X_above", m, [N("n")],
        [(N("x"), N("n")), (N("n"), N("x2")), (N("x2"), N("x")), (N("x"), N("top")), (N("m"), N("x2")), (N("k"), N("top"))],
        [N("top")], [N("x")]))
    cs.append(Case("b_cycle_X_above_x2", m, [N("n")],
        [(N("x"), N("n")), (N("n"), N("x2")), (N("x2"), N("x")), (N("x"), N("top")), (N("m"), N("x2")), (N("k"), N("top"))],
        [N("top")], [N("x2")]))
    # (c) exclusion reached only through a non-member
    m = [N(x) for x in ("top", "x", "m1", "m4")]
    cs.append(Case("c_below_X_via_nonmember", m, [N("n")],
        [(N("x"), N("top")), (N("m1"), N("n")), (N("n"), N("x")), (N("m1"), N("top")), (N("m4"), N("top"))], [N("top")], [N("x")]))
    m = [N(x) for x in ("a", "x", "t", "b")]
    cs.append(Case("c_above_X_via_nonmember", m, [N("n")],
        [(N("x"), N("n")), (N("n"), N("a")), (N("a"), N("t")), (N("b"), N("a")), (N("x"), N("b"))], [N("t")], [N("x")]))
    cs.append(Case("c_above_X_only_via_nonmember", m, [N("n")],
        [(N("x"), N("n")), (N("n"), N("a")), (N("a"), N("t")), (N("x"), N("t"))], [N("t")], [N("x")]))
    # (d) links stay among members
    m = [N(x) for x in ("top", "r", "x", "m1", "m2", "m3")]
    cs.append(Case("d_members_only", m, [N("n")],
        [(N("r"), N("top")), (N("x"), N("r")), (N("m1"), N("r")), (N("m2"), N("x")), (N("m3"), N("top")), (N("n"), N("top"))], [N("r")], [N("x")]))
    cs.append(Case("d_members_only_noX", m, [N("n")],
        [(N("r"), N("top")), (N("x"), N("r")), (N("m1"), N("r")), (N("m2"), N("x")), (N("m3"), N("top")), (N("n"), N("top"))], [N("r"), N("m3")], []))
    return cs

def tree(seed=7, sizes=(1, 5, 30, 150, 600, 1500, 3000, 3714), nonmembers=80):
    rnd = random.Random(seed)
    levels, edges = [], []
    i = 0
    for k, s in enumerate(sizes):
        lv = [N(f"c{i + j}") for j in range(s)]; i += s; levels.append(lv)
        if k:
            for c in lv: edges.append((c, rnd.choice(levels[k - 1])))
    members = [c for lv in levels for c in lv]
    non = [N(f"n{j}") for j in range(nonmembers)]
    return rnd, levels, members, non, edges

def subtree(edges, root):
    ch = defaultdict(list)
    for c, p in edges: ch[p].append(c)
    out, q = {root}, deque([root])
    while q:
        for v in ch[q.popleft()]:
            if v not in out: out.add(v); q.append(v)
    return out

def scale_cases():
    rnd, levels, members, non, edges = tree()
    ch = defaultdict(list)
    for c, p in edges: ch[p].append(c)
    size = {m: len(subtree(edges, m)) for m in members}
    anc = lambda m: _anc(edges, m)
    # R: two level-2 nodes in different level-1 branches. X: deep descendants of each.
    l1 = sorted(levels[1], key=lambda m: -size[m])
    def pick_l2_under(top):
        c = [m for m in levels[2] if top in anc(m)]; return max(c, key=lambda m: size[m])
    r1 = pick_l2_under(l1[0]); r2 = pick_l2_under(l1[1])
    def deep_under(r, lvl):
        c = [m for m in levels[lvl] if r in anc(m)]; return rnd.choice(c)
    x1 = deep_under(r1, 5); x2 = deep_under(r2, 6)
    R, X = [r1, r2], [x1, x2]
    base_edges = list(edges)
    def mk(name, extra, nmore=None, R=R, X=X):
        return Case(name, members, non, base_edges + extra, R, X, timed=True)
    cases = [mk("S0_no_stray", [])]
    # S1: one stray near root: a level-1 node (large subtree, other branch than r1) -> n -> r1
    a = l1[1] if r1 in subtree(edges, l1[0]) else l1[0]
    cases.append(mk("S1_one_stray_near_root", [(a, non[0]), (non[0], r1)]))
    # S2: a handful: leaf->n->r1, leaf->n->x1 (below-X), x1->n->y (above-X, y descendant of r1 not ancestor of x1)
    leaves = [m for m in levels[7] if not ch[m]]
    lf = rnd.sample([l for l in leaves if r1 not in anc(l) and r2 not in anc(l)], 4)
    y = [m for m in levels[3] if r1 in anc(m) and m not in anc(x1) and m != x1][0]
    cases.append(mk("S2_few_strays", [(lf[0], non[1]), (non[1], r1), (lf[1], non[2]), (non[2], x1), (lf[2], non[3]), (non[3], r2),
                                      (x1, non[4]), (non[4], y)]))
    # S3: cycle through a non-member: r1 -> n -> d (d a descendant of r1)
    d = [m for m in levels[4] if r1 in anc(m)][0]
    dx = [m for m in ch[x1]][0] if ch[x1] else x1
    cases.append(mk("S3_cycle_via_nonmember", [(r1, non[5]), (non[5], d)], R=[r1, d, r2], X=X))
    cases.append(mk("S3b_cycle_on_X", [(x1, non[6]), (non[6], dx)] if dx != x1 else [], R=R, X=[x1, dx, x2] if dx != x1 else X))
    # sweep: stray link from a node whose subtree is about k, into r2 (other branch)
    forbid = subtree(edges, r2) | set(anc(r2))
    others = [m for m in levels[1] if r2 not in subtree(edges, m)]
    for k in (1100,):
        cand = [m for m in members if m not in forbid and not (subtree(edges, m) & {r2})]
        a = min(cand, key=lambda m: (abs(size[m] - k), m))
        cases.append(mk(f"W_sweep_k{k}", [(a, non[9]), (non[9], r2)]))
    for k in (1, len(others)):
        cases.append(mk(f"W_branches{k}", [e for i, m in enumerate(others[:k]) for e in ((m, non[10 + i]), (non[10 + i], r2))]))
    return cases

def _anc(edges, m):
    par = {}
    for c, p in edges: par.setdefault(c, []).append(p)
    out, q = set(), deque([m])
    while q:
        for v in par.get(q.popleft(), []):
            if v not in out: out.add(v); q.append(v)
    return out

# ---------- run ----------
def decisions(rows):
    d = {}
    for r in rows:
        k = r["candidate"]; v = r["decision"]
        d[URIRef(k)] = None if v is None else str(v)
    return d

def wrong(res, truth): return sum(1 for m, t in truth.items() if res.get(m) != t) + sum(1 for m in res if m not in truth)

def main_engine(engine, out):
    from mork_compilers.engines import run_query
    results = []
    for case in [c for c in scale_cases() if c.name.startswith(('S0','W_'))]:
        eb, ea = case.exceptions(); truth = case.truth()
        today, new = render(case), render(case, eb, ea)
        row = dict(case=case.name, engine=engine, members=len(case.members))
        row["E_below"] = {c.split("/")[-1]: len(v) for c, v in eb.items()}
        row["E_above"] = {c.split("/")[-1]: len(v) for c, v in ea.items()}
        row["E_total"] = sum(len(v) for v in eb.values()) + sum(len(v) for v in ea.values())
        row["len_today"], row["len_new"] = len(today.encode()), len(new.encode())
        row["new_equals_today"] = today == new
        row["truth_counts"] = {k: sum(1 for v in truth.values() if v == k) for k in ("Permitted", "Denied", "Undetermined")}
        nruns = 3
        empty = Graph()
        for label, text, gg in (("today", today, case.g), ("new", new, case.g), ("base", BASE, case.g), ("parse_today", today, empty), ("parse_new", new, empty)):
            times, res, err = [], None, None
            for _ in range(nruns):
                t0 = time.perf_counter()
                try: res = run_query(gg, text, engine=engine)
                except Exception as e: err = repr(e)[:400]; break
                times.append(time.perf_counter() - t0)
            if err: row[label + "_error"] = err; continue
            row[label + "_median_s"] = statistics.median(times) if case.timed else None
            if label in ("today", "new"):
                dd = decisions(res)
                row[label + "_wrong"] = wrong(dd, truth)
                if row[label + "_wrong"]:
                    row[label + "_wrong_examples"] = [(str(m).split("/")[-1], truth[m], dd.get(m)) for m in list(truth) if dd.get(m) != truth[m]][:6]
        print(json.dumps({k: v for k, v in row.items() if "examples" not in k}), flush=True)
        results.append(row)
    json.dump(results, open(out, "w"), indent=1)

def report(d):
    allr = {}
    for f in sorted(glob.glob(os.path.join(d, "*.json"))):
        if f.endswith("results.json"): continue
        for r in json.load(open(f)): allr.setdefault(r["case"], {})[r["engine"]] = r
    engines = ["rdflib", "oxigraph", "jena", "dotnetrdf"]
    for case, per in allr.items():
        any_ = next(iter(per.values()))
        print(f"\n## {case}  members={any_['members']} E_total={any_['E_total']} E_below={any_['E_below']} E_above={any_['E_above']} len today/new={any_['len_today']}/{any_['len_new']} same_text={any_['new_equals_today']} truth={any_['truth_counts']}")
        for e in engines:
            r = per.get(e)
            if not r: continue
            f = lambda k: r.get(k) if k in r else r.get(k.replace("_median_s", "_error"))
            print(f"  {e:10s} wrong today/new={r.get('today_wrong', r.get('today_error'))}/{r.get('new_wrong', r.get('new_error'))}"
                  f"  t today={fmt(r.get('today_median_s'))} new={fmt(r.get('new_median_s'))} base={fmt(r.get('base_median_s'))}"
                  + (f"  today_ex={r.get('today_wrong_examples')}" if r.get("today_wrong_examples") and not (r.get("today_wrong", 0) > 6) else "")
                  + (f"  NEW_ex={r.get('new_wrong_examples')}" if r.get("new_wrong_examples") else ""))
def fmt(x): return "-" if x is None else f"{x:.3f}"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--engine"); ap.add_argument("--out"); ap.add_argument("--report")
    a = ap.parse_args()
    if a.report: report(a.report)
    else: main_engine(a.engine, a.out)
