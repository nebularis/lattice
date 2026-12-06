<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1g, the forms a long walk switches to

**Slice:** ECC-1g
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decision 9, and ECC-Q17 in the [sketch](../sketches/eligibility-conformance.md)

## Invariant

A form the plan switches to above 100 exceptions keeps L9's walk among members on every conformance engine, and costs no more than the `NOT IN` list it replaces. This slice measures the two forms ECC-Q17 keeps and changes no code.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1G-01 | Given the eleven small schemes of ECC-1e, with stray links, cycles through a non-member and exclusions above and below, when each form decides every member on four engines, then it agrees with the walk among members | L4 | each form keeps L9 | the closure right on every engine, the unrolled walk right on Oxigraph, Jena and dotNetRDF and wrong on rdflib | positive and negative |
| ECC1G-02 | Given the tree of 9,000 members with 0 to 6,266 exceptions, when each form decides every member, then it agrees with the walk among members | L7 | the same at scale | the closure right on every engine | positive |
| ECC1G-03 | Given the same tree, when each form is timed, then the closure's time does not grow with the exceptions | L7 | the cost of the switch | the table in the sketch under ECC-Q17 | positive |
| ECC1G-04 | Given an `OPTIONAL` holding a sub-select and a `FILTER` on an outer variable, when run on rdflib and Oxigraph, then rdflib drops the match | L4 | the store finding behind the unrolled walk's wrong answers | TSD-143 reproduces | negative |

## One command

None. The measurement runs from scripts kept out of the repository, as ECC-1e's and ECC-1f's did, and its numbers are in the sketch under ECC-Q17.

## Artefacts to inspect

- the measurement under ECC-Q17 and the question ECC-Q18 in the sketch
- TD-276, Surface's rule form of a closure
- TSD-143 in the triple-stores domain

## Deliberate non-coverage

- The closure was written into the data graph, not a named graph of its own, and by Python rather than a generated write path. ECC-Q18 decides where it lives.
- Only one shape of tree was measured, seven deep. A deeper or wider vocabulary changes the closure's size, members times their ancestors.
- The unrolled walk was tried in three forms of `EXISTS` and one sub-select. A form every engine evaluates well may exist.
- rdflib's run of the unrolled walk on the large tree was stopped after nine hours, so it has no time.

## Handoff

Built 2026-12-06. No code changed, so no check covers it beyond the pre-commit hook over the staged change, which ran clean. The measurement ran on macOS arm64 with rdflib 7.6.0, pyoxigraph 0.5.13, Jena ARQ 5.1.0 through the SPARQL testkit and dotNetRDF 3.5.2.

## Results

Filled at verification.
