<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Sketch: what a MORK lookup costs on Oxigraph, and whether a run derives keys for it

**Unit:** [`mork-lookup-keys`](../plans/mork-lookup-keys.md), prefix MLK, opened 2026-12-09 by the answer to MLK-Q1. [Status record](../status/mork-lookup-keys.md)
**Status:** sketch, 2026-12-09. MLK-Q1 and MLK-Q2 are answered, MLK-Q3 to MLK-Q6 are open, for the maintainer. MLK-1 is built, and section 7 says what it found, which changes what sections 2 to 5 say a key is needed for
**Takes on:** TD-278, raised by ECC-1l ([Validation Pack](../validation/ECC-1l.md))
**Builds on:** ADR-A23 with its addenda (Accepted), CAP-99 and MEC-92 (Proposed), [`tools/mork_rdf`](../../../tools/mork_rdf/README.md) sections 7.3, 12, 13 and 14, and the [run planner sketch](mork-run-planner.md), whose option D this is
**Measured by:** [`spikes/audit-derived-structures`](../../../spikes/audit-derived-structures/README.md), `keyed_join_shapes.py` and `compiled_lookup.py`, on pyoxigraph 0.5.13 and Python 3.14.7, on a laptop running macOS, 2026-12-09

## 1. The scene

A MORK lookup finds a reference node by matching a value of the source against it. `mork_rdf` compiles a lookup to three queries that each hold the match, a CONSTRUCT, a check for a value no member matches (`LookupUnresolved`) and a check for a value several match (`LookupAmbiguous`), in `tools/mork_rdf/src/mork_rdf/compile.py` lines 1041 to 1045. ECC-1l wrote two of the match's forms by hand and measured that a comparison of text grows with the product of the records and the members, and that a join on a derived key gave the same rows but grew the same way on Oxigraph, with no cause found.

This sketch closes those measurements. It ran the real compiler's output for every kind of lookup, found why the key's join grew, and found two costs ECC-1l did not see. It then puts the choices to the maintainer. No tracked mapping pays these costs today, as far as we found. The verification rig's tracked reference is 15 lines of Turtle and the compiler's test fixture's is 7. They are met when a reference scheme is large, or when a lookup's members are the nodes an earlier mapping made, whose number grows with the source.

### 1.1 What is compiled today

R is the number of records a lookup reads a value from and M the number of reference members.

| Kind of lookup | The match as compiled | `compile.py` |
|---|---|---|
| `mork:LexicalComparison` on a property | `GRAPH <ref> { ?found <p> ?code . ?found a <C> } FILTER (STR(?code) = STR(?key))` | line 1031 |
| `mork:CastComparison` with no `mork:lookupDatatype` | the same, with the finding `LookupLexical` | lines 1021 to 1023 |
| a match on the reference node's name, `mork:dataInline ""` | `GRAPH <ref> { ?found a <C> } FILTER (REPLACE(STR(?found), "^.*[/#]", "") = STR(?key))` | line 1026 |
| `mork:LookupExpression` | `GRAPH <ref> { ?lookup skos:inScheme <S> ; <p> ?code } FILTER (STR(?code) = <expression>)` | line 225 |
| `mork:CastComparison` with a datatype, the default | `BIND (IF(isIRI(?key), ?key, STRDT(STR(?key), <D>)) AS ?cast) GRAPH <ref> { ?found <p> ?cast . ?found a <C> }` | lines 1036 and 1037 |
| `mork:TermComparison` | `GRAPH <ref> { ?found <p> ?key . ?found a <C> }` | line 1033 |

```mermaid
flowchart LR
    SRC[source file] -->|skolemised, run.py line 101| DG[(default graph)]
    REF[reference file] -->|run.py line 103| RG[(reference graph)]
    MAP[mapping scheme] -->|compile_scheme| Q[a construct and two checks for each lookup]
    DG --> J{each query pairs records with members}
    RG --> J
    Q --> J
    J --> OUT[target triples and findings]
```

### 1.2 Facts checked against the source

