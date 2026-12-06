<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1f, the cost of long exception lists

**Slice:** ECC-1f
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** [ADR-A158](../../architecture/decisions/ADR-A158-eligibility-conformance-corpus.md), decision 9

## Invariant

A compiled hierarchical walk with exceptions gives the walk among members on every engine, whatever the length of its `NOT IN` lists, and what a long list costs to parse, to run and to send is measured rather than assumed. The slice changes no code. It measures, and records what it finds in the sketch under ECC-Q12 and in PDD-27.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1F-01 | Given the peril vocabularies as shipped, when every concept of each scheme is required and excluded at once, then the plan lists no exception | L7 | a clean vocabulary compiles to today's query | 0 exceptions | positive |
| ECC1F-02 | Given the cause scheme with one member dropped and its links kept, when its top concepts are required and excluded, then the exceptions are at most 29 | L7 | a stray link costs what lies below it | at most 29 | positive |
| ECC1F-03 | Given 9,000 members with 85-byte IRIs and 0 to 6,266 exceptions, when rdflib, Oxigraph, Jena and dotNetRDF run today's query and the query with exceptions, then the latter agrees with the walk among members on every candidate | L7 | L9 on every conformance engine at 571 KB | 0 wrong with exceptions | positive |
| ECC1F-04 | Given the same queries on an empty graph, when each engine runs them, then the parse cost is recorded | L7 | the cost of the text alone | the table in the sketch | positive |
| ECC1F-05 | Given an embedded Fuseki 6.2, when the 114 KB and 571 KB queries are sent by GET, POST form and POST body, then each POST is answered and the 571 KB GET is refused with 414 | L7 | how a long query reaches a store | the outcomes in the sketch | positive and negative |

## One command

None in the repository. The measurement and the Fuseki probe are scripts kept out of it, as ECC-1e's was, and their numbers are in the sketch under ECC-Q12.

## Artefacts to inspect

- the ECC-1f table under ECC-Q12 in `docs/developer/sketches/eligibility-conformance.md`
- PDD-27 in `docs/developer/pending-design-decisions.md`

## Deliberate non-coverage

- Only Fuseki was sent the queries over HTTP, embedded, with no proxy. A deployment's stores and proxies are what PDD-27 waits for.
- The trees are generated, of one shape, so the crossing points are measured points, not bounds.
- The plan still only warns above 100 exceptions. Whether it refuses above a size is PDD-27.

## Handoff

Built 2026-12-06 and ready for the maintainer to commit. Nothing in the code changed, so no check task covers it. The pre-commit hook ran over the change.

## Results

Filled at verification.
