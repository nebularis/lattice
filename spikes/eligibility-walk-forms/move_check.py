# SPDX-License-Identifier: MPL-2.0
"""ECC-1h. Run from the repository root: mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/move_check.py
The staged publish: rounds write <g>/staging, one MOVE makes <g>. Checks MOVE on dotNetRDF gives the same closure, and leaves no staging."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prove_d as P
from rdflib import URIRef
with P.DotNetRdfStore() as st:
    for case in P.small_cases():
        st.reset(); s = URIRef(f"{P.SCHEME}-{case.name}-v1"); g = URIRef(f"{s}/closure"); stg = URIRef(f"{g}/staging")
        P.load(st, case, s); case.scheme = s
        P.publish(st, stg, s)
        before_move = len(P.written(st, g))
        st.update(f"MOVE <{stg}> TO <{g}>")
        got = P.written(st, g); left = len(P.written(st, stg))
        broken = [k for k, q in P.laws(g, s).items() if st.ask(q)]
        print(json.dumps(dict(case=case.name, before_move=before_move, after=len(got), equal=got == P.reference(case), staging_left=left, laws_broken=broken)))