1. **What MORK promises for a lexical comparison is its rows, and its text also states the cost.** `ontology/mork/README.md` line 719 says "the lexical forms are equal whatever the datatypes, which compares every source value with every reference value", and the individual's definition at line 5208 says "No index can serve it, so each value read is compared with each reference value". A key that is the lexical form of each side, joined as one term, gives the rows the first clause promises. The second clause of each would then be untrue and would be reworded, a patch to MORK's text.
2. **A cast with no datatype, a match on a name and a lookup expression promise rows only.** Line 722 and line 5207 say a cast with no datatype is compared as a lexical comparison is. Line 712 says a match on a name matches "the part of its IRI after the last `/` or `#`". Line 1683 says a lookup expression finds "the concept in lookupScheme whose lookupProperty value equals the evaluated lookupSource". None states a cost or a mechanism, so each can take a key with no change to MORK.
3. **`mork_rdf`'s README promises that a compiled mapping only reads, in SPARQL 1.1.** `tools/mork_rdf/README.md` line 722 says "The queries only read. They are `CONSTRUCT` and `SELECT`, never an update", and line 37 says a compiled query can be run "by hand in any SPARQL 1.1 engine". A key written by an `INSERT` in the compiled text breaks the first, and a `LATERAL` breaks the second.
4. **The runner already writes derived triples to its store itself, and drops them.** `tools/mork_rdf/src/mork_rdf/run.py` makes a fresh in-memory store for each run at line 99. It keeps a mapping's output in a graph named for the mapping while a query of a later stratum reads it, lines 116 to 127, and removes the graph when the last reader has run, lines 130 and 131. A key graph written the same way needs no new mechanism.
5. **No store outlives a run, and a caller gives the reference to each run.** The verification rig passes its tracked `reference.ttl` (`tools/v_rig/src/v_rig/p1.py` line 111), and the studio's worker passes none (`workers/src/lattice_workers/config_studio_runs.py` line 272). Keys kept beside the reference would be a file the caller keeps and passes in.
6. **A lookup's members can be the output of an earlier mapping.** `compile.py` lines 1008 to 1011 read them from the graph the run keeps for that mapping. They exist only during the run, so a key for them can only be derived in the run.
7. **A lookup reads only the reference graph, so a source cannot answer it.** `tools/mork_rdf/README.md` line 721. The runner loads the source into the default graph alone (`run.py` line 101), so a key graph the runner names is out of a source's reach.
8. **The READMEs call the cast comparison "one index probe per source value".** `tools/mork_rdf/README.md` lines 237 and 736, and `ontology/mork/README.md` lines 718 and 5207, "which an index can serve". Section 14 of `mork_rdf`'s README says at line 727 that its costs "have not been measured on any engine". Section 2 measures them.
9. **The compiler never sees the data.** `tools/mork_rdf/README.md` line 241, "the compiler never sees the reference data and cannot guess its type". It cannot choose a form by the size of a reference.
10. **The run planner sketch already lists this as its option D,** "Hash a lexical lookup", ruled "later, if a lexical lookup over a large scheme is real" on 2026-10-29 ([mork-run-planner.md](mork-run-planner.md), section 6).

## 2. What was measured

All figures are for Oxigraph 0.5.13 in memory, through pyoxigraph, and are a hypothesis for any other version or engine (TSD-40). On rdflib 7.6.0 ECC-1l measured the hand-written filters at 7.5 s for 500 and 118 s for 2,000, and a `BIND` joined to a key triple as linear, 0.064 s at 2,000. Nothing here was run on rdflib, Jena or dotNetRDF, and `mork_rdf`'s runner uses Oxigraph alone.

### 2.1 Why the join on a key grew

**On Oxigraph 0.5.13 a join through a variable that `BIND` gave an expression's value costs the product of its two sides, and a join of two stored patterns, or of a pattern with a constant, costs their sum.** `keyed_join_shapes.py` writes the spike's join in nineteen shapes over the same data and checks each against rows computed in Python. The table holds fifteen. Seconds, the best of three, and one run at 8,000 by 8,000.

