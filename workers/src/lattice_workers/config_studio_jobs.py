"""Pure job logic of the Configuration Studio worker (ADR-A136). No AMQP and no HTTP.

Given a job's kind, target, configuration graph and baseline graph, `run_job` returns the result
triples the contract in `contracts/config-studio` describes. Ontology files are found through the
repository catalogue reader, never by a path written here (STD-273).
"""

from __future__ import annotations

import functools
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterable, Optional, Tuple

import pyshacl
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

from . import config_studio_layers as layers

CST = Namespace("https://www.nebularis.org/neuro-semantic/lattice/config-studio#")
SH = Namespace("http://www.w3.org/ns/shacl#")

_JOB_PREFIX = "urn:lattice:studio:job:"
_SPARQL_UPDATE = "application/sparql-update"
_SPARQL_QUERY = "application/sparql-query"
_WHOLE_GRAPH_PREFIX = "urn:x-persistence:"


def catalogue(root: Optional[Path | str] = None) -> Any:
    """The repository catalogue, loaded from `root` or found from `LATTICE_ROOT` or the working
    directory. The reader lives under `tools/`, which is not on the path of an installed worker."""
    try:
        import lattice_repo_catalogue as reader
    except ImportError:
        base = Path(root).resolve() if root is not None else _bootstrap_root()
        sys.path.insert(0, str(base / "tools"))
        import lattice_repo_catalogue as reader
    return reader.load(root)


def _bootstrap_root() -> Path:
    import os

    if os.environ.get("LATTICE_ROOT"):
        return Path(os.environ["LATTICE_ROOT"]).resolve()
    here = Path.cwd().resolve()
    for candidate in (here, *here.parents):
        if (candidate / "tools" / "lattice_repo_catalogue.py").is_file():
            return candidate
    raise RuntimeError("no repository found at or above the working directory: set LATTICE_ROOT")


def find_root(root: Optional[Path | str] = None) -> Path:
    """The repository root: `root`, else `LATTICE_ROOT`, else found from the working directory."""
    return Path(root).resolve() if root is not None else _bootstrap_root()


@functools.lru_cache(maxsize=None)
def _module_dir(root: str, module: str, role: str) -> Path:
    return catalogue(root).module(module).directory(role)


def _parse(*paths: Path) -> Graph:
    graph = Graph()
    for path in paths:
        graph.parse(path, format="turtle")
    return graph


# The ontology files each target is validated with: (module, role, file pattern) for its data, and
# (module, file) for its shapes. Surface's constraints.ttl is left out because pySHACL refuses it
# (TD-11), and the surface compiler checks those laws. No layer's rules.ttl is run.
_SPECS = {
    "persistence": [("persistence", "spec", "persistence.ttl")],
    "surface": [("surface", "spec", "surface.ttl")],
    "vocabulary": [("foundation", "spec", "*.ttl"), ("foundation", "vocab", "*.ttl"), ("vocabulary", "spec", "*.ttl")],
    "quantification": [("quantification", "spec", "*.ttl"), ("quantification", "vocab", "*.ttl")],
    "eligibility": [
        ("vocabulary", "spec", "*.ttl"), ("quantification", "spec", "*.ttl"), ("quantification", "vocab", "*.ttl"),
        ("eligibility", "spec", "*.ttl"), ("eligibility", "vocab", "*.ttl"),
    ],
    # Stated meaning, checked with the layers Instrument imports, the library's forms coming in with the input.
    "meaning": [("vocabulary", "spec", "*.ttl")] + [
        (module, role, "*.ttl")
        for module in ("foundation", "quantification", "party", "eligibility", "wording", "behaviour", "instrument")
        for role in ("spec", "vocab")
    ],
    # A mapping's target terms, which compiling it checks: the layers stated meaning is written in.
    "mapping": [("vocabulary", "spec", "*.ttl")] + [
        (module, role, "*.ttl")
        for module in ("foundation", "quantification", "party", "eligibility", "wording", "behaviour", "instrument")
        for role in ("spec", "vocab")
    ],
}
_SHAPES = {
    "persistence": [("persistence", "constraints.ttl")],
    "surface": [("surface", "structural.ttl")],
    "vocabulary": [("vocabulary", "structural.ttl"), ("vocabulary", "constraints.ttl")],
    "quantification": [("quantification", "constraints.ttl")],
    "eligibility": [("eligibility", "structural.ttl"), ("eligibility", "constraints.ttl")],
    "meaning": [("instrument", "structural.ttl"), ("instrument", "constraints.ttl")],
}
TARGETS = tuple(_SPECS)


