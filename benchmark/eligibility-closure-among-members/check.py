# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""The closure among a scheme's members, written by a generated update when a scheme version is published, on dotNetRDF, Oxigraph and Jena ARQ (ADR-A124, ECC-Q18's option (d), TSD-146).

Each scheme version's statements sit in a graph of the version. Publishing writes the closure among its members, `?m ex:withinAmongMembers ?a` where `?a` is `?m`
or is reached from it by `skos:broader` steps through members only (L9), into a staging graph, by two updates in Core SPARQL 1.1. The first writes each member to
itself, the second adds one step up among members `MINUS` the pairs already written, and it repeats until a round adds nothing. One `MOVE` then makes the staging
graph the version's closure graph. Four `ASK` queries state the closure's law, and the hierarchical decision of ECC-1g reads it.

**Pass criterion.** A wrong result fails the check. For every scheme and its second version, the closure equals the walk among members computed here apart, no law is
broken, no staging graph remains, every member's decision is the reference's, and publishing the second version leaves the first's closure and decisions as they
were. On the hand schemes, each law's `ASK` must catch a pair taken out or put in for it. **Time never fails it.** The timings go to `report.json` and `report.md`
in this directory, generated and git-ignored.

Run `mise run check:eligibility-closure-among-members`. `ECC_CLOSURE_QUICK=1` runs the hand schemes and a tree of 900 members in place of 9,000."""

from __future__ import annotations

import json
import os
import platform
import random
import statistics
import sys
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path

from rdflib import Namespace, URIRef
from rdflib.namespace import SKOS

HERE = Path(__file__).resolve().parent
EX = Namespace("https://www.example.org/lattice/benchmark/closure-among-members#")
W = EX["withinAmongMembers"]
"""A stand-in for the derived relation option (d) would give Vocabulary. Its name is not decided."""
REL = SKOS.broader
PFX = "PREFIX skos: <http://www.w3.org/2004/02/skos/core#>\n"
FULL_TREE = (1, 5, 30, 150, 600, 1500, 3000, 3714)
QUICK_TREE = (1, 3, 10, 30, 100, 250, 250, 256)


class WrongResult(AssertionError):
    """A published closure, a law or a decision is not what it should be. This is the one way the check fails."""


# ---- schemes and the reference ---------------------------------------------------------------------------------------------------

@dataclass
class Scheme:
    """A scheme version. `edges` are `(child, parent)` broader links, some through non-members. `required` and `excluded` are a hierarchical condition's concepts."""
    name: str
    members: set
    nonmembers: set
    edges: list
    required: list
    excluded: list = field(default_factory=list)
    timed: bool = False

    def up(self) -> dict:
        among = defaultdict(set)
        for child, parent in self.edges:
            if child in self.members and parent in self.members:
                among[child].add(parent)
        return among

    def reaches(self, start, links: dict) -> set:
        seen, queue = {start}, deque([start])
        while queue:
            for nxt in links[queue.popleft()]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return seen

    def closure(self) -> set:
        """The walk among members, each member with itself, computed apart from any engine."""
        up = self.up()
        return {(m, a) for m in self.members for a in self.reaches(m, up)}

    def decisions(self) -> dict:
        """Denied below an exclusion, else Undetermined below a requirement and above an exclusion, else Permitted below a requirement, else Denied (ECC-1g)."""
        up = self.up()
        down = defaultdict(set)
        for child, parents in up.items():
            for parent in parents:
                down[parent].add(child)
        below = lambda cs: set().union(*(self.reaches(c, down) for c in cs)) if cs else set()
        above = lambda cs: set().union(*(self.reaches(c, up) - {c} for c in cs)) if cs else set()
        bx, br, ax = below(self.excluded), below(self.required), above(self.excluded)
        return {m: "Denied" if m in bx else ("Undetermined" if m in ax else "Permitted") if m in br else "Denied" for m in self.members}

    def second_version(self) -> "Scheme":
        """One member with a parent and a child among members leaves the scheme, so its links now pass a non-member, and one other link moves."""
        ordered = sorted(self.members, key=str)
        up = self.up()
        has_child = {p for ps in up.values() for p in ps}
        keep = set(self.required) | set(self.excluded)
        gone = next((m for m in ordered if up[m] and m in has_child and m not in keep), None)
        edges = list(self.edges)
        mover = next(((c, p) for c, p in edges if gone not in (c, p) and c in self.members and c not in keep), None)
        if mover:
            full = defaultdict(set)
            for c, p in edges:
                full[c].add(p)
            others = [m for m in ordered if m not in (mover[0], mover[1], gone)]
            target = next((m for m in others if mover[0] not in self.reaches(m, full)), others[0])
            edges = [e for e in edges if e != mover] + [(mover[0], target)]
        members = self.members - {gone}
        return Scheme(self.name, members, (self.nonmembers | {gone}) - {None}, edges, self.required, self.excluded, self.timed)


