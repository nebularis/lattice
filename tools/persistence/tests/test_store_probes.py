# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""H2.4b: what each engine does, as tests (formal-methods track H, plan 4.2, probes P1 to P5). Validation Pack:
docs/developer/validation/FMH-H2-4b.md. Test IDs are H2.4b-Tn.

Each probe asserts what rdflib 7.6.0 and Oxigraph 0.5.11 do today. It decides nothing about which form to generate. If an
engine changes, the test fails and the table in the Validation Pack is updated, which is the point: H5's capability record
carries these answers with a probe each, and these are the probes. The engines differ on four of the five."""

from __future__ import annotations

import pytest
from rdflib import Literal, URIRef

import engines

U = URIRef
TRIPLE = (U("urn:s"), U("urn:p"), U("urn:o"))
LONG = "http://www.w3.org/2001/XMLSchema#long"

pytestmark = pytest.mark.usefixtures("engine")


def _current() -> str:
    return engines.CURRENT


def _pick(**by_engine):
    return by_engine[_current()]


# ---- P1 snapshotUpdateSemantics --------------------------------------------------------------------------------------

_ROWS = {"insert row first": "(<urn:s> UNDEF) (UNDEF <urn:s>)", "delete row first": "(UNDEF <urn:s>) (<urn:s> UNDEF)"}


def _snapshot_updates() -> bool:
    """Whether the installed pyoxigraph applies every deletion before any insertion (0.5.12 on, TSD-01). Imported here, since the rdflib
    runs need no Oxigraph."""
    from lattice_testing_oxigraph import SNAPSHOT_UPDATES

    return SNAPSHOT_UPDATES


def _p1(rows: str) -> bool:
    """Does the triple the DELETE removes and the INSERT writes survive? The specification removes every deletion and then
    adds every insertion, so it does in either order. An engine that applies each solution in turn loses it when the
    solution that deletes comes after the one that inserts."""
    ds = engines.dataset()
    ds.graph(U("urn:g")).add(TRIPLE)
    ds.update(
        "DELETE { GRAPH <urn:g> { ?d <urn:p> <urn:o> } } INSERT { GRAPH <urn:g> { ?i <urn:p> <urn:o> } } "
        f"WHERE {{ VALUES (?i ?d) {{ {rows} }} }}"
    )
    return TRIPLE in ds.graph(U("urn:g"))


_P1_CHILD = """
import sys
from rdflib import Dataset, URIRef
t = (URIRef("urn:s"), URIRef("urn:p"), URIRef("urn:o"))
d = Dataset(); d.graph(URIRef("urn:g")).add(t)
d.update("DELETE { GRAPH <urn:g> { ?d <urn:p> <urn:o> } } INSERT { GRAPH <urn:g> { ?i <urn:p> <urn:o> } } WHERE { VALUES (?i ?d) { " + sys.argv[1] + " } }")
print(t in d.graph(URIRef("urn:g")))
"""


def _p1_rdflib_by_seed(rows: str, seeds=range(12)) -> list[bool]:
    """rdflib evaluates this WHERE as a non-lazy join, whose right side it puts in a Python set
    (`evaluate.evalJoin`), so the order of the solutions follows the process's hash seed. `update.evalModify` then
    deletes and inserts one solution at a time. Run in child processes with fixed seeds, so the answer is the same on
    every run (docs/architecture/triple-store-discovery.md, TSD-01)."""
    import os
    import subprocess
    import sys

    from concurrent.futures import ThreadPoolExecutor

    def child(seed):
        env = {**os.environ, "PYTHONHASHSEED": str(seed)}
        return subprocess.run([sys.executable, "-c", _P1_CHILD, rows], env=env, capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip() == "True"

    with ThreadPoolExecutor(max_workers=len(seeds)) as pool:
        return list(pool.map(child, seeds))


@pytest.mark.conformance
@pytest.mark.parametrize("order", sorted(_ROWS))
def test_h2_4b_t1_p1_how_an_engine_applies_the_result_of_a_delete_insert_where(order):
    if _current() == "rdflib":
        # One solution at a time, in hash order: some seeds keep the triple and some lose it, in either written order.
        by_seed = _p1_rdflib_by_seed(_ROWS[order])
        assert True in by_seed and False in by_seed
    elif _snapshot_updates():
        # From pyoxigraph 0.5.12, every deletion and then every insertion, as the specification says, in either row order (TSD-01).
        assert _p1(_ROWS[order]) is True
    elif _current() == "jena":
        # Every deletion and then every insertion, in either row order (TSD-53).
        assert _p1(_ROWS[order]) is True
    else:
        # Up to 0.5.11, one solution at a time, in the order the VALUES block gives (the mutations are collected, then applied in order).
        assert _p1(_ROWS[order]) == {"insert row first": False, "delete row first": True}[order]


@pytest.mark.conformance
def test_h2_4b_t2_p1_snapshot_update_semantics_holds_on_oxigraph_from_0_5_12_and_not_on_rdflib():
    """Corrected on 2026-10-13. The first version asserted that rdflib keeps the triple in both orders, which held only
    for some hash seeds and made the test fail at random. Changed on 2026-10-20: pyoxigraph 0.5.12 applies the specification's order,
    and 0.5.11 does not, so the expectation follows the installed version (TSD-01). rdflib 7.6.0 does not."""
    if _current() == "rdflib":
        snapshot = all(all(_p1_rdflib_by_seed(rows)) for rows in _ROWS.values())
        assert snapshot is False
    elif _current() == "jena":
        assert all(_p1(rows) for rows in _ROWS.values()) is True
    else:
        snapshot = all(_p1(rows) for rows in _ROWS.values())
        assert snapshot is _snapshot_updates()


# ---- P2 a request whose second operation fails -----------------------------------------------------------------------


def _p2(failing: str) -> tuple[bool, bool]:
    """(the request failed, the first operation's insert is still there)."""
    ds = engines.dataset()
    failed = False
    try:
        ds.update("INSERT DATA { GRAPH <urn:g> { <urn:s> <urn:p> <urn:o> } } ; " + failing)
    except Exception:
        failed = True
    return failed, TRIPLE in ds.graph(U("urn:g"))


@pytest.mark.conformance
def test_h2_4b_t3_p2_a_request_that_fails_at_its_second_operation_keeps_or_loses_its_first():
    """The failure half of `atomicUpdateRequest`. Its isolation half needs concurrent writers, which is H5's."""
    if _current() == "rdflib":
        # CREATE GRAPH is not implemented, and DROP GRAPH of an absent graph does not fail. LOAD of an absent source does.
        assert _p2("LOAD <urn:no-such>") == (True, True)
        assert _p2("DROP GRAPH <urn:absent>") == (False, True)
    elif _current() == "jena":
        # In-memory ARQ, not TDB2 (TSD-Q13). Each update request runs in one write transaction, so a failure rolls the first operation back (TSD-50).
        # DROP of an absent graph succeeds, and CLEAR GRAPH of one fails, which is the departure TSD-50 records.
        assert _p2("DROP GRAPH <urn:absent>") == (False, True)
        assert _p2("CLEAR GRAPH <urn:absent>") == (True, False)
        assert _p2("LOAD <urn:no-such>") == (True, False)
    else:
        assert _p2("DROP GRAPH <urn:absent>") == (True, False)  # an error at run time, and the first insert is rolled back


# ---- P3 a correlated GRAPH ?g in an inner group is a cost measure (STD-290). benchmark/persistence-store-probes and
# benchmark/persistence-graph-naming-cost measure it, with ?g bound by a constant and as the compiler computes it (TSD-42) ----


# ---- P4 an unbound graph variable in a template ------------------------------------------------------------------------


@pytest.mark.conformance
def test_h2_4b_t5_p4_a_template_quad_whose_graph_variable_is_unbound_is_skipped_or_written_to_a_blank_node_graph():
    """TD-44. The specification skips it."""
    ds = engines.dataset()
    ds.update("INSERT { GRAPH ?g { <urn:s> <urn:p> <urn:o> } } WHERE {}")
    names = [str(g.identifier) for g in ds.graphs() if len(g)]
    if _current() == "rdflib":
        assert len(names) == 1 and not names[0].startswith("urn:")  # a fresh blank-node graph holds the triple
    elif _current() == "jena":
        assert names == []  # skipped, as the specification says (TSD-53)
    else:
        assert names == []


# ---- P5 numeric datatypes ---------------------------------------------------------------------------------------------


@pytest.mark.conformance
def test_h2_4b_t6_p5_an_integer_derived_literal_keeps_its_datatype_on_rdflib_and_becomes_xsd_integer_on_oxigraph():
    """The persistence profile pins `seq`, `epoch` and every position to `xsd:long` (guide Chapter 13). That holds only on an
    engine that keeps the datatype."""
    ds = engines.dataset()
    ds.update(f'INSERT DATA {{ GRAPH <urn:g> {{ <urn:s> <urn:p> "1"^^<{LONG}> }} }}')
    (stored,) = [o.datatype for _, _, o in ds.graph(U("urn:g"))]
    reported = list(ds.query(f'SELECT (DATATYPE("1"^^<{LONG}>) AS ?d) WHERE {{}}'))[0][0]
    expected = _pick(rdflib=LONG, jena=LONG, dotnetrdf=LONG, oxigraph="http://www.w3.org/2001/XMLSchema#integer")
    assert (str(stored), str(reported)) == (expected, expected)


def _datatype_forms(literal: str) -> dict[str, str]:
    """The datatype each engine reports for one literal in five forms: a constant, a parameter substituted by the caller
    (an initial binding on rdflib, text on Oxigraph, as `engines.OxDataset` does), a `VALUES` row, a stored value read back,
    and a stored value compared with the constant in the same query."""
    from rdflib.plugins.sparql.parser import parseQuery  # noqa: F401 (the literal below must be well formed)

    term = literal
    ds = engines.dataset()
    ds.update(f"INSERT DATA {{ GRAPH <urn:g> {{ <urn:s> <urn:p> {term} }} }}")
    param = ds.query(f"SELECT (DATATYPE($p) AS ?d) WHERE {{}}", initBindings={"p": _term(term)})
    forms = {
        "constant": list(ds.query(f"SELECT (DATATYPE({term}) AS ?d) WHERE {{}}"))[0][0],
        "parameter": list(param)[0][0],
        "values": list(ds.query(f"SELECT (DATATYPE(?v) AS ?d) WHERE {{ VALUES ?v {{ {term} }} }}"))[0][0],
        "stored": list(ds.query("SELECT (DATATYPE(?o) AS ?d) WHERE { GRAPH <urn:g> { <urn:s> <urn:p> ?o } }"))[0][0],
    }
    same = list(ds.query(f"SELECT (DATATYPE(?o) = DATATYPE({term}) AS ?same) WHERE {{ GRAPH <urn:g> {{ <urn:s> <urn:p> ?o }} }}"))[0][0]
    return {**{k: str(v) for k, v in forms.items()}, "stored equals constant": str(same)}


def _term(text: str):
    value, _, datatype = text.partition("^^")
    return Literal(value.strip('"'), datatype=URIRef(datatype.strip("<>"))) if datatype else Literal(value.strip('"'))


@pytest.mark.conformance
def test_h2_5_t1_p5_a_long_has_one_datatype_in_every_form_on_each_engine_so_guard_d_can_pass():
    """Guard D compares a parameter's datatype with a constant's (ADR-A123, addendum of 2026-10-13). That rests on a store
    treating the two alike. If an engine ever reports different datatypes for them, guard D refuses every write there, and the
    slice stops for the maintainer (plan 4.3, gate 1)."""
    forms = _datatype_forms(f'"1"^^<{LONG}>')
    expected = _pick(rdflib=LONG, jena=LONG, dotnetrdf=LONG, oxigraph="http://www.w3.org/2001/XMLSchema#integer")
    assert set(forms) == {"constant", "parameter", "values", "stored", "stored equals constant"}
    assert {k: v for k, v in forms.items() if k != "stored equals constant"} == dict.fromkeys(("constant", "parameter", "values", "stored"), expected)
    assert forms["stored equals constant"] == "true"


def test_h2_5_t2_p5_a_simple_literal_stays_xsd_string_in_every_form_on_each_engine():
    """Why `Digest` and `String` keep the fixed `xsd:string` test (ADR-A123, addendum of 2026-10-13, point 4)."""
    forms = _datatype_forms('"abc"')
    assert {k: v for k, v in forms.items() if k != "stored equals constant"} == dict.fromkeys(
        ("constant", "parameter", "values", "stored"), "http://www.w3.org/2001/XMLSchema#string")


def _bootstrap_written(bindings: dict, *, guards: bool) -> bool:
    from persistence.builders import build
    from persistence.ir_render import render
    from test_builders import CONTEXT

    ds = engines.dataset()
    ds.update(render(build("bootstrap-version-row", CONTEXT, guards=guards)), initBindings=bindings)
    return bool(len(ds.graph(U("urn:g:meta"))))


@pytest.mark.parametrize("guards", [True, False])
def test_h2_5_t3_a_guarded_write_applies_on_each_engine_where_before_guard_d_every_one_was_refused_on_oxigraph(guards):
    """TD-45. With the guards on, a bootstrap with a well typed epoch writes its row on rdflib and on Oxigraph."""
    from test_builders import LONG as LONG_TERM

    assert _bootstrap_written({"target": U("urn:stream:new"), "epoch": LONG_TERM(3)}, guards=guards)


@pytest.mark.conformance
def test_h2_5_t4_guard_d_refuses_a_missing_or_non_numeric_epoch_on_each_engine_and_an_integer_one_only_where_datatypes_are_kept():
    from rdflib import XSD
    from test_builders import LONG as LONG_TERM

    target = U("urn:stream:new")
    assert not _bootstrap_written({"target": target}, guards=True)
    assert not _bootstrap_written({"target": target, "epoch": Literal("three")}, guards=True)
    assert not _bootstrap_written({"target": target, "epoch": U("urn:epoch")}, guards=True)
    # The addendum's second point: on a store that keeps datatypes only an xsd:long passes, on one that turns every integer
    # into xsd:integer any integer passes and the mismatch cannot arise.
    assert _bootstrap_written({"target": target, "epoch": Literal(3, datatype=XSD.integer)}, guards=True) == _pick(rdflib=False, jena=False, dotnetrdf=False, oxigraph=True)
    assert _bootstrap_written({"target": target, "epoch": LONG_TERM(3)}, guards=True)


# ---- TSD-34 a GRAPH block, a sub-select, a UNION and a FILTER NOT EXISTS ----------------------------------------------------

_TSD34_TRIPLES = [("v1", "cp", "T"), ("v1", "has", "a"), ("v1", "has", "b"), ("v2", "drops", "a"), ("v2", "prev", "v1"), ("v3", "prev", "v2"), ("v2", "adds", "c")]
_TSD34_BODY = {
    "with a sub-select": "{ SELECT ?cp WHERE { ?cp <urn:cp> ?t } }",
    "without a sub-select": "?cp <urn:cp> ?t .",
}


def _tsd34_query(variant: str, version: str) -> str:
    """The members of version 3 (`a` is dropped by version 2, `b` is kept, `c` is added), with the drop test as a `FILTER NOT EXISTS` that has no
    `GRAPH` of its own. The correct answer is `b` and `c`. `version` is `<urn:v3>`, or `$v` when the caller passes it in."""
    return (
        f"SELECT ?m WHERE {{ GRAPH <urn:g> {{ {_TSD34_BODY[variant]} {version} <urn:prev>* ?w . ?w <urn:prev>* ?cp . "
        "{ ?w <urn:has> ?m } UNION { ?w <urn:adds> ?m } "
        f"FILTER NOT EXISTS {{ ?x <urn:drops> ?m ; <urn:prev> ?z . ?z <urn:prev>* ?w . {version} <urn:prev>* ?x }} }} }}"
    )


_TSD34_CHILD = """
import sys
from rdflib import Dataset, URIRef
d = Dataset(); g = d.graph(URIRef("urn:g"))
for s, p, o in %r: g.add((URIRef("urn:" + s), URIRef("urn:" + p), URIRef("urn:" + o)))
rows = d.query(sys.argv[1], initBindings={"v": URIRef("urn:v3")} if "$v" in sys.argv[1] else None)
print("".join(sorted(str(r[0])[-1] for r in rows)))
""" % (_TSD34_TRIPLES,)


def _tsd34_rdflib_by_seed(query: str, seeds=range(16)) -> set[str]:
    """The answers over a sweep of hash seeds, each in a child process (TSD-01, TSD-34)."""
    import os
    import subprocess
    import sys

    from concurrent.futures import ThreadPoolExecutor

    def child(seed):
        return subprocess.run([sys.executable, "-c", _TSD34_CHILD, query], env={**os.environ, "PYTHONHASHSEED": str(seed)}, capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()

    with ThreadPoolExecutor(max_workers=len(seeds)) as pool:
        return set(pool.map(child, seeds))


def _tsd34_here(query: str) -> str:
    ds = engines.dataset()
    for s, p, o in _TSD34_TRIPLES:
        ds.graph(U("urn:g")).add((U("urn:" + s), U("urn:" + p), U("urn:" + o)))
    rows = ds.query(query, initBindings={"v": U("urn:v3")} if "$v" in query else None)
    return "".join(sorted(str(r[0])[-1] for r in rows))


@pytest.mark.conformance
@engines.each_engine
@pytest.mark.parametrize("version", ["<urn:v3>", "$v"], ids=["constant", "parameter"])
def test_tsd_34_a_filter_not_exists_in_a_graph_block_with_a_sub_select_and_a_union_sees_the_graph_on_oxigraph_and_only_for_some_hash_seeds_on_rdflib(version):
    """rdflib's `evalGraph` sets `x.ctx.graph` back to the enclosing graph after it yields each solution. Solutions that share one
    context then evaluate a later `FILTER NOT EXISTS` against the dataset's default graph, which holds nothing, and the dropped member `a` stays.
    Which solution comes first follows the hash seed. The same form without the sub-select is right on every seed. The behaviour is the same
    with a constant as with a parameter, so it is not about initial bindings."""
    with_sub = _tsd34_query("with a sub-select", version)
    without = _tsd34_query("without a sub-select", version)
    if _current() == "rdflib":
        assert _tsd34_rdflib_by_seed(with_sub) == {"bc", "abc"}
        assert _tsd34_rdflib_by_seed(without) == {"bc"}
    else:  # Oxigraph and Jena (TSD-53)
        assert _tsd34_here(with_sub) == "bc"
        assert _tsd34_here(without) == "bc"


@engines.each_engine
def test_tsd_34_a_variable_used_inside_a_sub_select_takes_the_caller_value_on_each_engine():
    """What TD-68 first assumed was the fault. A parameter inside a sub-select is applied, on rdflib as an initial binding and on Oxigraph as text."""
    ds = engines.dataset()
    for s in ("a", "b"):
        for m in (1, 2, 3):
            ds.graph(U("urn:g")).add((U(f"urn:{s}"), U("urn:p"), U(f"urn:m{m}")))
    rows = ds.query("SELECT ?m WHERE { GRAPH <urn:g> { { SELECT ?m WHERE { $v <urn:p> ?m } } } }", initBindings={"v": U("urn:a")})
    assert len(rows if isinstance(rows, list) else list(rows)) == 3


# ---- MSA-I14: what a unit written receipt first relies on ----------------------------------------------------------------
#
# A unit of several operations is lowered to a receipt written first, under the joint guard of every row the unit writes,
# and to operations that each require that receipt (MSA-I14 section 5). Two behaviours carry it. A later operation of one
# request sees what an earlier one wrote, and a guard can say "every one of these rows is at its revision" for a list
# whose length is not known when the text is generated.

_YES = U("urn:yes")
_RECEIPT = (U("urn:unit"), U("urn:p"), U("urn:receipt"))


def _rows(ds, rows: dict[str, int], others: int = 0) -> None:
    listed = " ".join(f"<urn:{name}> <urn:seq> {seq} ." for name, seq in rows.items())
    filler = " ".join(f"<urn:other/{n}> <urn:seq> {n} ." for n in range(others))
    ds.update(f"INSERT DATA {{ GRAPH <urn:m> {{ {listed} {filler} }} }}")


def _step(name: str, seq: int) -> str:
    """One operation of a unit: its own row guard, and the unit's receipt."""
    return (
        f"DELETE {{ GRAPH <urn:m> {{ <urn:{name}> <urn:seq> {seq} }} }} "
        f"INSERT {{ GRAPH <urn:m> {{ <urn:{name}> <urn:seq> {seq + 1} ; <urn:done> <urn:yes> }} }} "
        f"WHERE {{ GRAPH <urn:r> {{ <urn:unit> <urn:p> <urn:receipt> }} GRAPH <urn:m> {{ <urn:{name}> <urn:seq> {seq} }} }}"
    )


def _receipt(guard: str) -> str:
    return (
        "INSERT { GRAPH <urn:r> { <urn:unit> <urn:p> <urn:receipt> } } "
        f"WHERE {{ {guard} FILTER NOT EXISTS {{ GRAPH <urn:r> {{ <urn:unit> ?p ?o }} }} }}"
    )


def _done(ds, name: str) -> bool:
    return (U(f"urn:{name}"), U("urn:done"), _YES) in ds.graph(U("urn:m"))


@pytest.mark.conformance
@engines.each_engine
@pytest.mark.parametrize("b_at", [4, 5], ids=["rows as planned", "one row moved"])
def test_msa_i14_p1_a_later_operation_of_one_request_sees_the_receipt_an_earlier_one_wrote_on_each_engine(b_at):
    ds = engines.dataset()
    _rows(ds, {"a": 1, "b": b_at})
    joint = "GRAPH <urn:m> { <urn:a> <urn:seq> 1 . <urn:b> <urn:seq> 4 }"
    ds.update(" ; ".join([_receipt(joint), _step("a", 1), _step("b", 4)]))
    whole = b_at == 4
    assert (_RECEIPT in ds.graph(U("urn:r"))) is whole
    assert _done(ds, "a") is whole and _done(ds, "b") is whole


_FOR_ALL = (
    "FILTER NOT EXISTS {{ VALUES (?root ?seq) {{ {at} }} FILTER NOT EXISTS {{ GRAPH <urn:m> {{ ?root <urn:seq> ?seq }} }} }} "
    "FILTER NOT EXISTS {{ VALUES ?new {{ {absent} }} GRAPH <urn:m> {{ ?new <urn:seq> ?any }} }}"
)


@pytest.mark.conformance
@engines.each_engine
@pytest.mark.parametrize(
    "stored, whole",
    [({"a": 1, "b": 4}, True), ({"a": 1, "b": 5}, False), ({"a": 1}, False), ({"a": 1, "b": 4, "c": 1}, False)],
    ids=["every row as planned", "one row moved", "one row missing", "a row to create exists"],
)
def test_msa_i14_p2_a_guard_over_a_list_of_rows_holds_only_where_every_row_is_as_planned_on_each_engine(stored, whole):
    ds = engines.dataset()
    _rows(ds, stored)
    guard = _FOR_ALL.format(at="(<urn:a> 1) (<urn:b> 4)", absent="<urn:c>")
    ds.update(" ; ".join([_receipt(guard), _step("a", 1), _step("b", 4)]))
    assert (_RECEIPT in ds.graph(U("urn:r"))) is whole
    assert _done(ds, "a") is whole and _done(ds, "b") is whole


@pytest.mark.conformance
@engines.each_engine
def test_msa_i14_p2_the_guard_over_a_list_holds_for_thirty_rows_among_a_thousand_on_each_engine():
    """Correctness at the size of a workspace's deletion. It does not judge cost. Among 5,000 other rows on 2026-11-24 the
    update took 0.01 s on Oxigraph, 0.11 s on Jena and 31.5 s on rdflib, which scans for each listed row (TSD-75)."""
    ds = engines.dataset()
    rows = {f"row/{n}": n + 1 for n in range(30)}
    _rows(ds, rows, others=1000)
    at = " ".join(f"(<urn:{name}> {seq})" for name, seq in rows.items())
    ds.update(_receipt(_FOR_ALL.format(at=at, absent="<urn:c>")))
    assert _RECEIPT in ds.graph(U("urn:r"))


@pytest.mark.conformance
@pytest.mark.parametrize(
    "stored, whole",
    [({"a": 1, "b": 4}, True), ({"a": 1, "b": 5}, False), ({"a": 1}, False), ({"a": 1, "b": 4, "c": 1}, False)],
    ids=["every row as planned", "one row moved", "one row missing", "a row to create exists"],
)
def test_msa_i14_p3_the_unit_applies_whole_or_not_at_all_on_oxigraph_on_disk_and_is_there_after_a_reopen(tmp_path, stored, whole):
    """I14-P1 and I14-P2 on Oxigraph's RocksDB store, by one client. It says nothing of two clients at once, where Oxigraph on disk
    lets both updates commit (TSD-73)."""
    if engines.CURRENT != "oxigraph":
        pytest.skip("the on-disk store is Oxigraph's, and is probed in the Oxigraph run alone")
    import pyoxigraph as ox

    def read(store) -> tuple[bool, int]:
        receipt = bool(store.query("ASK { GRAPH <urn:r> { <urn:unit> <urn:p> <urn:receipt> } }"))
        moved = sum(1 for _ in store.query("SELECT ?row WHERE { GRAPH <urn:m> { ?row <urn:done> <urn:yes> } }"))
        return receipt, moved

    store = ox.Store(str(tmp_path / "store"))
    listed = " ".join(f"<urn:{name}> <urn:seq> {seq} ." for name, seq in stored.items())
    store.update(f"INSERT DATA {{ GRAPH <urn:m> {{ {listed} }} }}")
    guard = _FOR_ALL.format(at="(<urn:a> 1) (<urn:b> 4)", absent="<urn:c>")
    store.update(" ; ".join([_receipt(guard), _step("a", 1), _step("b", 4)]))
    assert read(store) == ((True, 2) if whole else (False, 0))
    store.flush()
    del store
    assert read(ox.Store(str(tmp_path / "store"))) == ((True, 2) if whole else (False, 0))
