<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1k, the walk among members from a graph of their links

**Slice:** ECC-1k
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** ECC-Q17, ECC-Q18 and ECC-Q19 in the [sketch](../sketches/eligibility-conformance.md), and PDD-27

## Invariant

A hierarchical decision walks among a scheme's members (L9). A graph that holds only the links whose two ends are members gives that walk to a property path with no list of exceptions and no closure, at one triple a link, provided the path is spelled so that every engine evaluates it rightly. The slice measures that, puts ECC-Q17 and ECC-Q18 again around it, and builds nothing in a tool or a layer.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1K-01 | Given the benchmark's 14 schemes and the second version of each, when one update writes each version's links graph on Oxigraph, Jena ARQ and dotNetRDF, then each graph equals the links among members computed apart, and version 1's is unchanged after version 2 | L4 | the derived graph is the links among members | the column "(e) equal" is `True` in all 84 rows, and the last line reports version 1 unchanged | positive |
| ECC1K-02 | Given the same, when each member is decided with the path ending at a variable tested by `IN`, then every decision equals the walk among members | L4 | L9 on every engine | the first "wrong" column is 0 in all 84 rows, exit 0 | positive |
| ECC1K-03 | Given the same, when the path is `skos:broader*` to the constant with no equality, then Oxigraph denies a required concept that has no link among members | L4 | the check can tell a wrong spelling | the last (e) "wrong" column is 1 for `b_cycle_R v2` and `c_above_X_via_nonmember v2` on Oxigraph | negative |
| ECC1K-04 | Given the versions whose members each have one parent and no cycle, when interval labels decide, then every decision is right on each engine | L4 | (f) is right where it applies | the (f) "wrong" column is 0 wherever (f) ran | positive |

## One command

```bash
mise exec dotnet@10.0 -- python spikes/eligibility-walk-forms/member_links.py
```

Run from the repository root. It takes about six minutes, most of it Jena on the `p/p*` spelling, and exits 1 if a links graph or a decision of the generated spelling is wrong.

## Artefacts to inspect

- `spikes/eligibility-walk-forms/member_links.py` and the row for it in that folder's README
- the sketch, ECC-Q17's options (e) and (f), ECC-Q18's "Put again" paragraph, "Measured 2026-12-07, ECC-1k" and ECC-Q19
- TSD-147 and TSD-148 in the triple-stores domain's findings, which is another repository

## Deliberate non-coverage

- rdflib. The Python tests run the compiled query there, so it is measured before a slice builds the form.
- (e) beside today's plain walk and the `NOT IN` list in one harness. ECC-1g's figures for those came from another harness.
- A large scheme whose members have several parents. The 9,000-member tree gives each member one.
- The law of the links graph as two `ASK` queries. The spike compares the graph with a set computed in Python.
- A hierarchical set comparison read from the links graph, TD-275.

## Handoff

Built 2026-12-07. The command exited 0 on macOS arm64 with pyoxigraph 0.5.13, Jena ARQ 5.1.0 and dotNetRDF 3.5.2 on .NET 10, the versions ECC-1j's run reported. All 84 links graphs equalled the links among members, 8,999 and 8,987 triples for the two versions of the tree, and version 1's was unchanged by version 2. With the path ending at a variable tested by `IN`, with `skos:broader+` to the constant and with `skos:broader/skos:broader*`, every decision was right on every engine. With `skos:broader*` and no equality, Oxigraph was wrong for one member in each of two small versions and right elsewhere. Interval labels were right wherever they applied, 26 of the 28 versions. Decisions on the tree took 0.09 to 0.11 s on Oxigraph, 1.64 to 1.80 s on Jena and 0.96 to 1.14 s on dotNetRDF in the generated spelling, and `skos:broader/skos:broader*` took 22.1 to 22.4 s on Jena. An earlier run found dotNetRDF refusing the interval query for a `;` inside its `EXISTS`, reduced and recorded as TSD-147, and the script now writes the pattern in full.

## Results

Filled at verification.