def hand_schemes() -> list:
    """The eleven small schemes of ECC-1e: stray links, cycles through a non-member, exclusions reached only through a non-member, and links among members only."""
    n = lambda *names: [EX[x] for x in names]
    N = EX
    out = []
    m = n("r", "m1", "m2", "m3", "top")
    stray = [(N.m1, N.n), (N.n, N.r), (N.m2, N.r), (N.m3, N.m1), (N.r, N.top)]
    out.append(Scheme("a_stray_link", set(m), {N.n}, stray, [N.r]))
    out.append(Scheme("a_stray_link_with_X", set(m) | {N.x}, {N.n}, stray + [(N.x, N.r)], [N.r], [N.x]))
    m = n("r", "r2", "m", "k")
    cyc = [(N.r, N.n), (N.n, N.r2), (N.r2, N.r), (N.m, N.r), (N.k, N.r2)]
    out.append(Scheme("b_cycle_R", set(m), {N.n}, cyc, [N.r]))
    out.append(Scheme("b_cycle_R2", set(m), {N.n}, cyc, [N.r2]))
    m = n("top", "x", "x2", "m", "k")
    cyx = [(N.x, N.n), (N.n, N.x2), (N.x2, N.x), (N.x, N.top), (N.m, N.x2), (N.k, N.top)]
    out.append(Scheme("b_cycle_X_above", set(m), {N.n}, cyx, [N.top], [N.x]))
    out.append(Scheme("b_cycle_X_above_x2", set(m), {N.n}, cyx, [N.top], [N.x2]))
    out.append(Scheme("c_below_X_via_nonmember", set(n("top", "x", "m1", "m4")), {N.n},
                      [(N.x, N.top), (N.m1, N.n), (N.n, N.x), (N.m1, N.top), (N.m4, N.top)], [N.top], [N.x]))
    m = n("a", "x", "t", "b")
    out.append(Scheme("c_above_X_via_nonmember", set(m), {N.n}, [(N.x, N.n), (N.n, N.a), (N.a, N.t), (N.b, N.a), (N.x, N.b)], [N.t], [N.x]))
    out.append(Scheme("c_above_X_only_via_nonmember", set(m), {N.n}, [(N.x, N.n), (N.n, N.a), (N.a, N.t), (N.x, N.t)], [N.t], [N.x]))
    m = n("top", "r", "x", "m1", "m2", "m3")
    only = [(N.r, N.top), (N.x, N.r), (N.m1, N.r), (N.m2, N.x), (N.m3, N.top), (N.n, N.top)]
    out.append(Scheme("d_members_only", set(m), {N.n}, only, [N.r], [N.x]))
    out.append(Scheme("d_members_only_noX", set(m), {N.n}, only, [N.r, N.m3]))
    return out


