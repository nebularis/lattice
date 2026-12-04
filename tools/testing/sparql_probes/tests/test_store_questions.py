# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""
The open store questions a third engine could answer, on rdflib, Oxigraph, Jena and dotNetRDF (MSC-5, ADR-A157, TSD-15, TSD-16, TSD-17, TSD-18, TSD-34, TSD-54, TSD-55, TSD-81, TSD-88, TSD-89, TSD-90, TSD-91).

Every probe states what each engine returns, so a divergence shows and an engine that changes shows too. Test IDs are MSC5-nn. An engine that is
not available here is skipped, and ``SPARQL_PROBES_REQUIRED=1`` makes MSC5-12 fail instead.
"""

from __future__ import annotations

import os
import unittest
import warnings

from rdflib import Dataset, Literal

from sparql_probes.engines import REGISTRY, available

AVAILABLE = available()
ENGINES = tuple(engine for engine in REGISTRY if AVAILABLE[engine])
XSD = "http://www.w3.org/2001/XMLSchema#"


def run_quads(engine: str, nquads: str, text: str) -> list[tuple]:
    """``text`` run on ``engine`` over ``nquads``, as one tuple of N3 strings per solution, in the engine's order, None for unbound."""
    if engine == "rdflib":
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            dataset = Dataset()
            dataset.parse(data=nquads, format="nquads")
            return [tuple(None if v is None else v.n3() for v in row) for row in dataset.query(text)]
    if engine == "oxigraph":
        import pyoxigraph as ox

        store = ox.Store()
        store.load(input=nquads.encode(), format=ox.RdfFormat.N_QUADS)
        return [tuple(None if v is None else str(v) for v in solution) for solution in store.query(text)]
    if engine == "dotnetrdf":
        from lattice_testing_dotnetrdf import DotNetRdfStore

        with DotNetRdfStore() as store:
            store.load(nquads)
            variables, solutions = store.solutions(text)
            return [tuple(None if solution.get(v) is None else solution[v].n3() for v in variables) for solution in solutions]
    from lattice_testing_jena import JenaStore

    with JenaStore() as store:
        store.load(nquads)
        variables, solutions = store.solutions(text)
        return [tuple(None if solution.get(v) is None else solution[v].n3() for v in variables) for solution in solutions]


def integer(n: int) -> str:
    return f'"{n}"^^<{XSD}integer>'


def quads(*rows: tuple) -> str:
    return "".join(" ".join(row) + " .\n" for row in rows)


G15 = quads(*[(f"<urn:s{i}>", "<urn:p>", f"<urn:o{i}>", "<urn:g2>") for i in (1, 2, 3)], ("<urn:a>", "<urn:p>", "<urn:b>", "<urn:g1>"), ("<urn:c>", "<urn:p>", "<urn:d>", "<urn:g1>"))
G16 = quads(*[("<urn:c>", "<urn:p>", f"<urn:o:{i}>", "<urn:g>") for i in (2, 10, 1)])
G34 = quads(
    ("<urn:v3>", "<urn:prev>", "<urn:v2>", "<urn:g>"),
    ("<urn:v2>", "<urn:prev>", "<urn:v1>", "<urn:g>"),
    ("<urn:v1>", "<urn:cp>", "<urn:t>", "<urn:g>"),
    ("<urn:v1>", "<urn:has>", "<urn:a>", "<urn:g>"),
    ("<urn:v1>", "<urn:has>", "<urn:b>", "<urn:g>"),
    ("<urn:v2>", "<urn:drops>", "<urn:a>", "<urn:g>"),
    ("<urn:v2>", "<urn:adds>", "<urn:c>", "<urn:g>"),
)
Q34 = """SELECT ?m WHERE { GRAPH <urn:g> {
  { SELECT ?cp WHERE { ?cp <urn:cp> ?t } }
  <urn:v3> <urn:prev>* ?w . ?w <urn:prev>* ?cp .
  { ?w <urn:has> ?m } UNION { ?w <urn:adds> ?m }
  FILTER NOT EXISTS { ?x <urn:drops> ?m ; <urn:prev> ?z . ?z <urn:prev>* ?w . <urn:v3> <urn:prev>* ?x }
} }"""


