# SPDX-License-Identifier: MPL-2.0

"""The conformance cases generated from the three differential sweeps (ECC-2, ADR-A158).

Each input of a sweep in ``tools/reference/eligibility/tests/test_differential.py`` becomes one
case of ``test/conformance/``: the sweep's graph, an admission profile over its one condition, a
question and a decision node for each candidate or subject, and no decision value. Every reading
LATTICE has then decides the case, the plan module's decision table where it states one, the
reference evaluator, the compiled SPARQL on rdflib and on Oxigraph, and the compiled SHACL. Where
they agree the case is written with its expected decisions at level 1 and the semantic laws they
rest on. Where they disagree the input is no case and is reported.

``python -m tools.conformance_cases`` writes the files and the manifest's block. ``--check`` fails
where the committed ones differ from what the sweeps, the plan module and the reference evaluator
give, and leaves the compiled readings to the runner, which compares them with the same expected
files in the same task. Nothing here reads a clock, a random number or the order of a set.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, SKOS

from mork_compilers.eligibility_ir import ConceptPlan, compile_profile
from mork_compilers.engines import run_query
from mork_compilers.namespaces import ELG, FND, VOC
from mork_compilers.sparql_backend import render_profile_query
from reference_eligibility.denotation import Scheme, decide_concept_match, decide_set_comparison
from reference_eligibility.kernel import DENIED, PERMITTED, UNDETERMINED

from tools import lattice_repo_catalogue
from tools.phase8_conformance import _by_decision, _shacl_decisions, _sparql_decisions

CASES_NS = "https://example.org/lattice/test/conformance/"
BEGIN = "# ECC-2 generated cases begin. Written by mise run build:conformance-cases, never edited by hand."
END = "# ECC-2 generated cases end."
PREFIX = "eligibility-g"  # every generated file and case is named eligibility-g<sweep>-..., and no hand case is
NAME = {PERMITTED: ELG.Permitted, DENIED: ELG.Denied, UNDETERMINED: ELG.Undetermined}
SWEEP = {1: "concept matching", 2: "hierarchy relation", 3: "set comparison"}


def _sweeps(root: Path):
    """The module that holds the three sweeps, loaded from its file since a tests folder is no package."""
    package = next(tool for tool in lattice_repo_catalogue.load(root).tools if tool.name == "reference/eligibility")
    spec = importlib.util.spec_from_file_location("ecc_differential_sweeps", root / package.path / "tests" / "test_differential.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _ask(data: Graph, ex: Namespace, condition: URIRef, candidates: Dict[str, URIRef], bound: bool) -> Graph:
    """The input: the sweep's graph, a profile over its condition, and a question and a decision node
    for each name. A question offers its candidate, and under a bound condition names its subject."""
    case = Graph()
    case += data
    case.add((ex.profile, RDF.type, ELG.AdmissionProfile))
    case.add((ex.profile, ELG.hasCondition, condition))
    case.add((ex.profile, ELG.compositionOperation, ELG.AllRequired))
    for name, node in candidates.items():
        question, decision = ex[f"q-{name}"], ex[f"d-{name}"]
        case.add((question, RDF.type, ELG.Question))
        case.add((question, ELG.forCondition, condition))
        case.add((question, ELG.aboutSubject if bound else ELG.candidateConcept, node))
        case.add((decision, RDF.type, ELG.EligibilityDecision))
        case.add((decision, ELG.forProfile, ex.profile))
        case.add((decision, ELG.hasQuestion, question))
        case.add((decision, ELG.usesOperationalProfile, ELG.E5))
        if bound:
            case.add((decision, ELG.aboutSubject, node))
    return case


def _renamed(graph: Graph, old: str, new: str) -> Graph:
    """Every IRI of the sweep's namespace moved into the case's own, so no two cases share a node."""
    def move(term):
        return URIRef(new + str(term)[len(old):]) if isinstance(term, URIRef) and str(term).startswith(old) else term

    out = Graph()
    for triple in graph:
        out.add(tuple(move(term) for term in triple))
    return out


def _scheme(case: Graph, condition: URIRef) -> Scheme:
    """The reference evaluator's scheme, read from the case and never from the compiler's plan: the members
    of the scheme the condition's contract binds, ordered by the links of the condition's own relation."""
    scheme = case.value(case.value(condition, ELG.constrainedByContract), VOC.boundScheme)
    relation = case.value(condition, ELG.hierarchyRelation) or SKOS.broader
    return Scheme.over(frozenset(case.subjects(SKOS.inScheme, scheme)), list(case.subject_objects(relation)))


def _concept_readings(case: Graph, plan, ex: Namespace, names: List[str]) -> Tuple[Dict[str, Dict[URIRef, URIRef]], set]:
    """Each reading's decision for each decision node of a concept condition, and the laws the
    reference evaluator's decisions rest on (ECC-Q11)."""
    condition: ConceptPlan = plan.conditions[0]
    node = condition.condition
    required, excluded = set(case.objects(node, ELG.requiredConcept)), set(case.objects(node, ELG.excludedConcept))
    hierarchical = condition.hierarchical
    scheme = _scheme(case, node) if hierarchical or not required else None
    table = dict(condition.expansion)
    reference, stated, laws = {}, {}, {ELG.L9 if hierarchical else ELG.L22}
    for name in names:
        candidate = case.value(ex[f"q-{name}"], ELG.candidateConcept)
        decided = decide_concept_match(candidate, hierarchical=hierarchical, required=required, excluded=excluded, scheme=scheme)
        reference[ex[f"d-{name}"]] = NAME[decided]
        if candidate in table:
            stated[ex[f"d-{name}"]] = ELG[table[candidate]]
        elif condition.scheme is not None:
            stated[ex[f"d-{name}"]] = ELG.Undetermined  # no row of the table, so outside the scheme
        member = scheme is not None and candidate in scheme.members
        if decided is DENIED and (candidate in excluded if not hierarchical else member and excluded & scheme.ancestors(candidate)):
            laws.add(ELG.L10)
        if hierarchical and member and not scheme.has_hierarchy() and candidate not in required | excluded:
            laws.add(ELG.L14)
        if hierarchical and member and scheme.has_hierarchy() and decided is UNDETERMINED:
            laws.add(ELG.L11)
        if not required and (decided is PERMITTED or not hierarchical):
            laws.add(ELG.L12)
    return ({"reference": reference, "plan": stated} if stated else {"reference": reference}), laws


