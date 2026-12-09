# SPDX-License-Identifier: MPL-2.0
"""What `member_read.py` left open for the `members` read under `dal:DeltaMembership` (FMH-2.13, TD-277): the derived triples written by the append's own update, a history with a fork, and two forms that are right at a fork with no closure of a path.

The append is the generated `append-version-delta` with text added to its `INSERT` and its `WHERE`, as a builder would add it. It decides a checkpoint from `$nextSeq` and the interval, which the compiler knows. `position` writes the version's nearest checkpoint, copied from the version the row names as current, and its position, `$nextSeq`. `ancestors` writes one triple from the version to itself and to each version before it back to its checkpoint, copied the same way, so a delta append has one solution for each. Both read the prior version's triples in an `OPTIONAL` nested in the row's own, the one placement that stays flat on both engines, which `placement` shows.

Six reads are compared. `generated`, `nearest` and `ordinal` are `member_read.py`'s. `ancestors` reads the copied triples and has no path. `bounded` reads no derived triple. It reaches back at most one interval less one, by fixed-length paths, and groups each member's events, so it needs no change to the append and no migration. `bounded-ne` is `bounded` with the drops in a `NOT EXISTS`, which grows with the history on Oxigraph.

`fork` writes a short history where two writers both append onto version 20, as a store with broken isolation lets them, and reads every version after the checkpoint by every form. A member dropped is added again, and one version adds and drops the same member. `ordinal` is expected wrong from the fork to the next checkpoint and every other form right. `cost` grows three stores, one for each append, and prints the seconds of the last stretch of appends and of its slowest, the checkpoint, the derived triples a version, and one read of the newest version by each form the store serves. `placement` times one delta append with the copy read in three places, at a short and a long history.

Run from the root, `mise exec -- python spikes/audit-derived-structures/append_forms.py [largest history] [engine ...]`. `CHECKPOINT_EVERY` sets the interval, 16 when unset, and a milestone is then the longest read only where one more than it is a multiple of the interval, as 1,599 and 3,199 are for 32 and 64. Exits 1 on a member set, or a count of copied triples, that is not the expected one."""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import member_read as m  # noqa: E402
from member_read import PAT, c  # noqa: E402
from rdflib import RDF, Literal, URIRef  # noqa: E402

EVERY = int(os.environ.get("CHECKPOINT_EVERY", c.EVERY))  # the fork case is written for 16 and is left out at any other interval
DATA, META, ROOT = c.mf.DATA, c.mf.META, c.mf.ROOT
WITHIN = URIRef("urn:spike:within")
IS_CHECKPOINT = f"BIND(($nextSeq = 1 || FLOOR($nextSeq / {EVERY}) * {EVERY} = $nextSeq) AS ?isCp)"
ROW = "OPTIONAL { $root pat:currentVersion ?priorVersion }"
# For each form: the triples its `INSERT` gains, the pattern nested in the row's OPTIONAL, and the patterns after the row.
ADDED = {
    "position": (
        f"$newVersion <{m.NEAREST}> ?cp ; <{m.ORDINAL}> $nextSeq .",
        f"OPTIONAL {{ GRAPH <{DATA}> {{ ?priorVersion <{m.NEAREST}> ?priorCp }} }}",
        "BIND(IF(?isCp, $newVersion, ?priorCp) AS ?cp)",
    ),
    "ancestors": (
        f"$newVersion <{WITHIN}> $newVersion , ?a .",
        f"OPTIONAL {{ GRAPH <{DATA}> {{ ?priorVersion <{WITHIN}> ?before }} }}",
        "BIND(IF(?isCp, ?none, ?before) AS ?a)",  # unbound on a checkpoint, so the triple is not written
    ),
}
REREAD = f"GRAPH <{META}> {{ $root pat:currentVersion ?pv }} GRAPH <{DATA}> {{ ?pv <{WITHIN}> ?a }}"
PLACEMENTS = {
    "nested in the row's optional": ADDED["ancestors"],
    "the row read again, in a union": (f"$newVersion <{WITHIN}> ?a .", "", f"{{ BIND($newVersion AS ?a) BIND(true AS ?own) }} UNION {{ {REREAD} BIND(false AS ?own) }} FILTER (?own || !?isCp)"),
    "an optional after the row": (ADDED["ancestors"][0], "", f"OPTIONAL {{ GRAPH <{DATA}> {{ ?priorVersion <{WITHIN}> ?a }} FILTER (BOUND(?priorVersion) && !?isCp) }}"),
}