@functools.lru_cache(maxsize=None)
def _spec(root: str, target: str) -> Graph:
    """The target's specification graph. Cached, so never modified."""
    return _parse(*(path for module, role, pattern in _SPECS[target] for path in sorted(_module_dir(root, module, role).glob(pattern))))


@functools.lru_cache(maxsize=None)
def _shapes(root: str, target: str) -> Graph:
    """The shapes graph to validate against. Cached, so never modified."""
    return _merge(_spec(root, target), _parse(*(_module_dir(root, module, "shapes") / name for module, name in _SHAPES[target])))


def _merge(*graphs: Graph) -> Graph:
    merged = Graph()
    for graph in graphs:
        for prefix, namespace in graph.namespaces():
            merged.bind(prefix, namespace, override=False)
        merged += graph
    return merged


class _Result:
    """The triples a job adds to its graph, with deterministic minted IRIs."""

    def __init__(self, job: URIRef) -> None:
        self.job = job
        self.graph = Graph()
        self.report = URIRef(f"{job}#report")
        self._count = 0
        self.graph.add((job, CST.report, self.report))
        self.graph.add((self.report, RDF.type, SH.ValidationReport))

    def _mint(self, kind: str) -> URIRef:
        self._count += 1
        return URIRef(f"{self.job}#{kind}-{self._count}")

    def finding(self, severity: URIRef, message: str, code: Optional[str] = None, focus: Any = None, path: Any = None, value: Any = None) -> None:
        node = self._mint("result")
        add = self.graph.add
        add((self.report, SH.result, node))
        add((node, RDF.type, SH.ValidationResult))
        add((node, SH.resultSeverity, severity))
        add((node, SH.resultMessage, Literal(message)))
        if code is not None:
            add((node, CST.code, Literal(code)))
        if isinstance(focus, URIRef):
            add((node, SH.focusNode, focus))
        if isinstance(path, URIRef):
            add((node, SH.resultPath, path))
        if value is not None:
            add((node, SH.value, value))

    def conforms(self, value: bool) -> None:
        literal = Literal(value, datatype=XSD.boolean)
        self.graph.add((self.job, CST.conforms, literal))
        self.graph.add((self.report, SH.conforms, literal))

    def artefact(self, path: str, media_type: str, content: str, group: str, stratum: Optional[int] = None) -> None:
        node = self._mint("artefact")
        add = self.graph.add
        add((self.job, CST.artefact, node))
        add((node, RDF.type, CST.Artefact))
        if stratum is not None:
            add((node, CST.stratum, Literal(stratum, datatype=XSD.nonNegativeInteger)))
        add((node, CST.path, Literal(path)))
        add((node, CST.mediaType, Literal(media_type)))
        add((node, CST.content, Literal(content)))
        add((node, CST.group, Literal(group)))

    def gap(self, group: str, obligation: str, message: str) -> None:
        node = self._mint("gap")
        add = self.graph.add
        add((self.job, CST.gap, node))
        add((node, RDF.type, CST.Gap))
        add((node, CST.group, Literal(group)))
        add((node, CST.obligation, Literal(obligation)))
        add((node, CST.message, Literal(message)))


