# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""A keyed form written by hand for a join under a comparison of text, on each engine (ADR-A124, MLK-5).

`keyed` of `spikes/audit-derived-structures/compiled_lookup.py` returns no form for a join whose condition compares text, so `engines.py` could not say whether a key
would answer the queries of such a join that Jena ARQ does not finish. Here the three queries of `join, lexical comparison` are written by hand over key triples,
each order's and each customer's code as text in a graph of keys, written by two `INSERT`s, and run on the data `check.join_store_of` builds. Each query's rows are
compared with Oxigraph's rows for the text the compiler writes now. It fails on a difference in rows or a refused query and never on time.

Run from the root, `mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/keyed_join.py <oxigraph|jena|dotnetrdf> <size>...`."""

from __future__ import annotations

import sys

import engines
from engines import check

CASE = "lexical comparison"
A, SRC = "<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>", "http://example.org/src#"
KEYS, ORDER_KEY, CUSTOMER_KEY = "<http://example.org/graph/keys>", "<http://example.org/key#order>", "<http://example.org/key#customer>"
WRITES = [
    f"INSERT {{ GRAPH {KEYS} {{ ?o {ORDER_KEY} ?s }} }} WHERE {{ ?o {A} <{SRC}Order> . ?o <{SRC}code> ?v . BIND (STR(?v) AS ?s) }}",
    f"INSERT {{ GRAPH {KEYS} {{ ?c {CUSTOMER_KEY} ?s }} }} WHERE {{ ?c {A} <{SRC}Customer> . ?c <{SRC}code> ?v . BIND (STR(?v) AS ?s) }}",
]
ORDER = f"?f1 {A} <{SRC}Order> . ?f1 <{SRC}code> ?v3 . GRAPH {KEYS} {{ ?f1 {ORDER_KEY} ?k }}"
MATCH = f"GRAPH {KEYS} {{ ?f2 {CUSTOMER_KEY} ?k }}"
COUNTED = f"{{ SELECT ?f1 WHERE {{ GRAPH {KEYS} {{ ?f1 {ORDER_KEY} ?k2 . ?f6 {CUSTOMER_KEY} ?k2 }} }} GROUP BY ?f1 HAVING (COUNT(DISTINCT ?f6) %s) }}"
KEYED = {
    "construct": f"CONSTRUCT {{ ?f1 <http://example.org/tgt#placedFor> ?f2 . }}\nWHERE {{ {ORDER} {MATCH} {COUNTED % '= 1'} }}",
    "JoinUnmatched": f"SELECT DISTINCT (?f1 AS ?focus) (?v3 AS ?value)\nWHERE {{ {ORDER} FILTER NOT EXISTS {{ GRAPH {KEYS} {{ ?f9 {CUSTOMER_KEY} ?k }} }} }}",
    "JoinAmbiguous": f"SELECT DISTINCT (?f1 AS ?focus) (?f2 AS ?value)\nWHERE {{ {ORDER} {MATCH} {COUNTED % '> 1'} }}",
}


def main(argv: list) -> int:
    name, sizes, wrong = argv[0], argv[1:], []
    held = check.cases("join-before.json")[CASE]
    after = {text.split("\n", 1)[0]: text for text in check.compiled_texts(held["scheme"])}
    for size in sizes:
        records, members = engines.parse_size(size)
        store = check.join_store_of(records, members)
        engine = engines.engine_of(name, check.join_store_of, records, members)
        print(engine.version(), flush=True)
        try:
            for query, text in KEYED.items():
                want = engines.ox_rows(store, after[query])
                wrote = engine.write(WRITES)
                status, took, rows = engine.run(f"{query}\n{text}", WRITES)
                tag = f"R {records:5} M {members:5} {name:9} join, {CASE} {query:14} keyed by hand"
                if status == "over":
                    print(f"{tag} over {engines.LIMIT:.0f} s", flush=True)
                    continue
                if status != "ok":
                    wrong.append(f"{tag} refused, {rows}")
                    print(wrong[-1], flush=True)
                    continue
                same = rows == want
                if not same:
                    wrong.append(f"{tag} {len(rows - want)} rows only here and {len(want - rows)} only in Oxigraph's compiled text")
                print(f"{tag} {took:9.4f} s  {len(rows):5} rows  {'same' if same else 'DIFFERENT'}  key writes {engine.wrote or wrote:.4f} s", flush=True)
        finally:
            engine.close()
    for line in wrong:
        print("WRONG", line)
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