def append_text(*additions: tuple) -> str:
    """The generated delta append with each addition's triples in its `INSERT` and its patterns in its `WHERE`."""
    text, anchor = c.engines_render("append-version-delta"), "  BIND(STR($txnId) AS ?txnKey)"
    assert anchor in text and ROW in text and "{{{payloadTriples}}}" in text
    if not additions:
        return text
    inserts, nested, after = zip(*additions)
    text = text.replace(ROW, ROW[:-1] + " ".join(nested) + " }").replace(anchor, "  " + "\n  ".join((IS_CHECKPOINT, *after)) + "\n" + anchor)
    return text.replace("{{{payloadTriples}}}", "\n    ".join((*inserts, "{{{payloadTriples}}}")))


def _hops(var: str, then: str = "") -> str:
    """`$version` and each version up to one interval less one before it, with its distance, by fixed-length paths. `then` is matched inside each branch, where the version is bound."""
    steps = [f"{{ $version {'/'.join(['pat:previousVersion'] * k)} ?{var} . {then} BIND({k} AS ?{var}k) }}" for k in range(1, EVERY)]
    return " UNION ".join([f"{{ BIND($version AS ?{var}) {then} BIND(0 AS ?{var}k) }}", *steps])


ANCESTORS = f"""PREFIX pat: <{PAT}>
SELECT DISTINCT ?member WHERE {{ GRAPH <{DATA}> {{
  $version <{WITHIN}> ?w .
  {{ ?w $membershipProperty ?member }} UNION {{ ?w pat:addsMember ?member }}
  FILTER NOT EXISTS {{ GRAPH <{DATA}> {{ $version <{WITHIN}> ?x . ?x pat:dropsMember ?member ; <{WITHIN}> ?w }} FILTER (?x != ?w) }}
}} }}"""
NEAREST_CHECKPOINT = f"{{ SELECT (MIN(?ck) AS ?kcp) WHERE {{ {_hops('c')} ?c pat:checkpoint true }} }}"
# A member's nearest event decides. An add or a listing at distance k is 2k and a drop is 2k + 1, so the least is even where the member stays.
BOUNDED = f"""PREFIX pat: <{PAT}>
SELECT ?member WHERE {{ GRAPH <{DATA}> {{
  {NEAREST_CHECKPOINT}
  {_hops("w", "?w ?p ?member FILTER (?p IN ($membershipProperty, pat:addsMember, pat:dropsMember))")} FILTER (?wk <= ?kcp)
  BIND(2 * ?wk + IF(?p = pat:dropsMember, 1, 0) AS ?e)
}} }} GROUP BY ?member HAVING (FLOOR(MIN(?e) / 2) * 2 = MIN(?e))"""
# The same read with the drops in a NOT EXISTS, as the generated read has them. Kept for what it costs on Oxigraph.
BOUNDED_NOT_EXISTS = f"""PREFIX pat: <{PAT}>
SELECT DISTINCT ?member WHERE {{ GRAPH <{DATA}> {{
  {NEAREST_CHECKPOINT}
  {_hops("w")} FILTER (?wk <= ?kcp)
  {{ ?w $membershipProperty ?member }} UNION {{ ?w pat:addsMember ?member }}
  FILTER NOT EXISTS {{ GRAPH <{DATA}> {{ ?x pat:dropsMember ?member . {_hops("x")} }} FILTER (?xk < ?wk) }}
}} }}"""
READS = {"generated": c._members_text(), "nearest": m.DERIVED, "ordinal": m.NO_PATH, "ancestors": ANCESTORS, "bounded": BOUNDED, "bounded-ne": BOUNDED_NOT_EXISTS}
STORES = {"generated": ((), ("generated", "bounded", "bounded-ne")), "position": (("position",), ("nearest", "ordinal")), "ancestors": (("ancestors",), ("ancestors",))}
UP_TO = {"oxigraph": 3199, "rdflib": 207}  # a read that grows with the history is not run past this, since ECC-1l measured `generated` and `nearest` and they cost minutes on rdflib
GROWS = ("generated", "nearest", "bounded-ne")