def _copy_shacl_report(result: _Result, report: Graph, keep: Callable[[Any], bool] = lambda focus: True) -> list:
    """Copies pySHACL's results whose focus node `keep` accepts, sorted, with minted IRIs, and returns the severity of each
    one copied. Blank-node shape and path references are dropped, since their identifiers differ between processes."""
    rows = []
    for node in report.subjects(RDF.type, SH.ValidationResult):
        def one(predicate: URIRef) -> Any:
            value = report.value(node, predicate)
            return None if isinstance(value, BNode) else value

        messages = sorted(str(m) for m in report.objects(node, SH.resultMessage))
        rows.append((
            str(one(SH.resultSeverity)), str(one(SH.focusNode)), str(one(SH.resultPath)),
            str(one(SH.sourceConstraintComponent)), messages, one(SH.focusNode), one(SH.resultPath),
            one(SH.resultSeverity), one(SH.sourceConstraintComponent), one(SH.value),
        ))
    rows = sorted((row for row in rows if keep(row[5])), key=lambda row: row[:5])
    for row in rows:
        _, _, _, _, messages, focus, path, severity, component, value = row
        node = result._mint("result")
        add = result.graph.add
        add((result.report, SH.result, node))
        add((node, RDF.type, SH.ValidationResult))
        for predicate, obj in ((SH.focusNode, focus), (SH.resultPath, path), (SH.resultSeverity, severity),
                               (SH.sourceConstraintComponent, component), (SH.value, value)):
            if obj is not None:
                add((node, predicate, obj))
        for message in messages:
            add((node, SH.resultMessage, Literal(message)))
    return [row[7] for row in rows]


def _validate(result: _Result, target: str, config: Graph, baseline: Graph, root: str, now: datetime,
              context: Optional[Graph] = None) -> None:
    if target == "mapping":
        result.conforms(_mapping_findings(result, config, baseline, root, now))
        return
    data = _merge(Graph() if target == "surface" else _spec(root, target), baseline, config)
    conforms, report, _ = pyshacl.validate(
        data, shacl_graph=_shapes(root, target), inference="none", advanced=True, allow_warnings=True
    )
    # A finding about a subject only the context holds is that part's own validation's to report.
    kept = _copy_shacl_report(result, report, lambda focus: not (
        isinstance(focus, URIRef) and context is not None and (focus, None, None) in context and (focus, None, None) not in config))
    conforms = not any(severity == SH.Violation for severity in kept)
    # The dal: shapes target the dimension classes, so a dal:DataAccessProfile that declares several
    # dimensions at once is checked only by the compiler. Its refusal and warnings join the report.
    compiled = True
    if target == "persistence":
        compiled = _persistence_findings(result, config, baseline, root) is not None
    elif target == "vocabulary":
        layers.resolution_table(result, _merge(baseline, config), now)
    elif target == "eligibility":
        compiled = layers.eligibility(result, data, now)
    result.conforms(bool(conforms) and compiled)
    if target == "surface":
        result.finding(
            SH.Warning, "Surface constraints.ttl was not run, since pySHACL refuses it. Compile to check those laws.",
            "ConstraintsNotRun",
        )


# The namespace a mapping's compiled queries mint under. The studio never runs them on its own data, so it is a placeholder.
_MAPPING_BASE = "urn:lattice:studio:mapping/"
_MAPPING_SEVERITY = {"error": SH.Violation, "warning": SH.Warning}


def _mapping_findings(result: _Result, config: Graph, baseline: Graph, root: str, now: datetime, compiled: Optional[list] = None) -> bool:
    """Compiles every mapping scheme with mork_rdf, which validates it against MORK's shapes first and checks its target
    terms against the layers, and records each finding on the mapping it concerns. A finding that asks for review, such
    as an uncertain mapping, is information. Returns whether nothing is an error."""
    from mork_propose.check import check_graph

    # A draft that follows a library's lineage compiles as its published version would, which pins the lineage to a version. The
    # copy is rewritten and the saved part never is. A library nobody has published, which the context holds no version of, keeps
    # its name and gets mork_rdf's own finding.
    config = _followed(config, baseline)
    checked = check_graph(_merge(baseline, config), base=_MAPPING_BASE, at=now, target_vocabulary=_spec(root, "mapping"), compiled_out=compiled)
    for _, severity, code, about, message in checked.findings:
        result.finding(_MAPPING_SEVERITY.get(severity, SH.Info), message, code, URIRef(str(about)) if about else None)
    return not any(f[1] == "error" for f in checked.findings)


