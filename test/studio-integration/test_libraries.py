# SPDX-License-Identifier: MPL-2.0
"""Template libraries through a running studio: published, followed, compiled, pinned and followed again (slice SVA-M2c).

One workspace publishes a library that reads a second library, another follows the first by its lineage alone, compiles and dry
runs a scheme that instantiates it, and publishes the scheme. Everything goes through the studio's HTTP API as a browser would
send it, and the service, the writer, the worker and the store are the real ones. The libraries, the scheme and the source are
the worker tests' fixtures, generic and domain-neutral. On demand only (`mise run studio:integration`, SQ-D7)."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Iterator

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import RDF

from lattice_testing_studio_harness import Client, Topology
from lattice_testing_studio_harness._tools import catalogue

pytestmark = pytest.mark.studio_integration

ROOT = catalogue.find_root()
FIXTURES = ROOT / catalogue.load(ROOT).area("workers") / "tests" / "fixtures" / "template-library"
TOPOLOGY = Path(__file__).parent / "topologies" / "single.toml"

CST = Namespace("https://www.nebularis.org/neuro-semantic/lattice/config-studio#")
SH = Namespace("http://www.w3.org/ns/shacl#")
BASE = URIRef("http://example.org/library/base")
CHAIN = URIRef("http://example.org/library/chain")
SCHEME = URIRef("http://example.org/mapping/chain-scheme")
PLACEHOLDER = "urn:lattice:studio:mapping/"
STATE: dict = {}


def fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def graph(turtle: str) -> Graph:
    return Graph().parse(data=turtle, format="turtle")


class Session:
    """What a browser does, over the studio's HTTP API and nothing else."""

    def __init__(self, client: Client) -> None:
        self.client = client
        self.revisions: dict[tuple[str, str], int] = {}

    def workspace(self, label: str) -> str:
        reply = self.client.create_workspace(label)
        assert reply.status == 201, reply.text
        return self.client.workspace_id(reply)

    def save(self, ws: str, turtle: str) -> None:
        """Saves the mapping part, which is the revision the last save gave."""
        revision = self.revisions.get((ws, "mapping"), 0)
        reply = self.client.save_part(ws, "mapping", turtle, revision)
        assert reply.status == 204, reply.text
        self.revisions[(ws, "mapping")] = reply.revision

    def depend(self, ws: str, *iris: URIRef) -> None:
        reply = self.client.set_dependencies(ws, [str(i) for i in iris])
        assert reply.status == 200, reply.text

    def finished(self, reply) -> Graph:
        """The job a submission answered `202` to, once it has ended, as its graph. The job must have succeeded."""
        assert reply.status == 202, reply.text
        done = graph(self.client.wait_job(self.client.job_id(reply), timeout=180).text)
        job = next(done.subjects(RDF.type, CST.Job))
        assert (job, CST.status, CST.Succeeded) in done, done.value(job, CST.failureMessage) or reply.text[:400]
        return done

    def compile(self, ws: str, turtle: str = "", version: str | None = None) -> Graph:
        extra = {"version": version} if version else {}
        return self.finished(self.client.submit_job(ws, "compile", "mapping", turtle, **extra))

    def publish(self, ws: str, unit: URIRef) -> tuple[URIRef, Graph]:
        """A publish job and a publication of what it named. Gives the version and the job."""
        job = self.finished(self.client.submit_job(ws, "publish", "mapping", unit=str(unit)))
        node = next(job.subjects(RDF.type, CST.Job))
        reply = self.client.publish(ws, str(node).rsplit(":", 1)[-1])
        assert reply.status in (200, 201), reply.text
        return job.value(node, CST.version), job


def job_of(done: Graph) -> URIRef:
    return next(done.subjects(RDF.type, CST.Job))


def artefacts(done: Graph) -> dict[str, str]:
    job = job_of(done)
    return {str(done.value(a, CST.path)): str(done.value(a, CST.content)) for a in done.objects(job, CST.artefact)}


def queries(done: Graph) -> str:
    """The queries a compile wrote for the scheme. A version of the scheme names its file by the version's IRI."""
    files = [content for path, content in artefacts(done).items() if path.endswith(".rq")]
    assert len(files) == 1, sorted(artefacts(done))
    return files[0]


def findings(done: Graph) -> list[tuple[str, str]]:
    """The severity and code of each result of a job's report, apart from information."""
    report = done.value(job_of(done), CST.report)
    found = [(str(done.value(r, SH.resultSeverity)).rsplit("#", 1)[-1], str(done.value(r, CST.code))) for r in done.objects(report, SH.result)]
    return sorted(f for f in found if f[0] != "Info")


def written(done: Graph) -> Graph:
    """What a dry run wrote, which the studio compiles under a placeholder namespace, read under the fixtures' own."""
    out = Graph()
    for content in artefacts(done).values():
        for triple in Graph().parse(data=content, format="nt"):
            out.add(tuple(URIRef("http://example.org/out/" + t[len(PLACEHOLDER):]) if isinstance(t, URIRef) and t.startswith(PLACEHOLDER) else t for t in triple))
    return out


def with_sample(scheme: str) -> str:
    """The mapping part with a sample source in it, as a mapping's dry run asks."""
    g = graph(scheme)
    document = URIRef("urn:lattice:studio:import:sample")
    g.add((document, RDF.type, CST.ImportDocument))
    g.add((document, CST.documentContent, Literal(fixture("source-a.ttl"))))
    g.add((document, CST.documentMediaType, Literal("text/turtle")))
    return g.serialize(format="turtle")


