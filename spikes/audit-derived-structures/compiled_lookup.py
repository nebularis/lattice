# SPDX-License-Identifier: MPL-2.0
"""What each kind of MORK lookup costs when `tools/mork_rdf` compiles it and its runner's store evaluates it (TD-278).

`lexical_lookup.py` wrote its queries by hand. Here one mapping scheme for each kind of lookup is compiled by `mork_rdf.compile_scheme`, and every query of it that reads the reference, the CONSTRUCT and its checks, is run on a store loaded as `mork_rdf.run` loads it, the source in the default graph and the reference in its named graph. Beside each the same query is run with its comparison replaced by a join on key triples, one for each record and one for each reference member, written by two `INSERT`s, and with a `LATERAL` in place of the record's key. The rows must be equal.

Run from the root, `mise exec -- python spikes/audit-derived-structures/compiled_lookup.py [largest N] [only=<part of a kind's name>] [show] [unresolved] [small]`. `only=` keeps the kinds whose name holds the text, so a run stays short. `show` prints each query and its keyed form. `unresolved` instead runs the unresolved check of a lexical lookup and of a term comparison at sizes that move apart, as compiled and in three shapes that use no key. `small` instead runs many records under a small reference. Exits 1 where rows differ."""
from __future__ import annotations

import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))  # the catalogue reader, which mork_rdf finds MORK's shapes with

import pyoxigraph as ox  # noqa: E402
from mork_rdf import compile_scheme, run  # noqa: E402
from mork_rdf.model import REFERENCE_GRAPH  # noqa: E402
from rdflib import Graph  # noqa: E402

SRC, TGT, REC, MM = (f"http://example.org/{n}" for n in ("src#", "tgt#", "records/", "mapping#"))
KEYS, SRC_KEY, REF_KEY = "<http://example.org/graph/keys>", "<http://example.org/key#source>", "<http://example.org/key#reference>"
XSD = "http://www.w3.org/2001/XMLSchema#"
HEAD = f"""@prefix mork: <http://www.nebularis.org/ontologies/Mork#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <{XSD}> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix mm: <{MM}> . @prefix src: <{SRC}> . @prefix tgt: <{TGT}> .
mm:S a mork:MappingScheme ; sh:declare [ sh:prefix "src" ; sh:namespace "{SRC}"^^xsd:anyURI ] .
src:Thing a mork:Entity . mm:C a mork:DataConcept ; mork:representedAs src:Thing .
"""
ROOT = "mm:Root a mork:Datum ; mork:mappingScheme mm:S ; mork:mappingFor mm:C ; mork:exactTBoxMatch tgt:Thing .\n"
LOOKUP = ROOT + """mm:Code a mork:Lookup ; mork:mappingScheme mm:S ; mork:compositeBroaderMapping mm:Root ;
    mork:exactRBoxMatch tgt:code ; mork:exactTBoxMatch tgt:Code ; mork:dataRef "src:code" ; %s ."""
# The smallest scheme for each kind of lookup. The first four compare text.
KINDS = {
    "lexical comparison": LOOKUP % "mork:referenceDataPath tgt:number ; mork:lookupComparison mork:LexicalComparison",
    "cast, no datatype": LOOKUP % "mork:referenceDataPath tgt:number",
    "reference node's name": LOOKUP % 'mork:dataInline ""',
    "lookup expression": """mm:Root a mork:Datum ; mork:mappingScheme mm:S ; mork:mappingFor mm:C ; mork:identityTemplateMapping mm:Code ; mork:compositeNarrowerMapping mm:Label .
mm:Code a mork:LookupExpression ; mork:lookupScheme tgt:Codes ; mork:lookupProperty tgt:number ; mork:lookupSource mm:CodeSource .
mm:CodeSource a mork:RefExpression ; mork:dataRef "src:code" .
mm:Label a mork:DataMapping ; mork:mappingScheme mm:S ; mork:exactRBoxMatch tgt:label ; mork:dataRef "src:label" .""",
    "cast to xsd:string": LOOKUP % "mork:referenceDataPath tgt:number ; mork:lookupDatatype xsd:string",
    "term comparison": LOOKUP % "mork:referenceDataPath tgt:number ; mork:lookupComparison mork:TermComparison",
}
LIMIT = 30.0  # a query expected to take longer than this at a size is not run there


