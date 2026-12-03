"""Consumer and RabbitMQ adapter for Configuration Studio jobs (ADR-A136).

Reads a job graph, marks it running, runs the job and hands the whole graph back with its final
status, per `contracts/config-studio/README.md`.
"""

from __future__ import annotations

import json
import logging
import re
import uuid
from dataclasses import dataclass
from urllib.parse import quote
from importlib import resources
from pathlib import Path
from typing import Any, Callable, Mapping, Optional, Protocol

from rdflib import BNode, Dataset, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF
from rdflib.namespace import XSD

from .config_studio_consumer import InvalidMessage
from .config_studio_jobs import CST, run_job
from .fuseki_gsp import GraphNotFound

TOPOLOGY: dict[str, Any] = json.loads(
    resources.files("lattice_workers").joinpath("config-studio-topology.json").read_text(encoding="utf-8")
)
JOBS_QUEUE = "lattice.studio.jobs"

_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
_MESSAGE = re.compile(rf"urn:lattice:studio:job:{_UUID}")


def _graph(prefix: str, root: str) -> str:
    """The graph the store gives an aggregate's root, by the profile's rule, the prefix and then the root with every byte but
    the letters, the digits and `-_.~` percent-encoded, as SPARQL's ENCODE_FOR_URI does (contracts/config-studio/persistence-profile.ttl)."""
    return prefix + quote(root, safe="-_.~")


_PART = "urn:lattice:studio:part/"
_LINEAGE = "urn:lattice:studio:lineage/"
_VERSION = "urn:lattice:studio:version/"
# The configuration parts a job may read as context, beside its target (ADR-A149 decision 7).
_FND = Namespace("https://www.nebularis.org/neuro-semantic/lattice/foundation#")
_PROV = Namespace("http://www.w3.org/ns/prov#")
_HAS_IDENTITY = URIRef("https://www.nebularis.org/neuro-semantic/lattice/foundation#hasIdentity")
_IMPORT_GRAPH = re.compile(re.escape(_graph("urn:lattice:studio:imported/", "urn:lattice:studio:import:")) + "[0-9a-f]{64}")
_VERSION_GRAPH = re.compile(re.escape(_VERSION) + r"[A-Za-z0-9%._~-]+%2Frev%2F1-[0-9a-f]{16}")
_PARTS = ("library", "assembly", "meaning", "review", "mapping", "vocabulary", "quantification", "eligibility", "surface", "persistence")
_KINDS = {CST.Validate: "validate", CST.Compile: "compile"}
_TARGETS = {
    CST.Persistence: "persistence", CST.Surface: "surface", CST.Vocabulary: "vocabulary",
    CST.Quantification: "quantification", CST.Eligibility: "eligibility", CST.Meaning: "meaning",
    CST.Mapping: "mapping",
}
# What the worker writes, so that a rerun starts from what the service wrote.
_WORKER_PREDICATES = (
    CST.status, CST.startedAt, CST.finishedAt, CST.failureMessage, CST.conforms, CST.report, CST.artefact, CST.gap,
    CST.resolution, CST.expansion, CST.testResult, CST.declaresOntology, CST.declaresVersion,
)


LOG = logging.getLogger("lattice_workers.worker")
LOST = "The worker stopped while it ran this job, so the job did not finish. Submit it again."


@dataclass(frozen=True)
class Handled:
    """What `handle` did with a job, for the worker's log: the job's kind and target as the store names them, and what became of it."""

    kind: str
    target: str
    outcome: str

    def __str__(self) -> str:
        return f"{self.kind} {self.target} {self.outcome}"


def _name(term: object) -> str:
    return str(term).rsplit("#", 1)[-1] if term is not None else "unknown"


class GraphStore(Protocol):
    def get_graph(self, graph_iri: str) -> Graph:
        """Read a named graph, raising `GraphNotFound` when it does not exist."""

    def put_graph(self, graph_iri: str, graph: Graph, others: Optional[Mapping[str, Graph]] = None) -> None:
        """Write a named graph, replacing any prior content, with any `others` in the same write."""

    def graph_names(self) -> list[str]:
        """The name of every named graph that holds a triple, for a rebuild job."""

    def construct(self, query: str) -> Graph:
        """The graph a constant CONSTRUCT query gives, for a rebuild job."""


def _time(value: str) -> Literal:
    return Literal(value, datatype=XSD.dateTime)


