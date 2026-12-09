# SPDX-License-Identifier: MPL-2.0
"""Which shape of a join on a derived key Oxigraph serves from an index, and which it scans (TD-278).

`lexical_lookup.py` joined R records to M reference members on a key triple and the join grew with R x M on Oxigraph. Here the same join is written in several shapes over the same data, each checked against rows computed in Python, at sizes where R and M move together and apart, so the growth of each shape can be read.

Run from the root, `mise exec -- python spikes/audit-derived-structures/keyed_join_shapes.py [largest N]`. Exits 1 where a shape's rows differ from the model's."""
from __future__ import annotations

import sys
import time

import pyoxigraph as ox

EX = "http://example.org/"
XSD = "http://www.w3.org/2001/XMLSchema#"
SRC, REF, KEYS, ONE = (f"<{EX}graph/{n}>" for n in ("source", "reference", "keys", "one"))
P = f"PREFIX ex: <{EX}> PREFIX xsd: <{XSD}> "
LONG = "a-prefix-longer-than-sixteen-bytes-"  # Oxigraph keeps a string of up to 16 bytes inline in a term

# Run once, in order. Every key is a plain literal, the lexical form of the value.
DERIVE = [
    f"INSERT {{ GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }} WHERE {{ GRAPH {REF} {{ ?c ex:code ?code }} BIND (STR(?code) AS ?s) }}",
    f"INSERT {{ GRAPH {KEYS} {{ ?c ex:codeKeyLang ?s }} }} WHERE {{ GRAPH {REF} {{ ?c ex:code ?code }} BIND (STRLANG(STR(?code), \"en\") AS ?s) }}",
    f"INSERT {{ GRAPH {KEYS} {{ ?c ex:codeKeyLong ?s }} }} WHERE {{ GRAPH {REF} {{ ?c ex:code ?code }} BIND (CONCAT(\"{LONG}\", STR(?code)) AS ?s) }}",
    f"INSERT {{ GRAPH {SRC} {{ ?r ex:refKey ?s }} }} WHERE {{ GRAPH {SRC} {{ ?r ex:ref ?k }} BIND (STR(?k) AS ?s) }}",
    f"INSERT {{ GRAPH {ONE} {{ ?r ex:ref ?k ; ex:refKey ?s }} }} WHERE {{ GRAPH {SRC} {{ ?r ex:ref ?k ; ex:refKey ?s }} }}",
    f"INSERT {{ GRAPH {ONE} {{ ?c ex:codeKey ?s }} }} WHERE {{ GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }}",
]
READ = f"SELECT ?r ?c WHERE {{ GRAPH {SRC} {{ ?r ex:ref ?k }} "
SHAPES = {
    # the filter mork_rdf compiles today, for scale
    "filter on STR, as compiled": READ + f"GRAPH {REF} {{ ?c ex:code ?code }} FILTER (STR(?code) = STR(?k)) }}",
    # the spike's join
    "BIND before the key pattern": READ + f"BIND (STR(?k) AS ?s) GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }}",
    "BIND in a subquery": f"SELECT ?r ?c WHERE {{ {{ SELECT ?r ?s WHERE {{ GRAPH {SRC} {{ ?r ex:ref ?k }} BIND (STR(?k) AS ?s) }} }} GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }}",
    "key pattern first, then BIND": f"SELECT ?r ?c WHERE {{ GRAPH {KEYS} {{ ?c ex:codeKey ?s }} GRAPH {SRC} {{ ?r ex:ref ?k }} BIND (STR(?k) AS ?t) FILTER (?t = ?s) }}",
    "filter on the key, no BIND": READ + f"GRAPH {KEYS} {{ ?c ex:codeKey ?s }} FILTER (?s = STR(?k)) }}",
    "filter sameTerm on the key": READ + f"GRAPH {KEYS} {{ ?c ex:codeKey ?s }} FILTER (sameTerm(?s, STR(?k))) }}",
    "the cast mork_rdf writes, to xsd:string": READ + f"BIND (IF(isIRI(?k), ?k, STRDT(STR(?k), xsd:string)) AS ?s) GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }}",
    "BIND to a language-tagged key": READ + f"BIND (STRLANG(STR(?k), \"en\") AS ?s) GRAPH {KEYS} {{ ?c ex:codeKeyLang ?s }} }}",
    "BIND to a key longer than 16 bytes": READ + f"BIND (CONCAT(\"{LONG}\", STR(?k)) AS ?s) GRAPH {KEYS} {{ ?c ex:codeKeyLong ?s }} }}",
    "both sides computed, no key graph": f"SELECT ?r ?c WHERE {{ {{ SELECT ?r ?s WHERE {{ GRAPH {SRC} {{ ?r ex:ref ?k }} BIND (STR(?k) AS ?s) }} }} {{ SELECT ?c ?s WHERE {{ GRAPH {REF} {{ ?c ex:code ?code }} BIND (STR(?code) AS ?s) }} }} }}",
    "BIND, then OPTIONAL and BOUND": READ + f"BIND (STR(?k) AS ?s) OPTIONAL {{ GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }} FILTER (BOUND(?c)) }}",
    # LATERAL is SEP-0006, which Oxigraph evaluates and SPARQL 1.1 does not have
    "BIND, then LATERAL": READ + f"BIND (STR(?k) AS ?s) LATERAL {{ GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }} }}",
    # no expression between the two patterns
    "both sides keyed, two graphs": f"SELECT ?r ?c WHERE {{ GRAPH {SRC} {{ ?r ex:refKey ?s }} GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }}",
    "both sides keyed, one graph": f"SELECT ?r ?c WHERE {{ GRAPH {ONE} {{ ?r ex:refKey ?s . ?c ex:codeKey ?s }} }}",
    "BIND inside one graph": f"SELECT ?r ?c WHERE {{ GRAPH {ONE} {{ ?r ex:ref ?k BIND (STR(?k) AS ?s) ?c ex:codeKey ?s }} }}",
}
SLOW = 20.0  # a shape slower than this is not run at a larger product of records and members


