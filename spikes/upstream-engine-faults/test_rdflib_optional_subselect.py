# SPDX-License-Identifier: MPL-2.0
"""TSD-143. Standalone. The sub-select case fails "as released" on rdflib 7.6.0 and passes patched.
Run from this folder: mise exec -- python -m pytest test_rdflib_optional_subselect.py"""
import pytest
from rdflib import Graph
import rdflib.plugins.sparql.evaluate as ev

DATA = """@prefix e: <http://example.org/> . e:a e:p e:x . e:b e:p e:x . e:a e:q e:x ."""
QUERIES = {
    "triple pattern": "SELECT ?c ?hit WHERE { ?c e:p e:x . OPTIONAL { ?hit e:q e:x FILTER (?hit = ?c) } }",
    "sub-select": "SELECT ?c ?hit WHERE { ?c e:p e:x . OPTIONAL { { SELECT DISTINCT ?hit WHERE { ?hit e:q e:x } } FILTER (?hit = ?c) } }",
}

def patched_left_join(ctx, join):
    # SPARQL 1.1 section 18.5: LeftJoin keeps merge(m1, m2) where the expression holds on the merged solution.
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

@pytest.fixture(params=["as released", "patched"])
def mode(request, monkeypatch):
    if request.param == "patched":
        monkeypatch.setattr(ev, "evalLeftJoin", patched_left_join)
    return request.param

@pytest.mark.parametrize("name", list(QUERIES))
def test_optional_filter_sees_the_outer_variable(mode, name):
    g = Graph(); g.parse(data=DATA, format="turtle")
    rows = sorted((str(r.c), r.hit and str(r.hit)) for r in g.query("PREFIX e: <http://example.org/>\n" + QUERIES[name]))
    assert rows == [("http://example.org/a", "http://example.org/a"), ("http://example.org/b", None)]