class ConfigStudioWorker:
    def __init__(self, store: GraphStore, root: Path | str, clock: Callable[[], str]) -> None:
        self._store = store
        self._root = root
        self._clock = clock

    @staticmethod
    def accept(body: bytes) -> str:
        """The job IRI the message names, or `InvalidMessage`."""
        try:
            text = body.decode("utf-8")
        except UnicodeDecodeError as error:
            raise InvalidMessage("message is not UTF-8") from error
        if not _MESSAGE.fullmatch(text):
            raise InvalidMessage("message is not a studio job IRI")
        return text

    def handle(self, job_iri: str) -> Handled:
        job = URIRef(job_iri)
        try:
            written = self._get(job_iri)
        except GraphNotFound:
            # The author closed the view that waited for it, or the service gave up on it, and deleted the job. That is an outcome and not a fault.
            LOG.info("%s is gone from the store, so there is nothing to run", job_iri)
            return Handled("unknown", "unknown", "gone")
        graph = Graph()
        for triple in written.triples((job, None, None)):
            if triple[1] not in _WORKER_PREDICATES:
                graph.add(triple)
        label = (_name(graph.value(job, CST.kind)), _name(graph.value(job, CST.target)))
        status = written.value(job, CST.status)
        rebuild = (job, CST.kind, CST.Rebuild) in written
        # A message is delivered again whenever a worker stopped before it acknowledged, and the store says what became of the job.
        if status in (CST.Succeeded, CST.Failed):
            LOG.info("%s %s %s was delivered again after it ended %s, and is left as it is", *label, job_iri, _name(status))
            return Handled(*label, "skipped")
        if not rebuild and not _WORKSPACE.fullmatch(str(written.value(job, CST.workspace) or "")):
            raise InvalidMessage(f"job {job_iri} of kind {label[0]} names no workspace, so its result could not be written")
        if status == CST.Running and not rebuild:
            # Only a worker that stopped leaves a job running, and the consumer keeps the job it still runs from reaching here. The job may
            # have spent a model's tokens, so it is not run again unasked (plan studio-worker-liveness, WL-Q2).
            LOG.warning("%s %s %s was running when its worker stopped, and is marked failed", *label, job_iri)
            self.fail(job_iri, LOST)
            return Handled(*label, "failed, its worker stopped")
        LOG.info("%s %s %s starts", *label, job_iri)

        running = Graph() + graph
        running.add((job, CST.status, CST.Running))
        running.add((job, CST.startedAt, _time(self._clock())))
        # A rebuild job is read by the service alone, which waits for its end, so marking it running would cost a commit for no reader.
        if graph.value(job, CST.kind) != CST.Rebuild:
            self._store.put_graph(job_iri, running)

        final = Graph() + running
        final.remove((job, CST.status, None))
        self._record: Optional[Graph] = None
        self._promotions: dict[str, Graph] = {}
        try:
            final += self._run(job, graph)
            final.add((job, CST.status, CST.Succeeded))
        except Exception as error:  # the job could not run, which the author reads as a failure
            self._record = None
            self._promotions = {}
            for predicate in (CST.conforms, CST.report, CST.artefact, CST.gap, CST.resolution, CST.expansion, CST.testResult,
                              CST.declaresOntology, CST.declaresVersion):
                final.remove((job, predicate, None))
            final.add((job, CST.status, CST.Failed))
            final.add((job, CST.failureMessage, Literal(str(error) or type(error).__name__)))
        final.add((job, CST.finishedAt, _time(self._clock())))
        others = {f"{job_iri}:record": self._record} if self._record is not None and len(self._record) else {}
        self._store.put_graph(job_iri, final, {**others, **self._promotions})
        return Handled(*label, "succeeded" if (job, CST.status, CST.Succeeded) in final else "failed")

    def fail(self, job_iri: str, message: str) -> None:
        """Writes `Failed` and `message` on a job that is not finished, keeping what the service wrote. Nothing for one that is, or that
        cannot be read, or that names no workspace and so cannot be written."""
        job = URIRef(job_iri)
        try:
            written = self._get(job_iri)
        except GraphNotFound:
            return
        if (job, CST.status, CST.Succeeded) in written or (job, CST.status, CST.Failed) in written:
            return
        if not _WORKSPACE.fullmatch(str(written.value(job, CST.workspace) or "")) and (job, CST.kind, CST.Rebuild) not in written:
            return
        failed = Graph()
        for triple in written.triples((job, None, None)):
            if triple[1] not in _WORKER_PREDICATES:
                failed.add(triple)
        failed.add((job, CST.status, CST.Failed))
        failed.add((job, CST.failureMessage, Literal(message)))
        failed.add((job, CST.finishedAt, _time(self._clock())))
        self._store.put_graph(job_iri, failed)

    def _run(self, job: URIRef, graph: Graph) -> Graph:
        from . import config_studio_assembly

        input_ = lambda what: self._read(graph, job, CST.configGraph, what, allowed=lambda iri: iri == f"{job}:input")
        if graph.value(job, CST.kind) == CST.Rebuild:
            # A rebuild job names no workspace, target or input. It rebuilds every promotion, which the writer replaces whole.
            from .config_studio_rebuild import rebuild

            self._promotions = rebuild(self._store, self._root, str(job), self._clock())
            return Graph()
        if graph.value(job, CST.kind) == CST.ToolCall:
            from .config_studio_mork_tools import run_tool

            return run_tool(job, input_("configuration"), self._context(graph, job))
        if graph.value(job, CST.kind) == CST.Fence:
            from .config_studio_publish import fence

            return fence(job, input_("configuration"))
        if graph.value(job, CST.kind) == CST.Publish:
            from .config_studio_publish import prepare

            root = graph.value(job, CST.unit)
            if not isinstance(root, URIRef):
                raise ValueError("a publish job names the root of its unit with cst:unit")
            return prepare(job, input_("configuration"), root, self._context(graph, job), self._registry)
        if graph.value(job, CST.kind) == CST.DryRunJob:
            from . import config_studio_dryrun
            from .config_studio_jobs import _spec

            baseline = self._read(graph, job, CST.baselineGraph, "baseline", allowed=_own_baseline(graph, job), empty_if_missing=True)
            if graph.value(job, CST.target) == CST.Mapping:
                from .config_studio_jobs import run_mapping

                return run_mapping(job, input_("configuration"), baseline + self._context(graph, job), str(Path(self._root).resolve()),
                                   str(graph.value(job, CST.submittedAt)))
            spec = _spec(str(Path(self._root).resolve()), "meaning")
            return config_studio_dryrun.dry_run(job, input_("configuration") + baseline + self._context(graph, job), spec,
                                                str(graph.value(job, CST.submittedAt)))
        if graph.value(job, CST.kind) == CST.Propose:
            import os

            from . import config_studio_proposers as proposers
            from .config_studio_jobs import _spec

            target = graph.value(job, CST.target)
            if target == CST.OdrlProposer:
                from . import config_studio_odrl

                spec = _spec(str(Path(self._root).resolve()), "meaning")
                baseline = self._read(graph, job, CST.baselineGraph, "baseline", allowed=_own_baseline(graph, job), empty_if_missing=True)
                config = input_("configuration") + baseline
                documents = sorted(config.subjects(RDF.type, CST.ImportDocument), key=str)
                if len(documents) != 1:
                    raise ValueError(f"an ODRL import reads exactly one cst:ImportDocument, and the input holds {len(documents)}")
                return config_studio_odrl.propose_odrl(job, config, spec, documents[0], str(graph.value(job, CST.submittedAt)))
            if target == CST.RmlImporter:
                from .config_studio_mork_tools import import_rml

                return import_rml(job, input_("configuration"))
            if target == CST.MappingLanguageModelProposer:
                from . import config_studio_mapping_proposer as mapping
                from .llm_providers import provider_from_env

                baseline = self._read(graph, job, CST.baselineGraph, "baseline", allowed=_own_baseline(graph, job), empty_if_missing=True)
                rounds = int(os.environ.get("LATTICE_MAPPING_PROPOSER_ROUNDS") or 40)
                return mapping.propose_mapping(job, input_("configuration") + baseline, provider_from_env(os.environ),
                                               str(graph.value(job, CST.submittedAt)), rounds, context=self._context(graph, job))
            if target == CST.SentenceFormProposer:
                proposer = proposers.SentenceFormProposer()
            elif target == CST.LanguageModelProposer:
                proposer = proposers.language_model_from_env(os.environ)
            else:
                raise ValueError(f"no proposer is named {target}")
            spec = _spec(str(Path(self._root).resolve()), "meaning")
            # Roles are the baseline's, so the job reads its baseline beside the configurations, as a validation does.
            baseline = self._read(graph, job, CST.baselineGraph, "baseline", allowed=_own_baseline(graph, job), empty_if_missing=True)
            config = input_("configuration") + baseline
            return proposers.propose_all(job, config, spec, proposer, str(graph.value(job, CST.submittedAt)))
        if graph.value(job, CST.kind) == CST.Assemble:
            result, self._record = config_studio_assembly.assemble_all(job, input_("assembly"), str(graph.value(job, CST.submittedAt)))
            return result
        if graph.value(job, CST.kind) == CST.Validate and graph.value(job, CST.target) == CST.Library:
            return config_studio_assembly.validate_library(job, input_("library"))
        if graph.value(job, CST.kind) == CST.Validate and graph.value(job, CST.target) in (CST.AssemblyTarget, CST.Review):
            from .config_studio_jobs import _Result

            nothing = _Result(job)
            nothing.conforms(True)
            return nothing.graph
        if graph.value(job, CST.kind) == CST.Analyse:
            document = self._read(graph, job, CST.configGraph, "document", allowed=lambda iri: iri == f"{job}:input")
            return analyse_document(job, document)
        if graph.value(job, CST.kind) == CST.Validate and graph.value(job, CST.target) == CST.Baseline:
            from .config_studio_imports import validate_baseline

            return validate_baseline(job, input_("configuration"), self._held_imports(graph, job))
        kind = _KINDS.get(graph.value(job, CST.kind))
        target = _TARGETS.get(graph.value(job, CST.target))
        submitted = graph.value(job, CST.submittedAt)
        if kind is None or target is None or submitted is None:
            raise ValueError("job lacks a known kind, a known target or a submission time")
        # The job graph is the service's, but the worker reads only what a job of its own may name (STD-298).
        out = run_job(
            job, kind, target,
            self._read(graph, job, CST.configGraph, "configuration", allowed=lambda iri: iri == f"{job}:input"),
            self._read(graph, job, CST.baselineGraph, "baseline", allowed=_own_baseline(graph, job), empty_if_missing=True),
            self._root, str(submitted), self._context(graph, job),
        )
        if kind == "compile":
            self._provenance(out, graph, job)
        return out

    def _provenance(self, out: Graph, graph: Graph, job: URIRef) -> None:
        """Each compiled artefact is a fnd:DerivedArtefact the job generated, derived from what the job compiled, the
        version its description names or its input as submitted, and from every published version it read (ADR-A149
        decision 10)."""
        sources = [graph.value(job, CST.fromVersion) or URIRef(f"{job}:input")]
        for iri in sorted(graph.objects(job, CST.contextGraph), key=str):
            if _VERSION_GRAPH.fullmatch(str(iri)):
                sources += sorted(v for v in self._registry(str(iri)).subjects(_HAS_IDENTITY, None) if isinstance(v, URIRef))
        for artefact in list(out.objects(job, CST.artefact)):
            out.add((artefact, RDF.type, _FND.DerivedArtefact))
            out.add((artefact, _FND.derivationKind, _FND.Compiled))
            out.add((artefact, _PROV.wasGeneratedBy, job))
            for source in sources:
                out.add((artefact, _PROV.wasDerivedFrom, source))

    def _get(self, iri: str) -> Graph:
        """A graph of the store, with each skolem IRI the writer named a blank node with read back as a blank node
        (ADR-A149 decision 13)."""
        return unskolemise(self._store.get_graph(iri))

    def _registry(self, iri: str) -> Graph:
        """A registry graph, which everyone may read, or an empty one when the registry holds none."""
        if not iri.startswith((_LINEAGE, _VERSION)):
            raise ValueError(f"{iri} is not a registry graph")
        try:
            return self._get(iri)
        except GraphNotFound:
            return Graph()

    def _held_imports(self, graph: Graph, job: URIRef) -> list:
        """The fenced imports the job names as context, each as its own graph, in the order of their graph names. They are told
        apart from the workspace's parts by name, as `_context` tells them (the service and the writer checked each when the job
        was submitted)."""
        held = []
        for iri in sorted(graph.objects(job, CST.contextGraph), key=str):
            if _IMPORT_GRAPH.fullmatch(str(iri)):
                try:
                    held.append(self._get(str(iri)))
                except GraphNotFound:
                    pass
        return held

    def _context(self, graph: Graph, job: URIRef) -> Graph:
        """The graphs a job names as its context: its own workspace's other configuration parts (STD-298), a part never
        saved reading as empty, and the published versions its workspace depends on (ADR-A149 decision 7)."""
        workspace = str(graph.value(job, CST.workspace) or "")
        allowed = re.compile(re.escape(_graph(_PART, workspace + "/part/")) + "(?:" + "|".join(_PARTS) + ")") if _WORKSPACE.fullmatch(workspace) else None
        context = Graph()
        for iri in sorted(graph.objects(job, CST.contextGraph), key=str):
            # A published version is immutable and everyone's to read (ADR-A149 decision 4). A draft that follows its
            # lineage names the lineage, so the version is read under its lineage's IRI too.
            if _VERSION_GRAPH.fullmatch(str(iri)):
                version = self._registry(str(iri))
                context += version
                for v, lineage in list(version.subject_objects(_HAS_IDENTITY)):
                    for s, p, o in version:
                        if p != _HAS_IDENTITY:
                            context.add((lineage if s == v else s, p, lineage if o == v else o))
                continue
            # A fenced import the workspace holds, which the writer checked when the job was submitted.
            if _IMPORT_GRAPH.fullmatch(str(iri)):
                try:
                    context += self._get(str(iri))
                except GraphNotFound:
                    pass
                continue
            if allowed is None or not allowed.fullmatch(str(iri)):
                raise ValueError(f"context graph {iri} is not one this job may read")
            try:
                context += self._get(str(iri))
            except GraphNotFound:
                pass
        return context

    def _read(
        self, graph: Graph, job: URIRef, predicate: URIRef, what: str, allowed: Callable[[str], Any], empty_if_missing: bool = False,
    ) -> Graph:
        """A graph the job names. A baseline may be empty, and the store keeps no empty graph, so a
        missing baseline reads as empty. A missing configuration fails the job, since the service
        writes the input of every job it publishes."""
        iri = graph.value(job, predicate)
        if iri is None:
            raise ValueError(f"job names no {what} graph")
        if not allowed(str(iri)):
            raise ValueError(f"{what} graph {iri} is not one this job may read")
        try:
            return self._get(str(iri))
        except GraphNotFound as error:
            if empty_if_missing:
                return Graph()
            raise ValueError(f"{what} graph {iri} not found") from error


