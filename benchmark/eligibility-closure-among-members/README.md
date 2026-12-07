<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Closure among a scheme's members

A benchmark under [ADR-A124](../../docs/architecture/decisions/ADR-A124-benchmark-root.md). It writes the closure among a scheme's members on dotNetRDF, Oxigraph and Jena ARQ with a generated update, run when a scheme version is published, holds the closure to its law and decides an eligibility condition from it. It supports option (d) of the question ECC-Q18, where the closure among members lives, and the finding behind its use of `MINUS` is TSD-146 in the triple-stores domain.

## What it measures

Each scheme version's statements sit in a graph of the version. Publishing writes `?m ex:withinAmongMembers ?a`, where `?a` is `?m` or is reached from it by `skos:broader` steps through members only, into a staging graph:

1. One update writes each member to itself.
2. One update adds a step up among members, `MINUS` the pairs already written, repeated until a round adds nothing.
3. One `MOVE` makes the staging graph the version's closure graph.

Four `ASK` queries state the law: reflexive, closed under a step among members, members only, and grounded. The hierarchical decision of ECC-1g then reads the closure. The schemes are the eleven hand schemes of ECC-1e and a tree of 9,000 members, seven deep, as a plain tree, with stray links through non-members and with a cycle through a non-member. Each also has a second version with one member removed and one link moved.

## Pass criterion

On each engine, for every scheme and its second version:
- the closure equals the walk among members, computed apart
- no law is broken and no staging graph remains
- every member's decision is the reference's
- publishing the second version leaves the first version's closure and decisions as they were

On the hand schemes, each law's `ASK` must also catch a pair taken out or put in for it. **A wrong result fails the check. Time never does.**

## Run it

```bash
mise run check:eligibility-closure-among-members                       # the hand schemes and the 9,000-member tree on three engines, about 6 minutes
ECC_CLOSURE_QUICK=1 mise run check:eligibility-closure-among-members   # a tree of 900 members
```

It is never a dependency of `check`. The task builds the dotNetRDF and Jena testkits ([ADR-A157](../../docs/architecture/decisions/ADR-A157-dotnetrdf-conformance-engine.md), [ADR-A125](../../docs/architecture/decisions/ADR-A125-test-support-tooling.md)) and runs the check's own tests first, on every engine. rdflib is left out. The timings go to `report.md` and `report.json` here, which are generated and git-ignored. The report's first line carries the date and the versions of Python, rdflib, dotNetRDF, the .NET runtime, pyoxigraph and Jena ARQ.

dotNetRDF's kit copies the dataset at each update, so its publish time includes one copy a round. The relation `ex:withinAmongMembers` is a stand-in until ECC-Q18 names it.

| File | Role |
|---|---|
| `check.py` | the schemes, the reference walk, the write path, the law, the decision, the pass criterion and the report |
| `test_check.py` | the check's own tests: it passes on a right result, and fails on a write path that stops early, a publish that leaves its staging graph and a law that never reports |
