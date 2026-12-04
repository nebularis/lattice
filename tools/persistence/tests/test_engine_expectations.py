# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""The table of expected failures per engine (``engine_expectations.py``, ADR-A157): a row is refused where it names no finding, a finding that does not
head the record, an engine we do not have or a test that does not exist, and a row marks a test as a strict expected failure on its engine alone.
Test IDs are EE-n."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

import engine_expectations as ee
from engine_expectations import Expected

KNOWN = {"TSD-81", "TSD-82"}
HERE = Path(__file__).resolve().parent


def item(name="test_a", params=None, ids=None, module="test_x.py", pinned=False):
    """A stand-in for a collected test, with the parts that ``engine_expectations`` reads. ``ids`` is the list of the ids of its parameters."""
    marks = []
    callspec = SimpleNamespace(params=params, _idlist=ids, id="-".join(ids)) if params is not None else None
    return SimpleNamespace(
        path=Path(module), name=name + (f"[{'-'.join(ids)}]" if ids else ""), originalname=name, callspec=callspec, marks=marks,
        get_closest_marker=lambda n: object() if pinned and n == "rdflib" else None,
        add_marker=marks.append,
    )


def run(items, table):
    ee.apply(items, table, KNOWN, HERE)


def test_ee_1_the_table_names_findings_that_head_the_record():
    assert ee.problems_in(ee.TABLE, ee.known_findings()) == []


def test_ee_2_a_row_with_no_finding_is_refused():
    found = ee.problems_in({"dotnetrdf": {"test_x.py::test_a": Expected(())}}, KNOWN)
    assert len(found) == 1 and "names no finding" in found[0]
    with pytest.raises(pytest.UsageError, match="names no finding"):
        run([item()], {"dotnetrdf": {"test_x.py::test_a": Expected(())}})


def test_ee_3_a_finding_that_is_not_a_heading_of_the_record_is_refused():
    with pytest.raises(pytest.UsageError, match=r"TSD-9999, which is not a heading"):
        run([item()], {"dotnetrdf": {"test_x.py::test_a": Expected(("TSD-81", "TSD-9999"))}})


def test_ee_4_an_engine_we_do_not_have_is_refused():
    with pytest.raises(pytest.UsageError, match="is not an engine we have"):
        run([item()], {"virtuoso": {"test_x.py::test_a": Expected(("TSD-81",))}})


def test_ee_5_a_row_that_matches_no_test_of_a_collected_file_is_refused_and_a_file_that_is_not_collected_is_let_be():
    table = {"dotnetrdf": {"test_x.py::test_gone": Expected(("TSD-81",))}}
    with pytest.raises(pytest.UsageError, match="matches no test collected"):
        run([item()], table)
    run([item(module="test_y.py")], {"dotnetrdf": {"test_engines.py::test_gone": Expected(("TSD-81",))}})  # a file of the suite that this run did not collect
    with pytest.raises(pytest.UsageError, match="not a file of the suite"):
        run([item()], {"dotnetrdf": {"test_nowhere.py::test_a": Expected(("TSD-81",))}})


def test_ee_6_a_row_marks_the_test_on_its_engine_as_a_strict_expected_failure_and_no_other_test():
    on_dotnet = item(params={"engine": "dotnetrdf"}, ids=["dotnetrdf", "guards"])
    on_oxigraph = item(params={"engine": "oxigraph"}, ids=["oxigraph", "guards"])
    other = item(name="test_b", params={"engine": "dotnetrdf"}, ids=["dotnetrdf"])
    table = {"dotnetrdf": {"test_x.py::test_a[guards]": Expected(("TSD-81", "TSD-82"), "AssertionError")}}
    run([on_dotnet, on_oxigraph, other], table)
    assert ee.key_of(on_dotnet) == ee.key_of(on_oxigraph) == "test_x.py::test_a[guards]" and ee.key_of(other) == "test_x.py::test_b"
    [mark] = on_dotnet.marks
    assert (mark.name, mark.kwargs) == ("xfail", {"strict": True, "reason": "TSD-81, TSD-82", "raises": AssertionError})
    assert on_oxigraph.marks == [] and other.marks == []


def test_ee_7_a_test_with_no_engine_parameter_runs_on_the_current_engine_or_on_rdflib_where_it_is_pinned(monkeypatch):
    table = {"dotnetrdf": {"test_x.py::test_a": Expected(("TSD-81",))}}
    monkeypatch.setattr(ee.engines, "CURRENT", "dotnetrdf")
    plain, pinned = item(), item(pinned=True)
    run([plain, pinned], table)
    assert len(plain.marks) == 1 and pinned.marks == []
    monkeypatch.setattr(ee.engines, "CURRENT", "oxigraph")
    again = item()
    run([again], table)
    assert again.marks == []


def test_ee_8_the_exception_type_may_be_dotted_and_is_left_out_of_the_mark_when_a_row_gives_none():
    row = item(params={"engine": "jena"}, ids=["jena"])
    run([row], {"jena": {"test_x.py::test_a": Expected(("TSD-82",), "os.error")}})
    assert row.marks[0].kwargs["raises"] is OSError
    bare = item(params={"engine": "jena"}, ids=["jena"])
    run([bare], {"jena": {"test_x.py::test_a": Expected(("TSD-82",))}})
    assert "raises" not in bare.marks[0].kwargs
