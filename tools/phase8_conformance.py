# SPDX-License-Identifier: MPL-2.0

"""Phase 8 shared conformance and validation gate."""

from __future__ import annotations

from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, SKOS

from mork_compilers.common import mint
from mork_compilers.eligibility_ir import IRCompileError, ResolutionContext, compile_condition, compile_profile
from mork_compilers.engines import run_query
from mork_compilers.namespaces import ELG, FND, QNT, SH, VOC
from mork_compilers.shacl_backend import compile_shapes
from mork_compilers.sparql_backend import render_profile_query
from reference_eligibility import denotation
from reference_eligibility.kernel import UNDETERMINED
from surface.parity import run_shared_surface_parity
from vocabulary import NoApplicableBindingError, resolve

from tools.conftest import _sparql_translated_once

ECC = Namespace("https://www.nebularis.org/neuro-semantic/lattice/test/conformance#")

ROOT = Path(__file__).resolve().parents[1]
LAWS = ROOT / "ontology/eligibility/vocab/eligibility-vocab.ttl"
# Semantic laws whose cases a planned slice writes. The coverage check fails once one has a case,
# so this list only shrinks.
AWAITING_CASES = {ELG.L15: "ECC-3c"}
CONDITION = URIRef(
    "https://example.org/lattice/eligibility/minimum-credit-condition"
)


def require_conforms(data: Graph, shapes: Graph, label: str) -> None:
    conforms, _, report = validate(
        data_graph=data,
        shacl_graph=shapes,
        advanced=True,
        inference="none",
    )
    if not conforms:
        raise RuntimeError(f"{label} failed SHACL validation:\n{report}")


def _sparql_rows(case: Graph, plan) -> list:
    """The compiled query's rows on rdflib. A case carries its schemes, and ``run_query`` publishes each
    scheme version the query reads, writing its member links graph, before the query runs."""
    return run_query(case, render_profile_query(plan), engine="rdflib")


def _sparql_decisions(case: Graph, plan) -> dict:
    return {row.record: ELG[str(row.decision)] for row in _sparql_rows(case, plan)}


def _shacl_decisions(case: Graph, plan) -> dict:
    """Read the profile shapes' report: Undetermined or Denied when reported, else Permitted. pySHACL
    runs a shape's query once for each focus node and rdflib parses it each time, 0.18 s a parse and
    nine in ten of the runner's time over the generated cases, so each text is parsed once."""
    with _sparql_translated_once():
        _, report, _ = validate(case, shacl_graph=compile_shapes(plan), advanced=True, inference="none")
    outcome = {
        mint(plan.profile, "profile-undetermined-shape"): ELG.Undetermined,
        mint(plan.profile, "profile-denied-shape"): ELG.Denied,
    }
    reported = {
        report.value(result, SH.focusNode): outcome[report.value(result, SH.sourceShape)]
        for result in report.subjects(RDF.type, SH.ValidationResult)
    }
    bound = plan.subject_class
    records = case.subjects(ELG.forProfile, plan.profile) if bound is None else case.subjects(RDF.type, bound)
    return {record: reported.get(record, ELG.Permitted) for record in records}


def _by_decision(case: Graph, plan, by_record: dict) -> dict:
    """A reading of a bound profile is keyed by the subject (ADR-A91). Key it by the decision node of the
    profile that names that subject with ``elg:aboutSubject``, so a bound case states its expected
    decisions as a question case does."""
    if plan.subject_class is None:
        return by_record
    return {
        decision: value
        for subject, value in by_record.items()
        for decision in case.subjects(ELG.aboutSubject, subject)
        if (decision, ELG.forProfile, plan.profile) in case
    }


def validate_manifest(manifest_path: Path) -> None:
    """Refuse a manifest that breaks the corpus shapes (vocabulary.ttl, shapes.ttl)."""
    folder = manifest_path.parent
    conforms, _, report = validate(
        data_graph=Graph().parse(manifest_path),
        shacl_graph=Graph().parse(folder / "shapes.ttl"),
        ont_graph=Graph().parse(folder / "vocabulary.ttl"),
        inference="none",
    )
    if not conforms:
        raise RuntimeError(f"conformance manifest breaks the corpus shapes:\n{report}")


