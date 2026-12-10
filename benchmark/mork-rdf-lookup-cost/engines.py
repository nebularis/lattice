# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""A MORK lookup's or join's three forms on Oxigraph, Jena ARQ and dotNetRDF (ADR-A124, MLK-4, MLK-5).

`check.py` runs a lookup's or a join's earlier text and the text `tools/mork_rdf` writes now on Oxigraph. Here each query of a lookup that reads the reference, and each
query of a join that reads the customers, is run in three forms on each of three engines, on the same data `check.py` holds for the case. A lookup's is laid out as
`mork_rdf.run` lays it out, the source in the default graph and the reference in `urn:mork-rdf:reference`, and a join's is all in the default graph. A join's case is
named `join, ` and the case of `tools/mork_rdf/tests/fixtures/join-before.json`.
- before, the text held in `tools/mork_rdf/tests/fixtures/lookup-before.json`
- after, the text the compiler in the checkout writes
- keyed, the before text with its comparison replaced by a join on key triples, written for each record's value and each reference member by two `INSERT`s. The
  rewrite is `keyed` of `spikes/audit-derived-structures/compiled_lookup.py`, imported here and used as it is, and a query it returns nothing for or fails on has no
  keyed form, which the line says.

Each query's rows are compared with Oxigraph's after rows for it, a `CONSTRUCT` as a set of triples and a `SELECT` as a set of rows.

**Pass criterion.** The rows equal Oxigraph's after rows for every query, form and engine that ran, and no engine refuses a query. **Time never fails it.** A query
that passes `LIMIT` seconds is stopped, recorded as over the limit, and not run at a larger size in the same invocation.

