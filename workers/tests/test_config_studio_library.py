# SPDX-License-Identifier: MPL-2.0
"""A template library as a unit of the studio, and a compile that reads the libraries a scheme can read (ADR-A149, SVA-Q79 to SVA-Q82).

The fixtures in `fixtures/template-library` are one generic library, whose templates state no source path, and two schemes over
two different RDF sources that instantiate it with paths of their own."""

from __future__ import annotations

import uuid
from pathlib import Path
from urllib.parse import quote

import pytest
from rdflib import Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import RDF, SKOS, XSD

from lattice_workers import config_studio_jobs as jobs
from lattice_workers import config_studio_publish as publication
from lattice_workers.config_studio_jobs import CST, SH, run_job
from lattice_workers.config_studio_publish import HAS_IDENTITY, PINS, prepare, registry_graph, unit_of, units, version_graph
from lattice_workers.config_studio_worker import ConfigStudioWorker
from lattice_workers.fuseki_gsp import GraphNotFound

ROOT = jobs.find_root()
FIXTURES = Path(__file__).parent / "fixtures" / "template-library"
MORK = "http://www.nebularis.org/ontologies/Mork#"
LIBRARY = URIRef("http://example.org/library/records")
ITEM_SCHEME = URIRef("http://example.org/mapping/item-scheme")
ROW_SCHEME = URIRef("http://example.org/mapping/row-scheme")
NOW = "2026-12-01T10:00:00Z"
JOB = URIRef("urn:lattice:studio:job:00000000-0000-0000-0000-0000000000dd")
PIN_NAMESPACE = "https://www.nebularis.org/neuro-semantic/lattice/config-studio#"


def fixture(name: str) -> Graph:
    return Graph().parse(FIXTURES / name, format="turtle")