def tree_schemes(sizes=FULL_TREE, seed: int = 7) -> list:
    """A tree with the given members a level, each node under a random one of the level above, as a plain tree, with stray links through non-members, and with a
    cycle through a non-member. The requirements are two level-2 nodes in different branches, and the exclusions a level-5 and a level-6 node under them."""
    rnd = random.Random(seed)
    levels, edges, i = [], [], 0
    for k, size in enumerate(sizes):
        level = [EX[f"c{i + j}"] for j in range(size)]
        i += size
        if k:
            edges += [(c, rnd.choice(levels[-1])) for c in level]
        levels.append(level)
    members = {c for level in levels for c in level}
    non = [EX[f"n{j}"] for j in range(10)]
    parent = dict(edges)
    ancestors = lambda c: {parent[c]} | ancestors(parent[c]) if c in parent else set()
    r1 = next(c for c in levels[2] if levels[1][0] in ancestors(c))
    r2 = next(c for c in levels[2] if levels[1][0] not in ancestors(c))
    x1 = next(c for c in levels[5] if r1 in ancestors(c))
    x2 = next(c for c in levels[6] if r2 in ancestors(c))
    leaves = [c for c in levels[-1] if r1 not in ancestors(c) and r2 not in ancestors(c)][:3]
    deep = next(c for c in levels[4] if r1 in ancestors(c))
    make = lambda name, extra: Scheme(name, members, set(non), edges + extra, [r1, r2], [x1, x2], timed=True)
    return [
        make("tree", []),
        make("tree_strays", [(leaves[0], non[0]), (non[0], r1), (leaves[1], non[1]), (non[1], x1), (leaves[2], non[2]), (non[2], r2)]),
        make("tree_cycle_via_nonmember", [(r1, non[3]), (non[3], deep)]),
    ]


# ---- the engine ------------------------------------------------------------------------------------------------------------------

class KitEngine:
    """An engine reached through a SPARQL testkit that speaks rdflib terms, dotNetRDF (ADR-A157) or Jena ARQ (ADR-A125)."""

    def __init__(self) -> None:
        self.store = self.store_class()

    def close(self) -> None:
        self.store.close()

    def load(self, quads) -> None:
        self.store.add_all(quads)

    def update(self, text: str) -> None:
        self.store.update(text)

    def select(self, text: str) -> list:
        return self.store.select(text)

    def ask(self, text: str) -> bool:
        return self.store.ask(text)


class DotNetEngine(KitEngine):
    """The kit copies the dataset at each update, so a publish time on dotNetRDF includes those copies."""
    name = "dotnetrdf"

    @property
    def store_class(self):
        from lattice_testing_dotnetrdf import DotNetRdfStore
        return DotNetRdfStore

    @staticmethod
    def available() -> bool:
        import lattice_testing_dotnetrdf as kit
        return kit.available()

    @staticmethod
    def versions() -> dict:
        import lattice_testing_dotnetrdf as kit
        return {"dotNetRDF": kit.VERSION, ".NET runtime": kit.runtime_version()}


class JenaEngine(KitEngine):
    name = "jena"

    @property
    def store_class(self):
        from lattice_testing_jena import JenaStore
        return JenaStore

    @staticmethod
    def available() -> bool:
        import lattice_testing_jena as kit
        return kit.available()

    @staticmethod
    def versions() -> dict:
        """The Jena ARQ the kit's jar was built with, read from the jar the JVM runs."""
        import zipfile
        import lattice_testing_jena as kit
        with zipfile.ZipFile(kit.jar()) as z:
            text = z.read("META-INF/maven/org.apache.jena/jena-arq/pom.properties").decode()
        return {"Jena ARQ": next(line.split("=", 1)[1] for line in text.splitlines() if line.startswith("version="))}


