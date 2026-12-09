# SPDX-License-Identifier: MPL-2.0
"""Eligibility's single-candidate decision (L9-L12, L14) and its set-reading
and negation composition (L15, L16).

Written directly from ``ontology/eligibility/README.md`` \u00a76's law prose, then
cross-checked against ``tools/mork_compilers/src/mork_compilers/eligibility_ir.py``'s
``_expand`` function only to confirm no case was missed -- not copied from
it. ``_expand`` is what every compiler backend (SPARQL, SHACL, SWRL, OWL)
ultimately reads, directly or through its "Expanded" form (ADR-A89), so an
independent reference that imported it would be comparing ``_expand``
against itself: track B2's differential tests would never be able to catch
a mistake in ``_expand`` shared by every backend. See this package's
``README.md`` for the full account.

**L13 is deliberately not implemented here** (confirmed, B2.1): the law register
(``ontology/eligibility/README.md`` §6) marks L13 ``fnd:StaticConstraint``, not
``fnd:SemanticLaw`` -- a declaration-time well-formedness rule ("each excluded
concept matches at least one required concept"), discharged by SHACL/SPARQL
static analysis of a condition's own declarations, never by this decision
function. L15 and L16 are, by contrast, deliberately implemented one layer up,
in ``decide_condition`` below -- a different reason for the same absence here.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import reduce
from typing import AbstractSet, FrozenSet, Hashable, Iterable, Mapping, Optional, Sequence, Tuple

from .kernel import DENIED, PERMITTED, UNDETERMINED, Decision, and3, every_value, neg3, or3, some_value

Concept = Hashable

# The reasons an Undetermined decision gives (``elg:UndeterminedReason``, and Quantification's
# ``qnt:NoBoundInUnit``), by local name, in the order ``ontology/eligibility/README.md`` 5.1 states
# beside its decision table (ADR-A158 decision 11): the resolution of the scheme, the candidates
# offered, the value read, the candidate's membership of the scheme, its place in it, and last the
# closure a set reading lacks. Written from that list and from each reason's definition (README 6.4),
# never from the compilers' ``?diagnostic`` column, so the two are independent readings of a reason.
NO_APPLICABLE_BINDING = "NoApplicableBinding"
MISSING_CANDIDATE = "MissingCandidate"
SEVERAL_CANDIDATES = "SeveralCandidates"
VALUE_SPACE_MISMATCH = "ValueSpaceMismatch"  # for the value read, which this module does not decide
NO_BOUND_IN_UNIT = "NoBoundInUnit"  # likewise
OUTSIDE_SCHEME = "OutsideScheme"
NO_HIERARCHY = "NoHierarchy"
ABOVE_EXCLUSION = "AboveExclusion"
NO_CLOSURE_LICENCE = "NoClosureLicence"
REASON_ORDER = (
    NO_APPLICABLE_BINDING,
    MISSING_CANDIDATE,
    SEVERAL_CANDIDATES,
    VALUE_SPACE_MISMATCH,
    NO_BOUND_IN_UNIT,
    OUTSIDE_SCHEME,
    NO_HIERARCHY,
    ABOVE_EXCLUSION,
    NO_CLOSURE_LICENCE,
)


def first_reason(reasons: Iterable[Optional[str]]) -> Optional[str]:
    """The one reason a decision gives where several hold, the first of ``REASON_ORDER`` among
    ``reasons``, or ``None`` where none of them is a reason."""
    held = set(reasons)
    return next((reason for reason in REASON_ORDER if reason in held), None)


class Refused(ValueError):
    """The condition breaks ``law`` and has no decision. Every reading refuses it, before a
    decision is recorded."""

    def __init__(self, law: str, message: str) -> None:
        super().__init__(f"{message} ({law})")
        self.law = law


@dataclass(frozen=True)
class Scheme:
    """A concept scheme's membership and its ordering by one hierarchy relation,
    restricted to members (L9's "within the bound scheme"). The relation is the
    condition's own, ``elg:hierarchyRelation`` or ``skos:broader``: ``broader`` holds
    only the links of that relation, so every law below is stated over whichever
    relation the caller chose, and none reads a link of another."""

    members: AbstractSet[Concept]
    broader: Mapping[Concept, AbstractSet[Concept]]

    @classmethod
    def over(cls, members: AbstractSet[Concept], links: Iterable[Tuple[Concept, Concept]]) -> "Scheme":
        """The scheme whose ordering is ``links``, pairs of (narrower, broader) of the
        condition's hierarchy relation. A pair with an end outside ``members`` is dropped
        (L9's restriction to the bound scheme)."""
        above: dict = {member: set() for member in members}
        for narrower, broader in links:
            if narrower in members and broader in members:
                above[narrower].add(broader)
        return cls(members=frozenset(members), broader={m: frozenset(b) for m, b in above.items()})

    def ancestors(self, concept: Concept) -> frozenset:
        """``concept`` and everything above it, reflexive-transitive (L9).
        Safe over a cyclic ordering (visited members are never requeued),
        though L9 itself requires the bound scheme's ordering to be acyclic
        for hierarchical match to have a truth condition at all."""
        found: set = set()
        pending = [concept]
        while pending:
            current = pending.pop()
            if current not in found:
                found.add(current)
                pending.extend(self.broader.get(current, ()))
        return frozenset(found)

    def is_cyclic(self) -> bool:
        """True when some member stands above itself by the relation, which L9 gives no truth
        condition under hierarchical match."""
        return any(member in self.ancestors(broader) for member in self.members for broader in self.broader.get(member, ()))

    def has_hierarchy(self) -> bool:
        """True when at least one member has a link of the condition's hierarchy
        relation to another member (L14's own condition, negated: this is false
        exactly when L14 applies)."""
        return any(self.broader.get(member) for member in self.members)


def decide_concept_match(
    candidate: Concept,
    *,
    hierarchical: bool,
    required: AbstractSet[Concept],
    excluded: AbstractSet[Concept],
    scheme: Optional[Scheme] = None,
    unresolved: bool = False,
) -> Decision:
    """The single-candidate decision for ``elg:ExactMatch``, ``elg:SetMembership``
    or ``elg:HierarchicalMatch`` (ADR-A87's decision table), laws L9-L12 and
    L14. ``scheme`` is required when ``hierarchical`` is true, or when the
    condition declares exclusions only (no required concept) -- the two
    cases the law register's own decision table needs the bound scheme for.
    ``unresolved`` says the condition's contract has bindings and none of them
    applies at the resolution time, which differs from a condition bound to no
    contract at all.
    """
    return decide_concept_match_with_reason(
        candidate, hierarchical=hierarchical, required=required, excluded=excluded, scheme=scheme, unresolved=unresolved
    )[0]


def decide_concept_match_with_reason(
    candidate: Concept,
    *,
    hierarchical: bool,
    required: AbstractSet[Concept],
    excluded: AbstractSet[Concept],
    scheme: Optional[Scheme] = None,
    unresolved: bool = False,
) -> Tuple[Decision, Optional[str]]:
    """``decide_concept_match``'s decision, and the reason an Undetermined one gives, ``None`` for
    Permitted and Denied. Where several reasons hold the decision gives the first of
    ``REASON_ORDER``, so the tests below run in that order. A hierarchical condition bound to no
    contract at all is Undetermined with no reason, since the layer names none for it and every
    compiler refuses it.
    """

    # L9: the closure is "restricted to that scheme's members" -- a candidate
    # outside the resolved scheme entirely is Undetermined (elg:OutsideScheme
    # in the compilers), before anything else is asked of it, even an
    # otherwise-matching required or excluded concept. Found missing by
    # track B2's differential harness: the first version of this function
    # checked ancestry but never scheme membership itself.
    # L19: exclusions only with no contract has no members to admit, and L9: a cycle leaves
    # hierarchical match with no truth condition. Both are refused, never decided. An exact
    # condition never walks the relation, so a cycle does not refuse it.
    if not required and scheme is None and not unresolved:
        raise Refused("L19", "a condition with exclusions only and no scheme contract")
    if hierarchical and scheme is not None and scheme.is_cyclic():
        raise Refused("L9", "a condition under hierarchical match over a scheme with a cycle")

    # First in the order of README 5.1, since a candidate cannot be judged against a scheme that did
    # not resolve. L9 for hierarchical match, and L12 for exclusions only, where the empty scheme that
    # could have resolved leaves every candidate Undetermined, an excluded one included
    # (Resolution.thy, TR4). A condition with a required concept under exact match needs no scheme.
    if unresolved and (hierarchical or not required):
        return UNDETERMINED, NO_APPLICABLE_BINDING

    if scheme is not None and candidate not in scheme.members:
        return UNDETERMINED, OUTSIDE_SCHEME

    # L9: a hierarchical condition's closure is a relation *within the bound
    # scheme*. With no resolved scheme at all there is no closure to test a
    # candidate against -- not "this candidate fails the closure" (Denied),
    # but "there is no closure to ask", the same reason L14 leaves an
    # otherwise-undecided candidate Undetermined rather than Denied. Found by
    # the formal-methods epic's second review (B2.2): before this guard,
    # every hierarchical candidate fell through to the unmatched-required
    # branch below and was wrongly Denied.
    if hierarchical and scheme is None:
        return UNDETERMINED, None

    def matches(concept: Concept) -> bool:
        if not hierarchical:
            return candidate == concept
        return scheme is not None and concept in scheme.ancestors(candidate)

    # L10: an excluded match is Denied, whether or not it also matches a
    # required concept.
    if any(matches(concept) for concept in excluded):
        return DENIED, None

    # L14: a flat scheme (no member has a broader member within it) leaves an
    # otherwise-undecided member Undetermined, before L12's default
    # inclusion applies.
    if hierarchical and scheme is not None and not scheme.has_hierarchy():
        return (PERMITTED, None) if candidate in required else (UNDETERMINED, NO_HIERARCHY)

    # A declared required set the candidate matches none of: Denied. (ADR-A87's own
    # decision table, ``elg:AllRequired``; ``exe:NoMatchingRequiredConcept`` in the
    # compilers.) Untraced before B2.1: this branch carries no law-ID comment because
    # no single law states it in isolation; it is the complement of L12's default
    # inclusion, under the same hierarchical-vs-flat conditions L14 and L12 state.
    if required and not any(matches(concept) for concept in required):
        return DENIED, None

    # L11: under hierarchical match, standing strictly above an excluded
    # concept leaves Undetermined -- the candidate's true value may or may
    # not fall under the exclusion.
    if hierarchical and scheme is not None:
        for concept in excluded:
            if (
                concept in scheme.members
                and candidate in scheme.ancestors(concept)
                and candidate != concept
            ):
                return UNDETERMINED, ABOVE_EXCLUSION

    # L12: default inclusion -- a required match was found, or nothing is
    # required (only exclusions were declared, already checked above).
    return PERMITTED, None


def decide_condition(
    values: Sequence[Concept],
    *,
    reading: str,
    negated: bool,
    closed: bool = False,
    hierarchical: bool,
    required: AbstractSet[Concept],
    excluded: AbstractSet[Concept],
    scheme: Optional[Scheme] = None,
    unresolved: bool = False,
) -> Decision:
    """L15 (set readings) and L16 (negation), composed over L9-L12/L14's
    single-candidate decision (``decide_concept_match``). ``unresolved`` is that function's.

    ``reading`` is one of ``"SingleValue"``, ``"SomeValue"`` or ``"EveryValue"``
    (``elg:valueReading``, ADR-A103). ``closed`` is whether the binding names a
    closure in force (``elg:closedUnder``, ADR-A105, L17): only then does a set
    reading decide on the values reached being all there are. A closure never
    changes a single-value reading. A single-value reading decides only
    when there is exactly one value: no value is Undetermined
    (``elg:MissingCandidate``), and more than one is Undetermined too
    (``elg:SeveralCandidates``) -- a question with several candidates and no
    declared reading to combine them is ambiguous, not a silent pick of the
    first. Found while differentially testing against
    ``tools/mork_compilers``' SPARQL backend (track B2): this module's first
    version took ``values[0]`` regardless of length, which agreed with the
    compiler only by accident, on fixtures with exactly one candidate.
    """
    return _decide_condition(
        values, reading=reading, negated=negated, closed=closed, hierarchical=hierarchical,
        required=required, excluded=excluded, scheme=scheme, unresolved=unresolved,
    )[0]


def decide_condition_with_reason(
    values: Sequence[Concept],
    *,
    reading: str,
    negated: bool,
    closed: bool = False,
    hierarchical: bool,
    required: AbstractSet[Concept],
    excluded: AbstractSet[Concept],
    scheme: Optional[Scheme] = None,
    unresolved: bool = False,
) -> Tuple[Decision, Optional[str]]:
    """``decide_condition``'s decision, and the one reason an Undetermined one gives (README 5.1,
    ADR-A158 decision 11), ``None`` for Permitted and Denied.

    A condition that needs its scheme, under hierarchical match or with exclusions only, whose
    contract's bindings resolve to none gives ``NoApplicableBinding`` before its values are looked
    at, whatever its reading, a question with no candidate and a closed reading of no value
    included. A single-value reading of no value gives ``MissingCandidate`` and of several
    ``SeveralCandidates`` (L25), and of one value that value's reason. A set reading gives the reason
    of an Undetermined value it read, the first of ``REASON_ORDER`` where the values give several,
    else ``MissingCandidate`` where it read none, else ``NoClosureLicence`` (L15, L17). Negation
    keeps the reason (L16)."""
    decision, reason, _ = _decide_condition(
        values, reading=reading, negated=negated, closed=closed, hierarchical=hierarchical,
        required=required, excluded=excluded, scheme=scheme, unresolved=unresolved,
    )
    return decision, reason


def decide_condition_with_reliance(
    values: Sequence[Concept],
    *,
    reading: str,
    negated: bool,
    closed: bool = False,
    hierarchical: bool,
    required: AbstractSet[Concept],
    excluded: AbstractSet[Concept],
    scheme: Optional[Scheme] = None,
    unresolved: bool = False,
) -> Tuple[Decision, bool]:
    """``decide_condition``'s decision, and whether it relied on the closure (ADR-A105's
    2026-10-12 addendum, HQ6a2-Q3).

    A decision relies on the closure exactly when completeness decided it: ``SomeValue`` Denied
    or ``EveryValue`` Permitted under a closure in force, the empty case included. Reliance is
    decided before negation, so a negated condition relies on what it negates relied on. Without
    a closure those outcomes are Undetermined, and nothing relies on one. The differential
    harness checks the compilers' ``?closure`` column against this."""
    decision, _, relied = _decide_condition(
        values, reading=reading, negated=negated, closed=closed, hierarchical=hierarchical,
        required=required, excluded=excluded, scheme=scheme, unresolved=unresolved,
    )
    return decision, relied


def _set_reason(outcomes: Sequence[Tuple[Decision, Optional[str]]]) -> Optional[str]:
    """The reason a set reading left Undetermined gives (README 5.1), the reason of an Undetermined
    value it read, else ``MissingCandidate`` where it read none, else ``NoClosureLicence``."""
    reasons = [reason for decision, reason in outcomes if decision is UNDETERMINED]
    if reasons:
        return first_reason(reasons)
    return NO_CLOSURE_LICENCE if outcomes else MISSING_CANDIDATE


def _decide_condition(
    values: Sequence[Concept],
    *,
    reading: str,
    negated: bool,
    closed: bool,
    hierarchical: bool,
    required: AbstractSet[Concept],
    excluded: AbstractSet[Concept],
    scheme: Optional[Scheme],
    unresolved: bool,
) -> Tuple[Decision, Optional[str], bool]:
    """The decision, the reason an Undetermined one gives, and whether it relied on the closure."""
    if reading not in ("SingleValue", "SomeValue", "EveryValue"):
        raise ValueError(f"unknown value reading {reading!r}")

    def decide_one(candidate: Concept) -> Tuple[Decision, Optional[str]]:
        return decide_concept_match_with_reason(
            candidate, hierarchical=hierarchical, required=required, excluded=excluded, scheme=scheme, unresolved=unresolved
        )

    reason: Optional[str] = None
    relied = False
    if unresolved and (hierarchical or not required):
        # The scheme before the candidates (README 5.1). Nothing is judged against a scheme that did
        # not resolve, so no reading of the values decides, an empty closed one included.
        decision, reason = UNDETERMINED, NO_APPLICABLE_BINDING
    elif reading == "SingleValue":
        if len(values) == 1:
            decision, reason = decide_one(values[0])
        else:
            decision, reason = UNDETERMINED, (SEVERAL_CANDIDATES if values else MISSING_CANDIDATE)
    else:
        outcomes = [decide_one(v) for v in values]
        decided = [outcome for outcome, _ in outcomes]
        if reading == "SomeValue":
            decision = some_value(closed, decided)
            relied = closed and decision is DENIED
        else:
            decision = every_value(closed, decided)
            relied = closed and decision is PERMITTED
        if decision is UNDETERMINED:
            reason = _set_reason(outcomes)

    return (neg3(decision) if negated else decision), reason, relied


SUBSET, INTERSECTS, DISJOINT = "Subset", "Intersects", "Disjoint"


def _found(
    value: Concept, reference: AbstractSet[Concept], *, hierarchical: bool, scheme: Optional[Scheme]
) -> bool:
    """Whether ``value`` matches a reference value (L18): equal under exact match, and under
    hierarchical match a member of the scheme at or below a reference value that is a member,
    by the condition's hierarchy relation (L9)."""
    if not hierarchical:
        return value in reference
    return (
        scheme is not None
        and value in scheme.members
        and any(r in scheme.members and r in scheme.ancestors(value) for r in reference)
    )


def decide_member(
    value: Concept,
    reference: AbstractSet[Concept],
    *,
    hierarchical: bool,
    scheme: Optional[Scheme],
    reference_closed: bool,
) -> Decision:
    """``decide_member_with_reason``'s decision."""
    return decide_member_with_reason(
        value, reference, hierarchical=hierarchical, scheme=scheme, reference_closed=reference_closed
    )[0]


def decide_member_with_reason(
    value: Concept,
    reference: AbstractSet[Concept],
    *,
    hierarchical: bool,
    scheme: Optional[Scheme],
    reference_closed: bool,
) -> Tuple[Decision, Optional[str]]:
    """One tested value's decision (L18): Permitted when found among the reference values, Denied
    when found in none and the reference binding names a closure in force, otherwise Undetermined.
    Under hierarchical match a value outside the scheme is Undetermined, as a single candidate is
    (L9), and over a scheme in which no member has a link of the relation a value that is not found
    is Undetermined whatever the closure (L14). With it, the reason an Undetermined value gives, by
    each reason's definition, ``OutsideScheme``, ``NoHierarchy``, and ``NoClosureLicence`` where the
    value is found in no reference value and the reference values are not licensed as all there are."""
    if hierarchical and scheme is not None and value not in scheme.members:
        return UNDETERMINED, OUTSIDE_SCHEME
    if _found(value, reference, hierarchical=hierarchical, scheme=scheme):
        return PERMITTED, None
    if hierarchical and scheme is not None and not scheme.has_hierarchy():
        return UNDETERMINED, NO_HIERARCHY
    return (DENIED, None) if reference_closed else (UNDETERMINED, NO_CLOSURE_LICENCE)


def decide_set_comparison_with_reliance(
    tested: Sequence[Concept],
    reference: AbstractSet[Concept],
    *,
    comparison: str,
    hierarchical: bool,
    scheme: Optional[Scheme] = None,
    tested_closed: bool = False,
    reference_closed: bool = False,
    negated: bool = False,
    unresolved: bool = False,
) -> Tuple[Decision, FrozenSet[str]]:
    """L18: ``decide_set_comparison``'s decision, and which closures it relied on, a subset of
    ``{"tested", "reference"}``.

    The tested set's closure is relied on when completeness of the tested set decided: Subset
    Permitted, or Intersects Denied. The reference set's closure is relied on when a value was
    Denied and that decided (a Denied value needs a closed reference set and a scheme with a hierarchy): Subset Denied, or Intersects Denied with a tested value. Disjoint
    relies on what Intersects relied on (L16)."""
    decision, _, relied = _decide_set_comparison(
        tested, reference, comparison=comparison, hierarchical=hierarchical, scheme=scheme,
        tested_closed=tested_closed, reference_closed=reference_closed, negated=negated, unresolved=unresolved,
    )
    return decision, relied


def decide_set_comparison_with_reason(
    tested: Sequence[Concept],
    reference: AbstractSet[Concept],
    *,
    comparison: str,
    hierarchical: bool,
    scheme: Optional[Scheme] = None,
    tested_closed: bool = False,
    reference_closed: bool = False,
    negated: bool = False,
    unresolved: bool = False,
) -> Tuple[Decision, Optional[str]]:
    """L18, ``decide_set_comparison``'s decision, and the one reason an Undetermined one gives.
    ``NoApplicableBinding`` where no binding of the contract applies, else the reason of the reading
    of the tested values, as ``decide_condition_with_reason`` gives a set reading's."""
    decision, reason, _ = _decide_set_comparison(
        tested, reference, comparison=comparison, hierarchical=hierarchical, scheme=scheme,
        tested_closed=tested_closed, reference_closed=reference_closed, negated=negated, unresolved=unresolved,
    )
    return decision, reason


def _decide_set_comparison(
    tested: Sequence[Concept],
    reference: AbstractSet[Concept],
    *,
    comparison: str,
    hierarchical: bool,
    scheme: Optional[Scheme],
    tested_closed: bool,
    reference_closed: bool,
    negated: bool,
    unresolved: bool,
) -> Tuple[Decision, Optional[str], FrozenSet[str]]:
    """The decision, the reason an Undetermined one gives, and the closures it relied on."""
    if unresolved or (hierarchical and scheme is None):
        # L9 leaves no scheme to decide a value against. A comparison bound to no contract at all
        # gives no reason, as a hierarchical condition does.
        return UNDETERMINED, (NO_APPLICABLE_BINDING if unresolved else None), frozenset()
    if hierarchical and scheme.is_cyclic():
        raise Refused("L9", "a set comparison under hierarchical match over a scheme with a cycle")
    outcomes = [
        decide_member_with_reason(v, reference, hierarchical=hierarchical, scheme=scheme, reference_closed=reference_closed)
        for v in tested
    ]
    decided = [outcome for outcome, _ in outcomes]
    if comparison == SUBSET:
        decision = every_value(tested_closed, decided)
        relied = {"tested"} if tested_closed and decision is PERMITTED else set()
        if decision is DENIED:
            relied.add("reference")
    elif comparison in (INTERSECTS, DISJOINT):
        decision = some_value(tested_closed, decided)
        relied = {"tested"} if tested_closed and decision is DENIED else set()
        if decision is DENIED and outcomes:
            relied.add("reference")
        if comparison == DISJOINT:
            decision = neg3(decision)
    else:
        raise ValueError(f"unknown comparison {comparison!r}")
    reason = _set_reason(outcomes) if decision is UNDETERMINED else None
    return (neg3(decision) if negated else decision), reason, frozenset(relied)


def decide_set_comparison(
    tested: Sequence[Concept],
    reference: AbstractSet[Concept],
    *,
    comparison: str,
    hierarchical: bool,
    scheme: Optional[Scheme] = None,
    tested_closed: bool = False,
    reference_closed: bool = False,
    negated: bool = False,
    unresolved: bool = False,
) -> Decision:
    """L18, with L15 to L17 and L9: each tested value is decided against the reference values
    (``decide_member``), and the outcomes are read as every value under Subset, some value under
    Intersects, and some value negated under Disjoint, the tested set's closure licensing the
    reading. ``negated`` is the condition's own ``elg:negated`` (L16)."""
    return decide_set_comparison_with_reliance(
        tested,
        reference,
        comparison=comparison,
        hierarchical=hierarchical,
        scheme=scheme,
        tested_closed=tested_closed,
        reference_closed=reference_closed,
        negated=negated,
        unresolved=unresolved,
    )[0]


ALL_REQUIRED, ANY_SUFFICIENT = "AllRequired", "AnySufficient"


def decide_profile(
    outcomes: Sequence[Tuple[Decision, Optional[str]]], *, operation: str
) -> Tuple[Decision, Optional[str]]:
    """L24, an admission profile's decision, its conditions' decisions combined by strong Kleene
    conjunction under ``AllRequired`` and disjunction under ``AnySufficient``, and the one reason an
    Undetermined one gives. ``outcomes`` pairs each condition's decision with its reason, as
    ``decide_condition_with_reason`` gives them, a condition no question answers being decided over
    no value (L25).

    The layer states the order of reasons for one condition. For a profile this takes the first of
    ``REASON_ORDER`` among the reasons of its Undetermined conditions, which ADR-A158 decision 11
    implies and no law states (ECC-Q20)."""
    decided = [decision for decision, _ in outcomes]
    if operation == ALL_REQUIRED:
        decision = reduce(and3, decided, PERMITTED)
    elif operation == ANY_SUFFICIENT:
        decision = reduce(or3, decided, DENIED)
    else:
        raise ValueError(f"unknown composition operation {operation!r}")
    if decision is not UNDETERMINED:
        return decision, None
    return decision, first_reason(reason for outcome, reason in outcomes if outcome is UNDETERMINED)
