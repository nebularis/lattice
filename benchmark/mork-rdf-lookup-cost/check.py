# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""What each kind of MORK lookup costs as `tools/mork_rdf` compiles it, beside what it cost before MLK-1 (ADR-A124, TD-278).

Each case is a mapping scheme of `tools/mork_rdf/tests/fixtures/lookup-before.json`, which also holds every query the
compiler wrote for it before MLK-1. The scheme is compiled again by the compiler in the checkout, and each query that
reads the reference is run on a store loaded as `mork_rdf.run` loads it, the source in the default graph and the reference
in its named graph, with R records and M reference members, in its earlier text too where the text changed.

**Pass criterion.** The two texts of a query give the same rows at every size both ran at, and a compilation gives as
many queries as it did. Unequal rows fail the run. **Time never does.** A query's earlier text is not run at a size
where its last times say it would take longer than `MORK_LOOKUP_COST_LIMIT` seconds, 20 by default, and the line says so.

Run `mise run check:mork-rdf-lookup-cost`, with `-- <part of a case's name>` to keep the cases whose name holds the text. A join's cases, from `tools/mork_rdf/tests/fixtures/join-before.json` (MLK-3), are named `join, ` and the comparison, and an argument that starts with `join` selects them.
The sizes are 500, 2,000 and 8,000 of each. `MORK_LOOKUP_COST_QUICK=1` runs 500 alone, and 200 for a join, and `MORK_LOOKUP_COST_SMALL=1` runs
many records under a small reference instead, 8,000 under 5 and under 50 and 32,000 under 50, every text at every size."""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, TGT, REC = (f"http://example.org/{n}" for n in ("src#", "tgt#", "records/"))
REFERENCE = "urn:mork-rdf:reference"  # mork_rdf.model.REFERENCE_GRAPH, which store_of imports
XSD = "http://www.w3.org/2001/XMLSchema#"
# The cases the synthetic store holds data for. The fixture's other case reads an earlier mapping's output, which only a
# run holds, and tools/mork_rdf's own tests compare its rows.
OUTSIDE = ("an earlier mapping's output, by name",)


def sizes() -> list[tuple[int, int]]:
    """Records and reference members."""
    if os.environ.get("MORK_LOOKUP_COST_SMALL"):
        return [(8000, 5), (8000, 50), (32000, 50)]
    return [(500, 500)] if os.environ.get("MORK_LOOKUP_COST_QUICK") else [(500, 500), (2000, 2000), (8000, 8000)]


def cases(fixture: str = "lookup-before.json") -> dict:
    import lattice_repo_catalogue as reader

    return json.loads((reader.load().root / "tools/mork_rdf/tests/fixtures" / fixture).read_text(encoding="utf-8"))["cases"]


def compiled_texts(scheme: str) -> list[str]:
    from rdflib import Graph
    from mork_rdf import compile_scheme

    compiled = compile_scheme(Graph().parse(data=scheme, format="turtle"), "http://example.org/mapping#S", base="http://example.org/out/",
                              at=datetime(2026, 12, 9, tzinfo=timezone.utc))
    assert not compiled.errors, [f.message for f in compiled.errors]
    return [f"{q.code or q.kind}\n{q.text}" for q in compiled.queries]


def store_of(records: int, members: int):
    """The runner's layout. A third of the members have a language-tagged code, a third a plain one and a third an
    integer, each member's name is its plain code, and one member in fifty shares its code with a second. A record's value
    is an integer, a token or a plain string, about one in eleven resolves to nothing, every other record carries the flag
    the guarded cases ask for, and each has one part with a code of its own."""
    import pyoxigraph as ox
    from mork_rdf.model import REFERENCE_GRAPH

    store, quads = ox.Store(), []
    ref = ox.NamedNode(REFERENCE_GRAPH)
    a, integer, token = ox.NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type"), ox.NamedNode(XSD + "integer"), ox.NamedNode(XSD + "token")
    number, in_scheme, code_class, codes = (ox.NamedNode(n) for n in (TGT + "number", "http://www.w3.org/2004/02/skos/core#inScheme", TGT + "Code", TGT + "Codes"))
    for m in range(members):
        code = ox.Literal(f"K{m}", language="en") if m % 3 == 0 else ox.Literal(f"K{m}") if m % 3 == 1 else ox.Literal(str(m), datatype=integer)
        for c in [ox.NamedNode(f"{TGT}K{m}")] + ([ox.NamedNode(f"http://example.org/alt/K{m}")] if m % 50 == 7 else []):
            quads += [ox.Quad(c, a, code_class, ref), ox.Quad(c, number, code, ref), ox.Quad(c, in_scheme, codes, ref)]
    for r in range(records):
        j = (r * 7) % (members + members // 10)
        value = ox.Literal(str(j), datatype=integer) if r % 4 == 0 else ox.Literal(str(j), datatype=token) if r % 4 == 1 else ox.Literal(f"K{j}")
        record, part = ox.NamedNode(f"{REC}{r}"), ox.NamedNode(f"{REC}{r}/part")
        quads += [ox.Quad(record, a, ox.NamedNode(SRC + "Thing")), ox.Quad(record, ox.NamedNode(SRC + "code"), value),
                  ox.Quad(record, ox.NamedNode(SRC + "label"), ox.Literal(f"record {r}")), ox.Quad(record, ox.NamedNode(SRC + "part"), part),
                  ox.Quad(part, ox.NamedNode(SRC + "code"), value)]
        if r % 2 == 0:
            quads.append(ox.Quad(record, ox.NamedNode(SRC + "flag"), ox.Literal("2", datatype=integer)))
    store.extend(quads)
    return store


def join_store_of(records: int, members: int):
    """The store a join reads, in the default graph. M customers, a third with a language-tagged code, a third a plain one
    and a third an integer, one in fifty with a second node of the same code, each with an integer number and a region. R
    orders, each with a code that is an integer, a token or a plain string, about one in eleven naming no customer, a number
    that is an integer or a string, the region of the customer its code names, and one part with a code of its own."""
    import pyoxigraph as ox

    store, quads = ox.Store(), []
    a, integer, token = ox.NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type"), ox.NamedNode(XSD + "integer"), ox.NamedNode(XSD + "token")
    code, number, region, part = (ox.NamedNode(SRC + n) for n in ("code", "number", "region", "part"))
    for m in range(members):
        value = ox.Literal(f"K{m}", language="en") if m % 3 == 0 else ox.Literal(f"K{m}") if m % 3 == 1 else ox.Literal(str(m), datatype=integer)
        for c in [ox.NamedNode(f"{REC}c{m}")] + ([ox.NamedNode(f"{REC}c{m}b")] if m % 50 == 7 else []):
            quads += [ox.Quad(c, a, ox.NamedNode(SRC + "Customer")), ox.Quad(c, code, value), ox.Quad(c, number, ox.Literal(str(m), datatype=integer)),
                      ox.Quad(c, region, ox.Literal(f"r{m % 5}"))]
    for r in range(records):
        j = (r * 7) % (members + members // 10)
        value = ox.Literal(str(j), datatype=integer) if r % 4 == 0 else ox.Literal(str(j), datatype=token) if r % 4 == 1 else ox.Literal(f"K{j}")
        record, p = ox.NamedNode(f"{REC}{r}"), ox.NamedNode(f"{REC}{r}/part")
        quads += [ox.Quad(record, a, ox.NamedNode(SRC + "Order")), ox.Quad(record, code, value), ox.Quad(record, region, ox.Literal(f"r{j % 5}")),
                  ox.Quad(record, number, ox.Literal(str(j), datatype=integer) if r % 2 else ox.Literal(str(j))), ox.Quad(record, part, p), ox.Quad(p, code, value)]
    store.extend(quads)
    return store


def rows(store, text: str) -> tuple[set, float]:
    start = time.perf_counter()
    found = {str(row) for row in store.query(text.split("\n", 1)[1])}
    return found, time.perf_counter() - start


def verify(case: str, query: str, n: tuple, before: set | None, after: set) -> list[str]:
    """What is wrong with one query's two results, nothing when they are equal or the earlier text was not run."""
    if before is None or before == after:
        return []
    return [f"{case}, {query}, R {n[0]} M {n[1]}: the rows differ, {len(before - after)} only before and {len(after - before)} only after"]


