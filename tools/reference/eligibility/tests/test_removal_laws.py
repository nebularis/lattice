# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI
"""Removal laws and refusals, checked over every scheme of a few concepts.

L20: for a condition that is not negated and reads a single value, removing the candidate, or its
membership of the scheme, never moves the decision to Permitted. L21: for hierarchical match not
negated, removing a link on no route between a value read and an excluded concept, in either
direction, never moves the decision to Permitted, under any value reading. The decisions of every
acyclic set of links over four concepts are tabled once and each removal is a lookup.
"""

from __future__ import annotations

from itertools import chain, combinations
from typing import Dict, FrozenSet, Iterator, Tuple

import pytest

from reference_eligibility.denotation import (
    Refused,
    Scheme,
    decide_concept_match,
    decide_condition,
    decide_set_comparison,
)
from reference_eligibility.kernel import DENIED, PERMITTED, UNDETERMINED

CONCEPTS = ("a", "b", "c", "d")
MEMBERS = frozenset(CONCEPTS)
PAIRS = [(x, y) for x in CONCEPTS for y in CONCEPTS if x != y]


def _subsets(items, largest: int) -> list:
    return [frozenset(s) for s in chain.from_iterable(combinations(items, n) for n in range(largest + 1))]


def _acyclic(links: FrozenSet[Tuple[str, str]]) -> bool:
    """No concept reaches itself, found by repeated removal of a concept that nothing sits under,
    independent of ``Scheme.is_cyclic``."""
    left, remaining = set(CONCEPTS), set(links)
    while left:
        free = {c for c in left if not any(b == c for a, b in remaining)}
        if not free:
            return False
        left -= free
        remaining = {(a, b) for a, b in remaining if a in left and b in left}
    return True


LINKSETS = [s for s in _subsets(PAIRS, len(PAIRS)) if _acyclic(s)]
SCHEMES: Dict[FrozenSet, Scheme] = {links: Scheme.over(MEMBERS, links) for links in LINKSETS}
CHOICES2 = _subsets(CONCEPTS, 2)
CHOICES1 = _subsets(CONCEPTS, 1)


def test_every_acyclic_scheme_of_four_concepts_is_covered() -> None:
    assert len(LINKSETS) == 543  # the number of labelled acyclic digraphs on four nodes
    assert not any(s.is_cyclic() for s in SCHEMES.values())


def _on_route(scheme: Scheme, link, value, concept) -> bool:
    """``link`` lies on a route from ``value`` up to ``concept``: it starts at or above the value,
    and ends at or below the concept's ancestors."""
    a, b = link
    return a in scheme.ancestors(value) and concept in scheme.ancestors(b)


def _on_any_route(scheme: Scheme, link, values, excluded) -> bool:
    return any(_on_route(scheme, link, v, x) or _on_route(scheme, link, x, v) for v in values for x in excluded)


# ---- L21 over a single candidate ----------------------------------------------------------

def _single_table() -> Dict[tuple, object]:
    return {
        (links, req, exc, cand): decide_concept_match(cand, hierarchical=True, required=req, excluded=exc, scheme=scheme)
        for links, scheme in SCHEMES.items()
        for req in CHOICES2
        for exc in CHOICES2
        for cand in CONCEPTS
    }


SINGLE = _single_table()


def _single_removals() -> Iterator[tuple]:
    for links, scheme in SCHEMES.items():
        for link in links:
            for req in CHOICES2:
                for exc in CHOICES2:
                    for cand in CONCEPTS:
                        yield links, link, req, exc, cand, SINGLE[(links, req, exc, cand)], SINGLE[(links - {link}, req, exc, cand)]


def test_l21_a_link_on_no_route_never_moves_a_decision_to_permitted() -> None:
    checked = 0
    for links, link, req, exc, cand, before, after in _single_removals():
        if _on_any_route(SCHEMES[links], link, [cand], exc):
            continue
        checked += 1
        assert not (before is not PERMITTED and after is PERMITTED), (links, link, req, exc, cand)
    assert checked > 100_000


def test_l21_needs_its_route_condition_below_an_excluded_concept() -> None:
    """Removing the link that places the candidate below an excluded concept admits it."""
    links = frozenset({("a", "b"), ("c", "d")})
    args = dict(hierarchical=True, required=set(), excluded={"b"})
    assert decide_concept_match("a", scheme=SCHEMES[links], **args) is DENIED
    assert decide_concept_match("a", scheme=SCHEMES[links - {("a", "b")}], **args) is PERMITTED
    assert _on_any_route(SCHEMES[links], ("a", "b"), ["a"], {"b"})


def test_l21_needs_its_route_condition_above_an_excluded_concept() -> None:
    """Removing the link that places the candidate above an excluded concept ends L11's Undetermined."""
    links = frozenset({("a", "b"), ("c", "d")})
    args = dict(hierarchical=True, required=set(), excluded={"a"})
    assert decide_concept_match("b", scheme=SCHEMES[links], **args) is UNDETERMINED
    assert decide_concept_match("b", scheme=SCHEMES[links - {("a", "b")}], **args) is PERMITTED
    assert _on_any_route(SCHEMES[links], ("a", "b"), ["b"], {"a"})


