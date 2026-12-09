<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Spike: derived structures for two reads the query audit named

**Status:** a spike, not production. It defines no interface and changes no tool. Nothing in `tools/`, `benchmark/` or `platform/` imports it. `member_read.py` imports `benchmark/persistence-membership/check.py` for its history and its writes.

## Question

A read of every query LATTICE writes or generates (eligibility-conformance, 2026-12-07) named two reads outside Eligibility whose cost might grow with data they do not need, and which a small structure written once might bound. These scripts measure each read as it is generated today beside the read over the structure, on Oxigraph and rdflib, and check that both give the same rows.

## Scripts

| Script | Slice | What it measures |
|---|---|---|
| `member_read.py` | ECC-1l | The generated `members` read of a family under `dal:DeltaMembership`, on a history of 111 to 3,199 versions with a checkpoint every 16, each read 15 versions after a checkpoint. Beside it, a read that takes the version's nearest checkpoint from one triple a version and keeps a path, and a read that takes a position in the chain as well and has no path, right only on a history with no fork |
| `append_forms.py` | FMH-2.13's brief | What `member_read.py` left open. The derived triples written by the generated append with text added to it, where the append reads the prior version's triples, and the cost of a stretch of appends. A history with a fork, read by every form. Two forms that are right at a fork with no closure, one copying each version's ancestors back to its checkpoint and one that stores nothing and reaches back by fixed-length paths |
| `lexical_lookup.py` | ECC-1l | The two `FILTER` forms `tools/mork_rdf` compiles for a lookup that compares text, on a code and on a reference node's name, with N records against N reference members. Beside each, a join on a key triple that one `INSERT` derives from the reference |
| `keyed_join_shapes.py` | TD-278 | That join in nineteen shapes on Oxigraph, with the records and the members moved apart, to find which shapes cost their product and which their sum. Each shape's rows are checked against rows computed in Python |
| `compiled_lookup.py` | TD-278 | Each kind of MORK lookup compiled by `tools/mork_rdf`, which it imports, every query of it that reads the reference run as compiled and with its comparison replaced by a join on key triples for both sides. With `unresolved`, the unresolved check where the sizes move apart, as compiled and in three shapes that use no key. With `small`, many records under a small reference |

## How to run

Run from the repository root, through mise.

```bash
mise exec -- python spikes/audit-derived-structures/member_read.py 3199 oxigraph
mise exec -- python spikes/audit-derived-structures/member_read.py 1599 rdflib
mise exec -- python spikes/audit-derived-structures/lexical_lookup.py 8000
mise exec -- python spikes/audit-derived-structures/append_forms.py 3199 oxigraph
mise exec -- python spikes/audit-derived-structures/append_forms.py 399 rdflib
CHECKPOINT_EVERY=64 mise exec -- python spikes/audit-derived-structures/append_forms.py 3199 oxigraph
```

Each exits 1 on a wrong row. The rdflib run of `member_read.py` takes about four minutes and `lexical_lookup.py` about five, most of it rdflib's filters at 2,000. `append_forms.py` takes 22 s on Oxigraph and about two minutes on rdflib.

`compiled_lookup.py` reads the text `tools/mork_rdf` compiled before MLK-1, so its figures are those of the commit before that slice. On the compiler since, it finds no comparison to replace with a key, and `unresolved` stops. The before and after are `mise run check:mork-rdf-lookup-cost` ([benchmark](../../benchmark/mork-rdf-lookup-cost/README.md)).

The two scripts for TD-278 run on Oxigraph alone. `only=` keeps one kind of lookup, so each run stays under two minutes, where all six together take about five.

```bash
mise exec -- python spikes/audit-derived-structures/keyed_join_shapes.py 8000
mise exec -- python spikes/audit-derived-structures/compiled_lookup.py 8000 only=lexical
mise exec -- python spikes/audit-derived-structures/compiled_lookup.py 8000 "only=no datatype"
mise exec -- python spikes/audit-derived-structures/compiled_lookup.py 8000 only=name
mise exec -- python spikes/audit-derived-structures/compiled_lookup.py 8000 only=expression
mise exec -- python spikes/audit-derived-structures/compiled_lookup.py 8000 only=xsd:string only=term
mise exec -- python spikes/audit-derived-structures/compiled_lookup.py unresolved
mise exec -- python spikes/audit-derived-structures/compiled_lookup.py small
```

## Findings

The figures and what they do not cover are in the slice's Validation Pack, [ECC-1l](../../docs/developer/validation/ECC-1l.md). The two rdflib behaviours the runs met are TSD-149 and TSD-150 in the triple-stores domain. What `append_forms.py` found is in the [members read sketch](../../docs/developer/sketches/persistence-members-read.md).

What the two scripts for TD-278 found, with their figures and the choices they leave, is in the sketch [mork-lookup-keys](../../docs/developer/sketches/mork-lookup-keys.md).