class OxigraphEngine:
    """pyoxigraph in memory, with rdflib terms in and out so the checks compare one kind of term."""
    name = "oxigraph"

    def __init__(self) -> None:
        import pyoxigraph as ox
        self.ox = ox
        self.store = ox.Store()

    def close(self) -> None:
        pass

    def load(self, quads) -> None:
        text = "".join(" ".join(term.n3() for term in quad) + " .\n" for quad in quads)
        self.store.load(input=text.encode("utf-8"), format=self.ox.RdfFormat.N_QUADS)

    def update(self, text: str) -> None:
        self.store.update(text)

    def select(self, text: str) -> list:
        from sparql_probes.engines import _from_ox
        solutions = self.store.query(text)
        names = [v.value for v in solutions.variables]
        return [{n: _from_ox(solution[n]) for n in names if solution[n] is not None} for solution in solutions]

    def ask(self, text: str) -> bool:
        return bool(self.store.query(text))

    @staticmethod
    def available() -> bool:
        return True

    @staticmethod
    def versions() -> dict:
        import pyoxigraph
        return {"pyoxigraph": pyoxigraph.__version__}


ENGINES = (DotNetEngine, OxigraphEngine, JenaEngine)
"""rdflib is left out, as the maintainer asked. Its walk over a 9,000-member scheme is the slowest by far (ECC-1g)."""


# ---- the write path, the law and the decision ------------------------------------------------------------------------------------

def scheme_iri(scheme: Scheme, version: int) -> URIRef:
    return EX[f"scheme-{scheme.name}-v{version}"]


def data_graph(s) -> str:
    return f"{s}/data"


def closure_graph(s) -> str:
    return f"{s}/closure"


def seed(g: str, s) -> str:
    return f"{PFX}INSERT {{ GRAPH <{g}> {{ ?m <{W}> ?m }} }} WHERE {{ GRAPH <{data_graph(s)}> {{ ?m skos:inScheme <{s}> }} }}"


def step(g: str, s) -> str:
    """One step up among members, `MINUS` the pairs already written. `FILTER NOT EXISTS` gives the same pairs and is quadratic on dotNetRDF (TSD-146)."""
    return (f"{PFX}INSERT {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }} WHERE {{ GRAPH <{g}> {{ ?m <{W}> ?a }} "
            f"GRAPH <{data_graph(s)}> {{ ?a <{REL}> ?b . ?b skos:inScheme <{s}> }} MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }} }}")


def laws(g: str, s) -> dict:
    """Each `ASK` is true when its law is broken."""
    d = data_graph(s)
    return {
        "reflexive": f"{PFX}ASK {{ GRAPH <{d}> {{ ?m skos:inScheme <{s}> }} MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?m }} }} }}",
        "closed": f"{PFX}ASK {{ GRAPH <{g}> {{ ?m <{W}> ?a }} GRAPH <{d}> {{ ?a <{REL}> ?b . ?b skos:inScheme <{s}> }} MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?b }} }} }}",
        "members_only": f"{PFX}ASK {{ {{ GRAPH <{g}> {{ ?m <{W}> ?x }} MINUS {{ GRAPH <{d}> {{ ?m skos:inScheme <{s}> }} }} }} "
                        f"UNION {{ GRAPH <{g}> {{ ?x <{W}> ?m }} MINUS {{ GRAPH <{d}> {{ ?m skos:inScheme <{s}> }} }} }} }}",
        "grounded": f"{PFX}ASK {{ GRAPH <{g}> {{ ?m <{W}> ?a }} FILTER (?m != ?a) MINUS {{ GRAPH <{g}> {{ ?m <{W}> ?p }} "
                    f"GRAPH <{d}> {{ ?p <{REL}> ?a . ?p skos:inScheme <{s}> }} }} }}",
    }


def count(engine, g: str) -> int:
    return int(engine.select(f"SELECT (COUNT(*) AS ?n) WHERE {{ GRAPH <{g}> {{ ?m <{W}> ?a }} }}")[0]["n"])


def pairs(engine, g: str) -> set:
    return {(r["m"], r["a"]) for r in engine.select(f"SELECT ?m ?a WHERE {{ GRAPH <{g}> {{ ?m <{W}> ?a }} }}")}