def analyse_document(job: URIRef, document: Graph) -> Graph:
    """An analyse job's result: the document read as the sentence-form proposer reads it. Its artefacts are the analysis
    view, `analysis.json`, and the relations it proposes, `proposals.ttl` (contracts/config-studio/README.md)."""
    from .config_studio_jobs import _Result
    from .wording_le.analyse import analyse_wording
    from .wording_le.forms import load_profile
    from .wording_le.model import load_wording
    from .wording_le.namespaces import WRD
    from .wording_le.proposal import graph_view, proposal_graph

    wordings = [w for w in document.subjects(RDF.type, WRD.Wording) if isinstance(w, URIRef)]
    if len(wordings) != 1:
        raise ValueError(f"the document holds {len(wordings)} wordings, not one")
    profile = load_profile()
    wording = load_wording(document, str(wordings[0]))
    analysis = analyse_wording(wording, profile)
    proposal = proposal_graph(wording, analysis["elements"], f"{job}:proposals", profile)
    result = _Result(job)
    result.artefact("analysis.json", "application/json", json.dumps({**analysis, "graphView": graph_view(wording, proposal)}, sort_keys=True), "analysis")
    result.artefact("proposals.ttl", "text/turtle", proposal.serialize(format="turtle"), "analysis")
    result.conforms(True)
    return result.graph