class SubSelectAndOrderingTests(unittest.TestCase):
    def test_a_sub_select_does_not_see_an_outer_binding_except_on_rdflib(self) -> None:
        # MSC5-01: TSD-15, the count with ?s bound outside the sub-select. The specification says 3.
        q = "SELECT ?c WHERE { VALUES ?s { <urn:s1> } { SELECT (COUNT(*) AS ?c) WHERE { GRAPH <urn:g2> { ?s <urn:p> ?o } } } }"
        expected = {"rdflib": [(integer(1),)], "oxigraph": [(integer(3),)], "jena": [(integer(3),)], "dotnetrdf": [(integer(3),)]}
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, G15, q), expected[engine])

    def test_a_sub_select_inside_graph_reads_that_graph_everywhere(self) -> None:
        # MSC5-02: TSD-15, the count inside GRAPH <urn:g1>
        q = "SELECT ?c WHERE { GRAPH <urn:g1> { { SELECT (COUNT(*) AS ?c) WHERE { ?s ?p ?o } } } }"
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, G15, q), [(integer(2),)])

    def test_min_and_max_over_iris_are_iris_except_on_rdflib(self) -> None:
        # MSC5-03: TSD-16. Both choose by the IRI text, so urn:o:10 sorts before urn:o:2
        q = "SELECT (MIN(?o) AS ?l) (MAX(?o) AS ?h) WHERE { GRAPH <urn:g> { <urn:c> <urn:p> ?o } }"
        expected = {"rdflib": [('"urn:o:1"', '"urn:o:2"')], "oxigraph": [("<urn:o:1>", "<urn:o:2>")], "jena": [("<urn:o:1>", "<urn:o:2>")], "dotnetrdf": [("<urn:o:1>", "<urn:o:2>")]}
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, G16, q), expected[engine])

    def test_iri_of_min_of_str_is_an_iri_everywhere(self) -> None:
        # MSC5-04: TSD-16, the form the merge-rewrite uses
        q = "SELECT (IRI(MIN(STR(?o))) AS ?l) WHERE { GRAPH <urn:g> { <urn:c> <urn:p> ?o } }"
        # dotNetRDF returns the value once for each of the three rows and not once for the group (TSD-83)
        expected = {"dotnetrdf": [("<urn:o:1>",)] * 3}
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, G16, q), expected.get(engine, [("<urn:o:1>",)]))

    def test_a_chain_of_arithmetic_is_grouped_from_the_left(self) -> None:
        # MSC5-05: TSD-17, on the installed versions. A division of integers is a decimal, whose lexical form an engine chooses
        q = "SELECT ((10 - 3 + 2) AS ?a) ((10 - 3 - 2) AS ?b) ((8 / 4 / 2) AS ?c) WHERE {}"
        for engine in ENGINES:
            with self.subTest(engine=engine):
                [(a, b, c)] = run_quads(engine, "", q)
                self.assertEqual((a, b), (integer(9), integer(5)))
                self.assertEqual(float(c.split('"')[1]), 1.0)

    def test_count_distinct_over_a_long_and_an_integer_term(self) -> None:
        # MSC5-06: TSD-18, a VALUES row of 1^^long and 1^^integer. Oxigraph canonicalises both to integer
        q = f'SELECT (COUNT(DISTINCT ?o) AS ?n) WHERE {{ VALUES ?o {{ "1"^^<{XSD}long> "1"^^<{XSD}integer> }} }}'
        expected = {"rdflib": 2, "oxigraph": 1, "jena": 2, "dotnetrdf": 2}
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, "", q), [(integer(expected[engine]),)])

    def test_dividing_integers_gives_a_decimal_except_on_dotnetrdf(self) -> None:
        # MSC5-13: TSD-87. The operator mapping (§17.3) gives the quotient of two integers as an xsd:decimal, and dotNetRDF gives an xsd:integer when it divides exactly
        q = "SELECT ((8 / 4 / 2) AS ?c) ((1 / 4) AS ?d) WHERE {}"
        expected = {"dotnetrdf": (f'"1"^^<{XSD}integer>', f'"0.25"^^<{XSD}decimal>')}
        for engine in ENGINES:
            with self.subTest(engine=engine):
                [(c, d)] = run_quads(engine, "", q)
                self.assertEqual(float(d.split('"')[1]), 0.25)
                if engine in expected:
                    self.assertEqual((c, d), expected[engine])
                else:
                    self.assertTrue(c.endswith(f"^^<{XSD}decimal>") or engine == "rdflib", (engine, c))