def load(engine, scheme: Scheme, s) -> None:
    d = URIRef(data_graph(s))
    engine.load([(m, SKOS.inScheme, s, d) for m in scheme.members] + [(x, EX.kind, EX.Other, d) for x in scheme.nonmembers]
                + [(c, REL, p, d) for c, p in scheme.edges])


def publish(engine, s) -> tuple:
    """The rounds into a staging graph, then one `MOVE`. Returns the rounds and the seconds."""
    g = closure_graph(s)
    staging = f"{g}/staging"
    start = time.perf_counter()
    engine.update(seed(staging, s))
    rounds, before, now = 0, -1, count(engine, staging)
    while now != before:
        before = now
        engine.update(step(staging, s))
        rounds += 1
        now = count(engine, staging)
    engine.update(f"MOVE <{staging}> TO <{g}>")
    return rounds, time.perf_counter() - start


def decide(scheme: Scheme, s) -> str:
    g = closure_graph(s)
    listed = lambda cs: ", ".join(f"<{c}>" for c in cs)
    below = lambda cs: f"EXISTS {{ GRAPH <{g}> {{ ?candidate <{W}> ?t }} FILTER (?t IN ({listed(cs)})) }}"
    above = lambda cs: f"EXISTS {{ GRAPH <{g}> {{ ?t <{W}> ?candidate }} FILTER (?t IN ({listed(cs)}) && ?t != ?candidate) }}"
    if scheme.excluded:
        decision = (f'IF({below(scheme.excluded)}, "Denied", IF({below(scheme.required)}, '
                    f'IF({above(scheme.excluded)}, "Undetermined", "Permitted"), "Denied"))')
    else:
        decision = f'IF({below(scheme.required)}, "Permitted", "Denied")'
    return (f"{PFX}SELECT ?candidate ?decision WHERE {{ GRAPH <{data_graph(s)}> {{ ?candidate skos:inScheme <{s}> }} "
            f"BIND({decision} AS ?decision) }}")


def decided(engine, scheme: Scheme, s) -> dict:
    return {r["candidate"]: str(r["decision"]) for r in engine.select(decide(scheme, s))}


def wrong_decisions(got: dict, want: dict) -> list:
    return sorted(str(m) for m in want if got.get(m) != want[m])


# ---- one scheme ------------------------------------------------------------------------------------------------------------------

def check_version(engine, scheme: Scheme, version: int, repeats: int) -> dict:
    """Load and publish one version, then hold it to the pass criterion. Raises WrongResult."""
    s = scheme_iri(scheme, version)
    g = closure_graph(s)
    load(engine, scheme, s)
    rounds, seconds = publish(engine, s)
    where = f"{scheme.name} v{version}"
    got, want = pairs(engine, g), scheme.closure()
    if got != want:
        raise WrongResult(f"{where}: {len(want - got)} pairs missing and {len(got - want)} extra")
    if count(engine, f"{g}/staging"):
        raise WrongResult(f"{where}: the staging graph remains after the MOVE")
    broken = [law for law, q in laws(g, s).items() if engine.ask(q)]
    if broken:
        raise WrongResult(f"{where}: laws broken {broken}")
    times, result = [], {}
    for _ in range(repeats):
        start = time.perf_counter()
        result = decided(engine, scheme, s)
        times.append(time.perf_counter() - start)
    wrong = wrong_decisions(result, scheme.decisions())
    if wrong:
        raise WrongResult(f"{where}: {len(wrong)} wrong decisions, first {wrong[:3]}")
    return {"engine": engine.name, "scheme": scheme.name, "version": version, "members": len(scheme.members), "rounds": rounds,
            "publish_s": seconds, "closure_triples": len(want), "decide_s": statistics.median(times)}


