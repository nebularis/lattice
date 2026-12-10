<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Plan: what a MORK lookup costs in `mork_rdf`, and the keys a run may derive for it

**Unit ID:** `mork-lookup-keys` (MLK)
**Prefix:** MLK
**Unit type:** multi-slice unit, validation gate per slice
**Status:** MLK-1 built 2026-12-09, MLK-2 briefed and held, MLK-3 planned. MLK-Q1 and MLK-Q2 answered, MLK-Q3 to MLK-Q6 open
**Sketch:** [mork-lookup-keys.md](../sketches/mork-lookup-keys.md)
**Status record:** [mork-lookup-keys.md](../status/mork-lookup-keys.md)
**ADR:** none yet. MLK-2 drafts a Proposed addendum to ADR-A23 if it is built
**Takes on:** TD-278
**Depends on:** nothing unbuilt. `tools/mork_rdf` as `config-studio` and `studio-visual-authoring` left it

## 1. Goal and acceptance

A lookup compiled by `tools/mork_rdf` costs on its runner's engine what its README says it costs, with each figure measured and reproducible, and no query of a lookup costs more than the product of its records and its reference members. Accepted when each slice's Validation Pack passes, TD-278 names only what a later slice holds, and the rows of every lookup are what they were.

## 2. Decisions

The sketch's section 4. MLK-Q1 was answered on 2026-12-09 with a new unit, this one. MLK-Q2 was answered the same day with its leaning, so the absence check is reshaped and the README's cost statements corrected now, and keys are designed and held. MLK-Q3 to MLK-Q6 are open with their leanings, and MLK-2 is briefed on those leanings.

## 3. Slices

| Slice | What | Done when | Estimate |
|---|---|---|---|
| MLK-1 | the compiled `LookupUnresolved` check in a shape that costs no more than the lookup's own join, any comparison that needs no key and no stored triple to join on an index, `mork_rdf`'s README with measured costs, and a benchmark of the before and after | the rows of every lookup kind equal the earlier text's on unresolved, resolved and ambiguous records, `mise run check:mork-rdf` passes, and the benchmark prints both at 500, 2,000 and 8,000 | 60k tokens |
| MLK-2 | keys the run derives, the sketch's option C, on the leanings of MLK-Q3 to MLK-Q6 | held until the maintainer says so. Briefed in section 4 | 130k tokens |
| MLK-3 | a join's conditions (`tools/mork_rdf` README §7.10) measured, and written in the forms MLK-1 gave a lookup where the rows stay equal | the join's cases in the benchmark at 500, 2,000 and 8,000, and `test_join.py` unchanged and passing | 50k tokens |
| MLK-4 | a lookup's three forms measured on Jena ARQ and dotNetRDF, Oxigraph as the control | the benchmark's engines script prints rows, times and versions for six cases at three sizes, and its README holds the table | 60k tokens |
| MLK-5 | every case the keys decision touches measured on the three engines: a join's conditions, and the inverse, guarded and contextual lookups | the engines script prints rows, times and versions for each at three sizes, in every form that exists for it, and the README holds the tables and names anything not run | 80k tokens |

## 4. MLK-2, the brief

**Held, and on what is measured it is not needed on Oxigraph 0.5.13.** MLK-1 found a form with no key that joins a lookup's two sides at the cost of their sum (the sketch's section 7). A lookup's three queries at 8,000 records and 8,000 members take 0.08 to 0.11 s as compiled now, where the keyed form of the sketch's section 2.2 took 0.09 s with its writes. Keys would add a stratum, R + M stored triples for each keyed lookup and a second compiled form, for no measured gain. The case for building it is an engine or a version on which a join on a bound term is not served, which a run of `mise run check:mork-rdf-lookup-cost` on that engine would show. The brief is written so that it can be built on the maintainer's word, on the leanings of MLK-Q3 (b), MLK-Q4 (a), MLK-Q5 (a) for meaning and (b) for the first release, and MLK-Q6 (b), which stay open.

### 4.1 What the compiler emits

`compile_scheme` takes an option, `lookup_keys`, off by default (MLK-Q5 (b)). With it off the compiled text is MLK-1's, byte for byte. With it on, each lookup that compares text and each cast with a datatype (MLK-Q3 (b)) compiles to two more queries, and its construct and two checks move one stratum later. A term comparison takes no key.

