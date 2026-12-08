<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Validation Pack: Eligibility conformance ECC-1l, two reads the query audit named, measured

**Slice:** ECC-1l
**Unit:** [eligibility-conformance](../status/eligibility-conformance.md)
**Decision:** none. The slice measures, and the forms are for the units that own the reads to decide (TD-277, TD-278)

## Invariant

A structure derived to make a read cheaper must give the read the same rows. The slice measures two reads as they are generated today beside the same read over a small derived structure, and builds nothing in a tool or a layer.

## Test cases

| ID | Given / When / Then | Level | Invariant | Pass criterion | Kind |
|---|---|---|---|---|---|
| ECC1L-01 | Given a set of 500 under `dal:DeltaMembership` with a checkpoint every 16 and one member replaced a version, when the newest version's members are read 15 versions after a checkpoint by the generated query, then they equal the model at every history an engine can evaluate | L4 | the generated read is right | `generated` is `right` wherever a time is printed | positive |
| ECC1L-02 | Given the same, when the members are read with the nearest checkpoint taken from a triple on each version, with a path and with a position and no path, then both equal the model | L4 | the derived reads are right on a history with no fork | `nearest` and `ordinal` are `right` wherever a time is printed, exit 0 | positive |
| ECC1L-03 | Given N records and N reference members whose codes are language-tagged, plain and integer, when a lookup is run as each `FILTER` form `mork_rdf` compiles and as a join on a derived key, then the rows are equal | L4 | the key gives lexical comparison's rows | every printed line ends `same`, exit 0 | positive |

## One command

```bash
mise exec -- python spikes/audit-derived-structures/member_read.py 3199 oxigraph && mise exec -- python spikes/audit-derived-structures/member_read.py 1599 rdflib && mise exec -- python spikes/audit-derived-structures/lexical_lookup.py 8000
```

Run from the repository root. About ten minutes.

## Results, run 2026-12-08

pyoxigraph 0.5.13 and rdflib 7.6.0 on Python 3.14, macOS. All three runs exited 0.

**The member read.** Seconds for one read of the newest version's 500 members.

| Versions | Oxigraph generated | Oxigraph nearest | Oxigraph ordinal | rdflib generated | rdflib nearest | rdflib ordinal |
|---|---|---|---|---|---|---|
| 111 | 0.0085 | 0.0027 | 0.0020 | 0.81 | 0.58 | 0.048 |
| 207 | 0.0076 | 0.0037 | 0.0019 | 2.02 | 1.29 | 0.047 |
| 399 | 0.028 | 0.0062 | 0.0019 | 6.73 | 3.14 | 0.047 |
| 799 | 0.15 | 0.011 | 0.0020 | 43.1 | 9.18 | 0.048 |
| 1,599 | 0.94 | 0.022 | 0.0021 | `RecursionError` | `RecursionError` | 0.049 |
| 3,199 | 6.81 | 0.044 | 0.0023 | not run | not run | not run |

The generated read takes six to seven times as long for each doubling of the history from 399 on Oxigraph, between the square and the cube, though no read uses more than 16 versions. On rdflib it cannot be evaluated once the chain passes about 990 versions (TSD-149). With the nearest checkpoint on each version and the path kept, the read grows with the history on both engines, since each still walks `previousVersion*` from the version to the first. With a position as well and no path it does not move, about 2 ms on Oxigraph and 48 ms on rdflib.

**The lexical lookup.** Seconds, N records against N reference members.

| N | Engine | Filter on a code | Filter on a name | One `INSERT` of the keys | Join on the key |
|---|---|---|---|---|---|
| 500 | Oxigraph | 0.047 | 0.061 | 0.006 | 0.012 |
| 2,000 | Oxigraph | 0.71 | 0.99 | 0.003 | 0.16 |
| 8,000 | Oxigraph | 11.0 | 15.6 | 0.017 | 2.45 |
| 500 | rdflib | 7.5 | 7.5 | 0.08 | 0.020 |
| 2,000 | rdflib | 118 | 118 | 0.07 | 0.064 |
| 8,000 | rdflib | not run | not run | 0.32 | 0.25 to 0.30 |

Both filters take about sixteen times as long for four times N on each engine, the square. The join on the key is linear on rdflib. On Oxigraph it takes fifteen times as long for four times N, so it is faster than the filter by a factor of about four and grows as the filter does. The cause was not found.

## Artefacts to inspect

- `spikes/audit-derived-structures/`, its two scripts and README
- TD-277 and TD-278 in the technical debt register
- TSD-149 and TSD-150 in the triple-stores domain's findings, which is another repository

## Deliberate non-coverage

- A history with a fork. The `nearest` read keeps its path to tell a version of the chain from one on a fork, and the `ordinal` read cannot. Neither was run on one, and the benchmark's writes make none.
- The writes. The spike adds the triples beside each version itself. A design puts them in the append's own update, on the version it creates, which was not built.
- Jena and dotNetRDF, for both reads.
- `mork_rdf`'s compiler and runner. The lookup's queries are written by hand in the shape the compiler emits, on synthetic records, and a key graph kept for a run was not built.
- Why the join on the key grows as it does on Oxigraph.
- `mork:CastComparison` and `mork:TermComparison`, which already join on a term.

## Handoff

Authored and run on 2026-12-08, with the results above read from the runs' full output. Placement T0.