@pytest.fixture(scope="module")
def studio() -> Iterator[object]:
    started = time.perf_counter()
    topology = Topology.load(TOPOLOGY)
    running = topology.start()
    print(f"\nlibraries on {topology.name}: up in {time.perf_counter() - started:.1f} s")
    try:
        yield running
    finally:
        running.stop()
    assert running.leftovers() == [], "a process it started is still there"
    assert not running.run_dir.exists(), "its run folder is still there"


def test_a_library_that_reads_a_library_is_published_followed_compiled_pinned_and_followed_again(studio) -> None:
    session = Session(studio.client())
    libraries = fixture("base.ttl") + "\n" + fixture("chain.ttl")
    scheme = fixture("chain-scheme.ttl")

    # Workspace A publishes the second library and then the first, a publish job and a publication each.
    a = session.workspace("Libraries")
    session.save(a, libraries)
    base_v1, _ = session.publish(a, BASE)
    chain_v1, chain_job = session.publish(a, CHAIN)
    assert str(base_v1).startswith(f"{BASE}/rev/1-") and str(chain_v1).startswith(f"{CHAIN}/rev/1-")
    assert set(chain_job.objects(job_of(chain_job), CST.pins)) == {base_v1}, "the first library's version pins the second's"

    # Workspace B depends on the first library's lineage alone, and holds a scheme that reads it and not the second.
    b = session.workspace("Scheme")
    session.depend(b, CHAIN)
    session.save(b, scheme)
    followed = session.compile(b, scheme)
    assert (job_of(followed), CST.conforms, Literal(True)) in followed
    assert [f for f in findings(followed) if f[1] == "LibraryNotGiven"] == [], findings(followed)
    assert findings(followed) == [], "the compile finds nothing to report"
    draft_v1 = queries(followed)
    assert "tgt#name" in draft_v1 and "tgt#note" in draft_v1 and "mapping/entry/" in draft_v1, "the templates of both libraries are copied in"
    derived = {o for artefact in followed.objects(job_of(followed), CST.artefact) for o in followed.objects(artefact, URIRef("http://www.w3.org/ns/prov#wasDerivedFrom"))}
    assert {chain_v1, base_v1} <= derived, "a compiled artefact names each version it read, the second library's too"

    # The same scheme with both libraries in its own part, and no dependency, writes the same queries.
    c = session.workspace("Everything in one part")
    own = scheme + "\n" + libraries
    session.save(c, own)
    assert queries(session.compile(c, own)) == draft_v1

    # A dry run of the draft over a sample source writes what the source says.
    dry = session.finished(session.client.submit_job(b, "dry-run", "mapping", with_sample(scheme)))
    assert findings(dry) == [], findings(dry)
    assert isomorphic(written(dry), graph(fixture("expected-a.ttl")))

    # Workspace B publishes the scheme. Its version pins the first library's version, and a compile of it writes the same queries.
    scheme_v1, scheme_job = session.publish(b, SCHEME)
    assert set(scheme_job.objects(job_of(scheme_job), CST.pins)) == {chain_v1}
    pinned = session.compile(b, version=str(scheme_v1))
    assert (job_of(pinned), CST.conforms, Literal(True)) in pinned
    assert findings(pinned) == [], findings(pinned)
    assert queries(pinned) == draft_v1

    # Workspace A publishes a new version of the first library, which names its entry differently.
    session.save(a, libraries.replace('mork:conceptName "entry"', 'mork:conceptName "record"'))
    chain_v2, _ = session.publish(a, CHAIN)
    assert chain_v2 != chain_v1

    # B's draft follows the lineage and compiles against the new version, and writes to the new name.
    refollowed = session.compile(b, scheme)
    assert findings(refollowed) == [], findings(refollowed)
    draft_v2 = queries(refollowed)
    assert "mapping/record/" in draft_v2 and "mapping/entry/" not in draft_v2
    assert {chain_v2, base_v1} <= {o for artefact in refollowed.objects(job_of(refollowed), CST.artefact)
                                   for o in refollowed.objects(artefact, URIRef("http://www.w3.org/ns/prov#wasDerivedFrom"))}
    redry = session.finished(session.client.submit_job(b, "dry-run", "mapping", with_sample(scheme)))
    assert isomorphic(written(redry), graph(fixture("expected-a.ttl").replace("/out/entry/", "/out/record/")))

    STATE.update(session=session, workspace=b, version=scheme_v1, queries=draft_v1)


@pytest.mark.xfail(strict=True, reason="a compile of a version reads the closure of the workspace's dependencies and not the version's own pins, so once the lineage has moved the version's library is not given")
def test_a_published_scheme_still_compiles_against_the_library_version_it_pinned_after_the_library_moved(studio) -> None:
    """The last step of the scenario above. It needs that test's state, so it is skipped where that did not run."""
    if not STATE:
        pytest.skip("the scenario that publishes and moves the library did not run")
    session, ws, version = STATE["session"], STATE["workspace"], STATE["version"]
    again = session.compile(ws, version=str(version))
    assert findings(again) == [], findings(again)
    assert queries(again) == STATE["queries"]