def _followed(config: Graph, context: Graph) -> Graph:
    """`config` with each reference to a lineage `context` holds a version of rewritten to that version, by the function
    publication pins with (`config_studio_publish.follow`), so a compile reads what the published version would be read as."""
    from .config_studio_publish import follow

    return follow(config, None, context)[0]


def _compile_mapping(result: _Result, config: Graph, baseline: Graph, root: str, now: datetime) -> None:
    """Each scheme's compiled form as RDF, and its queries in the order a run takes them, grouped by scheme. A scheme whose
    source is JSON, XML or CSV, which mork_rdf leaves to another backend, is compiled to RML as well, with mork2rml, under
    its scheme's namespace."""
    from mork_rdf import to_rdf

    merged = _merge(baseline, config)
    # A scheme that reads a library over XML, JSON or CSV waits for SVA-M2b, which is told once, on the scheme.
    held = _waiting_for_backends(merged)
    for scheme in sorted(held, key=str):
        result.finding(
            SH.Warning, "the scheme reads a library, and the RML, XSLT and JOLT backends resolve no library's template yet, so none is written for it. "
            "Its SPARQL form is compiled as for any scheme", "LibraryNotResolvedByBackend", scheme)
    _compile_rml(result, merged, held)

    compiled: list = []
    result.conforms(_mapping_findings(result, config, baseline, root, now, compiled))
    for c in compiled:
        name = re.sub(r"[^A-Za-z0-9_-]+", "-", c.scheme.rsplit("#", 1)[-1].rsplit("/", 1)[-1]).strip("-") or "scheme"
        result.artefact(f"{name}.compiled.ttl", "text/turtle", to_rdf(c).serialize(format="turtle"), c.scheme)
        queries = sorted(c.queries, key=lambda q: (q.stratum, q.box != "tbox", q.mapping, q.kind))
        text = "\n\n".join(f"# {q.kind} for {q.mapping}, stratum {q.stratum}, {q.box}\n{q.text}" for q in queries)
        result.artefact(f"{name}.rq", "application/sparql-query", text + "\n", c.scheme)
    _compile_transforms(result, merged, now, held)


# The media type of each transform, by the format it reads. Its attribution table is `{path}.attribution.json` beside it.
_TRANSFORMS = {"xml": ("xsl", "application/xslt+xml"), "json": ("jolt.json", "application/json")}


def _waiting_for_backends(g: Graph) -> frozenset:
    """The schemes of `g` that read a library, with `mork:readsLibrary`, and whose mappings read a JSON, XML, CSV or YAML source.
    `mork2rml` and `mork_transforms` resolve no library's template (SVA-M2b), so what they would write for one leaves out every
    template the library holds and is silently wrong. A scheme over an RDF source is compiled by `mork_rdf`, which does resolve them.
    A mapping's source is its concept's representation scheme, which a template it instantiates may give in its place."""
    waiting = set()
    for scheme in g.subjects(RDF.type, URIRef(_MORK + "MappingScheme")):
        if not isinstance(scheme, URIRef) or (scheme, URIRef(_MORK + "readsLibrary"), None) not in g:
            continue
        pending, seen = list(g.subjects(URIRef(_MORK + "mappingScheme"), scheme)), set()
        while pending:
            mapping = pending.pop()
            if mapping in seen:
                continue
            seen.add(mapping)
            pending += [t for t in g.objects(mapping, URIRef(_MORK + "templateMapping"))]
            for concept in g.objects(mapping, URIRef(_MORK + "mappingFor")):
                for representation in g.objects(concept, URIRef("http://www.w3.org/2004/02/skos/core#inScheme")):
                    if any(f in _RML_FORMATS for f in g.objects(representation, URIRef(_MORK + "format"))):
                        waiting.add(scheme)
    return frozenset(waiting)


def _without_schemes(g: Graph, schemes: Iterable[Any]) -> Graph:
    """`g` less each given scheme and its mappings, and less every library and its templates, which no backend that writes
    for the source's own format reads on its own."""
    gone = set(schemes) | set(g.subjects(RDF.type, URIRef(_MORK + "MappingLibrary")))
    gone |= {m for scheme in gone for m in g.subjects(URIRef(_MORK + "mappingScheme"), scheme)}
    out = Graph()
    for prefix, namespace in g.namespaces():
        out.bind(prefix, namespace, override=False)
    for t in g:
        if t[0] not in gone:
            out.add(t)
    return out