Run from the root, one invocation at a time and each short,
`mise exec dotnet@10.0 -- python benchmark/mork-rdf-lookup-cost/engines.py <oxigraph|jena|dotnetrdf> <case|all> <size>...`
where a size is `N` for N records and N members, or `RxM`, as `8000x50`. `list` in place of the engine names the cases the script runs, and `all` in place of a case runs every one of them. `reduce` in place of the engine
runs the reductions of a finding kept at the end of this file."""

from __future__ import annotations

import multiprocessing
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT = 60.0
os.environ.setdefault("LATTICE_SPARQL_TESTKIT_TIMEOUT", str(int(LIMIT)))
os.environ.setdefault("LATTICE_SPARQL_TESTKIT_DOTNET_TIMEOUT", str(int(LIMIT)))
for path in (HERE, ROOT / "tools", ROOT / "spikes" / "audit-derived-structures"):
    sys.path.insert(0, str(path))

import check  # noqa: E402  the cases, the data and the compiled texts
from rdflib import Literal, URIRef  # noqa: E402
from rdflib.namespace import XSD  # noqa: E402

LOOKUPS = ["lexical comparison", "cast, no datatype", "reference node's name", "lookup expression", "cast to xsd:string", "term comparison"]  # MLK-4
MORE_LOOKUPS = ["cast to xsd:integer", "inverse, lexical", "guarded, lexical", "guarded, term", "guarded, cast", "beneath a contextual frame, lexical", "beneath a contextual frame, cast"]
JOINS = ["join, " + name for name in check.cases("join-before.json")]
CASES = LOOKUPS + MORE_LOOKUPS + JOINS


def canon(term) -> str:
    """One spelling for a term, so a plain literal and an `xsd:string` one are the one they are in RDF 1.1."""
    if isinstance(term, Literal) and term.datatype == XSD.string:
        term = Literal(str(term))
    return term.n3()


def of_ox(term):
    from sparql_probes.engines import _from_ox
    return _from_ox(term)


def body(text: str) -> str:
    """A query as `queries_of` names it has its code on a first line, which an engine is not given."""
    return text.split("\n", 1)[1]


def is_construct(text: str) -> bool:
    return any(line.startswith("CONSTRUCT") for line in body(text).split("\n")[:3])


def quads_of(make, records: int, members: int) -> list:
    """The data of `check.store_of`, or `check.join_store_of`, as rdflib terms, with `None` for the default graph."""
    return [(of_ox(q.subject), of_ox(q.predicate), of_ox(q.object), None if str(q.graph_name) == "DEFAULT" else URIRef(q.graph_name.value))
            for q in make(records, members)]


# ---- the engines ------------------------------------------------------------------------------------------------------------------

def ox_rows(store, text: str) -> frozenset:
    result = store.query(body(text))
    if is_construct(text):
        return frozenset((canon(of_ox(t.subject)), canon(of_ox(t.predicate)), canon(of_ox(t.object))) for t in result)
    names = [v.value for v in result.variables]
    return frozenset(tuple(sorted((n, canon(of_ox(s[n]))) for n in names if s[n] is not None)) for s in result)


def ox_child(connection, make, records: int, members: int, updates: list, text: str) -> None:
    """One query in a process of its own, so that Oxigraph can be stopped at the limit, with the data and the key writes it needs."""
    try:
        store = make(records, members)
        wrote = time.perf_counter()
        for update in updates:
            store.update(update)
        wrote = time.perf_counter() - wrote
        start = time.perf_counter()
        rows = ox_rows(store, text)
        connection.send(("ok", time.perf_counter() - start, wrote, rows))
    except Exception as error:  # reported to the caller as a refusal
        connection.send(("refused", 0.0, 0.0, f"{type(error).__name__}: {str(error)[:300]}"))


class Oxigraph:
    name = "oxigraph"

    def __init__(self, make, records: int, members: int) -> None:
        self.make, self.size, self.wrote = make, (records, members), 0.0

    def version(self) -> str:
        import pyoxigraph
        return f"pyoxigraph {pyoxigraph.__version__}"

    def write(self, updates: list) -> float:
        return 0.0  # written inside each query's own process

    def run(self, text: str, updates=()):
        """(`ok`, seconds, rows), (`over`, ...) past the limit, or (`refused`, ..., a message). Seconds are the query alone."""
        context = multiprocessing.get_context("spawn")
        mine, theirs = context.Pipe(duplex=False)
        process = context.Process(target=ox_child, args=(theirs, self.make, *self.size, list(updates), text))
        process.start()
        if not mine.poll(LIMIT + 5):  # the build of the data and the key writes are not in the limit
            process.terminate()
            process.join()
            return "over", LIMIT, None
        status, took, self.wrote, rows = mine.recv()
        process.join()
        if took > LIMIT:
            return "over", took, None
        return status, took, rows

    def close(self) -> None:
        pass


class Kit:
    """Jena ARQ or dotNetRDF through the testkit, which kills its process at the limit and loses its datasets, so the data is loaded again."""

    def __init__(self, name: str, make, records: int, members: int) -> None:
        self.name, self.size, self.quads = name, (records, members), quads_of(make, records, members)
        self.wrote, self.written, self.store = 0.0, {}, None
        self.fresh()

    def module(self):
        if self.name == "jena":
            import lattice_testing_jena as kit
        else:
            import lattice_testing_dotnetrdf as kit
        return kit

    def version(self) -> str:
        import importlib.util
        spec = importlib.util.spec_from_file_location("closure_check", ROOT / "benchmark" / "eligibility-closure-among-members" / "check.py")
        closure = importlib.util.module_from_spec(spec)  # its engine classes read the versions of the two kits, which this module has no need to repeat
        sys.modules["closure_check"] = closure
        spec.loader.exec_module(closure)
        engine = closure.JenaEngine if self.name == "jena" else closure.DotNetEngine
        return ", ".join(f"{k} {v}" for k, v in engine.versions().items())

    def fresh(self) -> None:
        kit = self.module()
        kit.TIMEOUT = 600
        self.store = (kit.JenaStore if self.name == "jena" else kit.DotNetRdfStore)()
        self.store.add_all(self.quads)
        self.written = {}
        kit.TIMEOUT = int(LIMIT)

    def write(self, updates: list) -> float:
        """Each distinct key write once per store, so the queries of a case that share their writes do not write them again. The seconds are this query's writes."""
        kit = self.module()
        kit.TIMEOUT = 600
        for update in updates:
            if update not in self.written:
                start = time.perf_counter()
                self.store.update(update)
                self.written[update] = time.perf_counter() - start
        kit.TIMEOUT = int(LIMIT)
        self.wrote = sum(self.written[u] for u in updates)
        return self.wrote

    def run(self, text: str, updates=()):
        query = body(text)
        start = time.perf_counter()
        try:
            if is_construct(text):
                rows = frozenset((canon(s), canon(p), canon(o)) for s, p, o in self.store.construct(query))
            else:
                rows = frozenset(tuple(sorted((n, canon(t)) for n, t in row.items())) for row in self.store.select(query))
        except Exception as error:
            took = time.perf_counter() - start
            if "did not answer" in str(error):
                self.fresh()  # the process was killed and its data went with it
                return "over", LIMIT, None
            return "refused", took, f"{type(error).__name__}: {' '.join(str(error).split())[:300]}"
        return "ok", time.perf_counter() - start, rows

    def close(self) -> None:
        self.store.close()


