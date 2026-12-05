# SPDX-License-Identifier: MPL-2.0

"""Phase 8 shared conformance and validation gate."""

from __future__ import annotations

from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF

from mork_compilers.common import mint
from mork_compilers.eligibility_ir import IRCompileError, compile_condition, compile_profile
from mork_compilers.namespaces import ELG, SH
from mork_compilers.shacl_backend import compile_shapes
from mork_compilers.sparql_backend import render_profile_query
from surface.parity import run_shared_surface_parity

ECC = Namespace("https://www.nebularis.org/neuro-semantic/lattice/test/conformance#")

ROOT = Path(__file__).resolve().parents[1]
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


def _sparql_decisions(case: Graph, plan) -> dict:
    return {row.record: ELG[str(row.decision)] for row in case.query(render_profile_query(plan))}


def _shacl_decisions(case: Graph, plan) -> dict:
    """Read the profile shapes' report: Undetermined or Denied when reported, else Permitted."""
    _, report, _ = validate(case, shacl_graph=compile_shapes(plan), advanced=True, inference="none")
    outcome = {
        mint(plan.profile, "profile-undetermined-shape"): ELG.Undetermined,
        mint(plan.profile, "profile-denied-shape"): ELG.Denied,
    }
    reported = {
        report.value(result, SH.focusNode): outcome[report.value(result, SH.sourceShape)]
        for result in report.subjects(RDF.type, SH.ValidationResult)
    }
    return {record: reported.get(record, ELG.Permitted) for record in case.subjects(ELG.forProfile, plan.profile)}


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
    """The elg:undeterminedReason each reading gives per record. Neither reading gives one yet.
    The compiled query's ?diagnostic is an exe:Diagnostic that no declared term maps to a reason,
    and the SHACL reading gives none (ECC-4)."""
    return {}


def run_eligibility_cases(manifest_path: Path, root: Path) -> dict:
    """Compile every admission profile in each Eligibility case and require both its SPARQL and
    SHACL artefacts to reach the expected decision for every record (level 1, ADR-A28 parity).
    Where an expected decision states ``elg:undeterminedReason``, compare the reason the reading
    gives (level 2), and count it as not compared where the reading gives none. A case that
    expects a refusal passes when the compiler refuses it with IRCompileError. Returns the totals."""
    validate_manifest(manifest_path)
    manifest = Graph().parse(manifest_path)
    totals = {"cases": 0, "refusals": 0, "level1": 0, "level2": 0, "level2_not_compared": 0, "refusal_laws_not_compared": 0}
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
                    plan = compile_profile(case, profile)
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
                plan = compile_profile(case, profile)
                actual.update(backend(case, plan))
                reasons.update(_reasons(case, plan, backend))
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

    eligibility_cases = run_eligibility_cases(ROOT / "test/conformance/manifest.ttl", ROOT)
    if not eligibility_cases["cases"]:
        raise RuntimeError("shared conformance manifest contains no Eligibility cases")

    print(
        f"Phase 8 conformance passed: {len(reports)} Surface parity cases, "
        f"{eligibility_cases['cases']} Eligibility cases (SPARQL and SHACL), "
        f"{eligibility_cases['refusals']} of them refusals"
    )
    print(
        f"Level 1 (decision values and refusals): {eligibility_cases['level1']} compared and held. "
        f"Level 2 (reasons): {eligibility_cases['level2']} compared and held, "
        f"{eligibility_cases['level2_not_compared']} not compared, the reading gives none. "
        f"Refusal laws and diagnostics not compared: {eligibility_cases['refusal_laws_not_compared']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