def append(ds, text: str, seq: int, node: URIRef, before: set | None, after: set, tag: str = "", also_drops: tuple = ()) -> None:
    """One append at `seq` of the version `node` holding `after`, a checkpoint where `is_checkpoint` says so."""
    triples = [(node, RDF.type, URIRef(c.mf.EX + "MemberSet"))]
    added = dropped = ()
    if c.is_checkpoint(seq, EVERY):
        triples += [(node, c.mf.MEMBER, x) for x in sorted(after, key=str)] + [(node, URIRef(PAT + "checkpoint"), Literal(True))]
    else:
        added = [(node, URIRef(PAT + "addsMember"), x) for x in after - before]
        dropped = [(node, URIRef(PAT + "dropsMember"), x) for x in (before - after) | set(also_drops)]
    filled = text.replace("{{{payloadTriples}}}", c._nt(triples)).replace("{{{addedMembers}}}", c._nt(added)).replace("{{{droppedMembers}}}", c._nt(dropped))
    ds.update(filled, initBindings={
        "root": ROOT, "epoch": c.LONG(1), "expectedSeq": c.LONG(seq - 1), "nextSeq": c.LONG(seq), "newRev": URIRef(f"urn:rev:set/{seq}{tag}"),
        "txnId": URIRef(f"urn:txn:{seq}{tag}"), "requestDigest": Literal("ab" * 32), "newVersion": node,
    })


def grow(ds, text: str, model: list, first: int, last: int) -> list[float]:
    """Appends versions `first` to `last` of `model` and returns the seconds of each."""
    return [c._timed(lambda: append(ds, text, v, c.mf.version(v), model[v - 2] if v > 1 else None, model[v - 1]))[1] for v in range(first, last + 1)]


def read(ds, form: str, node: URIRef) -> tuple[set, float]:
    return c._timed(lambda: c._rows(ds.query(READS[form], initBindings={"version": node, "membershipProperty": c.mf.MEMBER})))


def fork(engine: str, at: int = 21, last: int = 40) -> bool:
    """Two writers append at `at` onto the same current version. The row keeps the second, and the first stays in the data with no successor."""
    c.engines.CURRENT = engine
    model, ds, text = c.history(last), c._on_engine(c.mf.new_store()), append_text(ADDED["position"], ADDED["ancestors"])
    again, both, orphan = c.mf.member(at - 5), URIRef("urn:set:1/m-both"), URIRef(f"urn:set:1/v{at}-lost")
    for v in range(at + 2, last + 1):
        model[v - 1].add(again)  # dropped three versions before the fork, added again two after it
    for v in range(at + 4, last + 1):
        model[v - 1].add(both)  # added and dropped by one version, which lists it
    expected = {orphan: (model[at - 2] - {c.mf.member(c.SIZE - 1)}) | {URIRef("urn:set:1/m-lost")}}
    for v in range(1, last + 1):
        if v == at:
            row = [t for t in ds.graph(META) if t[0] == ROOT]
            append(ds, text, v, orphan, model[v - 2], expected[orphan], tag="-lost")
            ds.graph(META).remove((ROOT, None, None))
            for t in row:
                ds.graph(META).add(t)
        append(ds, text, v, c.mf.version(v), model[v - 2] if v > 1 else None, model[v - 1], also_drops=(both,) if v == at + 4 else ())
        expected[c.mf.version(v)] = model[v - 1]
    successors = sum(1 for o in ds.graph(DATA).objects(None, URIRef(PAT + "previousVersion")) if o == c.mf.version(at - 1))
    ok = successors == 2
    start = at // EVERY * EVERY
    print(f"{engine:9} fork at {at}: version {at - 1} has {successors} successors. The lost version and versions {start + 1} to {last} read by each form")
    ordinal_wrong = {orphan} | {c.mf.version(v) for v in range(at, start + EVERY)}
    for form in READS:
        wrong = {node for node in [orphan, *(c.mf.version(v) for v in range(start + 1, last + 1))] if read(ds, form, node)[0] != expected[node]}
        want = ordinal_wrong if form == "ordinal" else set()
        ok = ok and wrong == want
        names = ", ".join(sorted((str(n).rsplit("/v", 1)[1] for n in wrong), key=lambda s: (len(s), s))) or "none"
        print(f"{engine:9}   {form:10} wrong at {names}  {'as expected' if wrong == want else 'NOT AS EXPECTED'}", flush=True)
    return ok