def engine_of(name: str, make, records: int, members: int):
    return Oxigraph(make, records, members) if name == "oxigraph" else Kit(name, make, records, members)


# ---- the cases ---------------------------------------------------------------------------------------------------------------------

def held_of(case: str) -> tuple:
    """The case's held queries, the function that builds its data, and whether a compiled query of it reads what the case measures."""
    if case.startswith("join, "):
        return check.cases("join-before.json")[case[6:]], check.join_store_of, lambda q: f"{check.SRC}Customer>" in q and not q.startswith("Uncovered")
    return check.cases()[case], check.store_of, lambda q: check.REFERENCE in q


def queries_of(case: str) -> list:
    """For each query that reads the reference or the customers, (name, before text, after text, key writes or None, keyed text or None, why there is none), each text with its name on a first line."""
    from compiled_lookup import keyed

    held, make, reads = held_of(case)
    after = check.compiled_texts(held["scheme"])
    assert len(after) == len(held["queries"]), f"{case}: {len(after)} queries where there were {len(held['queries'])}"
    out = []
    for now, before in zip(after, held["queries"]):
        if not reads(now):
            continue
        name = now.split("\n", 1)[0]
        try:
            rewritten, why = keyed(before), "keyed returns none for it"
        except ValueError:  # the record's value is read in two patterns, the query and its sub-select
            rewritten, why = None, "keyed fails on it, the record's value is read in two patterns"
        out.append((name, f"{name}\n{before}", now, None if rewritten is None else rewritten[3], None if rewritten is None else f"{name}\n{rewritten[0]}", why))
    return out


def parse_size(text: str) -> tuple:
    r, _, m = text.partition("x")
    return int(r), int(m or r)


def measure(engine_name: str, case: str, sizes: list) -> list:
    """Print each query's three forms at each size, and return the lines that are wrong."""
    wrong, dead = [], set()
    for size in sizes:
        records, members = parse_size(size)
        make = held_of(case)[1]
        store = make(records, members)
        engine = engine_of(engine_name, make, records, members)
        try:
            for name, before, after, writes, keyed_text, why in queries_of(case):
                want = ox_rows(store, after)
                for form, text in (("before", before), ("after", after), ("keyed", keyed_text)):
                    tag = f"R {records:5} M {members:5} {engine_name:9} {case:41} {name:17} {form:6}"
                    if text is None:
                        print(f"{tag} no keyed form, {why}", flush=True)
                        continue
                    if (name, form) in dead:
                        print(f"{tag} not run, over {LIMIT:.0f} s at a smaller size", flush=True)
                        continue
                    wrote = engine.write(writes) if form == "keyed" else None
                    status, took, rows = engine.run(text, writes if form == "keyed" else ())
                    if form == "keyed" and engine_name == "oxigraph":
                        wrote = engine.wrote
                    note = "" if wrote is None else f"  key writes {wrote:.4f} s"
                    if status == "over":
                        dead.add((name, form))
                        print(f"{tag} over {LIMIT:.0f} s{note}", flush=True)
                    elif status == "refused":
                        wrong.append(f"{case}, {name}, {form}, R {records} M {members}: refused, {rows}")
                        print(f"{tag} REFUSED {rows}", flush=True)
                    else:
                        same = rows == want
                        if not same:
                            wrong.append(f"{case}, {name}, {form}, R {records} M {members}: {len(rows - want)} rows only here and {len(want - rows)} only in Oxigraph's after")
                        print(f"{tag} {took:9.4f} s  {len(rows):5} rows  {'same' if same else 'DIFFERENT'}{note}", flush=True)
        finally:
            engine.close()
    return wrong