| Shape | R 2,000, M 2,000 | R 8,000, M 8,000 | R 8,000, M 500 | R 500, M 8,000 | Grows with |
|---|---|---|---|---|---|
| the filter on `STR`, as compiled | 0.703 | 11.16 | 0.718 | 0.715 | R x M |
| `BIND (STR(?k) AS ?s)`, then the key pattern, ECC-1l's join | 0.155 | 2.50 | 0.156 | 0.154 | R x M |
| the `BIND` in a subquery | 0.129 | 2.10 | 0.137 | 0.127 | R x M |
| the key pattern, then a `FILTER` on `STR(?k)` | 0.623 | 9.87 | 0.646 | 0.634 | R x M |
| both sides computed in subqueries, no key graph | 0.134 | 2.10 | 0.139 | 0.129 | R x M |
| the cast `mork_rdf` writes, to `xsd:string` | 0.160 | 2.53 | 0.160 | 0.156 | R x M |
| `BIND`, then `OPTIONAL` and `BOUND` | 0.140 | 2.26 | 0.150 | 0.136 | R x M |
| `BIND` inside one graph with the keys | 0.154 | 2.47 | 0.156 | 0.155 | R x M |
| `NOT EXISTS` over the record's key pattern and the member's | 0.571 | 9.03 | 0.618 | 0.451 | R x M |
| a key triple on both sides, two graphs | 0.0022 | 0.0097 | 0.0110 | 0.0007 | R + M |
| a key triple on both sides, one graph | 0.0022 | 0.0093 | 0.0108 | 0.0007 | R + M |
| the record's key triple, then `NOT EXISTS` over the member's | 0.0019 | 0.0094 | 0.0090 | 0.0005 | R + M |
| two steps, the key sent back as constants in `VALUES` | 0.0081 | 0.0389 | 0.0344 | 0.0020 | R + M |
| `BIND`, then `FILTER EXISTS` over the key pattern, which finds no member | 0.0020 | 0.0090 | 0.0096 | 0.0005 | R + M |
| `BIND`, then `LATERAL` over the key pattern, which SPARQL 1.1 does not have | 0.0025 | 0.0141 | 0.0136 | 0.0008 | R + M |

Every shape gave the model's rows. A language-tagged key and a key longer than the 16 bytes Oxigraph keeps inline in a term cost what the plain key did, so the term's form is not the cause. `BIND (?k AS ?s)`, a rename with no function, joined at the cost of the sum in a scratch run, so the cause is an expression's value and not `BIND` itself. Key first or `BIND` first made no difference to the growth. The mechanism is not read from Oxigraph's source, and pyoxigraph gives no query plan. The behaviour is the neighbour of TSD-42, where Oxigraph never passes a computed graph name into `GRAPH ?g`. It is not yet a finding in the triple-stores domain, and section 6 gives the probe for one.

```mermaid
flowchart TD
    subgraph product [costs records times members]
        B1[record value] --> B2[BIND an expression to a key]
        B2 --> B3[key pattern joined after it]
    end
    subgraph sum [costs records plus members]
        S1[record key triple] --> S2[member key triple, joined on the key]
        E1[record value] --> E2[BIND an expression to a key]
        E2 --> E3[EXISTS or LATERAL over one pattern]
        V1[key as a constant in VALUES] --> V2[member key triple]
    end
```

So ECC-1l's join was four to five times faster than the filter because its comparison is cheaper, and no faster in growth. An earlier audit's 31 ms for it was not reproduced. The shapes that take 10 to 40 ms at 8,000 here are the ones with a key triple on both sides or constants in `VALUES`, so that figure may have come from one of them, which is a guess.