class ExistsInGraphTests(unittest.TestCase):
    def test_not_exists_in_a_graph_block_with_a_sub_select_and_a_union_tests_the_blocks_graph(self) -> None:
        # MSC5-07: TSD-34, the Jena half of TSD-Q19. rdflib's answer depends on the hash seed, so it is not asserted here
        for engine in ENGINES:
            if engine == "rdflib":
                continue
            with self.subTest(engine=engine):
                self.assertEqual(sorted(run_quads(engine, G34, Q34)), [("<urn:b>",), ("<urn:c>",)])

    def test_the_same_query_without_the_sub_select_gives_the_same_members_on_jena_and_oxigraph(self) -> None:
        # MSC5-08: the control, the sub-select replaced by a pattern
        q = Q34.replace("{ SELECT ?cp WHERE { ?cp <urn:cp> ?t } }", "?cp <urn:cp> ?t .")
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(sorted(run_quads(engine, G34, q)), [("<urn:b>",), ("<urn:c>",)])


class ParsingTests(unittest.TestCase):
    def test_a_blank_node_label_loaded_twice_is_one_node_only_where_the_loader_asks(self) -> None:
        # MSC5-09: TSD-54. Each engine's N-Quads loader is given the same line twice. Jena's own default is a fresh node per parse (Bn.java in the Validation Pack), and the kit asks for labels to be kept
        line = '_:b <urn:p> "x" .\n'
        count = "SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE { ?s <urn:p> ?o }"
        for engine, nodes in {"rdflib": 1, "oxigraph": 2, "jena": 1, "dotnetrdf": 1}.items():
            if engine not in ENGINES:
                continue
            with self.subTest(engine=engine):
                if engine == "rdflib":
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        dataset = Dataset()
                        dataset.parse(data=line, format="nquads")
                        dataset.parse(data=line, format="nquads")
                        self.assertEqual(int(next(iter(dataset.query(count)))[0]), nodes)
                elif engine == "oxigraph":
                    import pyoxigraph as ox

                    store = ox.Store()
                    for _ in range(2):
                        store.load(input=line.encode(), format=ox.RdfFormat.N_QUADS)
                    self.assertEqual(int(next(iter(store.query(count)))[0].value), nodes)
                elif engine == "dotnetrdf":
                    from lattice_testing_dotnetrdf import DotNetRdfStore

                    with DotNetRdfStore() as store:
                        store.load(line)
                        store.load(line)
                        self.assertEqual(int(store.select(count)[0]["n"]), nodes)
                else:
                    from lattice_testing_jena import JenaStore

                    with JenaStore() as store:
                        store.load(line)
                        store.load(line)
                        self.assertEqual(int(store.select(count)[0]["n"]), nodes)

    def test_rdflib_n3_writes_a_multi_line_literal_in_triple_quotes_which_n_quads_refuses(self) -> None:
        # MSC5-10: TSD-55. rdflib's n3() is Notation3 and not N-Quads. The N-Triples serialiser escapes the newline
        text = Literal("a\nb")
        self.assertEqual(text.n3(), '"""a\nb"""')
        line = f"<urn:s> <urn:p> {text.n3()} .\n"
        if "oxigraph" in ENGINES:
            import pyoxigraph as ox

            with self.assertRaises(SyntaxError):
                ox.Store().load(input=line.encode(), format=ox.RdfFormat.N_QUADS)
        if "jena" in ENGINES:
            from lattice_testing_jena import JenaError, JenaStore

            with JenaStore() as store, self.assertRaises(JenaError):
                store.load(line)
        if "dotnetrdf" in ENGINES:
            from lattice_testing_dotnetrdf import DotNetRdfError, DotNetRdfStore

            with DotNetRdfStore() as store, self.assertRaises(DotNetRdfError):
                store.load(line)
        from rdflib import Graph, URIRef

        graph = Graph()
        graph.add((URIRef("urn:s"), URIRef("urn:p"), text))
        self.assertIn(r'"a\nb"', graph.serialize(format="nt"))

    def test_max_and_min_over_a_group_with_an_unbound_row(self) -> None:
        # MSC5-11: TSD-Q21's remainder. Max over {2, no value}: rdflib 2, Oxigraph and Jena unbound. Min over the same: unbound on Oxigraph and Jena
        q = "SELECT (MAX(?y) AS ?mx) (MIN(?y) AS ?mn) WHERE { VALUES ?y { 2 UNDEF } }"
        # dotNetRDF skips the row with no value as rdflib does for Max, and Min is unbound, one of the two readings the specification allows (TSD-43)
        expected = {"oxigraph": (None, None), "jena": (None, None), "dotnetrdf": (integer(2), None)}
        for engine in ENGINES:
            with self.subTest(engine=engine):
                rows = run_quads(engine, "", q)
                if engine == "rdflib":
                    self.assertEqual(rows[0][0], integer(2))
                else:
                    self.assertEqual(rows, [expected[engine]])

    def test_every_engine_is_available_where_all_are_required(self) -> None:
        # MSC5-12
        if os.environ.get("SPARQL_PROBES_REQUIRED") == "1":
            self.assertEqual(ENGINES, REGISTRY)


