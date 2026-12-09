<!-- SPDX-License-Identifier: MPL-2.0 -->

# Eligibility's reference semantics (track B1/B2)

A hand-written, independent Python reference for Eligibility's logic kernel and denotation
(`ontology/eligibility/README.md` §6, laws L9-L17), differentially tested against
`tools/mork_compilers`' SPARQL and SHACL backends, for the formal-methods epic's track B
([sketch](../../../docs/developer/sketches/formal-methods-track-b.md),
[plan](../../../docs/developer/plans/formal-methods-track-b.md),
[ADR-A-FM3](../../../docs/architecture/decisions/ADR-A-FM3-reference-evaluator-home-and-scope.md)).

## What this is, and is not

- **`kernel.py`** is a direct port of `tools/proofs/eligibility/KernelLaws.thy`'s statements
  (`or3`, `and3`, `neg3`, `decision_leq`, and `Eligibility.thy`'s `some_value`/`every_value`) —
  same names, same case tables, restated in Python so Eligibility's compilers have an independent
  oracle to be checked against. Track E already proved TA1 (`or3`/`and3` monotone in both
  arguments) and TA2 (`neg3` involutive, monotone, fixes `Undetermined`) of the Isabelle original;
  this module is verified by test (`tests/test_kernel.py`), reproducing the same claims by
  exhaustive enumeration over the three-valued domain where the domain is small enough to make
  that a complete check, not merely an example.
- **`denotation.py`** is the single-candidate decision procedure for `elg:ExactMatch`, `elg:SetMembership` and `elg:HierarchicalMatch` (laws L9-L12, L14, L22, and L25 for no candidate or several), and the set-reading and negation composition on top of it (L15, L16), deciding on completeness only for a binding that names a closure (L17, ADR-A105). `decide_condition_with_reliance` also reports whether that decision relied on the closure (HQ6a2-Q3). L9, L11 and L14 are stated over the ordering of one hierarchy relation, the condition's own (`elg:hierarchyRelation`, `skos:broader` when it names none). `Scheme.over` builds a scheme from the links of that one relation, and the differential tests build it from the graph's links of the named relation, not from the compiler's plan, so a compiler that walked another relation would disagree. It was written directly from `ontology/eligibility/README.md` §6's law prose, then cross-checked against `tools/mork_compilers/src/mork_compilers/eligibility_ir.py`'s `_expand` function only to confirm no case was missed — not copied from it. `_expand` is what every compiler backend (SPARQL, SHACL, SWRL, OWL) ultimately reads (directly or via its "Expanded" form, ADR-A89), so an independent reference that imported it would be comparing `_expand` against itself: B2's differential tests would never be able to catch a mistake in `_expand` shared by every backend.
- **`decide_set_comparison`** (L18) decides each tested value against the reference values (`decide_member`), then reads the outcomes as every value for Subset, some value for Intersects and some value negated for Disjoint, under the tested set's closure. `decide_set_comparison_with_reliance` also reports which closures decided. `TestSetComparisonSweep` runs 48 cases (three comparisons, both closures each, exact and hierarchical match, negated or not) against SPARQL and SHACL, builds the scheme from the graph's part-of links, and checks the compilers' `?closure` column against the reliance.
- **Refusals.** `decide_concept_match` raises `Refused`, naming the law, for a condition with exclusions only and no contract (L19) and for hierarchical match over a scheme with a cycle (L9), and `decide_set_comparison` for the second. An exact condition over a cyclic scheme decides.
- **Reasons.** Each decision function has a `_with_reason` form that also returns the one reason an Undetermined decision gives, an `elg:UndeterminedReason` by its local name, and `None` for Permitted and Denied. `REASON_ORDER` is the order `ontology/eligibility/README.md` 5.1 states beside its decision table (ADR-A158 decision 11), and where several reasons hold a decision gives the first of it. The reasons are written from that list and from each reason's definition, never from the compilers' `?diagnostic` column, so the reference and the compiled SPARQL are two readings of a reason. A condition that needs its scheme, under hierarchical match or with exclusions only, whose contract's bindings resolve to none gives `NoApplicableBinding` before its values are looked at, whatever its reading, and `decide_condition` takes `unresolved` to say so. A set reading gives the reason of an Undetermined value it read, the first of the order where its values give several, else `MissingCandidate` where it read none, else `NoClosureLicence`. A hierarchical condition bound to no contract is Undetermined with no reason, since the layer names none and every compiler refuses it. `tests/test_differential.py` compares the reasons with the compiled SPARQL's over the fixtures and sweeps, and the conformance corpus compares both with each expected reason (`tools/phase8_conformance.py`).
- **Profiles.** `decide_profile` combines its conditions' decisions by strong Kleene conjunction under `AllRequired` and disjunction under `AnySufficient` (L24), a condition no question answers being decided over no value (L25). The layer states the order of reasons for one condition. For a profile with several Undetermined conditions `decide_profile` gives the first of the order among their reasons, which ADR-A158 decision 11 implies and no law states, and the compiled SPARQL gives another reason there (ECC-Q20 in the [conformance sketch](../../../docs/developer/sketches/eligibility-conformance.md)).
- **Removal laws.** L20 and L21, what removing a candidate, its membership or a link cannot do to a condition that is not negated, are checked by `tests/test_removal_laws.py` over every scheme of a few concepts.
- **Not implemented here**: `elg:IntervalContainment` (L4-L5 and L23, a different plan kind, `IntervalPlan`, not in track B1's scope per the plan), evidence-path reading from RDF, and the static constraints on a profile (L6-L8). B1 decides a condition's outcome from already-extracted Python values (candidates, required/excluded sets, a scheme's membership and ordering), not from an `rdflib.Graph` — reading a condition's own declarations out of RDF is `tools/mork_compilers`' job (`eligibility_ir.py`), and `tests/test_differential.py` (B2) is where this reference meets that extraction, for differential testing against the real compilers. The conformance runner reads a corpus case's concept conditions from the case's own statements for the same functions, never from a compiled plan.
- **`tests/test_differential.py`** (B2) runs `decide_concept_match` against `tools/mork_compilers`' compiled SPARQL (executed, not inspected as text) and SHACL (validated with pySHACL), reusing that package's own fixtures (`DIAGNOSES`, `ENTITLEMENT`) and one real Eligibility example (`ontology/eligibility/examples/flat-scheme-lending.ttl`), rather than duplicating them. Found, and fixed in `denotation.py`: the first version of `decide_concept_match` never checked whether a candidate was a member of the resolved scheme at all (L9's "restricted to that scheme's members"), so a candidate entirely outside the scheme could be wrongly Denied instead of Undetermined — caught by comparing against the compilers' own `elg:OutsideScheme` handling, the reason an independent oracle exists.
- **Never runs against the live graph** (ADR-A-FM3, restating epic principle E3). This package is a test-time oracle only, imported by its own tests, by B2's differential-test suite and by the conformance corpus's runner, which is a check, never by a runtime path.

## What each tested backend is claimed to preserve (B2.1)

The differential harness tests two of the four compiler backends (`tools/mork_compilers`'
SPARQL and SHACL), by design (track B's sketch §3): SWRL and OWL refuse more than this harness
exercises, by their own documented restrictions, and are out of scope until they do not. Each
tested backend projects the reference's three-valued `{Permitted, Denied, Undetermined}` result
differently, and the projection each one is claimed to preserve is stated here, not left implicit:

- **SPARQL**, executed with **rdflib** (the engine the differential harness actually runs
  against, not a production store — a different engine's semantics, for example around `IF`,
  `COUNT` over unbound values, or blank-node handling, is untested by this harness), preserves the
  full three-valued result directly: the compiled query's own result column names one of
  `Permitted`, `Denied` or `Undetermined` (`exe:` individuals), so the comparison is exact, with
  no projection at all.
- **SHACL**, validated with **pySHACL**, is a conformance check, not a three-valued query: it
  reports conforms/does-not-conform plus a results graph. The compiled shapes encode the
  three-valued result as structure (an admitted-members list, an undetermined-members list;
  `shacl_backend.py`'s own `admitted`/`undetermined` lists), which `tools/mork_compilers`' own
  `shacl()` test helper reads back into the same three-valued vocabulary this harness compares
  against — so what is actually tested is that reconstruction agreeing with the reference, not raw
  SHACL conformance alone.

## Adjudication log (B2.1)

Every reference/compiler disagreement this harness has found gets a record here: which side was
wrong, and the normative citation that settled it — never "the compiler says so" alone, since
correcting the reference by reading the compiler's own implementation erodes the independence the
reference exists to provide.

| Found | Disagreement | Which side was wrong | Normative citation |
|---|---|---|---|
| B2 (2026-10-07) | a candidate outside the resolved scheme entirely, under hierarchical match | the reference (`decide_concept_match` checked ancestry but never scheme membership) | L9: "restricted to that scheme's members," `ontology/eligibility/README.md` §6 |
| B2 (2026-10-07) | `SingleValue` reading with more than one candidate | the reference (took `values[0]` regardless of count) | the compiler's own SPARQL template (`elg:SeveralCandidates`) at the time — **recorded here as a reminder that this adjudication's citation is weaker than the others**: it was settled by reading the implementation, not a README law, and should be revisited if `ontology/eligibility/README.md` is ever extended to state `SingleValue`'s several-candidates case directly |
| B2.2 (2026-10-09) | hierarchical match with no resolved scheme at all | the reference (fell through to the unmatched-required branch and returned Denied) | L9 (amended 2026-10-09: "a condition... with no resolved scheme at all has no closure to test a candidate against, and is undetermined for every candidate"), `ontology/eligibility/README.md` §6 |



```bash
mise exec -- python -m pip install -e ./tools/reference/eligibility[test]
mise exec -- python -m pytest tools/reference/eligibility/tests -q
```
