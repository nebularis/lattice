# SPDX-License-Identifier: MPL-2.0
"""ECC-1m. Run from the repository root: mise exec -- python spikes/eligibility-walk-forms/links_missing_or_stale.py

What a caller sees on Oxigraph when a scheme version's member links graph was never written, or is stale."""
import re

import pyoxigraph as ox
from rdflib import Graph, RDF
from mork_compilers.eligibility_ir import compile_concept_condition
from mork_compilers.namespaces import ELG
from mork_compilers.test_scheme_walk import EX, HEADER, PREAMBLE, member, condition, graph, query_text, reference, everyone
from vocabulary.member_links import law_checks, publication_update

S = EX.s
BASE = PREAMBLE + member("t") + member("r", "t") + member("k", "r") + member("m", "k") + member("x", "r") + member("y", "x") + condition("walk", required=["r"], excluded=["x"])
P = "PREFIX ex: <%s> PREFIX skos: <http://www.w3.org/2004/02/skos/core#> " % str(EX)
CASES = {
    "never written": (False, ""),
    "written, nothing changed": (True, ""),
    "stale, member n added below k": (True, "INSERT DATA { ex:n a skos:Concept ; skos:inScheme ex:s ; skos:broader ex:k }"),
    "stale, m moved from below k to below the excluded x": (True, "DELETE DATA { ex:m skos:broader ex:k } ; INSERT DATA { ex:m skos:broader ex:x }"),
    "stale, k no longer a member": (True, "DELETE DATA { ex:k skos:inScheme ex:s }"),
}
print("pyoxigraph", ox.__version__)
data = graph(HEADER + BASE)
plan = compile_concept_condition(data, EX.walk)
text = query_text(plan)
plain = re.sub(r"GRAPH <[^<>]+> \{ ([^{}]+) \}", r"\1 .", text)
assert plain != text and "GRAPH" not in plain
names = sorted(list(everyone(data)) + ["n"])
print("| Case | Reading | " + " | ".join(names) + " | V7 too-many | V7 too-few |")
print("|---|---|" + "---|" * (len(names) + 2))
for case, (publish, change) in CASES.items():
    store = ox.Store()
    asked = Graph(); asked += data
    for name in names:
        q = EX[f"q-{name}"]
        asked.add((q, RDF.type, ELG.Question)); asked.add((q, ELG.forCondition, EX.walk)); asked.add((q, ELG.candidateConcept, EX[name]))
    store.load(asked.serialize(format="nt").encode(), format=ox.RdfFormat.N_TRIPLES)
    if publish:
        store.update(publication_update(S))
    if change:
        store.update(P + change)
    now = Graph(); now.parse(data=b"".join(ox.serialize([ox.Triple(q.subject, q.predicate, q.object) for q in store.quads_for_pattern(None, None, None, ox.DefaultGraph())], format=ox.RdfFormat.N_TRIPLES) for _ in [0]), format="nt")
    truth = reference(now, plan, {name: EX[name] for name in names})
    run = lambda t: {str(s["question"].value).rsplit("/q-", 1)[1]: s["decision"].value for s in store.query(t)}
    law = {name: bool(store.query(check)) for name, check in law_checks(S).items()}
    for reading, got in (("reference evaluator", truth), ("compiled, links graph", run(text)), ("plain walk", run(plain))):
        cells = [got.get(n, "no row") + ("" if got.get(n) == truth[n] else " **wrong**") for n in names]
        print(f"| {case} | {reading} | " + " | ".join(cells) + f" | {law['too-many']} | {law['too-few']} |")