def load(records: int, members: int) -> tuple[ox.Store, set]:
    """R records each reading one value and M members, a third with a language-tagged code, a third plain and a third an
    integer, as `lexical_lookup.py` has them, and the rows a lexical comparison gives, computed here."""
    store, by_text, rows = ox.Store(), {}, set()
    src, ref = ox.NamedNode(f"{EX}graph/source"), ox.NamedNode(f"{EX}graph/reference")
    code_p, ref_p = ox.NamedNode(f"{EX}code"), ox.NamedNode(f"{EX}ref")
    integer, token = ox.NamedNode(f"{XSD}integer"), ox.NamedNode(f"{XSD}token")
    quads = []
    for m in range(members):
        c = ox.NamedNode(f"{EX}concept/{m}")
        code = ox.Literal(f"K{m}", language="en") if m % 3 == 0 else ox.Literal(f"K{m}") if m % 3 == 1 else ox.Literal(str(m), datatype=integer)
        quads.append(ox.Quad(c, code_p, code, ref))
        by_text.setdefault(code.value, set()).add(c.value)
    for r in range(records):
        j = (r * 7) % (members + members // 10)  # about one in eleven resolves to nothing
        value = ox.Literal(str(j), datatype=integer) if r % 4 == 0 else ox.Literal(str(j), datatype=token) if r % 4 == 1 else ox.Literal(f"K{j}")
        record = ox.NamedNode(f"{EX}record/{r}")
        quads.append(ox.Quad(record, ref_p, value, src))
        rows |= {(record.value, c) for c in by_text.get(value.value, ())}
    store.extend(quads)
    return store, rows


def timed(f, repeats: int = 1):
    best, out = None, None
    for _ in range(repeats):
        start = time.perf_counter()
        out = f()
        took = time.perf_counter() - start
        best = took if best is None else min(best, took)
    return out, best


def two_steps(store: ox.Store) -> set:
    """The key computed by one query and sent back as constants in a VALUES block of a second."""
    pairs = [(b["r"], b["s"]) for b in store.query(P + f"SELECT ?r ?s WHERE {{ GRAPH {SRC} {{ ?r ex:ref ?k }} BIND (STR(?k) AS ?s) }}")]
    values = " ".join(f"({r} {s})" for r, s in pairs)
    return {(b["r"].value, b["c"].value) for b in store.query(P + f"SELECT ?r ?c WHERE {{ VALUES (?r ?s) {{ {values} }} GRAPH {KEYS} {{ ?c ex:codeKey ?s }} }}")}


def main(largest: int) -> int:
    print(f"oxigraph {ox.__version__}, python {sys.version.split()[0]}", flush=True)
    right, stop = True, {}
    sizes = [(n, n) for n in (500, 2000, 8000, 32000) if n <= largest]
    if largest >= 8000:
        sizes += [(8000, 500), (500, 8000)]
    for records, members in sizes:
        store, model = load(records, members)
        _, t_derive = timed(lambda: [store.update(P + u) for u in DERIVE])
        print(f"R {records:6} M {members:6}  rows {len(model)}  all six derivations {t_derive:.3f} s", flush=True)
        runs = {name: (lambda q=q: {(b["r"].value, b["c"].value) for b in store.query(P + q)}) for name, q in SHAPES.items()}
        runs["two steps, the key sent back in VALUES"] = lambda: two_steps(store)
        # EXISTS says only whether a member matches, so its rows are the records that resolve, each beside every member it has
        resolved = P + READ + f"BIND (STR(?k) AS ?s) FILTER EXISTS {{ GRAPH {KEYS} {{ ?any ex:codeKey ?s }} }} }}"
        runs["BIND, then FILTER EXISTS, records only"] = lambda: (lambda found: {row for row in model if row[0] in found})({b["r"].value for b in store.query(resolved)})
        # NOT EXISTS gives the records no member matches, so its rows are the model's when those are every other record
        unmatched = {f"{EX}record/{r}" for r in range(records)} - {row[0] for row in model}
        for name, where in (("NOT EXISTS over both key patterns", f"GRAPH {SRC} {{ ?r ex:ref ?k }} FILTER NOT EXISTS {{ GRAPH {SRC} {{ ?r ex:refKey ?s }} GRAPH {KEYS} {{ ?any ex:codeKey ?s }} }}"),
                            ("record's key outside the NOT EXISTS", f"GRAPH {SRC} {{ ?r ex:refKey ?s }} FILTER NOT EXISTS {{ GRAPH {KEYS} {{ ?any ex:codeKey ?s }} }}")):
            runs[name] = lambda where=where: model if {b["r"].value for b in store.query(P + f"SELECT ?r WHERE {{ {where} }}")} == unmatched else set()
        for name, run in runs.items():
            if stop.get(name, records * members + 1) <= records * members:
                print(f"    {name:42} not run", flush=True)
                continue
            rows, took = timed(run, 3 if records * members <= 4_000_000 else 1)
            if took > SLOW:
                stop[name] = records * members
            same = rows == model
            right = right and same
            print(f"    {name:42} {took:9.4f} s  {'same' if same else f'DIFFERENT, {len(rows)} rows'}", flush=True)
    return 0 if right else 1


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 8000))