def _reasons(case: Graph, plan, backend) -> dict:
    """The elg:undeterminedReason each reading gives per record. The SPARQL reading gives the reason
    its ?diagnostic column names, an Eligibility reason or Quantification's, and the SHACL reading
    gives none yet (ECC-4)."""
    if backend is not _sparql_decisions:
        return {}
    return {
        row.record: row.diagnostic
        for row in _sparql_rows(case, plan)
        if str(row.decision) == "Undetermined" and (str(row.diagnostic).startswith(str(ELG)) or row.diagnostic == QNT.NoBoundInUnit)
    }


CONCEPT_STRATEGIES = (ELG.ExactMatch, ELG.SetMembership, ELG.HierarchicalMatch)


def _reference_condition(case: Graph, condition: URIRef, context) -> dict | None:
    """What the reference evaluator decides one condition from, read from the case's own statements
    and never from a compiled plan, or None for a condition it does not read: one that is not a
    concept condition with no wildcard, a profile, a set comparison, one bound to evidence, or one
    whose scheme cannot be looked for. The scheme is looked for only where the decision needs it,
    under hierarchical match or with exclusions only (Eligibility README 5.1), and resolved by
    Vocabulary's reference resolver (ADR-A85)."""
    strategy = case.value(condition, ELG.matchStrategy)
    if (
        strategy not in CONCEPT_STRATEGIES
        or case.value(condition, ELG.wildcardSemantics) != ELG.NoWildcard
        or (condition, ELG.hasCondition, None) in case
        or (None, ELG.bindsCondition, condition) in case
    ):
        return None
    hierarchical = strategy == ELG.HierarchicalMatch
    required = frozenset(case.objects(condition, ELG.requiredConcept))
    read = {
        "hierarchical": hierarchical,
        "required": required,
        "excluded": frozenset(case.objects(condition, ELG.excludedConcept)),
        "negated": (condition, ELG.negated, None) in case and bool(case.value(condition, ELG.negated).toPython()),
        "scheme": None,
        "unresolved": False,
    }
    contract = case.value(condition, ELG.constrainedByContract)
    if contract is None or not (hierarchical or not required):
        return read
    scheme = case.value(contract, VOC.boundScheme)
    if (None, VOC.forContract, contract) in case:
        if context is None:
            return None
        try:
            scheme = resolve(case, contract, context.scope, context.at).scheme
        except NoApplicableBindingError:
            read["unresolved"] = True
            return read
    if scheme is None:
        return None
    relation = case.value(condition, ELG.hierarchyRelation) or SKOS.broader
    read["scheme"] = denotation.Scheme.over(frozenset(case.subjects(SKOS.inScheme, scheme)), case.subject_objects(relation))
    return read


def _reference_outcomes(case: Graph, profile: URIRef, context) -> dict:
    """The reference evaluator's reading of each decision node of the profile, its decision and the
    reason an Undetermined one gives, as an Eligibility IRI. Empty for a profile holding a condition
    the reference evaluator does not read, and a decision node with two questions for one condition
    is left out, so the runner counts those as not compared. A condition no question of the decision
    answers is decided over no candidate (L25, ECC-Q21)."""
    conditions = sorted(case.objects(profile, ELG.hasCondition))
    read = {condition: _reference_condition(case, condition, context) for condition in conditions}
    operation = str(case.value(profile, ELG.compositionOperation)).rsplit("#", 1)[-1]
    if not conditions or any(value is None for value in read.values()):
        return {}
    outcomes = {}
    for record in case.subjects(ELG.forProfile, profile):
        offered = {condition: [] for condition in conditions}
        questions = [(case.value(question, ELG.forCondition), question) for question in case.objects(record, ELG.hasQuestion)]
        if len({condition for condition, _ in questions}) != len(questions):
            continue
        for condition, question in questions:
            if condition in offered:
                offered[condition] = sorted(case.objects(question, ELG.candidateConcept))
        decision, reason = denotation.decide_profile(
            [denotation.decide_condition_with_reason(offered[c], reading="SingleValue", **read[c]) for c in conditions],
            operation=operation,
        )
        outcomes[record] = (decision, ELG[reason] if reason else None)
    return outcomes