def _compile_transforms(result: _Result, g: Graph, now: datetime, held: Optional[frozenset] = None) -> None:
    """Each scheme over an XML or JSON source compiled with mork_transforms to an XSLT 3.0 stylesheet or a JOLT chain
    (ADR-A148), with the table that attributes what a run writes to its mappings, which the transforms worker reads. What
    a backend refuses or warns of is a finding on its mapping, and the reader's notes are the SPARQL backend's already."""
    from mork_transforms import attribution, compile_xslt, plan, source_formats
    from mork_transforms.jolt import compile_jolt

    held = _waiting_for_backends(g) if held is None else held
    for scheme in sorted(g.subjects(RDF.type, URIRef(_MORK + "MappingScheme")), key=str):
        if scheme in held:
            continue
        name = re.sub(r"[^A-Za-z0-9_-]+", "-", str(scheme).rsplit("#", 1)[-1].rsplit("/", 1)[-1]).strip("-") or "scheme"
        for fmt in sorted(source_formats(g, scheme)):
            p = plan(g, scheme, fmt, base=_MAPPING_BASE, at=now)
            text, findings = (compile_xslt(p), p.findings) if fmt == "xml" else compile_jolt(p)
            for f in findings if fmt == "xml" else p.findings + findings:
                if f.severity.value in _MAPPING_SEVERITY:
                    result.finding(_MAPPING_SEVERITY[f.severity.value], f.message, f.code, URIRef(f.mapping) if f.mapping else None)
            suffix, media = _TRANSFORMS[fmt]
            result.artefact(f"{name}.{suffix}", media, text, str(scheme))
            table = json.dumps(attribution(p), indent=1, sort_keys=True)
            result.artefact(f"{name}.{suffix}.attribution.json", "application/json", table + "\n", str(scheme))


# The media types a sample source may be given in. JSON-LD is left out, since a context it names would be fetched.
_SAMPLE_FORMATS = {"text/turtle": "turtle", "application/n-triples": "nt"}


class Recorder:
    """The sink of a mapping's run, `mork_rdf.run`'s `Sink`: it keeps what each construct and closure wrote, by mapping and stratum. The
    studio's dry run of a mapping and its sample run over an RDF source both run with it, so they write the same triples."""

    def __init__(self) -> None:
        self.out: dict = {}

    def write(self, query, triples) -> None:
        self.out.setdefault((query.mapping, query.stratum), set()).update(triples)

    def close(self) -> None:
        pass


def mapping_artefact_path(mapping: str, stratum: int) -> str:
    """The path of what a mapping wrote at a stratum, `{stratum}/{name}.nt`, with the name the mapping's IRI ends in."""
    name = re.sub(r"[^A-Za-z0-9_-]+", "-", mapping.rsplit("#", 1)[-1].rsplit("/", 1)[-1]).strip("-") or "mapping"
    return f"{stratum}/{name}.nt"