REDUCTIONS = {
    # Finding: dotNetRDF 3.5.2 leaves a FILTER inside a NOT EXISTS unable to see a variable bound outside it, so the pattern never matches and NOT EXISTS is true.
    "filter in a not exists, in a graph": "SELECT ?r WHERE { ?r <urn:p> ?k . FILTER NOT EXISTS { GRAPH <urn:g> { ?m <urn:q> ?c } FILTER (STR(?c) = STR(?k)) } }",
    "filter in a not exists, no graph": "SELECT ?r WHERE { ?r <urn:p> ?k . FILTER NOT EXISTS { ?m <urn:q> ?c . FILTER (STR(?c) = STR(?k)) } }",
    "filter on the term, no STR": "SELECT ?r WHERE { ?r <urn:p> ?k . FILTER NOT EXISTS { ?m <urn:q> ?c . FILTER (?c = ?k) } }",
    "the variable shared by the pattern": "SELECT ?r WHERE { ?r <urn:p> ?k . FILTER NOT EXISTS { ?m <urn:q> ?k } }",
    "a MINUS on the bound text": "SELECT ?r WHERE { ?r <urn:p> ?k . BIND (STR(?k) AS ?t) MINUS { ?m <urn:q> ?c . BIND (STR(?c) AS ?t) } }",
}
REDUCTION_DATA = '<urn:r1> <urn:p> "a" .\n<urn:r2> <urn:p> "b" .\n<urn:m1> <urn:q> "a" .\n<urn:m1> <urn:q> "a" <urn:g> .\n'


def reduce(argv: list) -> int:
    """One record "a" with a member "a", and one record "b" with none, so only `urn:r2` is unresolved. Each engine in turn, with `urn:r2` as the right answer."""
    right = True
    for engine_name in ("oxigraph", "jena", "dotnetrdf"):
        if engine_name == "oxigraph":
            import pyoxigraph as ox
            store = ox.Store()
            store.load(input=REDUCTION_DATA.encode(), format=ox.RdfFormat.N_QUADS)
            answer = lambda q: sorted(str(s[0].value) for s in store.query(q))
        else:
            kit = Kit(engine_name, check.store_of, 1, 1)
            kit.store.reset()
            kit.store.load(REDUCTION_DATA)
            answer = lambda q: sorted(str(r["r"]) for r in kit.store.select(q))
        for name, query in REDUCTIONS.items():
            got = answer(query)
            right = right and got == ["urn:r2"]
            print(f"{engine_name:9} {name:38} {got}{'' if got == ['urn:r2'] else '  WRONG'}", flush=True)
    return 0 if right else 1


def main(argv: list) -> int:
    if argv[:1] == ["list"]:
        print("\n".join(CASES))
        return 0
    if argv[:1] == ["reduce"]:
        return reduce(argv[1:])
    engine_name, case, sizes = argv[0], argv[1], argv[2:]
    probe = engine_of(engine_name, check.store_of, 1, 1)
    print(f"{probe.version()}, Python {sys.version.split()[0]}, limit {LIMIT:.0f} s", flush=True)
    probe.close()
    wrong = []
    for c in (CASES if case == "all" else [case]):
        wrong += measure(engine_name, c, sizes)
    for line in wrong:
        print("WRONG", line, flush=True)
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