def _comparison_readings(case: Graph, plan, ex: Namespace, names: List[str]) -> Tuple[Dict[str, Dict[URIRef, URIRef]], set]:
    """The reference evaluator's decision for each decision node of a set comparison, and the laws it rests on.
    The plan module states no decision for a comparison."""
    node = plan.conditions[0].condition
    comparison = str(case.value(node, ELG.comparison)).rsplit("#", 1)[1]
    hierarchical = case.value(node, ELG.matchStrategy) == ELG.HierarchicalMatch
    negated = (node, ELG.negated, Literal(True)) in case
    tested, reference = case.value(node, ELG.testedBinding), case.value(node, ELG.referenceBinding)

    def read(binding: URIRef, subject: URIRef) -> List[URIRef]:
        return sorted(case.objects(subject, case.value(case.value(binding, ELG.evidenceStep), ELG.stepProperty)))

    closed = {binding: case.value(binding, ELG.closedUnder) is not None for binding in (tested, reference)}
    decided = {}
    for name in names:
        subject = case.value(ex[f"d-{name}"], ELG.aboutSubject)
        decided[ex[f"d-{name}"]] = NAME[decide_set_comparison(
            read(tested, subject), set(read(reference, subject)), comparison=comparison, hierarchical=hierarchical,
            scheme=_scheme(case, node) if hierarchical else None,
            tested_closed=closed[tested], reference_closed=closed[reference], negated=negated,
        )]
    # L18 cites L15 for its readings and L16 for disjoint. A case names a law only where its input states the
    # law's own subject, a negated condition for L16 and a closure a binding names for L17. No comparison
    # states L15's, a binding with a value reading.
    laws = {ELG.L18}
    laws |= {ELG.L9} if hierarchical else set()
    laws |= {ELG.L16} if negated else set()
    laws |= {ELG.L17} if any(closed.values()) else set()
    return {"reference": decided}, laws


