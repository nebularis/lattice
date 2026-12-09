# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""The check's own tests (ADR-A124): it passes on a small run of a case of each form, and fails on unequal rows and never on time."""

from __future__ import annotations

import check


def test_lc1_a_small_run_gives_the_earlier_rows(monkeypatch):
    monkeypatch.setattr(check, "sizes", lambda: [(60, 40)])
    measured, wrong = check.measure(["lexical comparison", "term comparison", "cast to xsd:integer", "name"], limit=20.0)
    assert wrong == [] and {m["query"] for m in measured} == {"construct", "LookupUnresolved", "LookupAmbiguous"}
    assert all(m["same"] for m in measured if not m["unchanged"]) and all(m["rows"] for m in measured if m["query"] != "LookupAmbiguous")


def test_lc2_unequal_rows_fail_and_time_never_does():
    assert len(check.verify("a case", "construct", (10, 10), {"a", "b"}, {"a"})) == 1
    assert check.verify("a case", "construct", (10, 10), {"a"}, {"a"}) == []
    assert check.verify("a case", "construct", (10, 10), None, {"a"}) == []  # the earlier text was not run at this size


def test_lc3_a_small_run_of_the_joins_gives_the_earlier_rows(monkeypatch):
    monkeypatch.setattr(check, "sizes", lambda: [(60, 40)])
    measured, wrong = check.measure(["join, lexical comparison", "join, cast to xsd:integer", "join, two conditions, cast and lexical"], limit=20.0)
    assert wrong == [] and {m["query"] for m in measured} == {"construct", "JoinUnmatched", "JoinAmbiguous"}
    assert all(m["same"] for m in measured if not m["unchanged"]) and all(m["rows"] for m in measured if m["query"] == "JoinUnmatched")