def cost(engine: str, largest: int) -> bool:
    c.engines.CURRENT = engine
    model, right = c.history(largest), True
    milestones = [n for n in (111, 207, 399, 799, 1599, 3199) if n <= largest]
    for store, (forms, reads) in STORES.items():
        ds, text, seconds = c._on_engine(c.mf.new_store()), append_text(*(ADDED[f] for f in forms)), []
        for v in range(1, largest + 1):
            seconds += grow(ds, text, model, v, v)
            if v not in milestones:
                continue
            derived = sum(1 for _, p, _ in ds.graph(DATA) if p in (m.NEAREST, m.ORDINAL, WITHIN))
            line = f"{engine:9} {store:9} versions {v:5}  {EVERY} appends {sum(seconds[-EVERY:]):7.4f} s  the checkpoint's {max(seconds[-EVERY:]):7.4f} s  derived a version {derived / v:5.2f}"
            for form in reads:
                if form in GROWS and v > UP_TO[engine] or form == "bounded-ne" and EVERY != c.EVERY:
                    continue
                rows, took = read(ds, form, c.mf.version(v))
                right = right and rows == model[v - 1]
                line += f"  {form} {took:8.4f} s {'right' if rows == model[v - 1] else 'WRONG'}"
            print(line, flush=True)
    return right


def placement(engine: str, largest: int) -> bool:
    """One delta append of the `ancestors` form with the prior version's triples read in each of three places, after 96 versions and after the largest history."""
    c.engines.CURRENT = engine
    short = 96 // EVERY * EVERY
    long = max(short, (largest + 1) // EVERY * EVERY)
    model, ds, right, done = c.history(long + 3 * len(PLACEMENTS)), c._on_engine(c.mf.new_store()), True, 0
    for size in dict.fromkeys((short, long)):
        grow(ds, append_text(ADDED["ancestors"]), model, done + 1, size)
        done = size
        for name, addition in PLACEMENTS.items():
            seconds = min(grow(ds, append_text(addition), model, done + 1, done + 3))
            done += 3
            copied = sum(1 for _ in ds.graph(DATA).objects(c.mf.version(done), WITHIN))
            right = right and copied == done - size + 1
            print(f"{engine:9} delta append after {done - 1:5}  {name:31} {seconds:7.4f} s  {'right' if copied == done - size + 1 else 'WRONG'}", flush=True)
    return right


if __name__ == "__main__":
    from importlib.metadata import version

    largest = int(sys.argv[1]) if len(sys.argv) > 1 else 799
    print(f"pyoxigraph {version('pyoxigraph')}, rdflib {version('rdflib')}, Python {sys.version.split()[0]}, a checkpoint every {EVERY}")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        results = [check(e) for e in (sys.argv[2:] or c.available_engines()) for check in ((fork,) if EVERY == c.EVERY else ()) + (lambda e: cost(e, largest), lambda e: placement(e, largest))]
    c.engines.CURRENT = "rdflib"
    sys.exit(0 if all(results) else 1)
