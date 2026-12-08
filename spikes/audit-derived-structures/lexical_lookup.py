# SPDX-License-Identifier: MPL-2.0
"""What a lookup that compares text costs as the records and the reference grow, and what a key triple written once per reference member does to it (ECC-1l).

`tools/mork_rdf` compiles a `mork:LexicalComparison` lookup, a lookup expression, and a match on a reference node's name to a `FILTER` over `STR`, which pairs every record with every reference member. Here N records each read one value and the reference holds N members, a third with a language-tagged code, a third with a plain one and a third with an integer, so equal text under different datatypes must match. Each of the two filters is run beside a join on a key triple that one `INSERT` derives from the reference, and the rows must be equal.

Run from the root, `mise exec -- python spikes/audit-derived-structures/lexical_lookup.py [largest N]`. Exits 1 where the rows differ."""
from __future__ import annotations

import sys
import time

import pyoxigraph as ox
from rdflib import Dataset, Literal, Namespace, URIRef
from rdflib.namespace import SKOS, XSD

EX = Namespace("http://example.org/")
REF, KEYS, SRC = EX["graph/reference"], EX["graph/keys"], EX["graph/source"]
P = f"PREFIX skos: <{SKOS}> PREFIX ex: <{EX}> "
READ = f"SELECT ?r ?c WHERE {{ GRAPH <{SRC}> {{ ?r ex:ref ?k }} "
FORMS = {
    "code": (
        READ + f"GRAPH <{REF}> {{ ?c skos:inScheme ex:S ; ex:code ?code }} FILTER (STR(?code) = STR(?k)) }}",
        f"INSERT {{ GRAPH <{KEYS}> {{ ?c ex:codeKey ?s }} }} WHERE {{ GRAPH <{REF}> {{ ?c skos:inScheme ex:S ; ex:code ?code }} BIND (STR(?code) AS ?s) }}",
        READ + f"BIND (STR(?k) AS ?s) GRAPH <{KEYS}> {{ ?c ex:codeKey ?s }} }}",
    ),
    "name": (
        READ + f"GRAPH <{REF}> {{ ?c a ex:Concept }} FILTER (REPLACE(STR(?c), \"^.*[/#]\", \"\") = STR(?k)) }}",
        f"INSERT {{ GRAPH <{KEYS}> {{ ?c ex:nameKey ?s }} }} WHERE {{ GRAPH <{REF}> {{ ?c a ex:Concept }} BIND (REPLACE(STR(?c), \"^.*[/#]\", \"\") AS ?s) }}",
        READ + f"BIND (STR(?k) AS ?s) GRAPH <{KEYS}> {{ ?c ex:nameKey ?s }} }}",
    ),
}
SLOW = 60.0  # a filter slower than this is not run at a larger N


def data(n: int) -> Dataset:
    ds = Dataset()
    ref, src = ds.graph(REF), ds.graph(SRC)
    for m in range(n):
        c = EX[f"concept/{m}"]
        code = Literal(f"K{m}", lang="en") if m % 3 == 0 else Literal(f"K{m}") if m % 3 == 1 else Literal(m)
        for t in ((c, SKOS.inScheme, EX.S), (c, URIRef(str(EX) + "code"), code), (c, URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#type"), EX.Concept)):
            ref.add(t)
    for r in range(n):
        j = (r * 7) % (n + n // 10)  # about one in eleven resolves to nothing
        value = Literal(j) if r % 4 == 0 else Literal(str(j), datatype=XSD.token) if r % 4 == 1 else Literal(f"K{j}")
        src.add((EX[f"record/{r}"], URIRef(str(EX) + "ref"), value))
    return ds


def engines(ds: Dataset):
    store = ox.Store()
    store.load(ds.serialize(format="nquads").encode(), format=ox.RdfFormat.N_QUADS)
    yield f"oxigraph {ox.__version__}", lambda q: {(str(b["r"]), str(b["c"])) for b in store.query(P + q)}, lambda u: store.update(P + u)
    yield "rdflib", lambda q: {(str(r), str(c)) for r, c in ds.query(P + q)}, lambda u: ds.update(P + u)


def timed(f):
    start = time.perf_counter()
    out = f()
    return out, time.perf_counter() - start


def main(largest: int) -> int:
    right, stop = True, set()
    for n in (n for n in (500, 2000, 8000, 32000) if n <= largest):
        for engine, query, update in engines(data(n)):
            for form, (filtered, derive, keyed) in FORMS.items():
                _, t_write = timed(lambda: update(derive))
                rows_k, t_keyed = timed(lambda: query(keyed))
                if (engine, form) in stop:
                    print(f"N {n:6} {engine:16} {form}  filter not run          key write {t_write:7.3f} s  keyed {t_keyed:7.3f} s  rows {len(rows_k)}", flush=True)
                    continue
                rows_f, t_filter = timed(lambda: query(filtered))
                if t_filter > SLOW:
                    stop.add((engine, form))
                same = rows_f == rows_k
                right = right and same
                print(f"N {n:6} {engine:16} {form}  filter {t_filter:8.3f} s  key write {t_write:7.3f} s  keyed {t_keyed:7.3f} s  rows {len(rows_f)}  {'same' if same else 'DIFFERENT'}", flush=True)
    return 0 if right else 1


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 8000))