def _own_baseline(graph: Graph, job: URIRef) -> Callable[[str], bool]:
    """Whether a graph is the baseline of the job's own workspace, the only baseline the job may read (PRI-75)."""
    workspace = str(graph.value(job, CST.workspace) or "")
    own = _graph(_PART, workspace + "/part/baseline") if _WORKSPACE.fullmatch(workspace) else None
    return lambda iri: own is not None and iri == own


SKOLEM = "urn:lattice:studio:genid:"


def unskolemise(graph: Graph) -> Graph:
    """`graph` with every skolem IRI read as a blank node, the same IRI as the same node."""
    if not any(str(t).startswith(SKOLEM) for s, _, o in graph for t in (s, o) if isinstance(t, URIRef)):
        return graph
    blank: dict = {}
    swap = lambda t: blank.setdefault(t, BNode()) if isinstance(t, URIRef) and str(t).startswith(SKOLEM) else t
    out = Graph()
    for prefix, namespace in graph.namespaces():
        out.bind(prefix, namespace, override=False)
    for s, p, o in graph:
        out.add((swap(s), p, swap(o)))
    return out


_WORKSPACE = re.compile(rf"urn:lattice:studio:ws:({_UUID})")
WRITES = TOPOLOGY["writes"]


class Publisher(Protocol):
    def publish(self, exchange: str, routing_key: str, headers: dict[str, Any], body: bytes) -> None:
        """Publish persistently, returning once the broker has confirmed it."""