def _context(case: Graph, profile: URIRef):
    """The resolution time and active scopes a question of the profile states, or None where none does."""
    conditions = set(case.objects(profile, ELG.hasCondition))
    for question in sorted(case.subjects(RDF.type, ELG.Question)):
        at = case.value(question, VOC.resolutionTime)
        if at is not None and case.value(question, ELG.forCondition) in conditions:
            return ResolutionContext(at=at.toPython(), scope=frozenset(case.objects(question, VOC.resolutionScope)))
    return None


def law_coverage(manifest_path: Path, laws_path: Path = LAWS, awaiting: dict = AWAITING_CASES) -> list:
    """ADR-A158 decision 8, both ways. Every semantic law of Eligibility has a case unless a planned
    slice is named for it, every Eligibility case that expects decisions names a semantic law and
    no static constraint, and every refusal case names a law of the layer. Returns the failures."""
    manifest, laws = Graph().parse(manifest_path), Graph().parse(laws_path)
    semantic = set(laws.subjects(FND.lawRegister, FND.SemanticLaw))
    static = set(laws.subjects(FND.lawRegister, FND.StaticConstraint))
    failures, covered = [], set()
    for case_node in sorted(manifest.subjects(RDF.type, ECC.ConformanceCase)):
        if not str(manifest.value(case_node, ECC.usesProfile)).startswith(str(ELG)):
            continue
        named = set(manifest.objects(case_node, ECC.tests))
        covered |= named & semantic
        refused = manifest.value(case_node, ECC.expectsRefusal)
        if refused is not None:
            if refused not in semantic | static:
                failures.append(f"{case_node} expects a refusal under {refused}, which is no law of Eligibility")
            continue
        if not named & semantic:
            failures.append(f"{case_node} expects decisions and names no semantic law with ecc:tests")
        if named & static:
            failures.append(f"{case_node} expects decisions and names a static constraint, {sorted(map(str, named & static))}")
    for law in sorted(semantic - covered - set(awaiting)):
        failures.append(f"{law} is a semantic law with no case")
    for law in sorted(covered & set(awaiting)):
        failures.append(f"{law} now has a case, so it no longer awaits {awaiting[law]}")
    return failures


def run_eligibility_cases(manifest_path: Path, root: Path) -> dict:
    """Compile every admission profile in each Eligibility case and require both its SPARQL and
    SHACL artefacts to reach the expected decision for every record (level 1, ADR-A28 parity).
    Where an expected decision states ``elg:undeterminedReason``, compare the reason each reading
    gives (level 2), the compiled SPARQL, the compiled SHACL and the reference evaluator, and count
    it as not compared where the reading gives none. The reference evaluator fails level 2 too where
    it reads the decision and does not find it Undetermined, or refuses the condition. A case that
    expects a refusal passes when the compiler refuses it with IRCompileError. Returns the totals."""
    validate_manifest(manifest_path)
    manifest = Graph().parse(manifest_path)
    totals = {
        "cases": 0, "refusals": 0, "level1": 0, "level2": 0, "level2_sparql": 0, "level2_reference": 0,
        "level2_not_compared": 0, "refusal_laws_not_compared": 0,
    }
    failures = []
    for case_node in sorted(manifest.subjects(RDF.type, ECC.ConformanceCase)):
        if not str(manifest.value(case_node, ECC.usesProfile)).startswith(str(ELG)):
            continue  # not an Eligibility case
        case = Graph().parse(manifest_path.parent / str(manifest.value(case_node, ECC.caseFile)))
        profiles = sorted(case.subjects(RDF.type, ELG.AdmissionProfile))
        totals["cases"] += 1
        if manifest.value(case_node, ECC.expectsRefusal) is not None:
            totals["refusals"] += 1
            try:
                for profile in profiles:
                    plan = compile_profile(case, profile, _context(case, profile))
                    for backend in (_sparql_decisions, _shacl_decisions):
                        backend(case, plan)
            except IRCompileError:
                totals["level1"] += 1
                totals["refusal_laws_not_compared"] += 1  # the compiler's errors do not yet name a law
            else:
                failures.append(f"{case_node}: expected a refusal, and the case compiled and ran")
            continue
        expected_graph = Graph().parse(manifest_path.parent / str(manifest.value(case_node, ECC.expectedFile)))
        expected = {record: value for record, _, value in expected_graph.triples((None, ELG.decisionValue, None))}
        wanted = {record: reason for record, _, reason in expected_graph.triples((None, ELG["undeterminedReason"], None))}
        for backend in (_sparql_decisions, _shacl_decisions):
            actual, reasons = {}, {}
            for profile in profiles:
                plan = compile_profile(case, profile, _context(case, profile))
                actual.update(_by_decision(case, plan, backend(case, plan)))
                reasons.update(_by_decision(case, plan, _reasons(case, plan, backend)))
            if actual != expected:
                failures.append(f"{case_node} ({backend.__name__}) level 1: expected {expected}, got {actual}")
            else:
                totals["level1"] += len(expected)
            for record, reason in wanted.items():
                if record not in reasons:
                    totals["level2_not_compared"] += 1
                elif reasons[record] != reason:
                    failures.append(f"{case_node} ({backend.__name__}) level 2: {record} expected {reason}, got {reasons[record]}")
                else:
                    totals["level2"] += 1
                    totals["level2_sparql"] += 1  # the compiled SHACL gives no reason
        try:
            reference = {}
            for profile in profiles:
                reference.update(_reference_outcomes(case, profile, _context(case, profile)))
        except denotation.Refused as refused:
            failures.append(f"{case_node} (reference) level 2: the reference evaluator refused the case, {refused}")
            continue
        for record, reason in wanted.items():
            if record not in reference:
                totals["level2_not_compared"] += 1
            elif reference[record] != (UNDETERMINED, reason):
                decision, given = reference[record]
                failures.append(f"{case_node} (reference) level 2: {record} expected {reason}, got {decision.value} with {given}")
            else:
                totals["level2"] += 1
                totals["level2_reference"] += 1
    if failures:
        raise RuntimeError("Eligibility conformance failed:\n" + "\n".join(failures))
    return totals