def _inputs(root: Path) -> Iterator[Tuple[int, str, str, Graph, str, URIRef, Dict[str, URIRef], bool]]:
    """Every input of the three sweeps, in the sweeps' own order: the sweep, the case's name and label,
    its graph, the graph's namespace, its condition, the candidates or subjects asked, and whether bound."""
    sweeps = _sweeps(root)
    from mork_compilers.test_set_comparisons import EX as CMP
    from mork_compilers.test_set_comparisons import SUBJECTS, fixture

    ex = sweeps.HIER_EX

    def listed(names) -> Tuple[str, str]:
        return ("-".join(names) or "none"), (" and ".join(names) or "nothing")

    concept = sweeps.TestBoundedExhaustiveConceptMatching
    for chained, hierarchical, required, excluded in concept.CASES:
        (r, r_label), (x, x_label) = listed(sorted(required)), listed(sorted(excluded))
        name = f"g1-{'chain' if chained else 'flat'}-{'hierarchical' if hierarchical else 'set'}-req-{r}-exc-{x}"
        label = (f"a {'chained' if chained else 'flat'} scheme under {'hierarchical match' if hierarchical else 'set membership'}, "
                 f"requiring {r_label} and excluding {x_label}")
        data = sweeps.graph_from(sweeps._generated_turtle(chained=chained, hierarchical=hierarchical, required=required, excluded=excluded))
        yield 1, name, label, data, str(ex), ex["gen-condition"], {n: ex[n] for n in (*sweeps._GEN_CONCEPTS, "outsider")}, False

    relation_sweep = sweeps.TestHierarchyRelationSweep
    example = Graph().parse(sweeps.RELATION_EXAMPLE)
    contract = ex["diagnosis-contract"]
    members = sorted(example.subjects(SKOS.inScheme, example.value(contract, VOC.boundScheme)))
    kept = {contract, example.value(contract, VOC.boundScheme), *members, *example.subjects(RDFS.subPropertyOf, SKOS.broader)}
    for relation in relation_sweep.RELATIONS:
        for required in relation_sweep.REQUIRED:
            for excluded in relation_sweep.EXCLUDED:
                # the example's diagnosis scheme, its contract and its two relations, and none of the example's own conditions
                data = Graph()
                for triple in example:
                    if triple[0] in kept:
                        data.add(triple)
                condition = ex["swept"]
                data.add((condition, RDF.type, ELG.Condition))
                data.add((condition, ELG.matchStrategy, ELG.HierarchicalMatch))
                data.add((condition, ELG.wildcardSemantics, ELG.NoWildcard))
                data.add((condition, ELG.constrainedByContract, contract))
                if relation != SKOS.broader:
                    data.add((condition, ELG.hierarchyRelation, relation))
                for concept_name in required:
                    data.add((condition, ELG.requiredConcept, ex[concept_name]))
                for concept_name in excluded:
                    data.add((condition, ELG.excludedConcept, ex[concept_name]))
                walked = str(relation).rsplit("/", 1)[1].rsplit("#", 1)[-1]
                (r, r_label), (x, x_label) = listed(required), listed(excluded)
                yield (2, f"g2-{walked}-req-{r}-exc-{x}", f"hierarchical match walking {walked}, requiring {r_label} and excluding {x_label}",
                       data, str(ex), condition, {n: ex[n] for n in sweeps._RELATION_MEMBERS}, False)

    # the product TestSetComparisonSweep builds inside its test, in its order
    for comparison in ("Subset", "Intersects", "Disjoint"):
        for tc in (False, True):
            for rc in (False, True):
                for hierarchical in (False, True):
                    for negated in (False, True):
                        name = (f"g3-{comparison.lower()}-{'hierarchical' if hierarchical else 'exact'}-tested-{'closed' if tc else 'open'}"
                                f"-reference-{'closed' if rc else 'open'}{'-negated' if negated else ''}")
                        label = (f"{comparison.lower()} under {'hierarchical' if hierarchical else 'exact'} match, the tested values "
                                 f"{'closed' if tc else 'open'} and the reference values {'closed' if rc else 'open'}{', negated' if negated else ''}")
                        data = fixture(comparison, tc, rc, negated=negated, hierarchical=hierarchical)
                        yield 3, name, label, data, str(CMP), CMP.comparison, {n: CMP[n] for n in SUBJECTS}, True


