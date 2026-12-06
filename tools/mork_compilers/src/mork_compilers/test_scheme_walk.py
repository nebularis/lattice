# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""
A hierarchy relation walked over the whole graph against the same relation among a scheme's
members (L9, L11). A link through a concept outside the scheme must not place one member below
or above another, so the plan lists the members the query's walk would wrongly reach and the
query excludes them. Every compiled decision is compared with the reference evaluator, built
from the graph's own links.
"""

from __future__ import annotations

import unittest
import warnings
from dataclasses import replace
from typing import Dict, List

from rdflib import Graph, URIRef
from rdflib.namespace import SKOS

from reference_eligibility.denotation import Scheme, decide_concept_match
from reference_eligibility.kernel import DENIED, PERMITTED, UNDETERMINED

from .eligibility_ir import (
    EXCEPTION_WARNING_THRESHOLD,
    ConceptPlan,
    ExceptionListWarning,
    IRCompileError,
    compile_concept_condition,
)
from .namespaces import MORK
from .sparql_backend import compile_query_template
from .test_hierarchical_conditions import EX, HEADER, ask, graph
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
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("x", "r") + member("m", "n") + "ex:n skos:broader ex:r .\n"
                + condition("below-required", required=["r"]))
        data = graph(HEADER + text)
        plan = compile_concept_condition(data, EX["below-required"])
        self.assertEqual(plan.below_exceptions, ((EX.r, (EX.m,)),))
        decisions = self.check(text, "below-required")
        self.assertEqual(decisions["m"], "Denied")
        self.assertEqual(decisions["x"], "Permitted")

    def test_excluded_concept_reached_only_through_a_non_member_below(self) -> None:
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("e", "r") + member("m", "r", "n") + "ex:n skos:broader ex:e .\n"
                + condition("below-excluded", required=["r"], excluded=["e"]))
        data = graph(HEADER + text)
        plan = compile_concept_condition(data, EX["below-excluded"])
        self.assertEqual(plan.below_exceptions, ((EX.e, (EX.m,)),))
        decisions = self.check(text, "below-excluded")
        self.assertEqual(decisions["m"], "Permitted")
        self.assertEqual(decisions["e"], "Denied")

    def test_excluded_concept_reached_only_through_a_non_member_above(self) -> None:
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("c", "r") + member("e", "r", "n") + "ex:n skos:broader ex:c .\n"
                + condition("above-excluded", required=["r"], excluded=["e"]))
        data = graph(HEADER + text)
        plan = compile_concept_condition(data, EX["above-excluded"])
        self.assertEqual(plan.above_exceptions, ((EX.e, (EX.c,)),))
        decisions = self.check(text, "above-excluded")
        self.assertEqual(decisions["c"], "Permitted", "L11 does not apply, c is not above e among members")

    def test_a_cycle_through_a_non_member_that_returns_to_a_member(self) -> None:
        text = (PREAMBLE + OUTSIDE_N + member("r") + member("x", "r") + member("a", "n") + member("b", "a")
                + "ex:n skos:broader ex:a , ex:r .\n" + condition("loop", required=["r"]))
        data = graph(HEADER + text)
        plan = compile_concept_condition(data, EX["loop"])
        self.assertEqual(dict(plan.below_exceptions)[EX.r], (EX.a, EX.b))
        decisions = self.check(text, "loop")
        self.assertEqual((decisions["a"], decisions["b"]), ("Denied", "Denied"))


class NoExceptionTests(unittest.TestCase):
    def test_links_among_members_leave_the_query_as_it_was(self) -> None:
        from .test_hierarchical_conditions import DIAGNOSES

        data = graph(DIAGNOSES)
        plan = compile_concept_condition(data, EX["solid-tumour-arm"])
        self.assertEqual((plan.below_exceptions, plan.above_exceptions), ((), ()))
        bare = replace(plan, below_exceptions=(), above_exceptions=())
        self.assertEqual(query_text(plan), query_text(bare))

    def test_a_stray_link_changes_the_query(self) -> None:
        text = HEADER + PREAMBLE + OUTSIDE_N + member("r") + member("x", "r") + member("m", "n") + "ex:n skos:broader ex:r .\n" + condition("k", required=["r"])
        data = graph(text)
        plan = compile_concept_condition(data, EX.k)
        self.assertNotEqual(query_text(plan), query_text(replace(plan, below_exceptions=(), above_exceptions=())))


class ExceptionWarningTests(unittest.TestCase):
    def stray(self, count: int) -> Graph:
        text = HEADER + PREAMBLE + OUTSIDE_N + member("r") + "ex:n skos:broader ex:r .\n" + condition("many", required=["r"])
        text += "".join(member(f"m{i}", "n") for i in range(count))
        return graph(text)

    def test_more_than_the_threshold_warns(self) -> None:
        with self.assertWarns(ExceptionListWarning):
            plan = compile_concept_condition(self.stray(EXCEPTION_WARNING_THRESHOLD + 1), EX.many)
        self.assertEqual(len(dict(plan.below_exceptions)[EX.r]), EXCEPTION_WARNING_THRESHOLD + 1)

    def test_the_threshold_itself_does_not_warn(self) -> None:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            compile_concept_condition(self.stray(EXCEPTION_WARNING_THRESHOLD), EX.many)
        self.assertEqual([w for w in caught if issubclass(w.category, ExceptionListWarning)], [])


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
