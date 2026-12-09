# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""
A hierarchy relation walked over the whole graph against the same relation among a scheme's
members (L9, L11). A link through a concept outside the scheme must not place one member below
or above another, so the compiled query walks inside the member links graph of the scheme
version, which holds only the links among members. Every compiled decision is compared with the
reference evaluator, built from the graph's own links. The path has one spelling (TSD-148), and
the tests here hold the compiler to it and show a wrong one failing on Oxigraph.
"""

from __future__ import annotations

import re
import unittest
from typing import Dict, List

from rdflib import Graph, URIRef
from rdflib.namespace import SKOS

from reference_eligibility.denotation import Scheme, decide_concept_match
from reference_eligibility.kernel import DENIED, PERMITTED, UNDETERMINED

from vocabulary.member_links import links_graph

from .eligibility_ir import (
    ConceptPlan,
    IRCompileError,
    compile_concept_condition,
    compile_profile,
)
from .engines import run_query
from .namespaces import ELG, MORK
from .sparql_backend import compile_query_template, render_profile_query
from .test_hierarchical_conditions import DIAGNOSES, EX, HEADER, ask, graph
from rdflib.namespace import RDF

NAME = {PERMITTED: "Permitted", DENIED: "Denied", UNDETERMINED: "Undetermined"}


def members_of(data: Graph, scheme: URIRef = EX.s) -> List[URIRef]:
    return sorted(data.subjects(SKOS.inScheme, scheme))


def reference(data: Graph, plan: ConceptPlan, candidates: Dict[str, URIRef], scheme: URIRef = EX.s) -> Dict[str, str]:
    """The reference evaluator's decision per candidate, over a scheme built from the graph's links."""
    members = frozenset(members_of(data, scheme))
    resolved = Scheme.over(members, [(a, b) for a, b in data.subject_objects(SKOS.broader)])
    return {
        name: NAME[decide_concept_match(
            concept, hierarchical=plan.hierarchical, required=set(plan.required), excluded=set(plan.excluded), scheme=resolved
        )]
        for name, concept in candidates.items()
    }


def everyone(data: Graph) -> Dict[str, URIRef]:
    found = {str(m).rsplit("/", 1)[1]: m for m in members_of(data)}
    found["outside"] = EX.outside
    return found


def query_text(plan: ConceptPlan) -> str:
    artefact = compile_query_template(plan)
    return str(artefact.value(next(artefact.subjects(RDF.type, MORK.QueryTemplate)), MORK.queryText))


def condition(name: str, required=(), excluded=(), strategy: str = "HierarchicalMatch") -> str:
    lines = [f"ex:{name} a elg:Condition ; elg:matchStrategy elg:{strategy} ; elg:wildcardSemantics elg:NoWildcard ;",
             "    elg:constrainedByContract ex:c"]
    lines += [f" ;\n    elg:requiredConcept ex:{r}" for r in required] + [f" ;\n    elg:excludedConcept ex:{x}" for x in excluded]
    return "\n".join(lines) + " .\n"


def member(name: str, *broader: str) -> str:
    links = "".join(f" ; skos:broader ex:{b}" for b in broader)
    return f"ex:{name} a skos:Concept ; skos:inScheme ex:s{links} .\n"


PREAMBLE = "ex:s a voc:ConceptScheme .\nex:c a voc:SchemeContract ; voc:boundScheme ex:s .\n"
# n stands outside the scheme, and is reached by a link of the relation.
OUTSIDE_N = "ex:n a skos:Concept .\n"


class StrayLinkTests(unittest.TestCase):
    def check(self, text: str, cond: str) -> Dict[str, str]:
        data = graph(HEADER + text)
        plan = compile_concept_condition(data, EX[cond])
        compiled = ask(data, plan, everyone(data))
        self.assertEqual(compiled, reference(data, plan, everyone(data)))
        return compiled

    def test_member_below_required_only_through_a_non_member_is_not_below_it(self) -> None:
        # ECC1M-05
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("x", "r") + member("m", "n") + "ex:n skos:broader ex:r .\n"
                + condition("below-required", required=["r"]))
        decisions = self.check(text, "below-required")
        self.assertEqual(decisions["m"], "Denied")
        self.assertEqual(decisions["x"], "Permitted")

    def test_excluded_concept_reached_only_through_a_non_member_below(self) -> None:
        # ECC1M-05
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("e", "r") + member("m", "r", "n") + "ex:n skos:broader ex:e .\n"
                + condition("below-excluded", required=["r"], excluded=["e"]))
        decisions = self.check(text, "below-excluded")
        self.assertEqual(decisions["m"], "Permitted")
        self.assertEqual(decisions["e"], "Denied")

    def test_excluded_concept_reached_only_through_a_non_member_above(self) -> None:
        # ECC1M-05
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("c", "r") + member("e", "r", "n") + "ex:n skos:broader ex:c .\n"
                + condition("above-excluded", required=["r"], excluded=["e"]))
        decisions = self.check(text, "above-excluded")
        self.assertEqual(decisions["c"], "Permitted", "L11 does not apply, c is not above e among members")

    def test_a_cycle_through_a_non_member_that_returns_to_a_member(self) -> None:
        # ECC1M-05
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("x", "r") + member("a", "n") + member("b", "a")
                + "ex:n skos:broader ex:a , ex:r .\n" + condition("loop", required=["r"]))
        decisions = self.check(text, "loop")
        self.assertEqual((decisions["a"], decisions["b"]), ("Denied", "Denied"))


STRAY = PREAMBLE + OUTSIDE_N + member("r") + member("x", "r") + member("m", "n") + "ex:n skos:broader ex:r .\n"
PART_OF_IRI = "https://example.org/lattice/eligibility/partOf"
RDFS_PREFIX = "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"


def hierarchical_texts() -> Dict[str, tuple]:
    """The compiled text of hierarchical conditions of each kind, with the relation each walks and its scheme:
    links among members only, a stray link, exclusions, exclusions only, a negated condition, a profile and a named sub-property."""
    broader = str(SKOS.broader)
    texts = {
        "members only": (query_text(compile_concept_condition(graph(DIAGNOSES), EX["solid-tumour-arm"])), broader, EX["diagnoses-2026"])
    }
    stray = graph(HEADER + STRAY + condition("k", required=["r"]) + condition("kx", required=["r"], excluded=["x"])
                  + condition("only-x", excluded=["x"]) + condition("not-k", required=["r"]) + "ex:not-k elg:negated true .\n"
                  + "ex:p a elg:AdmissionProfile ; elg:compositionOperation elg:AllRequired ; elg:hasCondition ex:k , ex:kx .\n")
    for name in ("k", "kx", "only-x", "not-k"):
        texts[name] = (query_text(compile_concept_condition(stray, EX[name])), broader, EX.s)
    texts["profile"] = (render_profile_query(compile_profile(stray, EX.p)), broader, EX.s)
    named = graph(HEADER + RDFS_PREFIX + "ex:partOf rdfs:subPropertyOf skos:broader .\n" + PREAMBLE + member("r")
                  + "ex:x a skos:Concept ; skos:inScheme ex:s ; ex:partOf ex:r .\n"
                  + condition("part", required=["r"], excluded=["x"]) + "ex:part elg:hierarchyRelation ex:partOf .\n")
    texts["a named sub-property"] = (query_text(compile_concept_condition(named, EX.part)), PART_OF_IRI, EX.s)
    return texts


PATH = re.compile(r"<([^<>]+)>([*+?/|^]\S*)")
"""An IRI with a path operator after it, and the operator with whatever follows it up to a space."""


class PathSpellingTests(unittest.TestCase):
    """The compiler writes a walk among members one way. Inside the member links graph the path takes one step
    or more and ends at a variable tested by ``IN``, and the concept itself is an equality (TSD-148)."""

    def test_every_path_over_the_hierarchy_has_the_one_spelling(self) -> None:
        # ECC1M-01
        for name, (text, relation, scheme) in hierarchical_texts().items():
            with self.subTest(name):
                self.assertNotIn("NOT IN", text)
                paths = [found for found in PATH.findall(text) if "subClassOf" not in found[0]]
                self.assertTrue(paths)
                self.assertEqual({(relation, "+")}, set(paths), "one step or more of the relation, and no other path")
                walk = re.compile(
                    rf"EXISTS \{{ GRAPH <{re.escape(str(links_graph(scheme)))}> \{{ (\?candidate|\?target) <{re.escape(relation)}>\+ (\?candidate|\?target) \}} "
                    rf"FILTER \(\?target IN \([^()]+\)( && \?target != \?candidate)?\) \}}"
                )
                self.assertEqual(len(walk.findall(text)), len(paths), "every path is inside the links graph and ends at a variable tested by IN")
                below = re.compile(rf"\(\?candidate IN \(([^()]+)\) \|\| EXISTS \{{ GRAPH <[^<>]+> \{{ \?candidate <{re.escape(relation)}>\+ \?target \}} FILTER \(\?target IN \(\1\)\) \}}\)")
                self.assertEqual(len(below.findall(text)), text.count(f"?candidate <{relation}>+ ?target"), "the concept itself is an equality beside each walk up")

    def test_no_failing_spelling_is_compiled(self) -> None:
        # ECC1M-02
        for name, (text, _, _) in hierarchical_texts().items():
            with self.subTest(name):
                for relation in (str(SKOS.broader), PART_OF_IRI):
                    self.assertNotIn(f"<{relation}>*", text, "a path of zero or more steps (TSD-08 on Oxigraph)")
                    self.assertNotIn(f"<{relation}>/<{relation}>", text, "one step then any number (slow on Jena)")
                    self.assertIsNone(re.search(rf"<{re.escape(relation)}>\+ <", text), "a path ending at a constant (TSD-112 on dotNetRDF)")
                self.assertNotRegex(text, r"skos:broader\s*[*+/]")

    def test_a_stray_link_leaves_the_query_as_it_was(self) -> None:
        # ECC1M-04
        clean = graph(HEADER + PREAMBLE + member("r") + member("x", "r") + member("m") + condition("k", required=["r"]))
        stray = graph(HEADER + STRAY + condition("k", required=["r"]))
        self.assertEqual(query_text(compile_concept_condition(clean, EX.k)), query_text(compile_concept_condition(stray, EX.k)))


# The two scheme versions on which `<r>*` to a constant was wrong on Oxigraph (TSD-148). In each the
# required concept has no link among members, so it is in no triple of the member links graph.
B_CYCLE_R_V2 = (PREAMBLE + "ex:n a skos:Concept ; skos:broader ex:r2 .\nex:r2 a skos:Concept ; skos:broader ex:r .\n"
                + member("r", "n") + member("k", "r2") + member("m", "k") + condition("walk", required=["r"]))
C_ABOVE_X_V2 = (PREAMBLE + "ex:n a skos:Concept ; skos:broader ex:a .\nex:a a skos:Concept ; skos:broader ex:t .\n"
                + member("t") + member("b", "a") + member("x", "n", "b") + condition("walk", required=["t"], excluded=["x"]))
EXPECTED = {
    "b_cycle_R v2": (B_CYCLE_R_V2, "r", {"r": "Permitted", "k": "Denied", "m": "Denied", "outside": "Undetermined"}),
    "c_above_X_via_nonmember v2": (C_ABOVE_X_V2, "t", {"t": "Permitted", "b": "Denied", "x": "Denied", "outside": "Undetermined"}),
}
BELOW = re.compile(r"\(\?candidate IN \(<([^<>]+)>\) \|\| EXISTS \{ (GRAPH <[^<>]+>) \{ \?candidate (<[^<>]+>)\+ \?target \} FILTER \(\?target IN \(<[^<>]+>\)\) \}\)")


def decide(data: Graph, text: str, engine: str, published: bool = True) -> Dict[str, str]:
    asked = Graph()
    asked += data
    for name, concept in everyone(data).items():
        asked.add((EX[f"q-{name}"], RDF.type, ELG.Question))
        asked.add((EX[f"q-{name}"], ELG.forCondition, EX.walk))
        asked.add((EX[f"q-{name}"], ELG.candidateConcept, concept))
    return {str(row.question).rsplit("/q-", 1)[1]: str(row.decision) for row in run_query(asked, text, engine=engine, published=published)}


class RequiredConceptWithNoLinkTests(unittest.TestCase):
    def test_the_compiled_spelling_is_right_on_oxigraph_and_rdflib(self) -> None:
        # ECC1M-03
        for name, (text, _, expected) in EXPECTED.items():
            data = graph(HEADER + text)
            plan = compile_concept_condition(data, EX.walk)
            self.assertEqual(reference(data, plan, everyone(data)), expected, "the reference evaluator gives the benchmark's decisions")
            for engine in ("oxigraph", "rdflib"):
                with self.subTest(name, engine=engine):
                    self.assertEqual(decide(data, query_text(plan), engine), expected)

    def test_zero_or_more_steps_to_the_constant_is_wrong_on_oxigraph(self) -> None:
        # ECC1M-03
        """The spelling the compiler must never write. It denies the required concept itself on Oxigraph
        (TSD-08), so a compiler that wrote it would fail the test above."""
        for name, (text, required, expected) in EXPECTED.items():
            with self.subTest(name):
                data = graph(HEADER + text)
                wrong, count = BELOW.subn(r"EXISTS { \2 { ?candidate \3* <\1> } }", query_text(compile_concept_condition(data, EX.walk)))
                self.assertGreaterEqual(count, 1)
                decisions = decide(data, wrong, "oxigraph")
                self.assertEqual(decisions[required], "Denied")
                self.assertEqual({name: decision for name, decision in decisions.items() if name != required},
                                 {name: decision for name, decision in expected.items() if name != required})

    def test_before_publication_a_member_below_is_not_found(self) -> None:
        # ECC1M-06
        """A reader of a store in which the version is not published finds no link, which is why publication writes the graph."""
        data = graph(HEADER + PREAMBLE + member("r") + member("x", "r") + condition("walk", required=["r"]))
        text = query_text(compile_concept_condition(data, EX.walk))
        for engine in ("oxigraph", "rdflib"):
            with self.subTest(engine=engine):
                self.assertEqual(decide(data, text, engine)["x"], "Permitted")
                self.assertEqual(decide(data, text, engine, published=False)["x"], "Denied")


class CyclicSchemeTests(unittest.TestCase):
    TEXT = HEADER + PREAMBLE + member("a", "b") + member("b", "a") + member("c")

    def test_exact_exclusions_only_decides_as_the_reference_does(self) -> None:
        data = graph(self.TEXT + condition("exact", excluded=["a"], strategy="ExactMatch"))
        plan = compile_concept_condition(data, EX.exact)
        compiled = ask(data, plan, everyone(data))
        self.assertEqual(compiled, reference(data, plan, everyone(data)))
        self.assertEqual((compiled["a"], compiled["b"], compiled["outside"]), ("Denied", "Permitted", "Undetermined"))

    def test_hierarchical_over_the_same_scheme_is_refused(self) -> None:
        data = graph(self.TEXT + condition("hier", excluded=["a"]))
        with self.assertRaises(IRCompileError):
            compile_concept_condition(data, EX.hier)


if __name__ == "__main__":
    unittest.main()
