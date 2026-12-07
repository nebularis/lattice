<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1h, the closure among members written on dotNetRDF

**Slice:** ECC-1h
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decision 9, and ECC-Q18 in the [sketch](../sketches/eligibility-conformance.md)

## Invariant

ECC-Q18's option (d) holds on dotNetRDF 3.5.2. A generated write path in Core SPARQL 1.1, run when a scheme version is published, writes the closure among the version's members that L9's walk gives, its law can be checked by queries, a decision read from it is right, and publishing a later version leaves an earlier one's closure and decisions as they were. This slice measures and changes no code.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1H-01 | Given the eleven small schemes of ECC-1e, with stray links and cycles, when the write path publishes each, then the closure equals the walk among members computed apart and the four laws hold | L4 | the write path keeps L9 | no pair missing or extra, no law broken | positive |
| ECC1H-02 | Given each small closure, when a pair is taken out or put in against each law, then that law's `ASK` reports it, and none does once it is restored | L4 | the law can fail | every law caught its break | negative |
| ECC1H-03 | Given the tree of 9,000 members in eight variants, when the write path publishes each, then the closure equals the walk and the decision is right for every member | L7 | the same at scale | 63,413 triples each, no wrong decision | positive |
| ECC1H-04 | Given each scheme published, when a second version with a member removed and a link moved is published, then its closure is right and the first version's closure and decisions are unchanged | L4 | a version's closure is its own | both hold for all nineteen schemes | positive |
| ECC1H-05 | Given the rounds written into a staging graph, when one `MOVE` publishes it, then the version's graph holds the closure and no staging graph remains | L4 | a reader sees no closure or all of it | equal on the eleven small schemes | positive |
| ECC1H-06 | Given the step written with `FILTER NOT EXISTS` in place of `MINUS`, when it runs on trees of 250 to 9,000 nodes, then its time grows quadratically | L7 | the store finding behind the choice of `MINUS` | TSD-146 reproduces | negative |

## One command

None. The proof runs from scripts kept out of the repository, as ECC-1e's to ECC-1g's did, and its numbers are in the sketch under ECC-Q18. Since ECC-1i it runs as `mise run check:eligibility-closure-among-members`, and the scripts are in `spikes/eligibility-walk-forms/`.

## Artefacts to inspect

- the measurement under ECC-Q18 in the sketch
- TSD-146 in the triple-stores domain

## Deliberate non-coverage

- The derived relation is `ex:withinAmongMembers`, a stand-in. Its name, its place in Vocabulary and the graph a version's closure lives in are for the slice that builds option (d), once ECC-Q18 is answered.
- The proof ran through the SPARQL testkit, which copies the dataset at each update, as TSD-140's snapshot does. A reader beside the publishing writer was not run, and rests on TSD-135 for SPARQL beside SPARQL and on TSD-140's lock where the graph API reads.
- Only one shape of tree was measured, seven deep. The rounds grow with the depth and each round's cost with the closure.
- A scheme with a cycle among its members publishes a closure, which the laws accept. Whether a hierarchical condition over it is refused is ECC-Q15's, answered (b), and is not tested here.
- During the diagnosis, an `OPTIONAL` with a `FILTER` on an outer variable and `!BOUND` gave 8,996 rows where `MINUS` and the reference gave 8,994. It is not in the write path and was not reduced.

## Handoff

Built 2026-12-07. No code changed, so no check covers it beyond the pre-commit hook over the staged change. The proof ran on macOS arm64 with dotNetRDF 3.5.2 through the SPARQL testkit on .NET 10.

## Results

Filled at verification.