def test_l21_every_move_to_permitted_is_a_link_on_a_route() -> None:
    """The converse, over the whole table, so the two tests above are not the only witnesses."""
    moves = [
        (links, link, exc, cand)
        for links, link, req, exc, cand, before, after in _single_removals()
        if before is not PERMITTED and after is PERMITTED
    ]
    assert moves
    assert all(_on_any_route(SCHEMES[links], link, [cand], exc) for links, link, exc, cand in moves)


# ---- L21 over value readings --------------------------------------------------------------

READINGS = [("SomeValue", True), ("SomeValue", False), ("EveryValue", True), ("EveryValue", False)]
PAIRS_OF_VALUES = list(combinations(CONCEPTS, 2))


def test_l21_holds_under_every_value_reading() -> None:
    table = {
        (links, req, exc, values, reading, closed): decide_condition(
            list(values), reading=reading, negated=False, closed=closed, hierarchical=True,
            required=req, excluded=exc, scheme=scheme,
        )
        for links, scheme in SCHEMES.items()
        for req in CHOICES1
        for exc in CHOICES1
        for values in PAIRS_OF_VALUES
        for reading, closed in READINGS
    }
    checked = 0
    for (links, req, exc, values, reading, closed), before in table.items():
        for link in links:
            if _on_any_route(SCHEMES[links], link, values, exc):
                continue
            checked += 1
            after = table[(links - {link}, req, exc, values, reading, closed)]
            assert not (before is not PERMITTED and after is PERMITTED), (links, link, req, exc, values, reading, closed)
    assert checked > 10_000


# ---- L20 ----------------------------------------------------------------------------------

@pytest.mark.parametrize("hierarchical", [True, False])
def test_l20_removing_the_candidate_or_its_membership_never_gives_permitted(hierarchical: bool) -> None:
    for links, scheme in SCHEMES.items():
        for req in CHOICES2:
            for exc in CHOICES2:
                for cand in CONCEPTS:
                    args = dict(hierarchical=hierarchical, required=req, excluded=exc)
                    gone = decide_condition([], reading="SingleValue", negated=False, scheme=scheme, **args)
                    assert gone is not PERMITTED, (links, req, exc, cand)
                    outside = Scheme.over(MEMBERS - {cand}, links)
                    assert decide_concept_match(cand, scheme=outside, **args) is not PERMITTED, (links, req, exc, cand)


def test_l20_is_stated_for_a_single_value_because_a_set_reading_can_move_to_permitted() -> None:
    """Under a set reading, removing one value can leave the others to decide. Negated or not."""
    scheme = SCHEMES[frozenset({("a", "b")})]
    args = dict(hierarchical=True, required={"b"}, excluded=set(), scheme=scheme)
    # every value read, open: a is below b (Permitted), c is outside b's reach (Denied) so the set is Denied,
    # and removing c leaves a alone.
    assert decide_condition(["a", "c"], reading="EveryValue", negated=False, closed=True, **args) is not PERMITTED
    assert decide_condition(["a"], reading="EveryValue", negated=False, closed=True, **args) is PERMITTED
    # negated, some value read, closed: b is Permitted and c Denied, so the set is Permitted and its negation is not.
    assert decide_condition(["b", "c"], reading="SomeValue", negated=True, closed=True, **args) is not PERMITTED
    assert decide_condition(["c"], reading="SomeValue", negated=True, closed=True, **args) is PERMITTED


def test_l20_under_negation_and_a_single_value_never_moves_to_permitted() -> None:
    """Negating Undetermined is Undetermined, so a single value's removal leaves negation no way to Permitted.
    The law's 'not negated' clause is stricter than a single value needs."""
    for links, scheme in SCHEMES.items():
        for req in CHOICES1:
            for exc in CHOICES1:
                gone = decide_condition([], reading="SingleValue", negated=True, hierarchical=True, required=req, excluded=exc, scheme=scheme)
                assert gone is UNDETERMINED


# ---- refusals -----------------------------------------------------------------------------

CYCLE = Scheme.over(MEMBERS, [("a", "b"), ("b", "a")])


def test_a_cyclic_hierarchical_concept_condition_is_refused_under_l9() -> None:
    with pytest.raises(Refused) as refused:
        decide_concept_match("c", hierarchical=True, required={"c"}, excluded=set(), scheme=CYCLE)
    assert refused.value.law == "L9"


@pytest.mark.parametrize("comparison", ["Subset", "Intersects", "Disjoint"])
def test_a_cyclic_hierarchical_set_comparison_is_refused_under_l9(comparison: str) -> None:
    with pytest.raises(Refused) as refused:
        decide_set_comparison(["c"], {"d"}, comparison=comparison, hierarchical=True, scheme=CYCLE)
    assert refused.value.law == "L9"


def test_an_exact_condition_over_the_same_cyclic_scheme_is_not_refused() -> None:
    assert decide_concept_match("c", hierarchical=False, required={"c"}, excluded=set(), scheme=CYCLE) is PERMITTED
    assert decide_concept_match("c", hierarchical=False, required=set(), excluded={"a"}, scheme=CYCLE) is PERMITTED
    assert decide_set_comparison(["c"], {"c"}, comparison="Subset", hierarchical=False, scheme=CYCLE, tested_closed=True) is PERMITTED
