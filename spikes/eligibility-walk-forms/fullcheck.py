# SPDX-License-Identifier: MPL-2.0
"""ECC-1e. Run from the repository root: mise exec -- python spikes/eligibility-walk-forms/fullcheck.py <engine>
Today's query vs a FULL-graph oracle (what the SPARQL path semantics should return), per engine. Isolates engine path bugs (TSD-104) from the scheme-law gap."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure as M
from mork_compilers.engines import run_query
eng=sys.argv[1]
for case in M.small_cases()+[c for c in M.scale_cases() if c.name in ("S3_cycle_via_nonmember","S3b_cycle_on_X","S0_no_stray")]:
    full=lambda c,k:case.below(c,"full") if k=="b" else case.above(c,"full")
    bx=set().union(*[full(x,"b") for x in case.X]) if case.X else set()
    br=set().union(*[full(r,"b") for r in case.R]); ax=set().union(*[full(x,"a") for x in case.X]) if case.X else set()
    t={m:("Denied" if m in bx else ("Undetermined" if m in ax else "Permitted") if m in br else "Denied") for m in case.members}
    res=M.decisions(run_query(case.g,M.render(case),engine=eng))
    print(eng,case.name,"today-vs-fullgraph-oracle wrong:",M.wrong(res,t))
