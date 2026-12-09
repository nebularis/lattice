# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""
MORK-to-SPARQL compiler for Eligibility interval conditions (ADR-A23, ADR-A24).

Generates one parameterised SPARQL ``SELECT`` per condition plan, answering
the three-valued question ADR-A24 requires — ``Permitted``, ``Denied``, or
``Undetermined`` — never a silent ``Denied`` for missing evidence. The query
is written as a ``mork:QueryTemplate``, which the MORK enhancements analysis recommends
as the first target and which ``ontology/mork/spec/Mork.ttl`` already models
(``queryText``, ``queryLanguage``, ``paramBinding``). It is not attached to a
``mork:DataMapping``: ``QueryTemplate`` is ``rdfs:subClassOf skos:Concept``
in the ontology today, with no property linking a mapping to one, so
provenance instead runs ``exe:IntervalContainmentPlan -> exe:producesArtefact
-> mork:QueryTemplate``.

Undetermined handling: a candidate missing either bound is Undetermined, not
Denied, matching ADR-A24's stated requirement that unsupported or absent
evidence must never silently read as a denial.

Every row carries ``?diagnostic``, an ``exe:Diagnostic`` individual, exactly
when its decision is Undetermined (ADR-A89 item 6).

Every condition row also carries ``?closure``, bound to the binding's ``elg:Closure`` exactly when
completeness decided the outcome: ``elg:SomeValue`` Denied or ``elg:EveryValue`` Permitted, the
empty case included, before any negation (ADR-A105 and its 2026-10-12 addendum, L15, L17). Without
a closure in force a set reading decides only what a record proves, and an outcome that needed
completeness is Undetermined with ``elg:NoClosureLicence``. A profile row carries ``?closures``,
the space-separated union of its conditions' closures, unbound when none relied on one. The
evaluator copies them into the decision record's ``elg:closureReliedOn`` and stamps the recording
time, the cut. This backend mints no decision records.