def measure(only: list[str], limit: float) -> tuple[list[dict], list[str]]:
    out, wrong = [], []
    past: dict = {}
    # A lookup's queries read the reference graph, and a join's read the customers in the default graph. A join's case is
    # named "join, " and the kind of comparison, and an argument selects joins only where it starts with "join".
    kinds = [("", cases(), store_of, REFERENCE), ("join, ", cases("join-before.json"), join_store_of, f"{SRC}Customer>")]
    for prefix, make, marker, case, held in ((k[0], k[2], k[3], k[0] + name, h) for k in kinds for name, h in k[1].items()):
        if case in OUTSIDE or (only and not any(o in case for o in only)) or (prefix and only and not any(o.startswith("join") for o in only)):
            continue
        before_texts = [f"{now.split(chr(10), 1)[0]}\n{text}" for now, text in zip(compiled_texts(held["scheme"]), held["queries"])]
        after_texts = compiled_texts(held["scheme"])
        if len(after_texts) != len(held["queries"]):
            wrong.append(f"{case}: {len(after_texts)} queries where there were {len(held['queries'])}")
            continue
        # The quick run reads a join's earlier text at 200 of each, where its unmatched check under a comparison of text takes
        # about a second, so the run stays under two minutes.
        for n in ([(200, 200)] if prefix and os.environ.get("MORK_LOOKUP_COST_QUICK") else sizes()):
            store = make(*n)
            for before, after in zip(before_texts, after_texts):
                if marker not in after or after.startswith("Uncovered"):
                    continue
                name = after.split("\n", 1)[0]
                times = past.setdefault((case, name), [])
                # The growth is taken from the last two times, and as 64, the cube of four, with one time behind it. The
                # small sizes do not grow from one to the next, so every text is run at each.
                if before == after:
                    rows_before, took_before = None, None
                elif times and times[-1] * (times[-1] / times[-2] if len(times) > 1 else 64) > limit and not os.environ.get("MORK_LOOKUP_COST_SMALL"):
                    rows_before, took_before = None, None
                else:
                    rows_before, took_before = rows(store, before)
                    times.append(took_before)
                rows_after, took_after = rows(store, after)
                wrong += verify(case, name, n, rows_before, rows_after)
                out.append({"case": case, "query": name, "records": n[0], "members": n[1], "unchanged": before == after, "before_s": took_before, "after_s": took_after, "rows": len(rows_after),
                            "same": None if rows_before is None else rows_before == rows_after})
                print(f"R {n[0]:5} M {n[1]:5} {case:36} {name:17} before {'unchanged' if before == after else '  not run' if took_before is None else f'{took_before:8.4f} s'}  after {took_after:8.4f} s  "
                      f"{len(rows_after):5} rows  {'' if rows_before is None else 'same' if rows_before == rows_after else 'DIFFERENT'}", flush=True)
    return out, wrong


def main(argv: list[str]) -> int:
    import pyoxigraph as ox

    engine = f"pyoxigraph {ox.__version__}, Python {sys.version.split()[0]}"
    print(engine, flush=True)
    measured, wrong = measure(argv, float(os.environ.get("MORK_LOOKUP_COST_LIMIT", "20")))
    (HERE / "report.json").write_text(json.dumps({"engine": engine, "measured": measured, "wrong": wrong}, indent=1) + "\n", encoding="utf-8", newline="\n")
    lines = [f"# MORK lookup cost, {engine}", "", "| Case | Query | Records | Members | Before, s | After, s | Rows | Same rows |", "|---|---|---|---|---|---|---|---|"]
    lines += [f"| {m['case']} | `{m['query']}` | {m['records']} | {m['members']} | {'unchanged' if m['unchanged'] else 'not run' if m['before_s'] is None else format(m['before_s'], '.4f')} | {m['after_s']:.4f} | {m['rows']} | "
              f"{'' if m['same'] is None else 'yes' if m['same'] else 'NO'} |" for m in measured]
    (HERE / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    for line in wrong:
        print("WRONG", line, flush=True)
    return 1 if wrong or not measured else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
