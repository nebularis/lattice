# SPDX-License-Identifier: MPL-2.0
"""How the generated `members` read under `dal:DeltaMembership` grows with the length of the history, and what one derived triple a version does to it (ECC-1l).

One store is grown a version at a time, a set of 500 with one member replaced per version and a checkpoint every 16, as `benchmark/persistence-membership` builds it. At each milestone, a history whose newest version is 15 after a checkpoint, the newest version's members are read twice, by the generated query and by two queries over triples written here beside each version. `nearest` reads the version's nearest checkpoint from one triple and keeps a path to tell a version of the chain from one on a fork. `ordinal` reads a position in the chain as well and has no path, so it is right only where the history has no fork, which this history has not. Each must equal the model, and a query an engine cannot evaluate is reported and not counted wrong.

Run from the root, `mise exec -- python spikes/audit-derived-structures/member_read.py [largest history] [engine ...]`. Exits 1 on a wrong member set."""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmark" / "persistence-membership"))

import check as c  # noqa: E402
from rdflib import RDF, Literal, URIRef  # noqa: E402

NEAREST = URIRef("urn:spike:nearestCheckpoint")
PAT = "https://www.nebularis.org/neuro-semantic/lattice/persistence-store#"
DERIVED = f"""PREFIX pat: <{PAT}>
SELECT DISTINCT ?member WHERE {{ GRAPH <{c.mf.DATA}> {{
  $version <{NEAREST}> ?cp .
  ?w <{NEAREST}> ?cp .
  $version pat:previousVersion* ?w .
  {{ ?w $membershipProperty ?member }} UNION {{ ?w pat:addsMember ?member }}
  FILTER NOT EXISTS {{ GRAPH <{c.mf.DATA}> {{
    ?x pat:dropsMember ?member . ?x <{NEAREST}> ?cp . ?x pat:previousVersion ?z .
    ?z pat:previousVersion* ?w . $version pat:previousVersion* ?x }} }}
}} }}"""
ORDINAL = URIRef("urn:spike:ordinal")
NO_PATH = f"""PREFIX pat: <{PAT}>
SELECT DISTINCT ?member WHERE {{ GRAPH <{c.mf.DATA}> {{
  $version <{NEAREST}> ?cp . $version <{ORDINAL}> ?vo .
  ?w <{NEAREST}> ?cp . ?w <{ORDINAL}> ?wo . FILTER (?wo <= ?vo)
  {{ ?w $membershipProperty ?member }} UNION {{ ?w pat:addsMember ?member }}
  FILTER NOT EXISTS {{ GRAPH <{c.mf.DATA}> {{
    ?x pat:dropsMember ?member . ?x <{NEAREST}> ?cp . ?x <{ORDINAL}> ?xo }} FILTER (?xo > ?wo && ?xo <= ?vo) }}
}} }}"""
SLOW = 120.0  # a read slower than this is not repeated at a longer history


def run(engine: str, largest: int) -> bool:
    c.engines.CURRENT = engine
    model, ds, right = c.history(largest), c._on_engine(c.mf.new_store()), True
    forms, stopped = {"generated": c._members_text(), "nearest": DERIVED, "ordinal": NO_PATH}, set()
    milestones = [n for n in (111, 207, 399, 799, 1599, 3199) if n <= largest]
    checkpoint = None
    for v in range(1, largest + 1):
        header = [(c.mf.version(v), RDF.type, URIRef(c.mf.EX + "MemberSet"))]
        if c.is_checkpoint(v, c.EVERY):
            checkpoint = v
            payload = header + [(c.mf.version(v), c.mf.MEMBER, m) for m in sorted(model[v - 1], key=str)] + [(c.mf.version(v), URIRef(PAT + "checkpoint"), Literal(True))]
            added = dropped = ()
        else:
            payload = header
            added = [(c.mf.version(v), URIRef(PAT + "addsMember"), m) for m in model[v - 1] - model[v - 2]]
            dropped = [(c.mf.version(v), URIRef(PAT + "dropsMember"), m) for m in model[v - 2] - model[v - 1]]
        c._append(ds, v, "delta", payload, added, dropped)
        ds.graph(c.mf.DATA).add((c.mf.version(v), NEAREST, c.mf.version(checkpoint)))
        ds.graph(c.mf.DATA).add((c.mf.version(v), ORDINAL, Literal(v)))
        if v not in milestones:
            continue
        bindings = {"version": c.mf.version(v), "membershipProperty": c.mf.MEMBER}
        line = f"{engine:9} versions {v:5}"
        for name, text in forms.items():
            if name in stopped:
                line += f"  {name} not run"
                continue
            try:
                rows, seconds = c._timed(lambda: c._rows(ds.query(text, initBindings=bindings)))
            except RecursionError:
                stopped.add(name)
                line += f"  {name} RecursionError"
                continue
            if seconds > SLOW:
                stopped.add(name)
            right = right and rows == model[v - 1]
            line += f"  {name} {seconds:9.4f} s {'right' if rows == model[v - 1] else 'WRONG'}"
        print(line, flush=True)
    return right


if __name__ == "__main__":
    largest = int(sys.argv[1]) if len(sys.argv) > 1 else 1600
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        results = [run(e, largest) for e in (sys.argv[2:] or c.available_engines())]
    c.engines.CURRENT = "rdflib"
    sys.exit(0 if all(results) else 1)