def text(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def copy(g: Graph) -> Graph:
    return Graph() + g


# --- a store, and the worker over it, as the studio would run them -------------------------------------------------------------

class FakeStore:
    def __init__(self) -> None:
        self.graphs: dict[str, Graph] = {}

    def get_graph(self, iri: str) -> Graph:
        if iri not in self.graphs:
            raise GraphNotFound(iri)
        return copy(self.graphs[iri])

    def put_graph(self, iri: str, graph: Graph, others=None) -> None:
        self.graphs[iri] = copy(graph)
        for name, other in (others or {}).items():
            self.graphs[name] = copy(other)


def clock():
    ticks = iter(range(10_000))
    return lambda: f"2026-12-01T10:00:{next(ticks) % 60:02d}Z"


def submit(store: FakeStore, kind: str, target: str, config: Graph, context: list[str] = (), version: str | None = None) -> URIRef:
    """A job as the service writes it, its context the graphs it names, and its input `config`."""
    iri = f"urn:lattice:studio:job:{uuid.uuid4()}"
    baseline = "urn:lattice:studio:part/" + quote("urn:lattice:studio:ws:00000000-0000-0000-0000-000000000001/part/baseline", safe="-_.~")
    store.graphs[f"{iri}:input"] = copy(config)
    store.graphs.setdefault(baseline, Graph())
    job = URIRef(iri)
    g = Graph()
    g.add((job, RDF.type, CST.Job))
    g.add((job, CST.kind, CST[kind]))
    g.add((job, CST.target, CST[target]))
    g.add((job, CST.workspace, URIRef("urn:lattice:studio:ws:00000000-0000-0000-0000-000000000001")))
    g.add((job, CST.configGraph, URIRef(f"{iri}:input")))
    g.add((job, CST.baselineGraph, URIRef(baseline)))
    for graph in context:
        g.add((job, CST.contextGraph, URIRef(graph)))
    if version is not None:
        g.add((job, CST.fromVersion, URIRef(version)))
    g.add((job, CST.status, CST.Queued))
    g.add((job, CST.submittedAt, Literal(NOW, datatype=XSD.dateTime)))
    store.graphs[iri] = g
    return job


def handle(store: FakeStore, job: URIRef) -> Graph:
    ConfigStudioWorker(store, ROOT, clock()).handle(str(job))
    done = store.graphs[str(job)]
    assert done.value(job, CST.status) == CST.Succeeded, done.value(job, CST.failureMessage)
    return done


def publish(store: FakeStore, config: Graph, target: str, unit: URIRef, context: list[str] = ()) -> tuple[URIRef, Graph]:
    """Publishes `unit` of `config` as the service and the writer would: the worker names the version, and the registry then holds
    its graph and the lineage's registry graph, which names it current."""
    job = submit(store, "Publish", target, config, context)
    store.graphs[str(job)].add((job, CST.unit, unit))
    done = handle(store, job)
    version = done.value(job, CST.version)
    artefact = next(a for a in done.objects(job, CST.artefact) if str(done.value(a, CST.path)) == "version.nt")
    content = Graph().parse(data=str(done.value(artefact, CST.content)), format="nt")
    store.graphs[version_graph(str(version))] = content
    store.graphs[registry_graph(str(unit))] = Graph()
    store.graphs[registry_graph(str(unit))].add((unit, CST.current, version))
    return version, done


def context_of(store: FakeStore, *graphs: str) -> Graph:
    """What a job reads of the graphs it names, which the worker builds."""
    job = submit(store, "Compile", "Mapping", Graph(), list(graphs))
    return ConfigStudioWorker(store, ROOT, clock())._context(store.graphs[str(job)], job)


def artefacts(g: Graph, job: URIRef) -> dict[str, str]:
    return {str(g.value(a, CST.path)): str(g.value(a, CST.content)) for a in g.objects(job, CST.artefact)}


def findings(g: Graph, job: URIRef) -> list[tuple[str, str, str | None]]:
    """The severity, code and focus of each result of a job's report."""
    report = g.value(job, CST.report)
    return sorted((str(g.value(r, SH.resultSeverity)).rsplit("#", 1)[-1], str(g.value(r, CST.code)), str(g.value(r, SH.focusNode)) if g.value(r, SH.focusNode) else None)
                  for r in g.objects(report, SH.result))


def compile_mapping(config: Graph, context: Graph | None = None) -> tuple[Graph, URIRef]:
    return run_job(JOB, "compile", "mapping", config, Graph(), ROOT, NOW, context or Graph()), JOB


@pytest.fixture()
def library() -> Graph:
    return fixture("library.ttl")


@pytest.fixture()
def registered(library):
    """A store whose registry holds the library, published by one workspace."""
    store = FakeStore()
    version, _ = publish(store, library, "Mapping", LIBRARY)
    return store, version, version_graph(str(version))


# --- the unit ------------------------------------------------------------------------------------------------------------------

def matching(g: Graph, root: URIRef) -> list[URIRef]:
    """Each unit that has a root class `root` is typed with, as the studio's list of units reads them."""
    types = set(g.objects(root, RDF.type))
    return [u for u in units().subjects(RDF.type, CST.PublicationUnit) if types & set(units().objects(u, CST.rootClass))]


def test_a_template_library_is_a_unit_of_its_own_authored_in_the_mapping_part():
    unit = CST.MappingLibraryUnit
    assert (unit, RDF.type, CST.PublicationUnit) in units()
    assert str(units().value(unit, URIRef("http://www.w3.org/2000/01/rdf-schema#label"))) == "Template library"
    assert str(units().value(unit, CST.authoredIn)) == "mapping"
    assert set(units().objects(unit, CST.rootClass)) == {URIRef(MORK + "MappingLibrary")}
    assert units().value(unit, CST.memberBy) == URIRef(MORK + "mappingScheme")


def test_no_unit_is_called_library_alone_since_the_library_part_holds_forms():
    labels = {str(units().value(u, URIRef("http://www.w3.org/2000/01/rdf-schema#label"))) for u in units().subjects(RDF.type, CST.PublicationUnit)}
    assert "Library" not in labels and "Form" in labels


def test_a_library_is_recognised_as_a_template_library_and_never_as_a_mapping_scheme(library):
    assert unit_of(library, LIBRARY) == CST.MappingLibraryUnit
    assert matching(library, LIBRARY) == [CST.MappingLibraryUnit], "no other unit has a root class the library is typed with"
    scheme = fixture("scheme-a.ttl")
    assert unit_of(scheme, ITEM_SCHEME) == CST.MappingSchemeUnit
    assert matching(scheme, ITEM_SCHEME) == [CST.MappingSchemeUnit]
    # The two units have no root class in common, and a library is typed as a library alone, so a root matches one of them.
    assert not set(units().objects(CST.MappingLibraryUnit, CST.rootClass)) & set(units().objects(CST.MappingSchemeUnit, CST.rootClass))
    assert (LIBRARY, RDF.type, URIRef(MORK + "MappingScheme")) not in library


def test_a_library_is_published_with_its_templates_under_a_version_that_names_it(library):
    out = prepare(JOB, library, LIBRARY)
    version = out.value(JOB, CST.version)
    assert str(version).startswith(str(LIBRARY) + "/rev/1-")
    assert out.value(JOB, CST.unitKind) == CST.MappingLibraryUnit and out.value(JOB, CST.lineage) == LIBRARY
    content = Graph().parse(data=str(next(out.objects(next(out.objects(JOB, CST.artefact)), CST.content))), format="nt")
    assert (version, HAS_IDENTITY, LIBRARY) in content and (version, RDF.type, URIRef(MORK + "MappingLibrary")) in content
    templates = {URIRef("http://example.org/library#" + n) for n in ("EntryTemplate", "EntryName", "EntryNote")}
    assert set(content.subjects(URIRef(MORK + "mappingScheme"), version)) == templates
    assert all(content.value(t, SKOS.prefLabel) is not None for t in templates)
    assert not list(content.subjects(URIRef(MORK + "mappingScheme"), LIBRARY)), "the lineage's name is rewritten to the version's"
    assert len(list(content.objects(version, URIRef("http://www.w3.org/ns/shacl#declare")))) == 1, "its prefixes come with it"


def test_a_scheme_that_reads_a_library_pins_the_version_it_is_published_with(registered):
    store, library_version, graph = registered
    context = context_of(store, graph)
    for lineage_read in (context, Graph()):
        # A followed lineage is found in the context, or, where the context holds none, in the registry.
        out = prepare(JOB, fixture("scheme-a.ttl"), ITEM_SCHEME, lineage_read, lambda iri: store.get_graph(iri) if iri in store.graphs else Graph())
        assert set(out.objects(JOB, PINS)) == {library_version}
        content = Graph().parse(data=str(next(out.objects(next(out.objects(JOB, CST.artefact)), CST.content))), format="nt")
        version = out.value(JOB, CST.version)
        assert (version, URIRef(MORK + "readsLibrary"), library_version) in content
        assert (version, PINS, library_version) in content
        # A template of the library the scheme instantiates is kept as written, and so pinned through its library's version.
        assert (URIRef("http://example.org/mapping#Map_Item"), URIRef(MORK + "templateMapping"), URIRef("http://example.org/library#EntryTemplate")) in content


# --- a followed lineage compiles as publication would pin it ---------------------------------------------------------------------

def test_publication_and_a_compile_pin_with_the_same_function(registered, monkeypatch):
    store, _, graph = registered
    context = context_of(store, graph)
    calls: list[str] = []
    real = publication.follow

    def spy(*args, **kwargs):
        calls.append("follow")
        return real(*args, **kwargs)

    monkeypatch.setattr(publication, "follow", spy)
    prepare(JOB, fixture("scheme-a.ttl"), ITEM_SCHEME, context, lambda iri: Graph())
    assert calls == ["follow"], "publication pins by follow"
    compile_mapping(fixture("scheme-a.ttl"), context)
    assert calls == ["follow", "follow"], "a mapping compile reads a draft by the same function"


def test_a_draft_that_follows_a_library_compiles_as_the_published_scheme_would_read_it(registered):
    store, library_version, graph = registered
    context = context_of(store, graph)
    assert (LIBRARY, RDF.type, URIRef(MORK + "MappingLibrary")) in context, "the lineage's copy of the library is in the context too"
    draft = fixture("scheme-a.ttl")
    saved = copy(draft)

    followed, job = compile_mapping(draft, context)
    assert (ITEM_SCHEME, URIRef(MORK + "readsLibrary"), LIBRARY) in draft, "the saved part still follows the lineage"
    assert isomorphic(draft, saved) and set(draft) == set(saved), "the copy is rewritten and the saved part never is"
    assert followed.value(job, CST.conforms) == Literal(True)
    assert not [f for f in findings(followed, job) if f[0] in ("Violation", "Warning")]
    files = artefacts(followed, job)
    assert "item-scheme.rq" in files and "tgt#name" in files["item-scheme.rq"] and "tgt#note" in files["item-scheme.rq"]

    # The same scheme naming the library's version compiles unchanged, and so do its queries.
    pinned = Graph()
    for s, p, o in draft:
        pinned.add((s, p, library_version if o == LIBRARY else o))
    named, job2 = compile_mapping(pinned, context)
    assert named.value(job2, CST.conforms) == Literal(True)
    assert artefacts(named, job2) == files
    assert findings(named, job2) == findings(followed, job)
    # Only the version's own graph, as a dependency on the version holds it, reads the same.
    only_version = Graph() + store.graphs[graph]
    # The compiled form states the digest of every graph it was given, so only the queries are compared.
    assert artefacts(*compile_mapping(draft, only_version))["item-scheme.rq"] == files["item-scheme.rq"]
    assert artefacts(*compile_mapping(pinned, only_version))["item-scheme.rq"] == files["item-scheme.rq"]


def test_a_library_nobody_has_published_gets_mork_rdfs_finding_and_keeps_its_name():
    draft = fixture("scheme-a.ttl")
    saved = copy(draft)
    out, job = compile_mapping(draft, Graph())
    assert out.value(job, CST.conforms) == Literal(False)
    assert ("Violation", "LibraryNotGiven", str(ITEM_SCHEME)) in findings(out, job)
    assert set(draft) == set(saved)
    # A context that holds some other published unit, and no version of this library, gives the same finding.
    other = Graph()
    other.add((URIRef("http://example.org/other/rev/1-0123456789abcdef"), HAS_IDENTITY, URIRef("http://example.org/other")))
    assert ("Violation", "LibraryNotGiven", str(ITEM_SCHEME)) in findings(*compile_mapping(draft, other))


def test_a_validation_and_a_dry_run_read_a_followed_library_the_same_way(registered):
    store, _, graph = registered
    context = context_of(store, graph)
    out = run_job(JOB, "validate", "mapping", fixture("scheme-a.ttl"), Graph(), ROOT, NOW, context)
    assert out.value(JOB, CST.conforms) == Literal(True)
    assert not [f for f in findings(out, JOB) if f[1] == "LibraryNotGiven"]


# --- templates for inputs not yet seen ---------------------------------------------------------------------------------------------

def dry_run(store: FakeStore, scheme: str, source: str, context: list[str]) -> tuple[URIRef, Graph]:
    config = fixture(scheme)
    document = URIRef("urn:lattice:studio:import:sample")
    config.add((document, RDF.type, CST.ImportDocument))
    config.add((document, CST.documentContent, Literal(text(source))))
    config.add((document, CST.documentMediaType, Literal("text/turtle")))
    job = submit(store, "DryRunJob", "Mapping", config, context)
    store.graphs[str(job)].set((job, CST.kind, CST.DryRunJob))
    return job, handle(store, job)


def written(done: Graph, job: URIRef) -> Graph:
    """What a dry run wrote, which the studio compiles under a placeholder namespace, read under the fixtures' own."""
    out = Graph()
    for content in artefacts(done, job).values():
        for s, p, o in Graph().parse(data=content, format="nt"):
            out.add(tuple(URIRef("http://example.org/out/" + t[len(jobs._MAPPING_BASE):]) if isinstance(t, URIRef) and t.startswith(jobs._MAPPING_BASE) else t for t in (s, p, o)))
    return out


@pytest.mark.parametrize("scheme, source, expected", [
    ("scheme-a.ttl", "source-a.ttl", "expected-a.ttl"),
    ("scheme-b.ttl", "source-b.ttl", "expected-b.ttl"),
])
def test_one_template_instantiated_over_two_sources_it_does_not_name_writes_each_expected_output(registered, scheme, source, expected):
    store, _, graph = registered
    library = text("library.ttl")
    assert "example.org/a#" not in library and "example.org/b#" not in library, "the library names neither source"
    job, done = dry_run(store, scheme, source, [graph])
    assert done.value(job, CST.conforms) == Literal(True)
    assert [f for f in findings(done, job) if f[0] != "Info"] == []
    assert isomorphic(written(done, job), fixture(expected))


def test_the_two_schemes_each_supply_paths_of_their_own_to_the_same_template():
    a, b = text("scheme-a.ttl"), text("scheme-b.ttl")
    assert 'mork:dataRef "a:title"' in a and 'mork:dataRef "b:text/b:caption"' in b, "each gives its paths through its own children"
    template = fixture("library.ttl")
    assert not list(template.subjects(URIRef(MORK + "dataRef"), None)), "the library states no path of its own"
    assert not list(template.subjects(URIRef(MORK + "mappingFor"), None))


# --- XML, JSON and CSV --------------------------------------------------------------------------------------------------------------

SOURCE_FORMATS = {"XML": ("xsl", "/p:items/p:item"), "JSON": ("jolt.json", "$.items[*]"), "CSV": ("rml-only", "$")}
BACKEND_FILES = (".rml.ttl", ".xsl", ".jolt.json", ".attribution.json")


def other_source(fmt: str, reads_library: bool, tag: str | None = None) -> Graph:
    """A scheme over a source of `fmt`, with a library to instantiate when it reads one, in which case the template gives the
    entry's class and name and the scheme gives neither. `tag` names its namespaces."""
    tag = tag or fmt.lower()
    library = "" if not reads_library else "mork:readsLibrary <http://example.org/library/records> ;"
    entry = "" if reads_library else 'mork:exactTBoxMatch tgt:Entry ; mork:conceptName "entry" ;'
    return Graph().parse(format="turtle", data=f"""
        @prefix mork: <{MORK}> . @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
        @prefix sh: <http://www.w3.org/ns/shacl#> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        @prefix tgt: <http://example.org/tgt#> . @prefix lib: <http://example.org/library#> .
        @prefix src: <http://example.org/source/{tag}#> . @prefix m: <http://example.org/mapping/{tag}#> .
        m:Scheme a mork:MappingScheme ; {library}
            sh:declare [ sh:prefix "p" ; sh:namespace "urn:example:items"^^xsd:anyURI ] .
        src:Source a mork:RepresentationScheme ; mork:format mork:{fmt} .
        src:Item a skos:Concept ; skos:inScheme src:Source ; mork:path "{SOURCE_FORMATS[fmt][1]}" .
        m:Item a mork:Datum ; mork:mappingScheme m:Scheme ; mork:mappingFor src:Item ;
            {entry} mork:dataRef "{'@id' if fmt == 'XML' else 'id'}" {"; mork:templateMapping lib:EntryTemplate" if reads_library else ""} .
        m:Name a mork:DataMapping ; mork:mappingScheme m:Scheme ; mork:compositeBroaderMapping m:Item ;
            mork:exactRBoxMatch tgt:name ; mork:dataRef "{'p:name' if fmt == 'XML' else 'name'}" .
    """)


@pytest.mark.parametrize("fmt", ["XML", "JSON", "CSV"])
def test_a_scheme_that_reads_a_library_over_xml_json_or_csv_compiles_as_it_does_with_the_templates_written_out(registered, fmt):
    store, _, graph = registered
    context = context_of(store, graph)
    suffix = SOURCE_FORMATS[fmt][0]

    by_hand, job = compile_mapping(other_source(fmt, False))
    written = artefacts(by_hand, job)
    assert "mapping.rml.ttl" in written and (suffix == "rml-only" or f"Scheme.{suffix}" in written)

    held, job = compile_mapping(other_source(fmt, True), context)
    read = artefacts(held, job)
    assert "LibraryNotResolvedByBackend" not in {f[1] for f in findings(held, job)}
    assert sorted(p for p in read if p.endswith(BACKEND_FILES)) == sorted(p for p in written if p.endswith(BACKEND_FILES))
    for path in read:
        if path.endswith(".rml.ttl"):
            assert isomorphic(Graph().parse(data=read[path], format="turtle"), Graph().parse(data=written[path], format="turtle")), path
        elif path.endswith(BACKEND_FILES):
            assert read[path] == written[path], path
    assert held.value(job, CST.conforms) is not None


def test_rml_mork2rml_refuses_is_a_violation_on_the_scheme_and_the_rest_of_the_compile_stands(registered, monkeypatch):
    # mork2rml refuses templates the merge refused, such as a renamed prefix that clashes again, and the studio says so.
    import mork2rml

    def refuse(self):
        raise ValueError("the templates cannot be merged in: PrefixRenameClash: as a test")
    monkeypatch.setattr(mork2rml.MorkToRmlCompiler, "compile", refuse)
    store, _, graph = registered
    out, job = compile_mapping(other_source("XML", True), context_of(store, graph))
    files = artefacts(out, job)
    assert "mapping.rml.ttl" not in files and "Scheme.xsl" in files
    refused = [f for f in findings(out, job) if f[1] == "RmlNotCompiled"]
    assert len(refused) == 1 and refused[0][0] == "Violation" and refused[0][2] == "http://example.org/mapping/xml#Scheme"


def test_a_scheme_that_reads_a_library_beside_one_that_does_not_is_written_its_rml_and_its_stylesheet_as_the_other_is():
    both = other_source("XML", False, "plain") + other_source("XML", True, "reads") + fixture("library.ttl")
    out, job = compile_mapping(both)
    files = artefacts(out, job)
    assert "example.org/mapping/plain#" in files["mapping.rml.ttl"] and "example.org/mapping/reads#" in files["mapping.rml.ttl"]
    assert "library#" not in files["mapping.rml.ttl"], "a library's templates are read through an instantiation, never written on their own"
    assert "Scheme.xsl" in files
    assert not [f for f in findings(out, job) if f[1] == "LibraryNotResolvedByBackend"]


# --- the acceptance ------------------------------------------------------------------------------------------------------------------

def test_a_scheme_compiles_against_a_library_held_as_a_dependency_pinned_when_it_is_published(library):
    """One workspace publishes the library. A second depends on its lineage and compiles a scheme that instantiates its template,
    then publishes the scheme, whose version pins the library's version. A compile of that published version reads the pinned library."""
    store = FakeStore()
    # The first workspace.
    library_version, published = publish(store, library, "Mapping", LIBRARY)
    graph = version_graph(str(library_version))
    assert published.value(next(iter(published.subjects(CST.unitKind, CST.MappingLibraryUnit))), CST.unitKind) == CST.MappingLibraryUnit

    # The second depends on the lineage, and the service names the version it follows as the job's context.
    followed = fixture("scheme-a.ttl")
    job = submit(store, "Compile", "Mapping", followed, [graph])
    compiled = handle(store, job)
    assert compiled.value(job, CST.conforms) == Literal(True)
    draft_queries = artefacts(compiled, job)["item-scheme.rq"]
    assert "tgt#name" in draft_queries
    derived = {o for a in compiled.objects(job, CST.artefact) for o in compiled.objects(a, URIRef("http://www.w3.org/ns/prov#wasDerivedFrom"))}
    assert library_version in derived, "a compiled artefact names the library version it read"

    # It publishes the scheme. The version pins the library's version, and names it where the draft named the lineage.
    scheme_version, done = publish(store, followed, "Mapping", ITEM_SCHEME, [graph])
    assert set(done.objects(done.value(None, CST.version, scheme_version), PINS)) == {library_version}
    content = store.graphs[version_graph(str(scheme_version))]
    assert (scheme_version, URIRef(MORK + "readsLibrary"), library_version) in content
    assert (scheme_version, PINS, library_version) in content
    assert not [t for t in content if LIBRARY in t], "the published scheme names no lineage"

    # A compile of the published version reads the library it pins, which the service gives from the closure of the version's pins.
    version_job = submit(store, "Compile", "Mapping", content, [version_graph(str(scheme_version)), graph], version=str(scheme_version))
    from_version = handle(store, version_job)
    assert from_version.value(version_job, CST.conforms) == Literal(True)
    assert artefacts(from_version, version_job)["item-scheme.rq"] == draft_queries, "the draft compiled as its published version does"
    assert not [f for f in findings(from_version, version_job) if f[1] == "LibraryNotGiven"]

    # The version alone, without the library it pins, cannot read it, which is why a job reads the closure.
    alone = submit(store, "Compile", "Mapping", content, [version_graph(str(scheme_version))], version=str(scheme_version))
    assert ("Violation", "LibraryNotGiven") in {(f[0], f[1]) for f in findings(handle(store, alone), alone)}


def test_a_scheme_that_reads_a_library_nobody_has_published_cannot_be_published(library):
    """A version depends only on versions, so a reference to the lineage of a library that is drafted and not published is refused."""
    with pytest.raises(ValueError, match="not published"):
        prepare(JOB, fixture("scheme-a.ttl"), ITEM_SCHEME, Graph() + library)