def store_of(records: int, members: int) -> ox.Store:
    """The runner's layout. A third of the members have a language-tagged code, a third a plain one and a third an
    integer, and each member's name is its plain code. A record's value is an integer, a token or a plain string."""
    store, quads = ox.Store(), []
    ref = ox.NamedNode(REFERENCE_GRAPH)
    a, integer, token = ox.NamedNode("http://www.w3.org/1999/02/22-rdf-syntax-ns#type"), ox.NamedNode(XSD + "integer"), ox.NamedNode(XSD + "token")
    number, in_scheme = ox.NamedNode(TGT + "number"), ox.NamedNode("http://www.w3.org/2004/02/skos/core#inScheme")
    for m in range(members):
        c = ox.NamedNode(f"{TGT}K{m}")
        code = ox.Literal(f"K{m}", language="en") if m % 3 == 0 else ox.Literal(f"K{m}") if m % 3 == 1 else ox.Literal(str(m), datatype=integer)
        quads += [ox.Quad(c, a, ox.NamedNode(TGT + "Code"), ref), ox.Quad(c, number, code, ref), ox.Quad(c, in_scheme, ox.NamedNode(TGT + "Codes"), ref)]
    for r in range(records):
        j = (r * 7) % (members + members // 10)  # about one in eleven resolves to nothing
        value = ox.Literal(str(j), datatype=integer) if r % 4 == 0 else ox.Literal(str(j), datatype=token) if r % 4 == 1 else ox.Literal(f"K{j}")
        record = ox.NamedNode(f"{REC}{r}")
        quads += [ox.Quad(record, a, ox.NamedNode(SRC + "Thing")), ox.Quad(record, ox.NamedNode(SRC + "code"), value), ox.Quad(record, ox.NamedNode(SRC + "label"), ox.Literal(f"record {r}"))]
    store.extend(quads)
    return store


def compiled_of(kind: str):
    compiled = compile_scheme(Graph().parse(data=HEAD + KINDS[kind], format="turtle"), MM + "S", base="http://example.org/out/", at=datetime(2026, 12, 9, tzinfo=timezone.utc))
    assert not compiled.errors, [f.message for f in compiled.errors]
    return compiled


def reference_queries(kind: str) -> list:
    """Each query the compiler writes for the kind's scheme that reads the reference graph, named by its check's code."""
    return [(q.code or q.kind, q.text) for q in compiled_of(kind).queries if REFERENCE_GRAPH in q.text]


# What the compiler writes for a comparison of text, in its three forms, each with the record's value, the member and how
# the member's key is read. A term comparison matches none of them, nor the cast below, and is run as compiled only.
FORMS = [
    # a lexical comparison on a property of the member
    (re.compile(r"GRAPH <[^>]+> \{ (?P<found>\?\w+) (?P<path>\S+) (?P<code>\?\w+) \. (?P<typed>[^}]*)\} FILTER \(STR\((?P=code)\) = STR\((?P<key>\?\w+)\)\)"),
     lambda m: f"{m['found']} {m['path']} ?code . {m['typed']} BIND (STR(?code) AS ?s)"),
    # a match on the member's name
    (re.compile(r"GRAPH <[^>]+> \{ (?P<typed>(?P<found>\?\w+) [^}]*)\} FILTER \(REPLACE\(STR\((?P=found)\), \"\^\.\*\[/#\]\", \"\"\) = STR\((?P<key>\?\w+)\)\)"),
     lambda m: f"{m['typed']} BIND (REPLACE(STR({m['found']}), \"^.*[/#]\", \"\") AS ?s)"),
    # a lookup expression, whose members are a scheme's
    (re.compile(r"GRAPH <[^>]+> \{ (?P<typed>(?P<found>\?\w+) \S+ \S+) ; (?P<path>\S+) (?P<code>\?\w+) \. \} FILTER \(STR\((?P=code)\) = STR\((?P<key>\?\w+)\)\)"),
     lambda m: f"{m['typed']} ; {m['path']} ?code . BIND (STR(?code) AS ?s)"),
]
CAST = re.compile(r"(?P<bind>BIND \((?P<cast>IF\(isIRI\((?P<key>\?\w+)\), (?P=key), STRDT\(STR\((?P=key)\), <[^>]+>\)\)) AS (?P<as>\?\w+)\))(?P<match>\s+GRAPH <[^>]+> \{[^}]*\})?")


def keyed(query: str):
    """The query with its comparison replaced by a join on stored keys, the same with a LATERAL in place of the record's
    stored key, the join with the reference pattern kept beside it, and the updates that write the keys, or None where
    the query joins the record's own term. A member's key is written only for a member the lookup's reference pattern
    admits, so the first two read the key graph and never the reference. A cast comparison needs no key for a member,
    whose own value is the term joined, and takes one for each record, the value cast."""
    def record(key: str) -> str:
        # the pattern that binds the record's value, which the key is derived from, as the compiler wrote it
        (read,) = re.findall(rf"(\?\w+ \S+ {re.escape(key)} \.)", query)
        return read

    m = CAST.search(query)
    if m is not None:
        read = record(m["key"])
        both = query.replace(m["bind"], f"GRAPH {KEYS} {{ {read.split()[0]} {SRC_KEY} {m['as']} }}")
        lateral = query.replace(m[0], f"{m['bind']} LATERAL {{{m['match']} }}") if m["match"] else None
        return both, lateral, None, [f"INSERT {{ GRAPH {KEYS} {{ {read.split()[0]} {SRC_KEY} ?s }} }} WHERE {{ {read} BIND ({m['cast']} AS ?s) }}"]
    for form, member_key in FORMS:
        m = form.search(query)
        if m is None:
            continue
        read = record(m["key"])
        mine, theirs = f"GRAPH {KEYS} {{ {read.split()[0]} {SRC_KEY} ?lookupKey }}", f"GRAPH {KEYS} {{ {m['found']} {REF_KEY} ?lookupKey }}"
        join = f"GRAPH {KEYS} {{ {read.split()[0]} {SRC_KEY} ?lookupKey . {m['found']} {REF_KEY} ?lookupKey }}"
        absent = f"FILTER NOT EXISTS {{ {m[0]} }}"
        # In the unresolved check the record's key is read outside the NOT EXISTS, which then holds one pattern. With
        # both patterns inside, Oxigraph reads every member's key for each record.
        both = query.replace(absent, f"{mine} FILTER NOT EXISTS {{ {theirs} }}") if absent in query else query.replace(m[0], join)
        kept = query.replace(m[0], f"{join} GRAPH <{REFERENCE_GRAPH}> {{ {m['typed']} }}") if "CONSTRUCT" in query else None
        lateral = query.replace(m[0], f"BIND (STR({m['key']}) AS ?lookupKey) LATERAL {{ GRAPH {KEYS} {{ {m['found']} {REF_KEY} ?lookupKey }} }}")
        writes = [
            f"INSERT {{ GRAPH {KEYS} {{ {m['found']} {REF_KEY} ?s }} }} WHERE {{ GRAPH <{REFERENCE_GRAPH}> {{ {member_key(m)} }} }}",
            f"INSERT {{ GRAPH {KEYS} {{ {read.split()[0]} {SRC_KEY} ?s }} }} WHERE {{ {read} BIND (STR({m['key']}) AS ?s) }}",
        ]
        return both, lateral, kept, writes
    return None


def timed(f):
    start = time.perf_counter()
    out = f()
    return out, time.perf_counter() - start


class Runs:
    """Runs a query unless its last two times say it would pass the limit at this size. With one time behind it the
    growth is taken as 64, the cube of four, the worst met here."""

    def __init__(self, store_at):
        self.times, self.store_at = {}, store_at

    def __call__(self, name: tuple, text: str):
        past = self.times.setdefault(name, [])
        if past and past[-1] * (past[-1] / past[-2] if len(past) > 1 else 64) > LIMIT:
            return None, "  not run"
        try:
            rows, took = timed(lambda: {str(s) for s in self.store_at().query(text)})
        except SyntaxError as error:
            return None, f"refused, {str(error)[:40]}"
        past.append(took)
        return rows, f"{took:8.4f} s"


def unresolved() -> int:
    """The unresolved check of a lexical lookup and of a term comparison where records and members move apart, as
    compiled and in three other shapes that use no key. One leaves the member's type out, which is the same rows only
    because every member here has the type. One tests the type in an EXISTS of its own. One is a MINUS of the lookup's
    own join."""
    absent = re.compile(r"FILTER NOT EXISTS \{ GRAPH (?P<graph><[^>]+>) \{ (?P<first>(?P<found>\?\w+) \S+ (?P<value>\?\w+) \.) (?P<typed>[^}]*)\}(?: FILTER \((?P<test>STR\(\?\w+\) = STR\((?P<key>\?\w+)\))\))? \}")
    right, only = True, [a[5:] for a in sys.argv if a.startswith("only=")]
    for kind, sizes in (("lexical comparison", ((125, 125), (250, 250), (500, 500), (1000, 1000), (1000, 250), (250, 1000))),
                        ("term comparison", ((2000, 2000), (8000, 8000), (8000, 2000), (2000, 8000)))):
        if only and not any(o in kind for o in only):
            continue
        (query,) = [text for name, text in reference_queries(kind) if name == "LookupUnresolved"]
        m = absent.search(query)
        read = re.findall(rf"(\?\w+ \S+ {re.escape(m['key'] or m['value'])} \.)", query)[0]  # the record's, which comes first
        typed = f"EXISTS {{ GRAPH {m['graph']} {{ {m['typed']}}} }}"
        shapes = {
            "one pattern inside": f"FILTER NOT EXISTS {{ GRAPH {m['graph']} {{ {m['first']} }}" + (f" FILTER ({m['test']})" if m["test"] else "") + " }",
            "type in its own EXISTS": f"FILTER NOT EXISTS {{ GRAPH {m['graph']} {{ {m['first']} }} FILTER (" + (f"{m['test']} && " if m["test"] else "") + f"{typed}) }}",
            "MINUS of the join": f"MINUS {{ {read} GRAPH {m['graph']} {{ {m['first']} {m['typed']}}}" + (f" FILTER ({m['test']})" if m["test"] else "") + " }",
        }
        print(f"--- {kind}, as compiled\n{query}", flush=True)
        for name, shape in shapes.items():
            print(f"--- {name}\n  {shape}", flush=True)
        for records, members in sizes:
            store = store_of(records, members)
            rows, took = timed(lambda: {str(s) for s in store.query(query)})
            line = f"R {records:5} M {members:5}  as compiled {took:8.3f} s"
            for name, shape in shapes.items():
                other, took = timed(lambda: {str(s) for s in store.query(query.replace(m[0], shape))})
                right = right and rows == other
                line += f"  {name} {took:7.3f} s{'' if rows == other else ' DIFFERENT'}"
            print(f"{line}  {len(rows)} rows", flush=True)
    return 0 if right else 1


def small() -> int:
    """Many records under a small reference, where the keys' writes cost about what they save. Each kind's queries
    that read the reference, as compiled and keyed, summed, the keyed sum with its writes."""
    right = True
    for kind in ("lexical comparison", "cast to xsd:string"):
        for records, members in ((8000, 5), (8000, 50), (8000, 500), (32000, 5), (32000, 50)):
            store, compiled_s, keyed_s, written, note = store_of(records, members), 0.0, 0.0, None, ""
            for name, query in reference_queries(kind):
                both, _, _, writes = keyed(query)
                if written is None:
                    _, written = timed(lambda: [store.update(u) for u in writes])
                rows_keyed, took = timed(lambda: {str(s) for s in store.query(both)})
                keyed_s += took
                if name == "LookupUnresolved" and kind == "lexical comparison" and members > 50:
                    note = ", the compiled sum without its unresolved check"  # which grows with the square of the members
                    continue
                rows, took = timed(lambda: {str(s) for s in store.query(query)})
                compiled_s += took
                right = right and rows == rows_keyed
            print(f"R {records:6} M {members:4} {kind:20} as compiled {compiled_s:7.4f} s  keyed {keyed_s + written:7.4f} s, of which writes {written:.4f} s{note}", flush=True)
    return 0 if right else 1


def main(largest: int, show: bool) -> int:
    print(f"oxigraph {ox.__version__}, python {sys.version.split()[0]}", flush=True)
    if "unresolved" in sys.argv:
        return unresolved()
    if "small" in sys.argv:
        return small()
    only = [a[5:] for a in sys.argv if a.startswith("only=")]
    queries = {kind: reference_queries(kind) for kind in KINDS if not only or any(o in kind for o in only)}
    if show:
        for kind, named in queries.items():
            for name, query in named:
                print(f"--- {kind}, {name}\n{query}\n--- keyed\n{(keyed(query) or ['as compiled only'])[0]}\n", flush=True)
    right, store = True, None
    runs = Runs(lambda: store)
    for n in (n for n in (500, 2000, 8000, 32000) if n <= largest):
        for kind, named in queries.items():
            store = store_of(n, n)
            if n == 500:  # the runner itself, once, so the queries timed below are seen to be a run's
                source, reference = (ox.Dataset(q for q in store if (q.graph_name == ox.DefaultGraph()) == default) for default in (True, False))
                result, took = timed(lambda: run(compiled_of(kind), source, reference))
                print(f"N {n:6} {kind:22} mork_rdf.run        {took:8.4f} s  {len(result.graph)} triples, {len(result.findings)} findings {sorted({f.code for f in result.findings})}", flush=True)
            written = False
            for name, query in named:
                rows, line = runs((kind, name, "compiled"), query)
                rewritten = keyed(query)
                if rewritten is None:
                    print(f"N {n:6} {kind:22} {name:18} as compiled {line}  {len(rows):5} rows  joins the record's own term, no key tried", flush=True)
                    continue
                both, lateral, kept, writes = rewritten
                if not written:
                    _, t_write = timed(lambda: [store.update(u) for u in writes])
                    written = True
                    print(f"N {n:6} {kind:22} key writes          {t_write:8.4f} s", flush=True)
                rows_both, line_both = runs((kind, name, "keyed"), both)
                rows_lateral, line_lateral = runs((kind, name, "lateral"), lateral) if lateral else (None, "  no form")
                rows_kept, line_kept = runs((kind, name, "kept"), kept) if kept else (None, "  no form")
                same = all(r in (None, rows_both) for r in (rows, rows_lateral, rows_kept))
                right = right and same
                print(f"N {n:6} {kind:22} {name:18} as compiled {line}  keyed {line_both}  lateral {line_lateral}  reference kept {line_kept}  {len(rows_both):5} rows  {'same' if same else 'DIFFERENT'}", flush=True)
    return 0 if right else 1


if __name__ == "__main__":
    sys.exit(main(int(next((a for a in sys.argv[1:] if a.isdigit()), 8000)), "show" in sys.argv))