| Query | Stratum | Reads | Text |
|---|---|---|---|
| the records' keys, kind `key` | n, the lookup's stratum today | the default graph, and what the lookup's chain reads | `CONSTRUCT { [] k:of ?focus ; k:value ?key ; k:term ?text } WHERE { <the chain's frames and the lookup's guard> ?focus <path> ?key . BIND (<the record's side of MLK-1> AS ?text) }` |
| the members' keys, kind `key` | n | the reference graph, or the graph of the earlier mapping whose output the members are | `CONSTRUCT { ?found k:member ?text } WHERE { GRAPH <g> { ?found <p> ?code . ?found a <C> } BIND (<the members' side of MLK-1> AS ?text) }`. A cast writes none, since the member's own value is the term |
| the construct | n + 1 | the lookup's key graph | the chain's frames, then `GRAPH <keys> { ?k k:of ?focus ; k:value ?key ; k:term ?text . ?found k:member ?text }` |
| `LookupUnresolved` | n + 1 | the same | `GRAPH <keys> { ?k k:of ?focus ; k:value ?key ; k:term ?text } MINUS { GRAPH <keys> { ?found k:member ?text } }` |
| `LookupAmbiguous` | n + 1 | the same | the construct's WHERE, grouped as today |

`k:` is `urn:mork-rdf:key:`, and `<keys>` is `urn:mork-rdf:keys:` followed by the SHA-256 of the lookup's mapping IRI, one graph for each lookup, so two lookups never share a key. The key's expression is the one `_always` call MLK-1 writes for that side, so the key and the comparison it replaces cannot disagree.

**A key is a node for each record and value, never a triple from the record to its text.** A record with two values, one resolved and one not, is reported for the second alone, and MLK-1's test data holds such a record. The blank node in the CONSTRUCT's template gives one key node for each solution. The sketch's section 2.2 wrote a triple from the record and measured on data with one value a record. A lookup expression has no record value to report and its key is `?focus k:term ?text`.

Only a member the lookup's reference pattern admits gets a key, so no query of stratum n + 1 reads the reference graph, which is the shape the sketch's section 2.1 found keeps the join at the sum.

### 4.2 What the runner keeps and drops

A query of kind `key` is a CONSTRUCT whose triples the runner adds to the store in the lookup's key graph, which the query names in a field of its own, at the end of its stratum, and never hands to the sink. The lookup's three queries name that graph in `reads`, so the runner's count of readers (`run.py`, the `readers` counter) drops the graph once the last of them has run, as it drops a mapping's output today. `strata` grows by one for a scheme whose deepest lookup is keyed. The key node's blank node never leaves the store. `describe.py` carries the new kind, so a compiled mapping described in RDF reads back as the same compilation.

Stored for a run, until the lookup's last query, are three triples for each record value and one for each admitted member.

### 4.3 What the README says after it

`tools/mork_rdf/README.md` alone (MLK-Q6 (b)), and MORK's text is not touched in this unit.

- §4.4, the options, gains `lookup_keys` and when to turn it on
- §7.3's cost column and §14.1 gain the keyed form beside MLK-1's, with its measured figures and the engine each is for
- §12 says a run keeps a lookup's key graph as it keeps a mapping's output, and that a keyed lookup runs a stratum later
- §13's "The queries only read" stays as it is, since a key derivation is a CONSTRUCT
- §11.1 names the `key` kind in the description

A Proposed addendum to ADR-A23 records the kind and the graph's name.

### 4.4 Tests

| ID | Checks |
|---|---|
| a | every case of `tests/fixtures/lookup-before.json` compiled with `lookup_keys` writes and reports what it does with the option off, on the data of `test_lookup_rows.py` |
| b | the option off compiles MLK-1's text unchanged, held by a digest of each case's queries |
| c | a record with two values, one resolved, is reported for the other alone |
| d | a streamed run writes no key triple to its sink, and the store holds no key graph after the lookup's last query |
| e | two lookups on one record keep two key graphs |
| f | a keyed lookup into an earlier mapping's output runs at stratum 2, after its keys at stratum 1 |
| g | the keyed compilation is the same for any order of the mapping graph, and its description in RDF reads back |
| h | the benchmark's cases run keyed beside MLK-1's text at 500, 2,000 and 8,000 and at the three small sizes, failing on unequal rows |

### 4.5 Estimate

130k tokens. 50k for the compiler and runner, 40k for the tests and the benchmark's keyed mode, 25k for the README and the addendum, 15k for the handoff. The sketch's 180k is less by the fixture, the test data and the benchmark MLK-1 leaves.

## 5. MLK-3, a join's conditions

A join datum's conditions compare as a lookup's do, and `_join_sides` writes a cast with a bare `BIND` and a lexical comparison as a `FILTER`, the two forms MLK-1 measured at the product of a lookup's two sides. Its unmatched check is a `FILTER NOT EXISTS` over the second class's patterns. None was measured. The slice measures them first, through the benchmark, and gives them MLK-1's forms where `test_join.py` and a fixture of the earlier text hold the rows equal. A join can hold several conditions and counts its matches in sub-selects that share only what they project (TSD-79), so the forms are measured in those shapes before any is written.

## 6. MLK-4, the three forms on the other engines

MLK-1's gain rests on one rule of Oxigraph's optimiser. MLK-2 stays held until the two other supported engines are measured. The slice adds `benchmark/mork-rdf-lookup-cost/engines.py`, which runs each query of six lookup cases in three forms, the earlier text, the text compiled now and the earlier text joined on key triples, on Oxigraph, Jena ARQ and dotNetRDF, at 500, 2,000 and 8,000 records and members and at 8,000 records under 50 members. Each query is stopped at 60 s. Rows are compared with Oxigraph's compiled-now rows, and a difference or a refused query fails the run. Time never does. Nothing under `tools/` changes. The figures are in the benchmark's README and the [Validation Pack](../validation/MLK-4.md).

## 7. MLK-5, every case the keys decision touches

The maintainer asked on 2026-12-10 that MLK-2 is not decided on part of the evidence (PRI-87). MLK-4 ran six lookup cases. MLK-5 runs what it left out on Oxigraph, Jena ARQ and dotNetRDF: the inverse, guarded and contextual lookups, and each join case of `check.py`, in the earlier text, the compiled text and, where a keyed form exists, the keyed form. Where no keyed form exists for a query the README says so. It changes no compiled text.