class WriterStore:
    """Reads from the store, and writes a job's graph through the writer of its workspace (ADR-A136): a `job-update`
    command on the writes super stream, in its workspace's partition, which the writer checks and applies. The worker
    never writes the store itself."""

    def __init__(self, reader: GraphStore, publisher: Publisher) -> None:
        self._reader = reader
        self._publisher = publisher

    def get_graph(self, graph_iri: str) -> Graph:
        return self._reader.get_graph(graph_iri)

    def graph_names(self) -> list[str]:
        return self._reader.graph_names()

    def construct(self, query: str) -> Graph:
        return self._reader.construct(query)

    def put_graph(self, graph_iri: str, graph: Graph, others: Optional[Mapping[str, Graph]] = None) -> None:
        job = _MESSAGE.fullmatch(graph_iri)
        workspace = _WORKSPACE.fullmatch(str(graph.value(URIRef(graph_iri), CST.workspace) or ""))
        # A rebuild job names no workspace, so its writes go to the partition of its own id.
        rebuild = workspace is None and (URIRef(graph_iri), CST.kind, CST.Rebuild) in graph
        if job is None or (workspace is None and not rebuild):
            raise ValueError(f"{graph_iri} is not a job graph naming its workspace")
        dataset = Dataset()
        named = dataset.graph(URIRef(graph_iri))
        for triple in graph:
            named.add(triple)
        for name, other in (others or {}).items():
            added = dataset.graph(URIRef(name))
            for triple in other:
                added.add(triple)
        # The id names the command's receipt, so a publish repeated after a broker failure is applied once.
        headers = {"id": str(uuid.uuid4()), "sender": "worker", "command": "job-update", "job": graph_iri.rsplit(":", 1)[1]}
        if workspace is not None:
            headers["workspace"] = workspace.group(1)
        key = routing_key(workspace.group(1) if workspace is not None else headers["job"])
        self._publisher.publish(WRITES["superStream"], key, headers, dataset.serialize(format="nquads").encode("utf-8"))