def _turtle(graph: Graph, ex: str, note: str) -> str:
    """One graph as Turtle. rdflib's serialiser sorts subjects, predicates and objects, so the text depends on
    the triples and on rdflib's version alone, and a new version that lays Turtle out differently needs the
    cases written again."""
    out = Graph(bind_namespaces="none")
    for prefix, namespace in (("elg", ELG), ("voc", VOC), ("fnd", FND), ("skos", SKOS), ("rdfs", RDFS), ("ex", ex)):
        out.bind(prefix, namespace)
    for triple in graph:
        out.add(triple)
    return f"# SPDX-License-Identifier: MPL-2.0\n\n# {note}\n\n{out.serialize(format='turtle').strip()}\n"


def generate(root: Optional[Path] = None, compiled: bool = True) -> Tuple[Dict[str, str], str, Dict[int, int], List[str]]:
    """The generated files by their path under ``test/conformance/``, the manifest's block, the count of
    cases by sweep, and the sweep inputs that are no case because two readings disagree. Without
    ``compiled`` the compiled SPARQL and SHACL are not run, under a second against 37 s as measured."""
    root = lattice_repo_catalogue.find_root(root)
    files: Dict[str, str] = {}
    entries: List[str] = []
    counts = {1: 0, 2: 0, 3: 0}
    disagreements: List[str] = []
    inputs = list(_inputs(root))
    assert [sum(1 for i in inputs if i[0] == sweep) for sweep in (1, 2, 3)] == [28, 27, 48], "the sweeps changed size"
    for sweep, name, label, data, old, condition, asked, bound in inputs:
        namespace = f"{CASES_NS}{name}/"
        ex = Namespace(namespace)
        case = _renamed(_ask(data, Namespace(old), condition, asked, bound), old, namespace)
        assert not any(case.triples((None, ELG.decisionValue, None))), "an input never holds a decision value (ADR-A158 decision 5)"
        plan = compile_profile(case, ex.profile, None)
        readings, laws = (_comparison_readings if bound else _concept_readings)(case, plan, ex, list(asked))
        if compiled:
            oxigraph = {row.record: ELG[str(row.decision)] for row in run_query(case, render_profile_query(plan), engine="oxigraph")}
            readings["SPARQL on rdflib"] = _by_decision(case, plan, _sparql_decisions(case, plan))
            readings["SPARQL on Oxigraph"] = _by_decision(case, plan, oxigraph)
            readings["SHACL"] = _by_decision(case, plan, _shacl_decisions(case, plan))
        agreed = readings["reference"]
        if any(given != agreed for given in readings.values()):
            for decision in sorted(agreed):
                given = {reading: str(decided.get(decision)).rsplit("#", 1)[-1] for reading, decided in sorted(readings.items())}
                if len(set(given.values())) > 1:
                    disagreements.append(f"{SWEEP[sweep]}, {name}, {str(decision)[len(namespace):]}: {given}")
            continue
        counts[sweep] += 1
        expected = Graph()
        for decision, value in agreed.items():
            expected.add((decision, ELG.forProfile, ex.profile))
            expected.add((decision, ELG.hasQuestion, case.value(decision, ELG.hasQuestion)))
            expected.add((decision, ELG.decisionValue, value))
        note = f"Generated from the {SWEEP[sweep]} sweep by mise run build:conformance-cases, {label}. Never edited by hand."
        files[f"cases/eligibility-{name}.ttl"] = _turtle(case, namespace, note)
        files[f"expected/eligibility-{name}.ttl"] = _turtle(expected, namespace, note)
        entries.append(
            f"ex:eligibility-{name} a ecc:ConformanceCase ;\n"
            f'    rdfs:label "Eligibility generated from the {SWEEP[sweep]} sweep, {label}" ;\n'
            "    ecc:usesProfile elg:E5 ;\n"
            f"    ecc:tests {', '.join('elg:' + str(law).rsplit('#', 1)[1] for law in sorted(laws, key=lambda law: int(str(law).rsplit('#L', 1)[1])))} ;\n"
            f'    ecc:caseFile "cases/eligibility-{name}.ttl" ;\n'
            f'    ecc:expectedFile "expected/eligibility-{name}.ttl" .\n'
        )
    return files, f"{BEGIN}\n\n" + "\n".join(entries) + f"\n{END}\n", counts, disagreements


