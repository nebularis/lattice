# SPDX-License-Identifier: MPL-2.0
"""The two proposed rdflib fixes, TSD-143 (evalLeftJoin) and TSD-144 (evalPart).
Python imports a module named sitecustomize at start-up, so putting this folder on PYTHONPATH loads them into any Python started afterwards.
Set RDFLIB_PATCH_SAY=1 to see a line when they load."""
try:
    import rdflib.plugins.sparql.evaluate as ev
except Exception:
    ev = None
if ev is not None:
    _released_eval_part = ev.evalPart
    def evalPart(ctx, part):
        if part.name != "BGP":
            return _released_eval_part(ctx, part)
        remaining, ordered, known = list(part.triples), [], set()
        while remaining:
            best = min(remaining, key=lambda t: sum(1 for n in t if ctx[n] is None and n not in known))
            remaining.remove(best); ordered.append(best)
            known.update(n for n in best if ctx[n] is None)
        return ev.evalBGP(ctx, ordered)
    def evalLeftJoin(ctx, join):
        for a in ev.evalPart(ctx, join.p1):
            ok = False
            c = ctx.thaw(a)
            for b in ev.evalPart(c, join.p2):
                if ev._ebv(join.expr, b.merge(a).forget(ctx)):
                    ok = True
                    yield b.merge(a)
            if not ok:
                p1_vars = join.p1._vars
                if p1_vars is None or not any(
                    ev._ebv(join.expr, b.merge(a).forget(ctx)) for b in ev.evalPart(ctx.thaw(a.remember(p1_vars)), join.p2)
                ):
                    yield a
    ev.evalPart = evalPart
    ev.evalLeftJoin = evalLeftJoin
    import os
    if os.environ.get("RDFLIB_PATCH_SAY"): print("rdflib patches loaded")