class DotNetRdfDepartureTests(unittest.TestCase):
    """Where dotNetRDF 3.5.2 departs from the specification and the other engines (ADR-A157, decision 5). Each probe records what every engine returns, so dotNetRDF's
    result is an expectation with its finding and an engine that changes shows. Test IDs are MSC5-14 to MSC5-24."""

    DATA = quads(("<urn:s>", "<urn:p>", '"1"', "<urn:g>"), ("<urn:s>", "<urn:q>", '"3"', "<urn:g>"), ("<urn:s>", "<urn:p>", '"2"'), ("<urn:s>", "<urn:q>", '"4"'))

    def test_a_group_with_only_a_filter_joined_with_a_pattern_that_matches_nothing_has_no_solution_except_on_dotnetrdf(self) -> None:
        # MSC5-14: TSD-81. Join(Z, no solutions) has no solutions (§18.5 algebra), and dotNetRDF returns the one empty solution, so a guard written as the first group fails open
        for text in ('SELECT * WHERE { { FILTER(true) } ?s ?p "nomatch" }', 'SELECT * WHERE { { FILTER(true) } GRAPH <urn:g> { ?s ?p "nomatch" } }'):
            for engine in ENGINES:
                with self.subTest(engine=engine, text=text):
                    self.assertEqual(run_quads(engine, self.DATA, text), [(None, None)] if engine == "dotnetrdf" else [])

    def test_a_filter_after_a_ground_match_in_a_graph_block_does_not_hide_a_later_pattern_that_fails_except_on_dotnetrdf(self) -> None:
        # MSC5-15: TSD-81, the second form. Without the FILTER, or with the failing pattern first, dotNetRDF agrees
        failing = 'SELECT * WHERE { GRAPH <urn:g> { <urn:s> <urn:q> "3" . <urn:s> <urn:p> "nomatch" FILTER(true) } }'
        control = 'SELECT * WHERE { GRAPH <urn:g> { <urn:s> <urn:q> "3" . <urn:s> <urn:p> "nomatch" } }'
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, self.DATA, failing), [()] if engine == "dotnetrdf" else [])
                self.assertEqual(run_quads(engine, self.DATA, control), [])

    def test_encode_for_uri_percent_encodes_the_string_except_on_dotnetrdf_which_returns_a_language_tag(self) -> None:
        # MSC5-16: TSD-82. The ENCODE_FOR_URI function (§17.4.3, functions on strings) percent-encodes every character that is not unreserved, "/" and ":" included. dotNetRDF returns a literal with no text whose language tag is the string
        for engine in ENGINES:
            with self.subTest(engine=engine):
                text = 'SELECT (ENCODE_FOR_URI("a b/c:d") AS ?e) WHERE {}'
                if engine == "dotnetrdf":
                    from lattice_testing_dotnetrdf import DotNetRdfStore

                    with DotNetRdfStore() as store:
                        binding = store._query(text, None)["result"]["results"]["bindings"][0]["e"]
                    self.assertEqual((binding["value"], binding["xml:lang"]), (None, "a%20b/c:d"))
                else:
                    self.assertEqual(run_quads(engine, "", text), [('"a%20b%2Fc%3Ad"',)])

    def test_a_bind_straight_after_a_triple_pattern_is_refused_only_by_dotnetrdf(self) -> None:
        # MSC5-17: TSD-86. The grammar's GroupGraphPatternSub allows a GraphPatternNotTriples after a TriplesBlock with no "."
        text = "SELECT ?s WHERE { ?s ?p ?o BIND(1 AS ?x) }"
        for engine in ENGINES:
            with self.subTest(engine=engine):
                if engine == "dotnetrdf":
                    from lattice_testing_dotnetrdf import DotNetRdfError

                    with self.assertRaises(DotNetRdfError):
                        run_quads(engine, self.DATA, text)
                    self.assertEqual(len(run_quads(engine, self.DATA, text.replace("?o BIND", "?o . BIND"))), 2)
                else:
                    self.assertEqual(len(run_quads(engine, self.DATA, text)), 2)

    def test_an_aggregate_inside_an_expression_makes_one_group_except_on_dotnetrdf(self) -> None:
        # MSC5-18: TSD-83. COUNT(*) + 1 over two default-graph triples is one row, and dotNetRDF returns it once for each solution
        text = "SELECT (COUNT(*) + 1 AS ?n) WHERE { ?s ?p ?o }"
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, self.DATA, text), [(integer(3),)] * (2 if engine == "dotnetrdf" else 1))

    def test_count_distinct_over_no_rows_is_zero_except_on_dotnetrdf(self) -> None:
        # MSC5-19: TSD-83. It is unbound as well where a group has rows and every one leaves the counted variable unbound, so a HAVING over it drops the group on dotNetRDF
        text = "SELECT (COUNT(DISTINCT ?o) AS ?n) WHERE { ?s <urn:none> ?o }"
        grouped = 'SELECT ?s (COUNT(DISTINCT ?o) AS ?n) WHERE { ?s <urn:p> ?v OPTIONAL { ?s <urn:none> ?o } } GROUP BY ?s %s'
        for engine in ENGINES:
            with self.subTest(engine=engine):
                self.assertEqual(run_quads(engine, self.DATA, text), [(None,)] if engine == "dotnetrdf" else [(integer(0),)])
            with self.subTest(engine=engine, form="grouped"):
                self.assertEqual(run_quads(engine, self.DATA, grouped % ""), [("<urn:s>", None if engine == "dotnetrdf" else integer(0))])
            with self.subTest(engine=engine, form="having"):
                self.assertEqual(run_quads(engine, self.DATA, grouped % "HAVING (COUNT(DISTINCT ?o) != 5)"), [] if engine == "dotnetrdf" else [("<urn:s>", integer(0))])
            with self.subTest(engine=engine, control="no DISTINCT"):
                # the control: without DISTINCT the count of an unbound variable is 0 on every engine, so the departure is DISTINCT's
                self.assertEqual(run_quads(engine, self.DATA, grouped.replace("DISTINCT ", "") % ""), [("<urn:s>", integer(0))])

    def test_a_filter_that_names_no_variable_does_not_hide_a_later_ground_pattern_that_fails_except_on_dotnetrdf(self) -> None:
        # MSC5-20: TSD-81, the widened form. A ground match and then a ground failure in a GRAPH block make the group empty whatever filter follows. dotNetRDF returns one row for a filter that names no variable
        # (true, EXISTS or NOT EXISTS over ground triples) when a BIND follows the block. The controls are a filter that is false, a NOT EXISTS that names a variable, and no filter, and dotNetRDF agrees on them
        head = 'SELECT ?x WHERE { GRAPH <urn:g> { <urn:s> <urn:q> "3" . <urn:s> <urn:p> "nomatch" %s } BIND(1 AS ?x) }'
        fires = ("FILTER(true)", 'FILTER EXISTS { <urn:s> <urn:q> "3" }', 'FILTER NOT EXISTS { <urn:s> <urn:z> "t" }')
        controls = ("FILTER(false)", "FILTER NOT EXISTS { <urn:s> <urn:z> ?o }", "")
        for engine in ENGINES:
            for filt in fires:
                with self.subTest(engine=engine, filter=filt):
                    self.assertEqual(run_quads(engine, self.DATA, head % filt), [(integer(1),)] if engine == "dotnetrdf" else [])
            for filt in controls:
                with self.subTest(engine=engine, control=filt):
                    self.assertEqual(run_quads(engine, self.DATA, head % filt), [])

    def test_a_filter_in_optional_that_names_a_bind_over_an_unbound_variable_passes_except_on_dotnetrdf(self) -> None:
        # MSC5-21: TSD-88. The filter of an OPTIONAL is a condition of the left join and sees ?l from the left side (the algebra's LeftJoin). ?l is 1 whichever way it is bound, so the filter passes
        # and ?o is "4". dotNetRDF leaves ?o unbound when the BIND names ?u, which nothing binds, and agrees when the BIND is a constant or names a variable that is bound
        template = 'SELECT ?l ?o WHERE { ?s <urn:p> ?v . BIND(%s AS ?l) OPTIONAL { ?s <urn:q> ?o FILTER(?l = 1) } }'
        for engine in ENGINES:
            for bound in ("1", "STRLEN(?v)"):
                with self.subTest(engine=engine, bind=bound):
                    rows = run_quads(engine, self.DATA, template % bound)
                    self.assertEqual([r[1] for r in rows], ['"4"'])
            with self.subTest(engine=engine, bind="COALESCE(?u, 1)"):
                self.assertEqual(run_quads(engine, self.DATA, template % "COALESCE(?u, 1)"), [(integer(1), None if engine == "dotnetrdf" else '"4"')])

    def test_a_bind_can_be_followed_by_a_pattern_that_uses_its_variable_except_on_dotnetrdf(self) -> None:
        # MSC5-22: TSD-89. BIND ends the pattern before it, and a pattern after it may use the variable it introduced, which the grammar allows. dotNetRDF refuses the query when the BIND names a variable that
        # nothing binds, and in a second form with a variable that is bound, with another message. It accepts a BIND of a constant, and a BIND of a bound variable in the first form of the controls
        forms = {
            "unbound, triple": ('SELECT ?g ?s WHERE { BIND(COALESCE(?x, "2") AS ?g) ?s <urn:p> ?g }', [('"2"', "<urn:s>")], "Cannot create an Extend"),
            "unbound, graph": ("SELECT DISTINCT ?g ?s WHERE { BIND(COALESCE(?x, <urn:g>) AS ?g) GRAPH ?g { ?s <urn:p> ?o } }", [("<urn:g>", "<urn:s>")], "Cannot create an Extend"),
            "bound, both ends variable": ('SELECT ?g ?s WHERE { ?s <urn:p> ?x . BIND(STR(?x) AS ?g) ?s <urn:p> ?g }', [('"2"', "<urn:s>")], "previously been used in the Query"),
        }
        controls = {
            "bound, constant subject": '<urn:s> <urn:p> ?x . BIND(STR(?x) AS ?g) ?s <urn:p> ?g',
            "constant": 'BIND("2" AS ?g) ?s <urn:p> ?g',
        }
        for engine in ENGINES:
            for name, (text, expected, message) in forms.items():
                with self.subTest(engine=engine, form=name):
                    if engine == "dotnetrdf":
                        from lattice_testing_dotnetrdf import DotNetRdfError

                        with self.assertRaisesRegex(DotNetRdfError, message):
                            run_quads(engine, self.DATA, text)
                    else:
                        self.assertEqual(sorted(run_quads(engine, self.DATA, text)), expected)
            for name, pattern in controls.items():
                with self.subTest(engine=engine, control=name):
                    self.assertEqual(run_quads(engine, self.DATA, f"SELECT ?g ?s WHERE {{ {pattern} }}"), [('"2"', "<urn:s>")])

    PATH_DATA = quads(("<urn:n6>", "<urn:a>", "<urn:n7>"), ("<urn:n7>", "<urn:b>", "<urn:n8>"), ("<urn:n8>", "<urn:c>", "<urn:n9>"))

    def test_a_sequence_path_of_three_steps_ending_in_an_optional_step_does_not_reach_the_node_after_an_earlier_step_except_on_dotnetrdf(self) -> None:
        # MSC5-23: TSD-90. n6 a/b/c? ?o reaches n8 and n9 (c? is zero or one step) and never n7, which is one step in. With ?o bound by VALUES or named by a FILTER, dotNetRDF also returns n7, and n6, the start. The two-step path,
        # the free ?o and the path in a sub-select are controls on which dotNetRDF agrees
        forms = ("SELECT DISTINCT ?o WHERE {{ VALUES ?o {{ <urn:{node}> }} <urn:n6> {path} ?o }}", "SELECT DISTINCT ?o WHERE {{ <urn:n6> {path} ?o FILTER(?o = <urn:{node}>) }}")
        for engine in ENGINES:
            for form in forms:
                for path in ("<urn:a>/<urn:b>/<urn:c>?", "<urn:a>/<urn:b>/<urn:c>*"):
                    for node, correct in (("n7", False), ("n6", False), ("n8", True)):
                        with self.subTest(engine=engine, form=form, path=path, node=node):
                            rows = run_quads(engine, self.PATH_DATA, form.format(node=node, path=path))
                            self.assertEqual(rows, [(f"<urn:{node}>",)] if correct or engine == "dotnetrdf" else [])
            with self.subTest(engine=engine, control="the path in a sub-select"):
                text = "SELECT ?o WHERE { VALUES ?o { <urn:n7> } { SELECT ?o WHERE { <urn:n6> <urn:a>/<urn:b>/<urn:c>? ?o } } }"
                self.assertEqual(run_quads(engine, self.PATH_DATA, text), [])
            with self.subTest(engine=engine, form="filter not exists"):
                # the form a generated guard takes, with ?o bound by the outer pattern. dotNetRDF finds every node reachable and returns no row
                text = "SELECT DISTINCT ?s WHERE { ?s ?p ?o FILTER NOT EXISTS { <urn:n6> <urn:a>/<urn:b>/<urn:c>? ?s } }"
                data = self.PATH_DATA + quads(("<urn:n1>", "<urn:t>", '"x"'))
                self.assertEqual(sorted(run_quads(engine, data, text)), [] if engine == "dotnetrdf" else [("<urn:n1>",), ("<urn:n6>",), ("<urn:n7>",)])
                self.assertEqual(sorted(run_quads(engine, data, text.replace("FILTER NOT EXISTS", "MINUS"))), [("<urn:n1>",), ("<urn:n6>",), ("<urn:n7>",)])
            with self.subTest(engine=engine, control="two steps"):
                text = "SELECT ?o WHERE { VALUES ?o { <urn:n7> } <urn:n6> <urn:a>/<urn:b>? ?o }"
                self.assertEqual(run_quads(engine, self.PATH_DATA, text), [("<urn:n7>",)])
            with self.subTest(engine=engine, control="free object"):
                text = "SELECT ?o WHERE { <urn:n6> <urn:a>/<urn:b>/<urn:c>? ?o }"
                self.assertEqual(sorted(run_quads(engine, self.PATH_DATA, text)), [("<urn:n8>",), ("<urn:n9>",)])

    def test_an_empty_group_as_a_union_branch_has_one_empty_solution_except_on_dotnetrdf(self) -> None:
        # MSC5-24: TSD-91. { } is the empty group, whose one solution is the identity of a join, and a union has the solutions of both branches. { A } UNION { } has the solutions of A and one empty one. rdflib agrees with Oxigraph and Jena,
        # and drops a row that is wholly unbound (TSD-10), so each query here projects a variable that is bound. dotNetRDF adds no row for the empty branch when the other branch has solutions
        cases = {
            "one match and an empty branch": ('SELECT ?s ?x WHERE { ?s <urn:p> "2" { ?x <urn:q> ?z } UNION { } }', [('<urn:s>', '<urn:s>'), ('<urn:s>', None)], [('<urn:s>', '<urn:s>')]),
            "two empty branches": ('SELECT (COUNT(*) AS ?n) WHERE { { } UNION { } }', [(integer(2),)], [(integer(0),)]),
            "a branch that has a bind": ('SELECT (COUNT(*) AS ?n) WHERE { ?s <urn:p> "2" { ?x <urn:q> ?z } UNION { BIND(1 AS ?w) } }', [(integer(2),)], [(integer(2),)]),
        }
        for engine in ENGINES:
            for name, (text, expected, dotnetrdf) in cases.items():
                with self.subTest(engine=engine, case=name):
                    rows = sorted(run_quads(engine, self.DATA, text), key=lambda row: tuple(str(v) for v in row))
                    self.assertEqual(rows, dotnetrdf if engine == "dotnetrdf" else expected)


if __name__ == "__main__":
    unittest.main()