def _manifest_with(manifest: str, block: str) -> str:
    """The manifest with the generated block in place: replaced between its markers, or added at the end."""
    if BEGIN in manifest:
        return manifest[: manifest.index(BEGIN)] + block + manifest[manifest.index(END) + len(END):].lstrip("\n")
    return manifest.rstrip("\n") + "\n\n" + block


def differences(corpus: Path, files: Dict[str, str], block: str) -> List[str]:
    """Where the corpus under ``corpus`` differs from what ``generate`` gives. Line endings are compared as
    ``\\n``, since a checkout may translate them (STD-322)."""
    def read(path: Path) -> str:
        return path.read_bytes().decode("utf-8").replace("\r\n", "\n")

    found = []
    for relative, text in sorted(files.items()):
        path = corpus / relative
        if not path.is_file():
            found.append(f"{relative} is missing")
        elif read(path) != text:
            found.append(f"{relative} differs from the generated case")
    for folder in ("cases", "expected"):
        for path in sorted((corpus / folder).glob(f"{PREFIX}*.ttl")):
            if f"{folder}/{path.name}" not in files:
                found.append(f"{folder}/{path.name} is named as a generated case and the generator gives none of that name")
    manifest = read(corpus / "manifest.ttl")
    if _manifest_with(manifest, block) != manifest:
        found.append("manifest.ttl's block of generated cases differs from the generated one")
    return found


def write(corpus: Path, files: Dict[str, str], block: str) -> None:
    for folder in ("cases", "expected"):
        for path in (corpus / folder).glob(f"{PREFIX}*.ttl"):
            if f"{folder}/{path.name}" not in files:
                path.unlink()
    for relative, text in files.items():
        (corpus / relative).write_bytes(text.encode("utf-8"))
    manifest = corpus / "manifest.ttl"
    manifest.write_bytes(_manifest_with(manifest.read_bytes().decode("utf-8").replace("\r\n", "\n"), block).encode("utf-8"))


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail where the committed cases differ from the generated ones, and write nothing")
    args = parser.parse_args(argv)
    catalogue = lattice_repo_catalogue.load()
    corpus = catalogue.root / catalogue.area("test") / "conformance"
    files, block, counts, disagreements = generate(compiled=not args.check)
    print(
        f"{sum(counts.values())} cases generated from the three differential sweeps: "
        + ", ".join(f"{counts[sweep]} from {SWEEP[sweep]}" for sweep in (1, 2, 3))
        + f". {len({line.split(', ')[1] for line in disagreements})} sweep inputs are no case, since two readings disagree"
    )
    for line in disagreements:
        print(f"  {line}")
    if args.check:
        found = differences(corpus, files, block)
        for line in found:
            print(f"  {line}", file=sys.stderr)
        if found:
            print("The committed cases differ from the generated ones. Run mise run build:conformance-cases and review the diff.", file=sys.stderr)
            return 1
        print("The committed cases are the generated ones")
        return 0
    write(corpus, files, block)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