def main() -> int:
    governance_data = Graph().parse(
        ROOT / "ontology/mork/examples/Governance/GovernanceAndVersioning.ttl",
        format="turtle",
    )
    governance_shapes = Graph().parse(
        ROOT / "ontology/mork/shapes/constraints.ttl",
        format="turtle",
    )
    require_conforms(governance_data, governance_shapes, "MORK governance")

    eligibility_data = Graph().parse(
        ROOT / "ontology/eligibility/examples/interval-containment.ttl",
        format="turtle",
    )
    eligibility_shapes = compile_shapes(
        compile_condition(eligibility_data, CONDITION)
    )
    require_conforms(
        eligibility_data,
        eligibility_shapes,
        "generated Eligibility shapes",
    )

    validate_manifest(ROOT / "test/conformance/manifest.ttl")
    reports = run_shared_surface_parity(
        ROOT / "test/conformance/manifest.ttl",
        ROOT,
        "2026-09-18T00:00:00Z",
    )
    if not reports:
        raise RuntimeError("shared conformance manifest contains no Surface cases")
    failures = [case for case, report in reports if not report.holds()]
    if failures:
        raise RuntimeError("Surface parity failed: " + ", ".join(failures))

    coverage = law_coverage(ROOT / "test/conformance/manifest.ttl")
    if coverage:
        raise RuntimeError("Eligibility law coverage failed:\n" + "\n".join(coverage))
    eligibility_cases = run_eligibility_cases(ROOT / "test/conformance/manifest.ttl", ROOT)
    if not eligibility_cases["cases"]:
        raise RuntimeError("shared conformance manifest contains no Eligibility cases")

    print(
        f"Phase 8 conformance passed: {len(reports)} Surface parity cases, "
        f"{eligibility_cases['cases']} Eligibility cases (SPARQL and SHACL, and the reference evaluator for reasons), "
        f"{eligibility_cases['refusals']} of them refusals"
    )
    print(
        f"Level 1 (decision values and refusals): {eligibility_cases['level1']} compared and held. "
        f"Level 2 (reasons): {eligibility_cases['level2']} compared and held, "
        f"{eligibility_cases['level2_sparql']} by the compiled SPARQL and {eligibility_cases['level2_reference']} by the reference evaluator, "
        f"{eligibility_cases['level2_not_compared']} not compared, the reading gives none. "
        f"Refusal laws and diagnostics not compared: {eligibility_cases['refusal_laws_not_compared']}"
    )
    awaited = ", ".join(f"{law.split('#')[-1]} ({slice_})" for law, slice_ in sorted(AWAITING_CASES.items()))
    print("Every semantic law of Eligibility has a case" + (f", but {awaited}, which planned slices write" if awaited else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