def run_mapping(job: URIRef, config: Graph, baseline: Graph, root: str, submitted_at: str) -> Graph:
    """A dry run of the mapping part over the sample source its one cst:ImportDocument carries: every scheme compiled,
    then run stratum by stratum, with what each mapping wrote at each stratum as an N-Triples artefact grouped by the
    mapping and marked with its stratum. Nothing is written but the job."""
    import pyoxigraph as ox
    from mork_rdf import run

    now = datetime.fromisoformat(submitted_at.replace("Z", "+00:00"))
    result = _Result(job)
    documents = list(config.subjects(RDF.type, CST.ImportDocument))
    if len(documents) != 1:
        raise ValueError("a mapping's dry run needs exactly one cst:ImportDocument, its sample source")
    content, media = config.value(documents[0], CST.documentContent), config.value(documents[0], CST.documentMediaType)
    if str(media) not in _SAMPLE_FORMATS:
        raise ValueError(f"a sample source is Turtle or N-Triples, not {media}")
    sample = Graph().parse(data=str(content), format=_SAMPLE_FORMATS[str(media)])
    mappings = Graph()
    for t in config:
        if t[0] != documents[0]:
            mappings.add(t)

    compiled: list = []
    conforms = _mapping_findings(result, mappings, baseline, root, now, compiled)
    for c in compiled:
        recorder = Recorder()
        ran = run(c, sample, sink=recorder)
        for f in ran.findings:
            message = f"{f.message} ({f.value})" if f.value else f.message
            result.finding(SH.Warning, message, f.code, URIRef(f.mapping) if f.mapping else None)
        for (mapping, stratum), triples in sorted(recorder.out.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            text = ox.serialize(sorted(triples, key=str), format=ox.RdfFormat.N_TRIPLES).decode("utf-8")
            result.artefact(mapping_artefact_path(mapping, stratum), "application/n-triples", text, mapping, stratum)
    result.conforms(conforms)
    return result.graph


_MORK = "http://www.nebularis.org/ontologies/Mork#"
_RML_FORMATS = {URIRef(_MORK + f) for f in ("JSON", "XML", "CSV", "YAML")}


def _compile_rml(result: _Result, g: Graph, held: Optional[frozenset] = None) -> None:
    import mork2rml

    held = _waiting_for_backends(g) if held is None else held
    if held or (None, RDF.type, URIRef(_MORK + "MappingLibrary")) in g:
        # What is left once the schemes that read a library, and every library's templates, are put aside. A library's
        # templates are read through the scheme that instantiates them, so none is a mapping to write on its own. Where that
        # leaves no mapping, nothing is written.
        g = _without_schemes(g, held)
        if held and next(g.subject_objects(URIRef(_MORK + "mappingScheme")), None) is None:
            return
    representations = sorted(s for s, f in g.subject_objects(URIRef(_MORK + "format")) if f in _RML_FORMATS)
    if not representations:
        return
    schemes = sorted(g.subjects(RDF.type, URIRef(_MORK + "MappingScheme")), key=str)
    scheme = str(schemes[0]) if schemes else ""
    base = scheme[: max(scheme.rfind("#"), scheme.rfind("/")) + 1] or "urn:lattice:studio:rml/"
    source = g.value(representations[0], URIRef(_MORK + "identifier"))
    if len(schemes) > 1:
        result.finding(SH.Info, f"the schemes are compiled to RML together, under {base}", "RmlTogether")
    rml = mork2rml.MorkToRmlCompiler(g, base_iri=base, default_source=str(source) if source else None).compile()
    result.artefact("mapping.rml.ttl", "text/turtle", rml.serialize(format="turtle"), scheme or "rml")


def _persistence_findings(result: _Result, config: Graph, baseline: Graph, root: str) -> Optional[Tuple[Graph, Any]]:
    """Compiles the configuration and records the compiler's refusal, or each of its warnings.
    Returns the compiled profile and targets, or None when the compiler refused."""
    from persistence.compiler import CompileError, compile_to_graph

    try:
        profile, compiled = compile_to_graph(_merge(_spec(root, "persistence"), baseline, config))
    except CompileError as error:
        focus = error.target.cls
        named = focus if not str(focus).startswith(_WHOLE_GRAPH_PREFIX) else None
        result.finding(SH.Violation, str(error.cause), type(error.cause).__name__, named)
        return None
    seen = sorted({
        (d.kind, d.message, str(ct.target.cls))
        for ct in compiled for d in ct.diagnostics if d.severity == "WARNING"
    })
    for kind, message, cls in seen:
        result.finding(SH.Warning, message, kind, URIRef(cls))
    return profile, compiled


def _compile_persistence(result: _Result, config: Graph, baseline: Graph, root: str) -> None:
    from persistence.gaps import find_gaps
    from persistence.instantiate import instantiate_by_target

    found = _persistence_findings(result, config, baseline, root)
    result.conforms(found is not None)
    if found is None:
        return
    profile, compiled = found
    result.artefact("compiled-profile.ttl", "text/turtle", profile.serialize(format="turtle"), "profile")
    for group, operations in sorted(instantiate_by_target(profile).items()):
        for operation, text in sorted(operations.items()):
            name = operation.replace(":", "_").replace("/", "_") + ".rq"
            media = _SPARQL_UPDATE if name.endswith(".ru") else _SPARQL_QUERY
            result.artefact(f"{group}/{name}", media, text, group)
    for gap in find_gaps(compiled):
        result.gap(gap.target, gap.obligation, f"[{gap.gap}] {gap.message}")


def _compile_surface(result: _Result, config: Graph, baseline: Graph, root: str, now: str) -> None:
    from surface.compile import CompileError, SurfaceCompiler, render
    from surface.model import ContractError, read_contracts

    # A promotion onto a LATTICE term, such as fnd:externalKey, finds it declared in the substrate's specifications.
    source = _merge(config, baseline, _spec(root, "vocabulary"))
    try:
        contracts = read_contracts(config)
    except ContractError as error:
        result.finding(SH.Violation, str(error), type(error).__name__)
        result.conforms(False)
        return
    failed = False
    for contract in sorted(contracts, key=lambda c: c.key):
        try:
            compiled = SurfaceCompiler(contract, source, now).compile()
            files = render(compiled)
        except (CompileError, ContractError, ValueError) as error:
            result.finding(SH.Violation, str(error), type(error).__name__, contract.iri)
            failed = True
            continue
        for warning in compiled.warnings:
            result.finding(SH.Warning, str(warning), "SurfaceWarning", contract.iri)
        for name, text in sorted(files.items()):
            result.artefact(f"{contract.key}/{name}.ttl", "text/turtle", text, contract.key)
    if _compile_projections(result, source, root, now):
        failed = True
    result.conforms(not failed)
    if not failed:
        _maintenance_artefacts(result, contracts)


_COMPILE_SEVERITY = {"error": SH.Violation, "warning": SH.Warning, "info": SH.Info}


def _compile_projections(result: _Result, source: Graph, root: str, now: str) -> bool:
    """Lowers every projection contract of the configuration with Surface's lowering and compiles each scheme with `mork_rdf`, holding each compiled
    form and each lowered scheme as artefacts of the group `projections` beside the manifest that names them (`config_studio_projections`). The compiler's findings are the
    job's, with their severities, on the contract, so `DerivationReview`, `ExpansionReview` and `MappingReview` are warnings. A contract that cannot
    be lowered or compiled is a violation that names it. A configuration with no projection adds nothing. Returns whether a violation was found."""
    from . import config_studio_projections as projections
    from surface.model import ContractError

    try:
        compiled = projections.lower_and_compile(source, source, datetime.fromisoformat(now.replace("Z", "+00:00")))
    except ContractError as error:
        result.finding(SH.Violation, str(error), type(error).__name__)
        return True
    failed = False
    for item in compiled:
        if item.refusal is not None:
            result.finding(SH.Violation, f"the projection {item.key} could not be compiled: {item.refusal}", "ProjectionRefused", item.iri)
            failed = True
            continue
        if item.compiled is None:
            result.finding(SH.Info, f"the projection {item.key} states nothing to write, so it has no compiled form", "ProjectionNotCompiled", item.iri)
            continue
        for finding in item.compiled.findings:
            severity = _COMPILE_SEVERITY.get(finding.severity.value, SH.Info)
            result.finding(severity, finding.message, finding.code, item.iri)
            failed = failed or severity == SH.Violation
    entries = projections.manifest(item for item in compiled if item.refusal is None)
    if entries:
        from mork_rdf import to_rdf

        by_scheme = {item.scheme: item for item in compiled if item.compiled is not None and item.refusal is None}
        for entry in entries:
            item = by_scheme[entry["scheme"]]
            result.artefact(entry["path"], "text/turtle", to_rdf(item.compiled).serialize(format="turtle"), projections.PROJECTIONS)
            result.artefact(entry["mork"], "text/turtle", item.lowered.serialize(format="turtle"), projections.PROJECTIONS)
        result.artefact(projections.MANIFEST, "application/json", projections.manifest_text(entries), projections.PROJECTIONS)
    return failed


MAINTENANCE = "maintenance"
"""The group of the artefacts a surface compilation holds for the surface simulator, in the layout `config_studio_stage.py` stages for the
studio's own promotions: `partition-clear.rq`, a `{key}-fill-all.rq`, a `{key}-reach.rq` and a `{key}-read-set.rq` for each contract that has them,
and the `manifest.json` that names them."""


def _maintenance_artefacts(result: _Result, contracts: Iterable[Any]) -> None:
    """What the run worker needs to simulate a write over a source, since it has no compiler to generate it. A promotion whose rows a write
    keeps has the fill the writer sends (`surface.maintenance.fill_all`, which reads the world as the compiler does) and the query that names the
    sources another write reaches (`surface.maintenance.reach`), and a contract that materialises rows has the query that gives the graph its
    read set hashes (`surface.invalidation.instance_graph_query`). A contract a write does not keep is listed with the reason."""
    from persistence.ir_render import render
    from surface.invalidation import instance_graph_query
    from surface.maintenance import MaintenanceRefused, fill_all, partition_clear, reach

    manifest = []
    for contract in sorted(contracts, key=lambda c: c.key):
        entry: dict[str, Any] = {"key": contract.key, "contract": str(contract.iri), "kind": "index" if contract.is_index else "promotion"}
        if contract.emits_assertions:
            entry["readSet"] = f"{contract.key}-read-set.rq"
            result.artefact(f"{MAINTENANCE}/{entry['readSet']}", _SPARQL_QUERY, instance_graph_query(contract), MAINTENANCE)
        if not contract.emits_assertions:
            entry["reason"] = "the contract stores no rows, since it only defines"
        elif contract.is_index:
            entry["reason"] = "an index mints its symbols under its naming policy, which a write does not do yet"
        else:
            try:
                text, lookup = render(fill_all(contract)), render(reach(contract))
            except MaintenanceRefused as refused:
                entry["reason"] = refused.reason
            else:
                entry["fill"] = f"{contract.key}-fill-all.rq"
                entry["reach"] = f"{contract.key}-reach.rq"
                result.artefact(f"{MAINTENANCE}/{entry['fill']}", _SPARQL_UPDATE, text, MAINTENANCE)
                result.artefact(f"{MAINTENANCE}/{entry['reach']}", _SPARQL_QUERY, lookup, MAINTENANCE)
        manifest.append(entry)
    if any("fill" in entry for entry in manifest):
        result.artefact(f"{MAINTENANCE}/partition-clear.rq", _SPARQL_UPDATE, render(partition_clear()), MAINTENANCE)
    result.artefact(f"{MAINTENANCE}/manifest.json", "application/json", json.dumps(manifest, indent=2) + "\n", MAINTENANCE)


def run_job(
    job: URIRef, kind: str, target: str, config: Graph, baseline: Graph, root: Path | str, submitted_at: str,
    context: Optional[Graph] = None,
) -> Graph:
    """The triples a finished job adds. `kind` is `validate` or `compile`, `target` is `persistence`
    or `surface`. `submitted_at` is the compile time of a surface, so two runs give the same files. `context` is the
    workspace's other parts, read as the baseline is and never reported on (ADR-A149 decision 7)."""
    context = context if context is not None else Graph()
    baseline = _merge(baseline, context) if len(context) else baseline
    if kind not in ("validate", "compile") or target not in TARGETS:
        raise ValueError(f"unknown job kind {kind!r} or target {target!r}")
    if kind == "compile" and target in ("vocabulary", "quantification"):
        raise ValueError(f"{target} configuration has nothing to compile")
    base = str(Path(root).resolve())
    now = datetime.fromisoformat(submitted_at.replace("Z", "+00:00"))
    result = _Result(job)
    if kind == "validate":
        _validate(result, target, config, baseline, base, now, context)
    elif target == "persistence":
        _compile_persistence(result, config, baseline, base)
    elif target == "mapping":
        _compile_mapping(result, config, baseline, base, now)
    elif target == "eligibility":
        result.conforms(layers.eligibility_artefacts(result, _merge(_spec(base, target), baseline, config), now))
    else:
        _compile_surface(result, config, baseline, str(root), submitted_at)
    return result.graph