Concept plans (ADR-A89) follow the ADR-A87 decision table: a question with no
``elg:candidateConcept``, or more than one, is Undetermined. An excluded
candidate is Denied (L10), a required one Permitted, and any other Denied.
Where the plan resolved a scheme, a candidate outside it is Undetermined, and
hierarchical match walks the plan's hierarchy relation at query time (the
"QueryTime" form of ADR-A89 item 3), ``elg:hierarchyRelation`` or ``skos:broader``
when the condition names none (L9). A property path cannot check that the concepts it
passes belong to the scheme, so the walk runs inside the member links graph of the scheme
version (Vocabulary's law V7, ``vocabulary.member_links``), which holds only the links whose
two ends are members and is written when the version is published. :func:`_walk` is the one
place the path is spelled. Over a
scheme in which no member has a link of the relation to another member (L14,
ADR-A100), no walk happens: the named concepts decide by equality and every other
member is Undetermined with ``elg:NoHierarchy``. A plan whose contract's bindings
apply at no instant (``plan.unresolved``) answers Undetermined for every row, with
``elg:NoApplicableBinding``, and runs no walk.

Set comparisons (L18) decide each value the tested binding reaches from a subject by whether the
reference binding's path, started from the same bound subject (STD-033), reaches a match: the
value itself under exact match, and under hierarchical match a reference value that is a member of the
resolved scheme and stands above it by the constant relation, also a member. The per-value row is
``Permitted`` when found, ``Denied`` when not found and the reference binding names a closure in force,
and otherwise ``Undetermined`` with ``elg:NoClosureLicence``, whose definition (an outcome that needs the
records to be complete, with no closure licensing it) is the reason. ``?decision`` is bound on every row, a
subject with no tested value having one row of ``Undetermined`` with ``elg:MissingCandidate``. The rows are
read by ``_read_set`` with ``elg:EveryValue`` for Subset and ``elg:SomeValue`` for Intersects and Disjoint,
under the tested binding's closure, and Disjoint then goes through ``_negate``. A comparison's ``?closure``
is the tested binding's closure, bound when completeness of the tested set decided, and its
``?referenceClosure`` the reference binding's, bound when a Denied value decided. Both stay IRIs. Under
hierarchical match (L18) a tested value outside the scheme is ``Undetermined`` with ``elg:OutsideScheme``, and
over a scheme in which no member has a link of the relation a value that is not equal to a reference value is
``Undetermined`` with ``elg:NoHierarchy`` whatever the closure (L14). A plan whose contract's bindings apply at
no instant answers Undetermined for every subject, with ``elg:NoApplicableBinding``.

**Cost of a set comparison (STD-020).** One tested-path walk per subject, then one existence test into the
reference path per tested value, each started from the bound subject, so the work is the sum over subjects of
tested values times one lookup. Hierarchical match adds a constant-property-path test between two bound ends
inside that lookup. The two closures and the strong Kleene read add no join. Measured on no engine yet.

**Cost (STD-020).** The relation is a constant IRI of the plan, so each walk is a
property path over one predicate, never a variable predicate, inside one named graph
that holds one triple for each link among members. Per decided candidate (one question,
one bound subject, or one value under a set reading) the query runs at most three
path tests: ``<r>+`` upwards from the candidate to a required concept, the same to
an excluded concept, and ``<r>+`` from an excluded concept down to the candidate,
each bounded by the candidate's ancestors or descendants among members. The text holds
each condition concept and no list that grows with the data. The shape is the one
the module's other concept queries have, one grouped sub-select per condition and
no join between conditions. Measured for a decision over every member of a scheme of
9,000 on rdflib 7.6.0 and pyoxigraph 0.5.13 by ``spikes/eligibility-walk-forms/links_beside_walk.py``,
and on Jena ARQ 5.1.0 and dotNetRDF 3.5.2 by ``member_links.py`` beside it (TSD-148).
"""

from __future__ import annotations

from typing import Sequence, Union

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF

from .common import mint
from .eligibility_ir import (
    PERMITTED,
    UNDETERMINED,
    ConceptPlan,
    EvidencePath,
    IntervalPlan,
    IRCompileError,
    ProfilePlan,
    RequiredInterval,
    SetComparisonPlan,
    closures_of,
)
from vocabulary.member_links import links_graph

from .namespaces import ELG, EXE, MORK, QNT

PREFIXES = (
    "PREFIX elg: <https://www.nebularis.org/neuro-semantic/lattice/eligibility#>\n"
    "PREFIX qnt: <https://www.nebularis.org/neuro-semantic/lattice/quantification#>\n"
    "PREFIX skos: <http://www.w3.org/2004/02/skos/core#>\n"
    "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n"
)


def _interval_clause(interval: RequiredInterval) -> str:
    clauses = []
    if interval.lower is not None:
        op = ">=" if interval.lower_closed else ">"
        clauses.append(f"?candLower {op} {interval.lower!r}")
    if interval.upper is not None:
        op = "<=" if interval.upper_closed else "<"
        clauses.append(f"?candUpper {op} {interval.upper!r}")
    if interval.unit is not None:
        clauses.append(f"BOUND(?candUnit) && ?candUnit = <{interval.unit}>")
    return "(" + " && ".join(clauses) + ")" if clauses else "true"


def containment_expression(plan: IntervalPlan) -> str:
    """A SPARQL boolean expression: the candidate is contained by *some* required interval."""
    return " || ".join(_interval_clause(interval) for interval in plan.required)


def applicable(plan: IntervalPlan) -> str:
    """A SPARQL boolean expression: some required interval is stated in the
    candidate's unit (ADR-A95). Always true when an interval states no unit."""
    units = sorted({i.unit for i in plan.required}, key=lambda u: str(u or ""))
    if None in units:
        return "true"
    return f"(BOUND(?candUnit) && ?candUnit IN ({_in_list(units)}))"


def render_query(plan: IntervalPlan) -> str:
    """The SPARQL query text for one condition plan."""
    return PREFIXES + interval_select(plan)


def evidence_path(evidence: EvidencePath) -> str:
    """The binding's steps as a SPARQL property path."""
    return "/".join(f"^<{prop}>" if inverse else f"<{prop}>" for prop, inverse in evidence.steps)


def _subjects(evidence: EvidencePath, key: str) -> str:
    """Instances of the subject class, including subclass instances, matching
    how a SHACL ``sh:targetClass`` selects them."""
    return f"{key} a/rdfs:subClassOf* <{evidence.subject_class}> ."


def interval_select(plan: IntervalPlan, carry: str = "", key: str = "?question") -> str:
    """The SELECT block, without prefixes, projecting ``key`` ?decision ?diagnostic.
    ``key`` is the question, or the subject when the condition is bound.
    ``carry`` is prepended to every projection (see ``profile_select``).
    A set reading and negation are applied around the per-candidate decision (L15, L16)."""
    return _finish(plan, carry, key, lambda per_value: _interval_core(plan, carry, key, per_value))


def _interval_core(plan: IntervalPlan, carry: str, key: str, per_value: bool) -> str:
    if plan.evidence is not None:
        return _bound_interval_select(plan, carry, key, per_value)
    return (
        f"SELECT {carry}{key} ?decision ?diagnostic ?closure WHERE {{\n"
        f"  {key} elg:forCondition <{plan.condition}> .\n"
        "  OPTIONAL {\n"
        f"    {key} elg:candidateRangeSet ?candidateRangeSet .\n"
        "    ?candidateRangeSet qnt:hasRange ?candidateRange .\n"
        "    ?candidateRange qnt:lowerBound/qnt:boundValue/qnt:numericValue ?candLower .\n"
        "    ?candidateRange qnt:upperBound/qnt:boundValue/qnt:numericValue ?candUpper .\n"
        "    OPTIONAL { ?candidateRange qnt:lowerBound/qnt:boundValue/qnt:inUnit ?candUnit }\n"
        "  }\n"
        "  BIND(\n"
        "    IF(!BOUND(?candLower) || !BOUND(?candUpper), \"Undetermined\",\n"
        f"       IF(!{applicable(plan)}, \"Undetermined\", IF({containment_expression(plan)}, \"Permitted\", \"Denied\"))\n"
        "    ) AS ?decision\n"
        "  )\n"
        f"  BIND(IF(!BOUND(?candLower) || !BOUND(?candUpper), <{ELG.MissingCandidate}>, "
        f"IF(!{applicable(plan)}, <{QNT.NoBoundInUnit}>, ?none)) AS ?diagnostic)\n"
        "}\n"
    )


def literal_readable(plan: IntervalPlan) -> bool:
    """Whether a literal at the end of the path is read on the condition's space."""
    return plan.evidence is not None and plan.evidence.space == plan.value_space


def _bound_interval_select(plan: IntervalPlan, carry: str, key: str, per_value: bool = False) -> str:
    """A bound interval condition reads one value per subject: a qnt:Quantity on
    the condition's space, or a literal where the binding reads on that space.
    Any other value leaves the subject Undetermined (elg:ValueSpaceMismatch)."""
    literal = "isLiteral(?reading)" if literal_readable(plan) else "false"
    value = " ?value" if per_value else ""
    return (
        f"SELECT {carry}{key} ?decision ?diagnostic ?closure WHERE {{\n"
        "  {\n"
        f"    SELECT {carry}{key}{value} (COUNT(DISTINCT ?value) AS ?candidates) (SAMPLE(?value) AS ?reading)"
        " (SAMPLE(?number) AS ?quantity) (SAMPLE(?unitOfValue) AS ?candUnit) WHERE {\n"
        f"      {_subjects(plan.evidence, key)}\n"
        f"      OPTIONAL {{ {key} {evidence_path(plan.evidence)} ?value .\n"
        f"        OPTIONAL {{ ?value qnt:numericValue ?number ; qnt:onSpace <{plan.value_space}> }}\n"
        "        OPTIONAL { ?value qnt:inUnit ?unitOfValue } }\n"
        "    }\n"
        f"    GROUP BY {carry}{key}{value}\n"
        "  }\n"
        f"  BIND(IF({literal}, ?reading, ?quantity) AS ?candLower)\n"
        "  BIND(?candLower AS ?candUpper)\n"
        f'  BIND(IF(?candidates != 1 || !BOUND(?candLower), "Undetermined", '
        f'IF(!{applicable(plan)}, "Undetermined", IF({containment_expression(plan)}, "Permitted", "Denied"))) AS ?decision)\n'
        f"  BIND(IF(?candidates = 0, <{ELG.MissingCandidate}>, IF(?candidates > 1, <{ELG.SeveralCandidates}>, "
        f"IF(!BOUND(?candLower), <{ELG.ValueSpaceMismatch}>, IF(!{applicable(plan)}, <{QNT.NoBoundInUnit}>, ?none)))) AS ?diagnostic)\n"
        "}\n"
    )


def _in_list(concepts: Sequence[URIRef]) -> str:
    return ", ".join(f"<{concept}>" for concept in concepts)


def _flat_decision(plan: ConceptPlan) -> str:
    admitted = f"?candidate IN ({_in_list(plan.required)})" if plan.required else "true"
    decision = f'IF({admitted}, "Permitted", "Denied")'
    if plan.excluded:
        decision = f'IF(?candidate IN ({_in_list(plan.excluded)}), "Denied", {decision})'
    return decision


def _walk(plan: ConceptPlan, start: str, end: str, tested: str, concepts: Sequence[URIRef], also: str = "") -> str:
    """The one spelling of a walk among the scheme's members, and no other is written (TSD-148). The
    path runs inside the member links graph, takes one step or more, and ends at a variable tested
    by ``IN``. ``<r>*`` to a constant is wrong on Oxigraph for a concept with no link among members,
    which is in no triple of the graph (TSD-08), and ``<r>/<r>*`` takes 13 times as long on Jena.
    Each pattern inside the ``EXISTS`` is written in full, with no ``;`` (TSD-147), and the filter
    stands outside the ``GRAPH`` block (TSD-150)."""
    links = links_graph(plan.scheme.scheme)
    return (
        f"EXISTS {{ GRAPH <{links}> {{ {start} <{plan.relation}>+ {end} }} "
        f"FILTER ({tested} IN ({_in_list(concepts)}){also}) }}"
    )


def _hierarchical_decision(plan: ConceptPlan) -> str:
    def below(concepts: Sequence[URIRef]) -> str:
        """At or below one of ``concepts``. The concept itself is an equality, since the path takes a step."""
        return f"(?candidate IN ({_in_list(concepts)}) || {_walk(plan, '?candidate', '?target', '?target', concepts)})"

    admitted = below(plan.required) if plan.required else "true"
    if not plan.excluded:
        return f'IF({admitted}, "Permitted", "Denied")'
    above = _walk(plan, "?target", "?candidate", "?target", plan.excluded, " && ?target != ?candidate")
    return (
        f'IF({below(plan.excluded)}, "Denied", '
        f'IF({admitted}, IF({above}, "Undetermined", "Permitted"), "Denied"))'
    )


def _expanded_decision(plan: ConceptPlan) -> str:
    """The hierarchical decision with no walk, from the plan's expansion, which the IR computed among the
    scheme's members. It is for a reading that cannot name a graph, a SHACL-SPARQL constraint, which
    reads one data graph, and its text grows with the scheme's members."""
    decision = '"Denied"'
    for outcome in (UNDETERMINED, PERMITTED):
        concepts = [concept for concept, decided in plan.expansion if decided == outcome]
        if concepts:
            decision = f'IF(?candidate IN ({_in_list(concepts)}), "{outcome}", {decision})'
    return decision


def _no_hierarchy_decision(plan: ConceptPlan) -> str:
    """L14: over a scheme with no hierarchy, only the named concepts decide."""
    decision = f'IF(?candidate IN ({_in_list(plan.required)}), "Permitted", "Undetermined")' if plan.required else '"Undetermined"'
    if plan.excluded:
        decision = f'IF(?candidate IN ({_in_list(plan.excluded)}), "Denied", {decision})'
    return decision


def render_concept_query(plan: ConceptPlan) -> str:
    """The SPARQL query text for one concept plan."""
    return PREFIXES + concept_select(plan)


def concept_select(plan: ConceptPlan, carry: str = "", key: str = "?question", expanded: bool = False) -> str:
    """The SELECT block, without prefixes, projecting ``key`` ?decision ?diagnostic.
    ``key`` is the question, or the subject when the condition is bound.
    ``carry`` is prepended to every projection and grouping (see ``profile_select``).
    A set reading and negation are applied around the per-candidate decision (L15, L16).
    ``expanded`` decides a hierarchical condition from the plan's expansion in place of the walk
    inside the member links graph, for a SHACL-SPARQL constraint, which cannot name a graph."""
    return _finish(plan, carry, key, lambda per_value: _concept_core(plan, carry, key, per_value, expanded))


def _concept_core(plan: ConceptPlan, carry: str, key: str, per_value: bool, expanded: bool = False) -> str:
    """The per-candidate decision. With ``per_value``, one row per value the
    binding's path reaches, each decided as a single candidate (L15)."""
    if plan.hierarchical and plan.scheme is None and not plan.unresolved:
        raise IRCompileError(f"{plan.condition} matches hierarchically with no resolved scheme (L9)")
    if plan.unresolved:
        decision, diagnostic = '"Undetermined"', f"<{ELG.NoApplicableBinding}>"
    else:
        if plan.no_hierarchy:
            decision = _no_hierarchy_decision(plan)
        else:
            hierarchical = _expanded_decision if expanded else _hierarchical_decision
            decision = hierarchical(plan) if plan.hierarchical else _flat_decision(plan)
        reason = ELG.NoHierarchy if plan.no_hierarchy else ELG.AboveExclusion
        determined = f'IF(?decision = "Undetermined", <{reason}>, ?none)'
        if plan.scheme is not None:
            membership = f"EXISTS {{ ?candidate skos:inScheme <{plan.scheme.scheme}> }}"
            decision = f'IF({membership}, {decision}, "Undetermined")'
            determined = f"IF({membership}, {determined}, <{ELG.OutsideScheme}>)"
        diagnostic = (
            f"IF(?candidates = 0, <{ELG.MissingCandidate}>, "
            f"IF(?candidates > 1, <{ELG.SeveralCandidates}>, {determined}))"
        )
    if plan.evidence is None:
        source = (
            f"      {key} elg:forCondition <{plan.condition}> .\n"
            f"      OPTIONAL {{ {key} elg:candidateConcept ?offered }}\n"
        )
    else:
        source = (
            f"      {_subjects(plan.evidence, key)}\n"
            f"      OPTIONAL {{ {key} {evidence_path(plan.evidence)} ?offered }}\n"
        )
    value = " ?offered" if per_value else ""
    return (
        f"SELECT {carry}{key} ?decision ?diagnostic ?closure WHERE {{\n"
        "  {\n"
        f"    SELECT {carry}{key}{value} (COUNT(DISTINCT ?offered) AS ?candidates) (SAMPLE(?offered) AS ?candidate) WHERE {{\n"
        f"{source}"
        "    }\n"
        f"    GROUP BY {carry}{key}{value}\n"
        "  }\n"
        f'  BIND(IF(?candidates != 1, "Undetermined", {decision}) AS ?decision)\n'
        f"  BIND({diagnostic} AS ?diagnostic)\n"
        "}\n"
    )


def _finish(plan: Union[IntervalPlan, ConceptPlan], carry: str, key: str, core) -> str:
    """Apply the binding's set reading (L15), then negation (L16), to ``core``,
    a function of ``per_value`` returning the per-candidate SELECT."""
    reading = plan.evidence.reading if plan.evidence is not None else ELG.SingleValue
    select = core(reading != ELG.SingleValue)
    if reading != ELG.SingleValue:
        select = _read_set(reading, plan.evidence.closure, carry, key, select)
    if plan.negated:
        select = _negate(carry, key, select)
    return select


def _read_set(
    reading: URIRef, closure, carry: str, key: str, per_value: str, reference_closure=None, comparison: bool = False
) -> str:
    """Strong Kleene over the per-value decisions of one subject (L15), deciding on completeness
    only under ``closure`` (L17). A subject with no value has one per-value row, Undetermined with
    elg:MissingCandidate, which counts as no value, not as an undetermined one. Under a closure,
    some value is Denied when no value is Permitted or undetermined, and every value Permitted when
    none is Denied or undetermined, so the empty case decides. Without one those outcomes are
    Undetermined, reporting an undetermined value's diagnostic, else elg:MissingCandidate for no
    value, else elg:NoClosureLicence. ``?closure`` names the closure when it decided.

    A set comparison passes ``comparison`` and the reference binding's closure too (L18). ``?closure`` is
    still the tested binding's closure, an IRI bound when completeness of the tested set decided, and
    ``?referenceClosure`` the reference binding's, an IRI bound when a Denied value decided, which only a
    closed reference set gives."""
    closed = "true" if closure is not None else "false"
    undetermined = "(?undetermined - ?missing)"
    if reading == ELG.SomeValue:
        decide = f'IF(?permitted > 0, "Permitted", IF({closed} && {undetermined} = 0, "Denied", "Undetermined"))'
        relied = '?decision = "Denied"'
        by_value = '?decision = "Denied" && ?denied > 0'
    else:
        decide = f'IF(?denied > 0, "Denied", IF({closed} && {undetermined} = 0, "Permitted", "Undetermined"))'
        relied = '?decision = "Permitted"'
        by_value = '?decision = "Denied"'
    if closure is not None:
        reliance = f"  BIND(IF({relied}, <{closure}>, ?none) AS ?closure)\n"
    else:
        reliance = ""
    if comparison and reference_closure is not None:
        reliance += f"  BIND(IF({by_value}, <{reference_closure}>, ?none) AS ?referenceClosure)\n"
    columns = " ?closure ?referenceClosure" if comparison else " ?closure"

    def count(outcome: str) -> str:
        return f'(SUM(IF(?decision = "{outcome}", 1, 0)) AS ?{outcome.lower()})'

    missing = (
        f'(SUM(IF(?decision = "Undetermined" && COALESCE(STR(?diagnostic), "") = "{ELG.MissingCandidate}", 1, 0))'
        " AS ?missing)"
    )
    return (
        f"SELECT {carry}{key} ?decision ?diagnostic{columns} WHERE {{\n"
        "  {\n"
        f"    SELECT {carry}{key} {count('Permitted')} {count('Denied')} {count('Undetermined')} {missing}\n"
        '      (MAX(IF(?decision = "Undetermined", COALESCE(STR(?diagnostic), ""), "")) AS ?reason) WHERE {\n'
        "      {\n" + per_value + "      }\n"
        "    }\n"
        f"    GROUP BY {carry}{key}\n"
        "  }\n"
        f"  BIND({decide} AS ?decision)\n"
        f'  BIND(IF(?decision = "Undetermined", IF(?reason = "", <{ELG.NoClosureLicence}>, IRI(?reason)), ?none) AS ?diagnostic)\n'
        f"{reliance}"
        "}\n"
    )


def _negate(carry: str, key: str, select: str, comparison: bool = False) -> str:
    """Swap Permitted and Denied, keeping Undetermined and its diagnostic (L16). A set comparison's
    ``?referenceClosure`` is kept too."""
    columns = " ?closure ?referenceClosure" if comparison else " ?closure"
    return (
        f"SELECT {carry}{key} ?decision ?diagnostic{columns} WHERE {{\n"
        "  {\n"
        f"    SELECT {carry}{key} (?decision AS ?raw) ?diagnostic{columns} WHERE {{\n"
        "      {\n" + select + "      }\n"
        "    }\n"
        "  }\n"
        '  BIND(IF(?raw = "Permitted", "Denied", IF(?raw = "Denied", "Permitted", ?raw)) AS ?decision)\n'
        "}\n"
    )


def _match(plan: SetComparisonPlan) -> str:
    """The existence test for one tested value, ``?offered``, among the reference values (L18). The
    reference path starts from the bound subject (STD-033)."""
    path = evidence_path(plan.reference)
    if not plan.hierarchical:
        return f"EXISTS {{ {{key}} {path} ?offered }}"
    scheme = plan.scheme.scheme
    return (
        f"EXISTS {{ {{key}} {path} ?reference . ?offered <{plan.relation}>* ?reference . "
        f"?offered skos:inScheme <{scheme}> . ?reference skos:inScheme <{scheme}> }}"
    )


def _comparison_core(plan: SetComparisonPlan, carry: str, key: str) -> str:
    """One row per value the tested path reaches from each subject, decided against the reference
    values (L18), and one Undetermined row with ``elg:MissingCandidate`` for a subject that reaches none."""
    reference_closed = plan.reference.closure is not None
    found = _match(plan).replace("{key}", key)
    closed = "true" if reference_closed else "false"
    if plan.hierarchical and plan.no_hierarchy:
        # L14: no member has a link of the relation, so only an equal value is found and any other member is undetermined
        not_found, why = '"Undetermined"', f"<{ELG.NoHierarchy}>"
    else:
        not_found, why = f'IF({closed}, "Denied", "Undetermined")', f"IF({closed}, ?none, <{ELG.NoClosureLicence}>)"
    placed = ""
    decision = f'IF(?found, "Permitted", {not_found})'
    diagnostic = f"IF(?found, ?none, {why})"
    if plan.hierarchical:
        # a tested value outside the scheme cannot be placed, as a single candidate cannot (L9)
        placed = f"  BIND(IF(?candidates = 0, true, EXISTS {{ ?offered skos:inScheme <{plan.scheme.scheme}> }}) AS ?placed)\n"
        decision = f'IF(?placed, {decision}, "Undetermined")'
        diagnostic = f"IF(?placed, {diagnostic}, <{ELG.OutsideScheme}>)"
    return (
        f"SELECT {carry}{key} ?decision ?diagnostic ?closure WHERE {{\n"
        "  {\n"
        f"    SELECT {carry}{key} ?offered (COUNT(DISTINCT ?offered) AS ?candidates) WHERE {{\n"
        f"      {_subjects(plan.tested, key)}\n"
        f"      OPTIONAL {{ {key} {evidence_path(plan.tested)} ?offered }}\n"
        "    }\n"
        f"    GROUP BY {carry}{key} ?offered\n"
        "  }\n"
        f"{placed}"
        f"  BIND(IF(?candidates = 0, false, {found}) AS ?found)\n"
        f'  BIND(IF(?candidates = 0, "Undetermined", {decision}) AS ?decision)\n'
        f"  BIND(IF(?candidates = 0, <{ELG.MissingCandidate}>, {diagnostic}) AS ?diagnostic)\n"
        "}\n"
    )


def set_comparison_select(plan: SetComparisonPlan, carry: str = "", key: str = "?question") -> str:
    """The SELECT block, without prefixes, projecting ``key`` ?decision ?diagnostic ?closure
    ?referenceClosure for a set comparison (L18). Subset reads the per-value decisions as every value, Intersects as some
    value and Disjoint as some value negated (L16), under the tested binding's closure. The
    condition's own ``elg:negated`` is applied last."""
    if plan.unresolved:
        select = (
            f"SELECT {carry}{key} ?decision ?diagnostic ?closure ?referenceClosure WHERE {{\n"
            f"  {_subjects(plan.tested, key)}\n"
            '  BIND("Undetermined" AS ?decision)\n'
            f"  BIND(<{ELG.NoApplicableBinding}> AS ?diagnostic)\n"
            "}\n"
        )
    else:
        reading = ELG.EveryValue if plan.comparison == ELG.Subset else ELG.SomeValue
        select = _read_set(
            reading, plan.tested.closure, carry, key, _comparison_core(plan, carry, key), plan.reference.closure, comparison=True
        )
    if plan.comparison == ELG.Disjoint:
        select = _negate(carry, key, select, comparison=True)
    if plan.negated:
        select = _negate(carry, key, select, comparison=True)
    return select


def condition_select(
    plan: Union[IntervalPlan, ConceptPlan, SetComparisonPlan], carry: str = "", key: str = "?question", expanded: bool = False
) -> str:
    if isinstance(plan, SetComparisonPlan):
        return set_comparison_select(plan, carry, key)
    if isinstance(plan, ConceptPlan):
        return concept_select(plan, carry, key, expanded)
    return interval_select(plan, carry, key)


def _aggregate(plan: ProfilePlan) -> str:
    if plan.aggregation == ELG.AllRequired:
        return 'IF(?denied > 0, "Denied", IF(?undetermined > 0 || ?missing > 0, "Undetermined", "Permitted"))'
    return 'IF(?permitted > 0, "Permitted", IF(?undetermined > 0 || ?missing > 0, "Undetermined", "Denied"))'


def profile_select(plan: ProfilePlan, record: str = "?record", expanded: bool = False) -> str:
    """The SELECT block, without prefixes, projecting the record, ?decision,
    ?diagnostic (ADR-A89 item 5) and ?closures, the union of the closures its conditions relied on
    (ADR-A105's 2026-10-12 addendum). A record is an ``elg:EligibilityDecision`` of
    the profile, or each bound subject when the profile's conditions are bound
    (ADR-A91). A condition with no answer for the record counts as Undetermined.

    ``record`` names the record variable. A SHACL-SPARQL constraint passes
    ``$this``, which SHACL then requires every nested SELECT to project, so it
    is carried through each condition block as well.

    ``?closures`` is built from one ``SUM`` flag per distinct closure the conditions name, in IRI
    order, and not from a ``GROUP_CONCAT`` over the rows' ``?closure``. A record's rows leave
    ``?closure`` unbound for each condition that did not rely on a closure, and an aggregate over an
    expression that errors on any row of its group is an error under SPARQL 1.1 §18.5.1, for
    ``GROUP_CONCAT``, ``SUM`` and ``AVG`` (``MIN`` is unbound, and ``MAX`` is open, TSD-43). Oxigraph follows that and
    returns no value for the group, and rdflib skips the row, so the two engines disagreed (TSD-41). A condition that
    relied on no closure contributes nothing to a closure's flag, so each flag gives the unbound value the neutral
    element of ``SUM`` (STD-279, the second meaning).

    Cost (STD-020). The outer group holds one row per condition for each record, so ``c`` rows. It
    gains ``k`` accumulators, ``k`` being the number of distinct closures the conditions name, at
    most ``c`` and in practice 0 or 1, and no join, sub-select or ``UNION`` branch, so the nested
    condition blocks, which dominate the query, are unchanged. That is ``c * k`` additions per
    record on either engine, and the string is built once per record from ``k`` terms. Not measured
    against the old form on a large graph, so any speed claim is a hypothesis (STD-176, TSD-41)."""
    if plan.subject_class is not None:
        key, carry = record, ""
        records = f"{record} a/rdfs:subClassOf* <{plan.subject_class}> ."
        link = guard = ""
    else:
        key, carry = "?question", ("$this " if record == "$this" else "")
        records = f"{record} elg:forProfile <{plan.profile}> ."
        link = f"        {record} elg:hasQuestion ?question .\n"
        # rdflib evaluates a grouped subquery under the outer binding of ?question,
        # which yields an empty row from other conditions' branches.
        guard = "        ?question elg:forCondition ?condition .\n"
    branches = "\n        UNION\n".join(
        "        {\n        {\n" + condition_select(condition, carry, key, expanded)
        + f"        }}\n        BIND(<{condition.condition}> AS ?condition)\n        }}"
        for condition in plan.conditions
    )

    def count(outcome: str) -> str:
        return f'(SUM(IF(COALESCE(?outcome, "") = "{outcome}", 1, 0)) AS ?{outcome.lower()})'

    closures = sorted({str(closure) for c in plan.conditions for closure in closures_of(c)})
    # a set comparison binds ?closure to its tested closure and ?referenceClosure to its reference closure, so a flag tests both
    flags = " ".join(
        f'(SUM(IF(COALESCE(STR(?relied), "") = "{closure}" || COALESCE(STR(?reliedReference), "") = "{closure}", 1, 0))'
        f" AS ?relied{i})"
        for i, closure in enumerate(closures)
    )
    names = ", ".join(f'IF(?relied{i} > 0, " {closure}", "")' for i, closure in enumerate(closures))
    listed = f"SUBSTR(CONCAT({names}), 2)" if closures else '""'

    return (
        f"SELECT {record} ?decision ?diagnostic ?closures WHERE {{\n"
        "  {\n"
        f"    SELECT {record} {count('Permitted')} {count('Denied')} {count('Undetermined')}\n"
        "      (COUNT(DISTINCT ?condition) AS ?answered) (MAX(COALESCE(STR(?reason), '')) AS ?conditionDiagnostic)\n"
        f"      {flags} WHERE {{\n"
        f"      {records}\n"
        "      OPTIONAL {\n"
        f"{link}"
        f"{branches}\n"
        f"{guard}"
        "        FILTER (BOUND(?decision))\n"
        "        BIND(?decision AS ?outcome)\n"
        "        BIND(?diagnostic AS ?reason)\n"
        "        BIND(?closure AS ?relied)\n"
        "        BIND(?referenceClosure AS ?reliedReference)\n"
        "      }\n"
        "    }\n"
        f"    GROUP BY {record}\n"
        "  }\n"
        f"  BIND({len(plan.conditions)} - ?answered AS ?missing)\n"
        f"  BIND({_aggregate(plan)} AS ?decision)\n"
        f'  BIND(IF(?decision != "Undetermined", ?none, IF(?missing > 0, <{ELG.MissingCandidate}>, IRI(?conditionDiagnostic))) AS ?diagnostic)\n'
        f"  BIND({listed} AS ?closureList)\n"
        '  BIND(IF(?closureList = "", ?none, ?closureList) AS ?closures)\n'
        "}\n"
    )


def render_profile_query(plan: ProfilePlan) -> str:
    """The SPARQL query text for one profile plan."""
    return PREFIXES + profile_select(plan)


def _compile_profile_template(plan: ProfilePlan) -> Graph:
    graph = Graph()
    for prefix, namespace in (("mork", MORK), ("exe", EXE), ("elg", ELG)):
        graph.bind(prefix, namespace)
    plan_node = mint(plan.profile, "execplan")
    template = mint(plan.profile, "sparql")
    graph.add((plan_node, RDF.type, EXE.ProfilePlan))
    graph.add((plan_node, EXE.implementsProfile, plan.profile))
    graph.add((plan_node, EXE.usesCompositionOperation, plan.aggregation))
    graph.add((plan_node, EXE.derivedFromEligibilityNode, plan.profile))
    graph.add((plan_node, EXE.producesArtefact, template))
    for condition in plan.conditions:
        graph.add((plan_node, EXE.hasConditionPlan, mint(condition.condition, "execplan")))
    graph.add((template, RDF.type, MORK.QueryTemplate))
    graph.add((template, RDF.type, EXE.SparqlArtefact))
    graph.add((template, MORK.queryLanguage, Literal("SPARQL")))
    graph.add((template, MORK.queryText, Literal(render_profile_query(plan))))
    return graph


def compile_query_template(plan: Union[IntervalPlan, ConceptPlan, SetComparisonPlan, ProfilePlan]) -> Graph:
    """Emit the ``mork:QueryTemplate`` and its executable-plan provenance."""
    if isinstance(plan, ProfilePlan):
        return _compile_profile_template(plan)
    graph = Graph()
    for prefix, namespace in (("mork", MORK), ("exe", EXE), ("elg", ELG), ("qnt", QNT)):
        graph.bind(prefix, namespace)

    plan_node = mint(plan.condition, "execplan")
    template = mint(plan.condition, "sparql")

    graph.add((plan_node, EXE.implementsCondition, plan.condition))
    graph.add((plan_node, EXE.producesArtefact, template))
    graph.add((plan_node, EXE.derivedFromEligibilityNode, plan.condition))
    if isinstance(plan, SetComparisonPlan):
        graph.add((plan_node, RDF.type, EXE.SetComparisonPlan))
        provenance, text = EXE.derivedFromVocabularyNode, PREFIXES + set_comparison_select(plan)
    elif isinstance(plan, ConceptPlan):
        graph.add((plan_node, RDF.type, EXE.ConceptMatchPlan))
        provenance, text = EXE.derivedFromVocabularyNode, render_concept_query(plan)
    else:
        graph.add((plan_node, RDF.type, EXE.IntervalContainmentPlan))
        provenance, text = EXE.derivedFromQuantificationNode, render_query(plan)
    for node in plan.source_nodes:
        if node != plan.condition:
            graph.add((plan_node, provenance, node))

    graph.add((template, RDF.type, MORK.QueryTemplate))
    graph.add((template, RDF.type, EXE.SparqlArtefact))
    graph.add((template, MORK.queryLanguage, Literal("SPARQL")))
    graph.add((template, MORK.queryText, Literal(text)))
    return graph