def declare_topology(channel: Any, topology: Mapping[str, Any]) -> None:
    """Declares the exchanges, queues and bindings of `topology`. Idempotent.

    Each queue is bound to the exchange its `bindsTo` names and dead-letters to the one its `deadLettersTo` names, or
    nowhere when that is null, as `Topology.declare` does in the Java service (MSAI12-01).
    """
    exchanges = (topology["exchange"], topology["deadLetterExchange"])
    for exchange in exchanges:
        channel.exchange_declare(exchange=exchange, exchange_type="topic", durable=True)
    for queue in topology["queues"]:
        for field in ("bindsTo", "deadLettersTo"):
            if queue[field] is not None and queue[field] not in exchanges:
                raise ValueError(f"queue {queue['name']}: {field} names {queue[field]}, which the topology does not declare")
        if queue["deadLettersTo"] is None:
            channel.queue_declare(queue=queue["name"], durable=True)
        else:
            channel.queue_declare(queue=queue["name"], durable=True, arguments={"x-dead-letter-exchange": queue["deadLettersTo"]})
        channel.queue_bind(queue=queue["name"], exchange=queue["bindsTo"], routing_key=queue["routingKey"])


def routing_key(workspace: str) -> str:
    """The partition of a workspace's writes, as the Java side computes it: the id's first 32 bits, unsigned, modulo
    the partitions."""
    return str(int(workspace[:8], 16) % WRITES["partitions"])


def declare_writes(channel: Any) -> None:
    """Declares the writes super stream as the service and the writer do, from the packaged topology. Idempotent."""
    channel.exchange_declare(
        exchange=WRITES["superStream"], exchange_type=WRITES["exchangeType"], durable=True, arguments=WRITES["exchangeArguments"]
    )
    for i in range(WRITES["partitions"]):
        name = WRITES["partitionStream"].format(i=i)
        channel.queue_declare(queue=name, durable=True, arguments=WRITES["partitionArguments"])
        channel.queue_bind(queue=name, exchange=WRITES["superStream"], routing_key=str(i), arguments={"x-stream-partition-order": i})