Three further shapes matter to a design. A `LATERAL` or a `NOT EXISTS` that holds two patterns loses the gain. With the member's value and the member's type both inside it, `LATERAL` took 22 s at 8,000 for the cast, ten times the query it was to replace (section 2.2's script prints it), and a `NOT EXISTS` over the two key patterns took 9.0 s, in the table. With the keyed join and a pattern on the reference graph in one group, a lookup expression's construct took 2.5 s at 2,000, three times the compiled filter. Each is avoided by a key graph that holds a key only for a member the lookup's own reference pattern admits, so the query reads the key graph alone, and by reading the record's key outside a `NOT EXISTS`.

### 2.2 Each kind through the compiler

`compiled_lookup.py` compiles the smallest scheme for each kind with `mork_rdf.compile_scheme` and runs each query that reads the reference on a store loaded as the runner loads it. "Keyed" is the same query with its comparison replaced by a join on key triples for both sides, written first by two `INSERT`s. Seconds for N records and N members, one run. The rows were equal in every run.

| Kind | Query | Compiled, 500 | 2,000 | 8,000 | Keyed, 500 | 2,000 | 8,000 |
|---|---|---|---|---|---|---|---|
| lexical comparison | construct | 0.046 | 0.735 | 11.25 | 0.0012 | 0.0048 | 0.0208 |
| | `LookupUnresolved` | 5.53 | not run | not run | 0.0016 | 0.0051 | 0.0210 |
| | `LookupAmbiguous` | 0.050 | 0.743 | 11.69 | 0.0013 | 0.0049 | 0.0209 |
| | the two key writes | | | | 0.0022 | 0.0055 | 0.0251 |
| cast, no datatype | construct | 0.046 | 0.717 | 11.32 | 0.0012 | 0.0048 | 0.0206 |
| | `LookupUnresolved` | 5.57 | not run | not run | 0.0015 | 0.0050 | 0.0211 |
| | `LookupAmbiguous` | 0.048 | 0.742 | 12.12 | 0.0013 | 0.0051 | 0.0237 |
| | the two key writes | | | | 0.0014 | 0.0055 | 0.0256 |
| reference node's name | construct | 0.065 | 1.037 | 16.29 | 0.0012 | 0.0049 | 0.0207 |
| | `LookupUnresolved` | 0.075 | 1.256 | 19.57 | 0.0013 | 0.0058 | 0.0234 |
| | `LookupAmbiguous` | 0.072 | 1.155 | 18.40 | 0.0012 | 0.0048 | 0.0236 |
| | the two key writes | | | | 0.0013 | 0.0053 | 0.0222 |
| lookup expression | `IdentityAmbiguous` | 0.047 | 0.711 | 10.98 | 0.0007 | 0.0031 | 0.0117 |
| | construct | 0.044 | 0.725 | 11.04 | 0.0010 | 0.0043 | 0.0185 |
| | the two key writes | | | | 0.0013 | 0.0059 | 0.0245 |
| cast to `xsd:string` | construct | 0.0098 | 0.141 | 2.23 | 0.0011 | 0.0044 | 0.0176 |
| | `LookupUnresolved` | 0.0053 | 0.070 | 1.20 | 0.0051 | 0.067 | 1.26 |
| | `LookupAmbiguous` | 0.0116 | 0.172 | 3.01 | 0.0011 | 0.0043 | 0.0267 |
| | the one key write, for the records | | | | 0.0006 | 0.0029 | 0.0112 |
| term comparison | construct | 0.0011 | 0.0041 | 0.0206 | | | |
| | `LookupUnresolved` | 0.0066 | 0.092 | 1.70 | | | |
| | `LookupAmbiguous` | 0.0009 | 0.0040 | 0.0183 | | | |

`mork_rdf.run` itself, on the same scheme and data at 500, took 5.44 s for the lexical comparison, 5.41 s for the cast with no datatype, 0.27 s for the name, 0.15 s for the lookup expression, 0.084 s for the cast to `xsd:string` and 0.066 s for the term comparison, so the queries timed are the run's.

Three things follow that TD-278 did not say.

1. **Every comparison of text costs R x M in each of its queries, as ECC-1l found for the construct.** At 8,000 a lookup's construct and its ambiguity check together take 23 to 35 s, where the keyed three and their writes take 0.09 s.
2. **The cast comparison, the default, costs R x M on Oxigraph 0.5.13 too,** 2.2 s for its construct at 8,000 against 0.018 s with a key triple for each record's cast value. The READMEs' "one index probe per source value" does not hold for the query as compiled, by section 2.1. A join's cast condition is written the same way (`compile.py` line 567) and was not measured.
3. **The unresolved check of a lexical comparison on a property costs R x M x M.** Section 2.3.

### 2.3 The unresolved check

The check holds the match inside `FILTER NOT EXISTS`. `compiled_lookup.py unresolved` runs it as compiled and in three shapes that use no key, where R and M move apart. Seconds.

| Lookup | R | M | As compiled | Member's type left out | Type in an `EXISTS` of its own | `MINUS` of the join |
|---|---|---|---|---|---|---|
| lexical | 250 | 250 | 0.730 | 0.016 | 0.017 | 0.013 |
| lexical | 500 | 500 | 5.81 | 0.068 | 0.087 | 0.047 |
| lexical | 1,000 | 1,000 | 44.7 | 0.253 | 0.247 | 0.186 |
| lexical | 1,000 | 250 | 2.79 | 0.064 | 0.064 | 0.051 |
| lexical | 250 | 1,000 | 10.9 | 0.063 | 0.063 | 0.046 |
| term | 2,000 | 2,000 | 0.099 | 0.005 | 0.005 | 0.005 |
| term | 8,000 | 8,000 | 1.46 | 0.020 | 0.020 | 0.022 |
| term | 8,000 | 2,000 | 0.363 | 0.019 | 0.020 | 0.018 |
| term | 2,000 | 8,000 | 0.398 | 0.006 | 0.005 | 0.010 |

As compiled, the lexical check takes eight times as long when both sizes double, about fifteen times when the members alone are multiplied by four and about four times when the records are, so it costs R x M x M, about 44 ns for each. A run of 1,000 records against 1,000 members spends 45 s in it, and at 8,000 it would take about six hours, which is extrapolated and was not run. With one pattern inside the `NOT EXISTS`, or as a `MINUS`, it costs R x M, and the term comparison's check falls from R x M to R + M. The rows were equal in every run. Leaving the type out is not a candidate, since it admits a member of another class, and is here to show that the second pattern is the cause. Why two patterns inside a `NOT EXISTS` are joined this way is not read from the source.

### 2.4 A small reference

`compiled_lookup.py small` sums a lookup's queries for many records under few members. Seconds, the keyed sum with its writes.

| R | M | Lexical, compiled | Lexical, keyed | Cast to `xsd:string`, compiled | Cast, keyed |
|---|---|---|---|---|---|
| 8,000 | 5 | 0.090 | 0.080 | 0.059 | 0.075 |
| 8,000 | 50 | 1.27 | 0.081 | 0.097 | 0.089 |
| 8,000 | 500 | 1.47 without its unresolved check | 0.072 | 0.428 | 0.140 |
| 32,000 | 5 | 0.380 | 0.303 | 0.243 | 0.306 |
| 32,000 | 50 | 5.29 | 0.420 | 0.407 | 0.367 |

With five members the keys cost what they save, and for the cast a quarter more. The costs cross between 5 and 50 members. At 50 the lexical lookup's compiled sum is mostly its unresolved check, 1.10 of 1.28 s in a scratch run that printed each query.

## 3. The options

Each is stated for one lookup of R records and M members on Oxigraph 0.5.13. They are not exclusive. B can be taken with or without C.

| Option | What changes | Solutions per query | 8,000 by 8,000, measured | Triples written | Promises touched |
|---|---|---|---|---|---|
| A. Document and hold | the READMEs' cost statements and a finding. No code | text R x M, its unresolved check on a property R x M x M, cast R x M, term's check R x M | 23 to 35 s and the check, about six hours extrapolated | none | the cast's "an index can serve" is reworded |
| B. Reshape the absence check | the unresolved check's `NOT EXISTS` holds one pattern, or is a `MINUS`. No key | text R x M in all three queries, the term comparison R + M in all three | about 35 s for a lexical lookup, by the check's R x M shapes at 1,000. Term's check 1.46 s to 0.02 s | none | none |
| C. Keys the run derives | for each keyed lookup, a key triple for each record's value and each admitted member, kept in a graph for the run | R + M in all three queries | 0.09 s with the writes | R + M for each keyed lookup, dropped | MORK's two cost clauses for the lexical comparison are reworded |
| D. Keys sent back as constants | the runner reads the records' keys with one query and writes them into a `VALUES` block of the next | R + M, in two round trips, with query text that grows with R | 0.040 s for the join alone | M for the members, none for the records | a compiled query is no longer the text that runs |
| E. `LATERAL` | the record's key is bound and a `LATERAL` reads the member's key | R + M while it holds one pattern, R x M and worse with two | 0.018 s, and 22 s in the two-pattern shape | M | "any SPARQL 1.1 engine" |
| F. Member keys kept beside the reference | a key file the publisher of a reference derives, passed in with it | R x M with a `BIND`, about a fifth of the filter's time. R + M only with D or E for the record's side | 2.5 s with a `BIND` | M, kept between runs | none in the READMEs |

```mermaid
flowchart TD
    DG[(default graph)] --> K1[stratum n. CONSTRUCT a key for each record value]
    RG[(reference graph)] --> K2[stratum n. CONSTRUCT a key for each admitted member]
    K1 --> KG[(key graph named for the lookup)]
    K2 --> KG
    KG --> L[stratum n plus 1. the lookup's construct and checks join on the key]
    DG --> L
    L --> OUT[target triples and findings]
    L -.-> DROP[key graph removed once its last reader has run]
```

### 3.1 Design overheads

- **A** leaves a cost an author meets as a run that does not finish. `tools/mork_rdf/README.md` line 735 already tells an author that a large scheme wants an exact-term lookup, which is right for the construct and is the only way out today. It needs the source's values and the reference's to be the same RDF term, datatype and language tag included, and untidy data is the case the lexical comparison exists for.
- **B** is a change of shape inside one method, with rows that a test can hold equal on the existing cases. It needs a rule in the query rules that says a `NOT EXISTS` holds one pattern on Oxigraph, or the next check written repeats the cost. It leaves every text comparison at R x M.
- **C** adds queries to a compiled mapping, two key derivations for each keyed lookup, and moves the lookup one stratum later, since the runner adds a stratum's output only when the stratum is done (`run.py` line 127). A reviewer reading the lookup's construct sees a join on a key graph and reads the key's derivation in another query. The key's expression and the comparison it replaces must agree, which is one rule in one place if the compiler writes both from the same expression. Section 2.1's traps bind the shape, and nothing shows a plan, so each chain shape a lookup can sit in is a measured case.
- **D** makes the text that runs differ from the compiled text, so the artefact a reviewer reads, and the digest it is cached by, no longer describe the run.
- **E** ties the compiled text to engines with SEP-0006, and its gain is lost by a second pattern.
- **F** adds a derived artefact someone else keeps. Its failure is silent, as the timeline shows, and it cannot serve a lookup into an earlier mapping's output (fact 6).

```mermaid
sequenceDiagram
    participant P as publisher of the reference
    participant F as key file beside the reference
    participant R as a run
    P->>F: derive the keys, reference version 1
    P->>P: change a member's code, reference version 2
    Note over F: the keys still say version 1
    R->>F: load reference 2 and keys 1
    R->>R: a record with the old code finds the member
    Note over R: a wrong link and no finding
```

### 3.2 Runtime overheads

C writes terms at run time, so the four drivers apply. Its history is defensible, since a key is derived from the source and the reference the run was given and the compiled text states how, and nothing of it reaches the output. It stores R + M triples for each keyed lookup, 16,000 at 8,000 by 8,000 beside 48,000 the run already holds, until the lookup's last query has run. Its memory was not measured. Retrieval is the gain of section 2.2. Throughput is unchanged, since a run has one writer and its own store. F stores M triples for good, and its reads are right only while the file is.

With a reference of a few members C costs what it saves (section 2.4), and the compiler cannot tell which case it is compiling (fact 9).

### 3.3 Where the costs cross

| Case | A | B | C |
|---|---|---|---|
| 8,000 records, 5 members, lexical | 0.090 s | not measured, at most A | 0.080 s |
| 8,000 records, 50 members, lexical | 1.27 s | about 0.27 s, the construct, the ambiguity check and a check near the construct's cost | 0.081 s |
| 1,000 by 1,000, lexical | about 45 s, nearly all of it the check | about 0.6 s | not measured, between 0.006 and 0.02 s by its neighbours at 500 and 2,000 |
| 8,000 by 8,000, lexical | hours | about 35 s | 0.09 s |
| 8,000 by 8,000, cast with a datatype | 6.4 s | 5.3 s, if its check falls as the term comparison's did, which was not measured for the cast | 0.06 s for the construct, the ambiguity check and the write, and the check as B leaves it |
| 8,000 by 8,000, term | 1.74 s | 0.06 s | no key needed |

B's figures for the lexical lookup are put together from section 2.3's shapes and section 2.2's constructs, and no compiled query in that shape was run.

## 4. Questions for the maintainer

**MLK-Q1. Which unit takes this slice?** No unit on the board is named for MORK's RDF backend. `tools/mork_rdf` was built in `config-studio`'s CB5, which is merged and has no prefix. (a) The run planner sketch becomes a unit, with a plan, a status record and its prefix `MP`, and this is its option D, already ruled "later". (b) `studio-visual-authoring`, whose slices SVA-S2f to SVA-S2j and SVA-M2a last changed `tools/mork_rdf`, as the next `SVA-M` slice. (c) `mork-transforms`, which reads through `mork_rdf`'s reader and compiles nothing to SPARQL. (d) A new unit for `mork_rdf`'s costs. Leaning (a), since the question is what a run derives and keeps, which that sketch owns, and its MP-Q3 already places SPARQL rewrites. (b) is the unit that knows the code best, and its subject is the studio. Answered 2026-12-09, (d), a new unit, `mork-lookup-keys` with the prefix MLK.

**MLK-Q2. What is built?** The options of section 3. Leaning B now, with the READMEs' cost statements corrected to the measured ones, and C designed here and held until a mapping with a reference of more than a few tens of members, or a lookup into an earlier mapping's output at scale, is real. B removes the one cost that stops a run at a thousand members, needs no decision about keys, and touches no promise. C is some hundreds of times faster at 8,000 and is the only option that makes a text comparison scale, at the price of section 3.1's overheads for a case no tracked mapping has. If the maintainer has such a mapping in view, C with B is the answer, and A alone is the answer only if `mork_rdf` is not meant for references above a few hundred members. Answered 2026-12-09, the leaning, so B is built now as MLK-1 with the README's cost statements corrected, and C is designed and held as MLK-2. The maintainer said the same day that the cubic check and the cast comparison's product need fixing and that a lookup's queries should run at the keyed form's time, and which of the two governs has been asked.

**MLK-Q3. If keys, which comparisons take them?** (a) The four that compare text. (b) Those and the cast with a datatype, by a key for each record's cast value, since section 2.2 shows the default comparison pays R x M on Oxigraph. (c) Every lookup. Leaning (b). The term comparison needs none once B reshapes its check. Without (b) the comparison the READMEs recommend for scale stays at 2 to 3 s a query at 8,000.

**MLK-Q4. Who writes the keys, and where do they live?** (a) The compiler emits each key derivation as a CONSTRUCT in an earlier stratum, and the runner keeps its output in a graph named for the lookup and drops it, as it does a mapping's output. (b) The compiled text holds `INSERT`s. (c) The runner sends the records' keys back in `VALUES`, option D. (d) The members' keys are kept beside the reference, option F, with (a) or (c) for the records. Leaning (a). It reuses a mechanism the runner has (fact 4), keeps "the queries only read" true, serves a lookup into an earlier mapping's output, and leaves nothing to keep right when a reference changes. It costs the two writes in every run, 0.025 s together at 8,000 by 8,000, where (d) would save the members' part of that, which was not timed apart, and add a file whose staleness is silent.

**MLK-Q5. Is a key an author's choice or the backend's?** (a) The backend's, for every comparison MLK-Q3 names, with MORK's two cost clauses reworded to say what the comparison means and leave the cost to a backend's own document. (b) An option of `compile_scheme`, off by default. (c) Stated in MORK, as a property of a lookup. Leaning (a) for meaning and (b) for the first release of it. A key changes no row, so MORK has nothing to state, and a framework's user with a five-member reference should not pay for it unasked (section 2.4). (b) costs two compiled forms of each lookup to hold equal by test.

**MLK-Q6. Does the cast comparison's text change now, whatever MLK-Q2 answers?** `ontology/mork/README.md` lines 718 and 5207 and `tools/mork_rdf/README.md` lines 237 and 736 say an index serves it. (a) Reword them now to what was measured, a patch to MORK. (b) Leave MORK's text, which is true of the comparison in general and of rdflib by ECC-1l's join, and correct `mork_rdf`'s README alone, which is about this backend on Oxigraph. Leaning (b), with TD-278 holding the gap until MLK-Q3 closes it.

## 5. The slice, once the questions are answered

Part 1 is MLK-1 and part 2 is MLK-2 on the unit's board, and the [plan](../plans/mork-lookup-keys.md) holds each.

| Part | If | Delivers | Held by | Estimate |
|---|---|---|---|---|
| 1 | MLK-Q2 is B or C | the unresolved check in a shape with one pattern inside its `NOT EXISTS`, or a `MINUS`, for a lookup, with the rows of the existing tests unchanged. The same read of a join's unmatched check, measured first. `mork_rdf`'s README section 14 with measured costs for Oxigraph 0.5.13. A rule in the query rules and a finding | `mise run check:mork-rdf`, and a benchmark under `benchmark/` beside `mork-rdf-run-cost` that fails on unequal rows and never on time | 60k tokens |
| 2 | MLK-Q2 is C | the key derivations and the keyed match as MLK-Q3 to MLK-Q5 answer, a Proposed addendum to ADR-A23, the READMEs' section 7.3 and 12, and MORK's wording if MLK-Q5 is (a) | the same, with a lookup in each chain shape the compiler can put it in, each measured at 500, 2,000 and 8,000 | 180k tokens |

What the measurements did not cover, for the slice to cover first: a lookup beneath a contextual frame or a guard, a lookup into an earlier mapping's output, a lookup expression inside a concatenation, a join's conditions, memory, any Oxigraph version but 0.5.13, and any other engine.

## 6. The finding to record

For the triple-stores domain, which this branch does not write to.

**On Oxigraph 0.5.13 a join through a variable bound by `BIND` to an expression's value costs the product of its two sides, where a join of two stored patterns, a constant from `VALUES`, an `EXISTS` or a `LATERAL` over one pattern costs their sum.** Observed 2026-12-09 on pyoxigraph 0.5.13, Python 3.14.7, a laptop running macOS, with `mise exec -- python spikes/audit-derived-structures/keyed_join_shapes.py 8000`, which exits 0 with every shape's rows equal to the model's. The smallest form is `SELECT ?r ?c WHERE { GRAPH <s> { ?r ex:ref ?k } BIND (STR(?k) AS ?s) GRAPH <k> { ?c ex:codeKey ?s } }` beside `SELECT ?r ?c WHERE { GRAPH <s> { ?r ex:refKey ?s } GRAPH <k> { ?c ex:codeKey ?s } }`, 2.50 s against 0.010 s for 8,000 records and 8,000 keys. Not read from Oxigraph's source. Not run on another version or engine, and rdflib 7.6.0 joined the first form linearly in ECC-1l.

A second, from `mise exec -- python spikes/audit-derived-structures/compiled_lookup.py unresolved`. **On Oxigraph 0.5.13 a `FILTER NOT EXISTS` that holds two triple patterns and a `FILTER` on an outer variable costs the outer solutions times the square of the inner pattern's matches, and with one pattern, or as a `MINUS`, their product.** 44.7 s against 0.19 to 0.25 s at 1,000 by 1,000.

## 7. What MLK-1 found, 2026-12-09

**A lookup needs no key to join at the cost of the sum on Oxigraph 0.5.13.** Section 2.1 found that a join through a variable `BIND` gave an expression's value costs the product, with no cause. The cause is in the optimiser's source at tag `v0.5.13`. It types the result of `STR`, `IF`, `STRDT`, `CONCAT` or `REPLACE` as possibly unbound (`lib/sparopt/src/type_inference.rs`), and `join_key_variables` (`lib/sparopt/src/optimizer.rs`) leaves a possibly unbound variable out of a join's keys, so the join has no keys and pairs every row with every row. It types a `COALESCE` as bound once one argument is. So `BIND (COALESCE(STR(?key), false) AS ?text)` on the record's side and `BIND (COALESCE(STR(?code), true) AS ?text)` on the members' side, in a group of its own, are joined on `?text`, both sides computed and nothing stored. None of the nineteen shapes of section 2.1 wraps the expression in a `COALESCE`. A one-argument `COALESCE` and a `FILTER (BOUND(?s))` do not clear the flag.

**The same source explains section 2.3.** A join inside `EXISTS` or `NOT EXISTS` is never reordered on that version and keeps no keys, so two patterns inside one cost their product for each outer row. A `MINUS` is a hash join on the variables its two sides share.

MLK-1 compiles every comparison of text and the cast in that form, and `LookupUnresolved` as a `MINUS` on the shared term, with the rows held equal to the earlier text's by test. Seconds for a lookup's three queries together at 8,000 records and 8,000 members, one run each, from `mise run check:mork-rdf-lookup-cost`.

| Lookup | Compiled before | Keyed, section 2.2, with its writes | Compiled by MLK-1 |
|---|---|---|---|
| lexical comparison | 27.5 and the unresolved check, hours extrapolated | 0.088 | 0.105 |
| reference node's name | 54.3 by section 2.2 | 0.090 | 0.094 |
| lookup expression, two queries | 28.6 | 0.055 | 0.063 |
| cast to `xsd:string` | 7.78 | 1.31, its unresolved check left as compiled | 0.105 |
| term comparison | 2.10 | no key | 0.083 |

With 8,000 records under 5 members the new text takes 0.082 s where the earlier took 0.159 s, so there is no small reference at which it costs more, where section 2.4 found keys cost what they saved.

**What this changes in the questions.** Option C's gain over what is compiled now is not measurable on Oxigraph 0.5.13, and it would cost a stratum, R + M triples and a second form to hold equal. MLK-Q3 to MLK-Q6 stay open, since the maintainer has not answered them, and the reason to answer them is now an engine or a version where a join on a bound term is not served, which nothing here has measured. The plan's brief of MLK-2 says what would be built. Three things MLK-1 met bear on it.

1. **A key for a record must be a key for one value of it.** A record with two values, one that resolves and one that does not, is reported for the second alone. A key triple from the record to its text, as section 2.2's keyed form wrote, loses which value the text came from, and section 2.2's data gave each record one value. MLK-2's key is a node for each record and value.
2. **rdflib overwrites a shared term a group binds.** It hands a group the outer row and lets a `BIND` inside it replace the value, so a group joined on a term both sides bind gave wrong rows on rdflib 7.6.0 in `mork_rdf`'s own engine test. A `DISTINCT` sub-select is evaluated on its own, and the compiled members are one. The neighbour is TSD-79.
3. **A `FILTER NOT EXISTS` over a group whose `BIND` assigns a variable the outer row holds returns no row on Oxigraph 0.5.13.** The unresolved check written that way reported nothing at all, where the `MINUS` reported 271 of 500. It was a shape tried and is not compiled.

What MLK-1 did not change is a join's conditions (`compile.py`, `_join_sides`), which bind a cast with a bare `BIND` and compare text in a `FILTER`, and were not measured. It is MLK-3 on the board.

For the triple-stores domain, which this branch does not write to, the two findings of section 6 stand with their cause now read from source, and the two behaviours of points 2 and 3 are candidates with their probes in the handoff of MLK-1.