def probe_laws(engine, scheme: Scheme, s) -> None:
    """Each law's ASK must report a pair taken out or put in for it, and none once the pair is restored."""
    g = closure_graph(s)
    closure = sorted(scheme.closure(), key=str)
    held = set(closure)
    reflexive = next(p for p in closure if p[0] == p[1])
    stepped = next((p for p in closure if p[0] != p[1]), None)
    ordered = sorted(scheme.members, key=str)
    unrelated = next(((m, a) for m in ordered for a in ordered if (m, a) not in held), None)
    trials = {"reflexive": ("DELETE", reflexive), "members_only": ("INSERT", (reflexive[0], sorted(scheme.nonmembers, key=str)[0]))}
    if stepped:
        trials["closed"] = ("DELETE", stepped)
    if unrelated:
        trials["grounded"] = ("INSERT", unrelated)
    queries = laws(g, s)
    for law, (op, (m, a)) in trials.items():
        triple = f"GRAPH <{g}> {{ <{m}> <{W}> <{a}> }}"
        engine.update(f"{op} DATA {{ {triple} }}")
        caught = engine.ask(queries[law])
        engine.update(f"{'INSERT' if op == 'DELETE' else 'DELETE'} DATA {{ {triple} }}")
        if not caught:
            raise WrongResult(f"{scheme.name}: the law {law} missed a {op.lower()}d pair")
    if any(engine.ask(q) for q in queries.values()):
        raise WrongResult(f"{scheme.name}: a law still reports a break after the pair was restored")


def check_scheme(engine_class, scheme: Scheme, repeats: int = 1) -> list:
    """Both versions of one scheme in a fresh dataset, then the first again after the second is published."""
    engine = engine_class()
    try:
        rows = [check_version(engine, scheme, 1, repeats)]
        s1 = scheme_iri(scheme, 1)
        before = pairs(engine, closure_graph(s1))
        rows.append(check_version(engine, scheme.second_version(), 2, repeats))
        if pairs(engine, closure_graph(s1)) != before:
            raise WrongResult(f"{scheme.name}: publishing version 2 changed version 1's closure")
        wrong = wrong_decisions(decided(engine, scheme, s1), scheme.decisions())
        if wrong:
            raise WrongResult(f"{scheme.name}: version 1 decides {len(wrong)} members wrongly after version 2")
        if not scheme.timed:
            probe_laws(engine, scheme, s1)
        return rows
    finally:
        engine.close()


# ---- the report ------------------------------------------------------------------------------------------------------------------

def environment() -> dict:
    import rdflib
    return {"date": time.strftime("%Y-%m-%d"), "python": platform.python_version(), "machine": platform.machine(), "system": platform.system(),
            "rdflib": rdflib.__version__, **{k: v for e in ENGINES for k, v in e.versions().items()}}


def write_report(rows: list, directory: Path = HERE) -> None:
    env = environment()
    (directory / "report.json").write_text(json.dumps({"environment": env, "rows": rows}, indent=2), encoding="utf-8", newline="\n")
    lines = [", ".join(f"{k} {v}" for k, v in env.items()), "",
             "| Engine | Scheme | Version | Members | Rounds | Publish (s) | Closure triples | Decision (s) |", "|---|---|---|---|---|---|---|---|"]
    lines += [f"| {r['engine']} | {r['scheme']} | {r['version']} | {r['members']:,} | {r['rounds']} | {r['publish_s']:.3f} | {r['closure_triples']:,} | {r['decide_s']:.3f} |"
              for r in rows]
    (directory / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    missing = [e.name for e in ENGINES if not e.available()]
    if missing:
        print(f"no kit for {missing}, run mise run bootstrap:testing-dotnetrdf and bootstrap:testing-jena", file=sys.stderr)
        return 2
    quick = os.environ.get("ECC_CLOSURE_QUICK") == "1"
    rows = []
    try:
        for engine in ENGINES:
            for scheme in hand_schemes() + tree_schemes(QUICK_TREE if quick else FULL_TREE):
                rows += check_scheme(engine, scheme, repeats=3 if scheme.timed else 1)
                print(f"{engine.name} {scheme.name}: right", flush=True)
    except WrongResult as error:
        print(f"WRONG RESULT on {engine.name}: {error}", file=sys.stderr)
        return 1
    write_report(rows)
    print((HERE / "report.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
