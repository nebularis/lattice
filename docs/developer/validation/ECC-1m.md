<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1m, the links graph built

**Slice:** ECC-1m
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), its addendum of 2026-12-09, decisions 14 to 18, Proposed, and ECC-Q17 to ECC-Q19 in the [sketch](../sketches/eligibility-conformance.md)

## Invariant

A hierarchical decision walks among a scheme's members (L9). Every compiled hierarchical concept condition walks inside the member links graph of its scheme version, which holds a triple exactly when the version's statements hold it, its predicate is `skos:broader` or a declared sub-property, and both ends are members (Vocabulary's law V7). One generated update writes the graph. The path has one spelling, one step or more ending at a variable tested by `IN`, with the concept itself an equality, the spelling rule of TSD-148, and one function of the compiler writes it, so a path of zero or more steps to a constant (wrong on Oxigraph, TSD-08), one step and then any number (slow on Jena) and a path ending at a constant inside `EXISTS` (TSD-112) cannot be compiled. The compiled query holds no exception list, so a link through a non-member leaves its text as it was.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1M-01 | Given a hierarchical condition with required and excluded concepts, alone and inside a profile, when it is compiled, then every path over the relation is inside the links graph, takes one step or more and ends at a variable tested by `IN` | L1 | one spelling | `PathSpellingTests.test_every_path_over_the_hierarchy_has_the_one_spelling` | positive |
| ECC1M-02 | Given the same compiled texts, then none holds `<r>*`, `<r>/<r>*` or a path ending at a constant | L1 | no failing spelling | `test_no_failing_spelling_is_compiled` | negative |
| ECC1M-03 | Given `b_cycle_R v2` and `c_above_X_via_nonmember v2`, whose required concept has no link among members, when the compiled query runs on Oxigraph and rdflib, then each decision is the reference evaluator's. When the same query is respelled `<r>*` to the constant, Oxigraph denies the required concept itself | L4 | the spelling is right where the wrong one fails | `RequiredConceptWithNoLinkTests`, two tests | positive and negative |
| ECC1M-04 | Given a scheme and the same scheme with a link through a non-member, when each is compiled, then the two query texts are equal | L1 | no list grows with the data | `test_a_stray_link_leaves_the_query_as_it_was` | positive |
| ECC1M-05 | Given a member below a required or excluded concept only through a non-member, above an excluded one only through a non-member, and a cycle through a non-member, when the compiled query decides, then it agrees with the reference evaluator | L4 | L9 | `StrayLinkTests`, four tests | negative |
| ECC1M-06 | Given a scheme version whose links graph is not written, when the compiled query runs, then a member below the required concept is Denied | L4 | what ECC-Q27 records | `test_before_publication_a_member_below_is_not_found` | negative |
| ECC1M-07 | Given a scheme with members, non-members, a declared sub-property and a second version, when the generated update runs on rdflib, then the graph equals the links among members, only the relations asked for are written, and the other version's graph is as it was | L4 | V7, one graph a version | `tools/vocabulary/tests/test_member_links.py`, its first three tests and `test_publishing_one_version_leaves_another_as_it_was` | positive |
| ECC1M-08 | Given a published version, then both checks of V7 are false. Given a triple through a non-member, of another predicate or absent from the statements, then `too-many` is true. Given a link taken out, or no publication, then `too-few` is true | L4 | the law can fail | the five law tests of the same file | positive and negative |
| ECC1M-09 | Given two scheme IRIs, then their graph names differ. Given text that would end an IRI, then it is refused | L1 | the generated text is safe (PRI-55) | `test_the_graph_name_is_injective_in_the_scheme`, `test_text_that_would_end_an_iri_is_refused` | negative |
| ECC1M-10 | The update and both checks of V7 on pyoxigraph, with a triple too many and a link too few | L4 | V7 off rdflib | `test_member_links_oxigraph.py`, four tests | positive and negative |
| ECC1M-11 | Given the corpus, with e3, e5, e7, e7b, e10a and e10b unchanged in their case and expected files, when the runner reads each through the compiled SPARQL and SHACL, then every decision is as expected | L5 | the readings agree | `mise run check:conformance-corpus` exits 0 | positive |
| ECC1M-12 | Given a profile over a hierarchical condition, when the SHACL shapes decide it from the plan's expansion, then they agree with the SPARQL reading | L4 | a reading that cannot name a graph | `test_profiles.py::ProfileTests::test_shacl_agrees_with_sparql`, `test_evidence_bindings.py::BoundShaclTests::test_profile_shapes_agree_with_sparql` | positive |
| ECC1M-13 | Given the benchmark's 28 scheme versions, when the generated update, V7's checks, the plain walk, the `NOT IN` list and the links form run in one harness on rdflib, Oxigraph, Jena ARQ and dotNetRDF, then every links graph, law check and decision of the links form is right | L7 | the form on four engines | the spike exits 0 and prints its closing line | positive |

## One command

```bash
mise run check:mork-compilers && mise run check:vocabulary && mise run check:reference-eligibility && mise run check:conformance-corpus && mise run check:mork-compilers-conformance
```

ECC1M-13 is a measurement, run on demand, about twenty minutes with rdflib.

```bash
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/links_beside_walk.py oxigraph jena dotnetrdf rdflib
```

## Artefacts to inspect

- `tools/vocabulary/src/vocabulary/member_links.py`, the graph's name, the update and the law's two checks
- `_walk` and `_hierarchical_decision` in `tools/mork_compilers/src/mork_compilers/sparql_backend.py`, the one place a path over a hierarchy is written, and `_expanded_decision` for the shapes
- `run_query` in `tools/mork_compilers/src/mork_compilers/engines.py`, which publishes each scheme version a query reads
- section 5.3 and law V7 in `ontology/vocabulary/README.md`
- ECC-Q20 to ECC-Q28 in the status record, the choices built and not yet ratified

## Deliberate non-coverage

- A hierarchical set comparison's walk, which still reads the whole graph with `<r>*` between two variables (TD-275).
- Surface's closure rule, which walks `<basis>*` to a variable (TD-276), and the class tests `rdf:type/rdfs:subClassOf*` to a constant in `mork_rdf` and in the evidence path of this compiler. None is a walk over a scheme, and none was changed.
- Running the update where a store publishes a vocabulary (TD-281), and a guard for a graph not yet written (ECC-Q27).
- V7's checks on Jena ARQ and dotNetRDF in a test suite. The measurement runs them there, and the suites run them on rdflib and Oxigraph.
- A corpus case that names V7. The corpus's cases name semantic laws, and V7 is a static constraint.
- The reasoner tests, which skip where the reasoning testkit is not built.
- A release of Vocabulary. The change is noted under Unreleased, and the release moves at the merge.

## Handoff

Built 2026-12-09, on macOS arm64 with Python 3.14, rdflib 7.6.0, pyoxigraph 0.5.13, Jena ARQ 5.1.0 and dotNetRDF 3.5.2 on .NET 10.0.15. `mise run check:mork-compilers` gave 202 passed and 9 skipped on Oxigraph, the skips being the reasoner tests, whose testkit is not built in this checkout. `mise run check:mork-compilers-conformance` gave 202 passed and 9 skipped on each of rdflib, Jena and dotNetRDF. `mise run check:vocabulary` gave 31 passed, `mise run check:reference-eligibility` 96 passed, and `mise run check:conformance-corpus` exited 0 with 14 Eligibility cases, 70 decisions compared and held at level 1 and 9 reasons at level 2, and its own 13 tests passed, with no case or expected file changed. `check:wording-assembler` (20 passed), `check:workers` (414 passed), `check:python-root` (356 tests), `check:import-guard`, `check:ontology-catalog`, `check:formal-freshness` and `check:identifiers` exited 0, and Vocabulary's README extracts unchanged.

ECC1M-13 ran in full and exited 0. All 112 rows, 28 scheme versions on four engines, had the links graph equal to the links among members, both law checks false, and no wrong decision from the links graph. The figures are in the sketch under ECC-Q19, "Measured 2026-12-09, ECC-1m".

Two checks do not pass, neither from this slice's files. `mise run check:ontology-versioning -- --base-ref main` asks for a release, since release members changed on this branch before this slice and Vocabulary's spec changes here, and the release moves at the merge. `mise run check:knowledge` fails one test on four questions of other units, VR-Q1, VR-Q3, VR-Q6 and WPG-Q1, answered more than thirty days ago with a rule and not promoted.

The choices the answers did not settle are ECC-Q20 to ECC-Q28 in the status record, for the maintainer.

## Results

Filled at verification.
