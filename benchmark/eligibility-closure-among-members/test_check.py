# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""The check's own tests (ADR-A124): it passes on a right result, and fails on a wrong one, never on time."""

from __future__ import annotations

import pytest

import check

ENGINES = [pytest.param(e, id=e.name, marks=pytest.mark.skipif(not e.available(), reason=f"no {e.name} kit")) for e in check.ENGINES]
HAND = {s.name: s for s in check.hand_schemes()}


def test_bench_t1_the_reference_walk_stays_among_members():
    scheme = HAND["c_below_X_via_nonmember"]
    assert (check.EX.m1, check.EX.x) not in scheme.closure()
    assert scheme.decisions()[check.EX.m1] == "Permitted"
    assert HAND["b_cycle_R"].closure() >= {(check.EX.r2, check.EX.r), (check.EX.k, check.EX.r)}


@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("name", sorted(HAND))
def test_bench_t2_every_hand_scheme_and_its_second_version_is_right(engine, name):
    rows = check.check_scheme(engine, HAND[name])
    assert [r["version"] for r in rows] == [1, 2]


@pytest.mark.parametrize("engine", ENGINES)
def test_bench_t3_a_small_tree_is_right(engine):
    for scheme in check.tree_schemes(check.QUICK_TREE):
        check.check_scheme(engine, scheme)


@pytest.mark.parametrize("engine", ENGINES)
def test_bench_t4_a_write_path_that_stops_after_one_round_fails_the_check(engine):
    class OneRound(engine):
        steps = 0

        def update(self, text):
            if "MINUS" in text:
                self.steps += 1
                if self.steps > 1:
                    return
            super().update(text)

    with pytest.raises(check.WrongResult, match="missing"):
        check.check_scheme(OneRound, HAND["d_members_only"])


@pytest.mark.parametrize("engine", ENGINES)
def test_bench_t5_a_publish_that_leaves_the_staging_graph_fails_the_check(engine):
    class NoMove(engine):
        def update(self, text):
            if not text.startswith("MOVE"):
                super().update(text)

    with pytest.raises(check.WrongResult):
        check.check_scheme(NoMove, HAND["a_stray_link"])


@pytest.mark.parametrize("engine", ENGINES)
def test_bench_t6_a_law_that_never_reports_fails_the_probe(engine, monkeypatch):
    real = check.laws
    monkeypatch.setattr(check, "laws", lambda g, s: {k: "ASK { ?s <urn:nothing> ?o }" for k in real(g, s)})
    with pytest.raises(check.WrongResult, match="missed"):
        check.check_scheme(engine, HAND["d_members_only"])
