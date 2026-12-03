<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Sketch: baseline management, canvases and run panes for the Configuration Studio

**Unit:** `studio-visual-authoring` (SVA), raised by the maintainer on 2026-11-12
**Status:** sketch. SVA-Q1 to SVA-Q16 answered 2026-11-12
**Plan:** [studio-visual-authoring.md](../plans/studio-visual-authoring.md)
**Status record:** [studio-visual-authoring.md](../status/studio-visual-authoring.md)
**Builds on:** [ADR-A136](../../architecture/decisions/ADR-A136-configuration-studio.md) and its amendments (the studio, its writers and its worker), [ADR-A149](../../architecture/decisions/ADR-A149-publication-from-the-studio.md) (fenced imports, dependencies, units), [ADR-A88](../../architecture/decisions/ADR-A88-ontology-import-resolution-for-consumers.md) (the XML catalog), [ADR-A148](../../architecture/decisions/ADR-A148-mork-transform-backends.md) (the transforms worker), the [events sketch](browser-events-over-web-mqtt.md) (PM-Q18, PM-Q20), [ADR-A132](../../architecture/decisions/ADR-A132-persistence-caller-library.md) (the caller library)

## 1. The scene

The maintainer asked for six things. The baseline should import ontologies with their imports, resolved through an XML catalog as Protege resolves them, and show how ontologies and vocabularies relate. An ontology element should show its axioms in a form. The ontology should be drawn in several views. Persistence and surface configuration should each have an editable canvas and a simulator. Mapping mode should list its mapping schemes, gain reusable template libraries, and replace its automatic sample run with a pane where the author picks what to run and reads what it wrote.

What exists today, each fact read from the source on 2026-11-12.

| Area | Today | Where |
|---|---|---|
| baseline | one part of a workspace. An uploaded graph is sorted into parts by namespace. The view is a class tree, a class's properties and a Replace button | `BaselineView.tsx`, `rdf/split.ts` |
| `owl:imports` | no code in the browser, the service or the worker reads it | a search of `apps/config-studio/src`, `platform/config-studio-*` and the worker |
| fenced imports | a workspace holds read-only graphs stored once by the digest of their content, which every job reads as context. A `fence` job digests one, and `POST …/imports?job=` holds it | ADR-A149 decision 6, the contract's HTTP table |
| the catalog | `ontology/catalog-v001.xml` is generated, with a stub in each directory that chains to it by `nextCatalog`. rdflib has no catalog support, so the same tool holds a small resolver | ADR-A88, `tools/ontology_catalog.py` (CAP-18) |
| forms | every field is derived from SHACL shapes first, then `rdfs:domain` and `rdfs:range` | `rdf/shapes.ts`, `rdf/vocabulary.ts`, the architecture's "Forms are read from the ontology" |
| mapping schemes | a `select` appears when a workspace holds more than one scheme | `MappingView.tsx`, the `Mapping scheme` select |
| the mapping canvas | React Flow 12, one node a mapping, links for parent, template and source. Positions are kept in the browser, never in the graph | `MappingCanvas.tsx` |
| templates | a template is merged only when it is among the mappings of the scheme being read (`if t in present`), and the canvas draws a template link only inside one scheme | `tools/mork_rdf/src/mork_rdf/read.py`, `MappingCanvas.tsx` |
| the sample run | a text box and a file button. The part reruns 800 ms after it or the sample changes. A Turtle sample is a `dry-run` job. An XML or JSON sample compiles the part, then posts to `/transforms`, where the service waits up to 30 seconds on RabbitMQ's direct reply-to | `useSampleRun` in `MappingView.tsx`, `RabbitJobBus.java`, the contract's Transforms section |
| an earlier answer | XJ-Q8 chose the waiting request for a transform on 2026-10-30, "for now", with a push for jobs that run long. The push it drew used Web STOMP, before PM-Q18 chose Web MQTT for the studio's events | the [mork-transforms plan](../plans/mork-transforms.md), XJ-Q8 |
| the transforms worker | takes one request at a time (`basicQos(1)`), writes nothing, and replies with a Turtle graph | `TransformsMain.java` |
| events | the writer publishes a CloudEvent for each applied job update, holding the status and the workspace and never content. Each service instance reads every event and every watch frame through queues of its own, and publishes to a tab's own MQTT topic after checking `mayRead` | `Relay.java`, `Notifier.java`, the contract's Completion events section |
| persistence | `compile` writes a `dal:CompiledProfile`, `instantiate` writes one SPARQL file per operation and target. A caller binds parameters, fills request-time slots and checks the request with the caller library, which has a Java port the writer uses | `tools/persistence/README.md`, ADR-A149 decision 12 |
| surface | promotions are maintained in the write by a clear and a fill per source family. A projection lowers to a MORK mapping graph | the contract's Promotions section, ADR-A18 |
| RML | the studio compiles a scheme to RML and nothing in the studio runs it. `tools/spc` holds a wrapper that calls RMLMapper as a subprocess | `mork2rml.py`, `tools/spc/python/src/spc/ingress/rml_executor.py`, TD-151 |

Three of these constrain every option below.

1. **A blocked request is the studio's only way to return a result that is not stored.** The transforms route holds an HTTP request open while one worker runs one transform. A simulator that answers each edit would hold many.
2. **Events are hints.** They are sent at QoS 0 on a clean session, and a reader that misses one reads the job again from the store. Nothing that is sent only as an event can be read again.
3. **The store's commit is the cost of a write.** A small update on TDB2 costs about its commit ([TSD-44](../../architecture/triple-store-discovery.md#tsd-44-a-small-update-on-fuseki-tdb2-costs-its-commit-so-batching-updates-is-the-lever-for-write-throughput)), a workspace's writes are applied in order by one writer, and a delete leaves space TDB2 reclaims only by compaction.

## 2. Terms

- **Mapping scheme** is the repository's term for what the request calls a mapping graph, a `mork:MappingScheme` and the mappings that name it. This sketch uses it throughout.
- **A run** executes compiled artefacts over an input that is not saved, and stores nothing. It is a deterministic function of the compile job, the input and a time the request states.
- **A simulator** is a pane whose runs show what a write would do to the graph. Persistence and surface each have one.
- **The sample pane** is mapping mode's pane. It runs a compiled mapping over a sample source, which is a test and no simulation, so it is labelled Sample.
- **A sample world** is the small dataset a tab holds for a workspace's simulators, as TriG, with the steps that made it.

## 3. The shell

Every mode keeps the navigation on the left and its editor or canvas in the middle. The right-hand dock holds the inspector today. It gains a second tab, the run pane, laid out the same way in every mode.

```mermaid
flowchart LR
    subgraph Left["Left rail"]
        N["mode navigation"]
        L["the mode's list, for example mapping schemes and template libraries"]
    end
    subgraph Middle["Middle"]
        C["canvas or editor"]
    end
    subgraph Dock["Right dock, run pane"]
        K["controls: what to run, which compiled form, which input, Run"]
        D["displays: canvas, table, text"]
    end
    N --> L
    L --> C
    C --> K
    K --> D
```

| Mode | Left list | Canvas | Run pane |
|---|---|---|---|
| Baseline | ontologies and imports, with what is missing | the import graph, class and property views | none |
| Persistence | scopes: aggregates, profiles, scope nodes | the exploded view | Simulator |
| Surface | contracts by kind | read paths and what each contract instantiates | Simulator |
| Mapping | schemes and template libraries | the mapping canvas, as today | Sample |

The controls sit on the left of the pane and the displays on the right, as the maintainer asked. A pane says which compile job its picture comes from, and says so when the configuration has moved since, which keeps the rule of [ux-design.md](../../architecture/ux-design.md) that nothing is shown as done before the server confirms it.

## 4. Runs

This section decides how a result that is not stored reaches a browser without a request waiting for it. It is the part of the design where concurrent flows can go wrong, so it is drawn in full.

### 4.1 Three ways to carry a run

- **(a) Every run is a job.** The input and the result are graphs in the store, written by the workspace's writer, and events say when to read.
- **(b) Every run is a request that waits,** as a transform is today.
- **(c) A run is accepted at once, and its result comes as frames on the tab's own events topic,** relayed by the service instance that accepted it.

| | (a) job | (b) waiting request | (c) frames |
|---|---|---|---|
| writes to the store per run | two commands and a delete | none | none |
| where a run waits | behind the workspace's saves, in its partition | on an HTTP request | nowhere. The request answers `202` |
| partial results | one more write each | none | one frame each |
| a lost result | read again from the store | the request fails, run again | the deadline passes, run again |
| state outside the graph | none | one pending reply per request | one pending entry per run, in the accepting instance |
| store growth | each run's graphs until they are deleted, then dead space until compaction | none | none |
| new to assure | nothing | nothing | frame order, duplicates, loss and the deadline |

A worked example, one author stepping a persistence simulator 20 times in a minute, each result 60 KB of quads, with 10 saves in the same minute.

| | (a) job | (b) waiting request | (c) frames |
|---|---|---|---|
| commands to the workspace's writer | 60 for the runs, beside 10 saves | 10 saves | 10 saves |
| commits on TDB2, at one batch a command | up to 70 | 10 | 10 |
| bytes written to the store and later dead | about 2.4 MB, the input and the result twice over | 0 | 0 |
| requests held open | 0 | 20, each for the run's length | 0 |
| MQTT publishes | 40 status events | 0 | 40 frames of at most 48 KiB |

(a) crosses (c) at the first run, since every run costs commits the others do not. (b) crosses (c) when runs overlap or a result is wanted in steps. (a) remains right for anything worth reading again later, which is why compilation stays a job.

**Answered (c)** for the sample pane and both simulators, with compilation unchanged (SVA-Q1).

### 4.2 The flow under (c)

```mermaid
sequenceDiagram
    participant B as Browser tab
    participant S as Service instance
    participant Q as Queue lattice.studio.runs
    participant W as Run worker
    participant F as Fuseki, read only
    participant X as Exchange lattice.studio.events
    participant M as Broker, Web MQTT
    B->>S: POST /api/workspaces/ws/runs, compile job, input, tab
    S->>S: authenticate, may read ws, job is a finished compilation, size and type
    S->>S: pending entry: run id to principal, tab, workspace, deadline
    S->>Q: input as body. Headers: run id, job IRI, kind, deadline
    S-->>B: 202, the run id
    Q->>W: the request
    W->>F: read the compile job
    W->>W: check as the service did, then execute
    loop each frame
        W->>X: CloudEvent run.frame, subject the run, seq, last
        X->>S: every instance reads it
        S->>S: only the instance holding the pending entry goes on
        S->>F: may read ws, now
        S->>M: publish to studio/u/name/tab/events
        M-->>B: the frame
    end
    W->>Q: acknowledge
    B->>B: all frames 0 to last present, show the result
```

The rules, each one a line of the contract when built.

1. **The request never waits.** The service checks, records a pending entry, publishes and answers `202` with the run's id, `urn:lattice:studio:run:{uuid}`.
2. **The accepting instance relays.** Every instance reads every event, as today, and only the one holding the pending entry forwards a run's frames. So a frame reaches a tab once, in the order one consumer read it, and who may hear it never travels in a message.
3. **The check is still at delivery.** The relay asks `mayRead` for the workspace before each frame, as it does for a job's events, so locking a workspace withholds the next frame with no change in the broker (PM3-T5 holds). A run withheld reads to its author as a run that failed.
4. **A run is deterministic.** Its output is ordered canonically and takes its time and its identifiers from the request (PRI-56), so two executions of one request give the same frames, and the function is tested with a permutation and a repeat (PRI-58).
5. **A frame is `(run, seq, last, data)`.** The browser keeps the first frame it sees for each `seq`, ignores a frame of a run it no longer shows, and has the result when `0` to `last` are present.
6. **A deadline bounds everything.** The request states it, as an absolute time. The message expires at it, the worker stops an execution that passes it, and the accepting instance sends a failed frame for a run it has not seen end by then and drops the pending entry. The browser keeps the same deadline for the case where that instance has stopped, and then shows the run as incomplete with Run again. XJ-Q8's push drew the timeout as a message dead-lettered into the events exchange. The accepting instance already holds the deadline, so no second message races the worker.
7. **A redelivered run is not run again.** A worker that receives a run with the broker's redelivered flag sends a failed frame saying a worker stopped during it, and acknowledges. This follows ADR-A136's amendment of 2026-11-05 and keeps an input that ends a worker from ending the next one.
8. **One run in flight per pane.** The browser numbers a pane's runs. While one is in flight a newer request waits, and only the newest waiting one is sent, as live validation keeps one job in flight per graph.
9. **Limits.** A frame's data is at most 48 KiB and a run sends at most 128 frames, about 6 MiB. A result over that fails with a message that says to narrow what is run. A tab holds at most 4 pending runs, and the service answers `429` beyond.
10. **Without events the same run answers on the request.** When a deployment offers no events, or the tab's connection is down, the browser sends `wait=true`. The accepting instance then collects the frames from its own events queue into the response, or answers `504` at the deadline. The worker behaves the same either way.

### 4.3 What can go wrong, and what the author sees

```mermaid
sequenceDiagram
    participant B as Browser tab
    participant S as Service instance
    participant W as Run worker
    Note over B,W: 1. The worker stops mid run
    W--xS: frames 0 to 3, then nothing
    Note over W: the broker redelivers to another worker
    W->>S: a failed frame, a worker stopped during this run
    S->>B: failed. Run again is offered
    Note over B,W: 2. The accepting instance stops
    W->>S: frames, which no instance forwards
    Note over B: the deadline passes. Incomplete. Run again is offered
    Note over B,W: 3. The author edits during a run
    B->>B: the run in flight is superseded, its frames are ignored
    B->>S: the newest waiting request is sent when the first ends
    Note over B,W: 4. The tab reconnects during a run
    S--xB: frames sent while it was away are dropped by the broker
    Note over B: a seq is missing at the deadline. Incomplete. Run again is offered
    Note over B,W: 5. The workspace is locked during a run
    S->>S: mayRead says no. The frame is withheld
    Note over B: the deadline passes. The run reads as failed
```

Two more cases need no drawing. A compile job deleted before the worker reads it gives a failed frame, and the browser compiles again. Two tabs of one principal each have their own tab identifier, pending entries and sample world, so they do not see one another's runs.

**What this design does not protect.** A frame lost between the relay and the tab is found only at the deadline. An interactive run's deadline is short, 15 seconds by default, so the cost is a wait and a click. Whether the broker drops QoS 0 messages to a slow tab before 128 frames, and what its largest packet is, are facts to probe before the limits of rule 9 are fixed (slice SVA-R0), as PM-3a probed the HTTP backend.

### 4.4 Queues and the worker

The transforms worker already runs compiled artefacts over a sample, warm between requests, and writes nothing. The run worker is that component generalised. It consumes two queues, since a mapping over a 5 MiB sample should not delay a simulator's step, as ADR-A136's fourth amendment split long jobs from short ones.

| Queue | Carries | Deadline by default |
|---|---|---|
| `lattice.studio.runs.interactive` | simulator steps | 15 seconds |
| `lattice.studio.runs` | sample runs | 120 seconds |

A worker takes a queue from its configuration and a bounded number of requests at once. `POST …/transforms` stays through a deprecation, answered by the same worker, as the contract requires of a change that would break a client.

**Which engine executes a simulation** is SVA-Q4. The facts: Fuseki runs Jena, the Java caller library exists and the writer already binds generated operations with it, the transforms worker is Java, and rdflib differs from Jena on corners the triple-store record lists, for example [TD-44](../technical-debt.md). The answer is Jena's in-memory dataset in the run worker, with every simulator display saying it shows the write as Jena evaluates it. Oxigraph as a second engine is BL-26.

## 5. Baseline management

### 5.1 Importing an ontology with its imports

```mermaid
flowchart TD
    A["author drops files or a folder, with or without catalog-v001.xml"] --> P["browser reads each file's ontology IRI, version IRI and owl:imports"]
    P --> R{"each import IRI, in this order"}
    R -- "1. the dropped catalog, following nextCatalog among the dropped files" --> OK["resolved"]
    R -- "2. a dropped file that declares the IRI" --> OK
    R -- "3. an import the workspace already holds under the IRI" --> OK
    R -- "4. a LATTICE document the service stages" --> OK
    R -- "none" --> MISS["missing"]
    OK --> PLAN["the plan, drawn as the import graph, each node with how it resolved"]
    MISS --> PLAN
    PLAN --> GO["the author confirms"]
    GO --> J["one fence job per resolved document, side by side"]
    J --> H["one POST imports naming every job"]
    H --> SAVE["the baseline is saved, its owl:imports statements kept"]
```

- **The browser resolves, since only the browser has the files.** A catalog maps an IRI to a path relative to the catalog, and a dropped folder gives each file's relative path. The worker takes no path and fetches nothing, which ADR-A35 already requires of it.
- **Nothing is fetched from the web by default.** LATTICE's version IRIs do not dereference (ADR-A88), and a fetch chosen by a document's content is a request-forgery risk. An import that is neither dropped, held nor staged is missing, and the author supplies the file (SVA-Q5).
- **An imported document is a fenced import.** It is stored once by its digest, read-only, and every job reads it as context, all of which ADR-A149 already gives. The baseline part holds only the author's own ontology (SVA-Q6).
- **The closure is held in one write.** The fence jobs digest in parallel, since each reads only its own body. One command then names them all, so the description is replaced once and no reader sees half a closure. Today's route takes one job, so it gains repeated `job` parameters, an additive change.
- **A held import records what it is.** Its root gains the ontology IRI and the version IRI it declares, so the import graph is drawn from the description without reading every import.
- **Missing imports are reported, never refused.** A baseline saves with an import missing. The Baseline view shows the import as a missing node, and validation reports an `owl:imports` with no held document as a warning on the statement (SVA-Q7).
- **RDF/XML.** The browser's parser reads Turtle. For an RDF/XML file it reads only the ontology header with the browser's XML parser, and the service converts the body when it is fenced, as it converts any RDF/XML body today.

The cost is one job and one stored graph per imported document, once, however many workspaces hold it. A closure of 12 documents is 12 fence jobs and one description write. The 5 MiB body limit bounds one document, which a large published ontology can exceed, and such a document is reported with its size.

### 5.2 How ontologies and vocabularies relate

The import graph is one of the Baseline canvas's views. Its nodes and edges are read from what the browser already holds.

| Node | Read from |
|---|---|
| the workspace's ontology | the baseline part's `owl:Ontology` |
| a held import, or a missing one | the description, and the `owl:imports` statements |
| a concept scheme | the vocabulary part and the workspace's dependencies |

| Edge | Stated or derived |
|---|---|
| imports | stated, `owl:imports` |
| binds | stated, a scheme contract's binding names the scheme, and the contract's property belongs to an ontology |
| uses terms of | derived in the browser from the namespaces a document's terms use. It is never stored |

## 6. Viewing an ontology element

Selecting a class, a property or an individual opens a form of its axioms, read-only in the first slice (SVA-Q9). The form states every axiom the element has, and puts what it does not recognise in a plain table, so nothing about an element is hidden.

| Element | Sections |
|---|---|
| class | annotations by language. Superclasses, named and as restrictions. Equivalent classes, disjoint classes and keys. Properties by domain, direct and inherited. The shapes that target it, each constraint a row. Individuals. What configures it, as today |
| property | characteristics. Domain and range. Super-properties, inverse and chain. The shapes that name it as a path |
| individual | types and assertions |

A class expression is shown as a nested structure and never as a line of text. A restriction is a row of property, quantifier or cardinality, and filler, and an intersection, union, complement or enumeration nests its members. The reader is a new module, `rdf/axioms.ts`, that turns the RDF lists and blank nodes of OWL into that tree.

## 7. Rendering the ontology

| View | Nodes | Edges |
|---|---|---|
| classes and object properties | classes | one edge per object property between the classes it links |
| class hierarchy | classes | `rdfs:subClassOf` |
| import graph | section 5.2 | section 5.2 |

A toggle chooses where a property's ends come from. **Domain and range only** draws an edge from each `rdfs:domain` to each `rdfs:range`. **With shapes** adds an edge from class C to class D when a node shape targeting C has a property shape whose path is the property and whose `sh:class`, or `sh:node` with a target class, is D. It is the reading the forms already use, so `rdf/shapes.ts` is reused, and an edge that comes from a shape is drawn in a second style and names its shape. OWL restrictions are shown in the element's form and are not a third source of edges in this unit.

Everything is derived in the browser from graphs it already holds, so these views add no request and no concurrent flow. A large ontology is the risk. A view opens on the neighbourhood of the selected class, two hops by default, and offers the whole graph on request. The layout is our own layered layout, as the mapping canvas has, reached through one function of the canvas kit so that `elkjs` or `dagre` can be added as a second implementation later (SVA-Q8, BL-23). The time to lay out 500 classes is a figure to measure in the first canvas slice, not one this sketch claims, and a layout that proves slow moves into a web worker.

A shared canvas kit is taken out of `MappingCanvas.tsx` for all of these: node and edge types, context menus, positions kept in the browser, and laying out again. The mapping canvas then uses it too.

## 8. The persistence canvas and simulator

### 8.1 The exploded view

The canvas draws, for the scope the author picks, one domain object in the middle and every place its data lands when written. It is a function of the compile job's `compiled-profile.ttl`, the configuration and the baseline, so it needs no run.

```mermaid
flowchart LR
    subgraph Aggregate["The aggregate as the author sees it"]
        R["root, for example a Facility"]
        O1["owned node, a Drawdown"]
        REF["referenced node, a Lender"]
        R -- "owned edge" --> O1
        R -. "reference, by identity or pinned" .-> REF
    end
    R ==> DG["data graph, named from the root by the profile's rule"]
    R ==> VR["version row, in the family's meta graph"]
    R ==> RC["receipt and transaction claim"]
    R ==> PL["patch log, add and del graphs, when the profile keeps one"]
    R ==> KC["key claim, one per uniqueness constraint"]
    R ==> PR["promoted rows, when a surface contract reads it"]
```

- **The scope picker** has three lenses, which is the leaning the maintainer asked for (SVA-Q10). *Aggregate* shows one root with the closure of its boundary shape, and is the default. *Profile* shows every target that resolves to one profile, so a choice shared by many classes is seen once. *Scope node* shows what one `dal:` scope matches. Each lens lists only what the compile job holds.
- **Each landing place is labelled by the worker's reading of the compiled profile,** never by the browser matching IRI patterns.
- **Edits on the canvas are the form's edits.** A click opens the element's editor in the dock. A drag or a menu choice makes the same change to the graph that the form field makes, through the model's one edit function, so it is undoable and validated like any edit. Which gestures exist is fixed against the `dal:` shapes in the slice's brief. Where an aggregate's boundary is a shape in the baseline, an edit of the boundary is an edit of the baseline part (SVA-Q11).

### 8.2 The simulator

The author makes or changes a domain object in the pane, and the display shows the write.

| Control | Does |
|---|---|
| the object | a form derived from the aggregate's boundary shape, an uploaded instance in Turtle, or one generated from the boundary shape (SVA-Q12) |
| the operation | create, replace, delete or append, limited to what the target's profile compiles |
| as another writer | sends the step with an earlier expected position, to show the guard refusing a lost race |
| step back | removes the last step from the sample world |

A step's result has four parts, each a group of frames, shown in order.

1. **The checks** the caller library makes before anything is sent, and the payload check.
2. **The request** as it would be sent, the operation's SPARQL with its parameters bound and its slots filled.
3. **The delta**, the quads added and removed in each graph, grouped by the landing places of the exploded view, which light up on the canvas.
4. **The outcome**, read as the caller's confirmation read classifies it: applied, lost race or refused.

**The state is the tab's** (SVA-Q3). A step's request carries the sample world as TriG and the edit, and the worker returns the delta, so a step is a function of its request. No worker holds a session, any worker serves any step, and a step sent twice gives the same answer. The sample world is bounded by the service's limit on a request body, 5 MiB (`StudioApi.MAX_BODY_BYTES`), which is a rule of the HTTP API and has nothing to do with MQTT. The frames bound the response, at 48 KiB each and 128 a run.

How much that is, measured on the facility sample's six files on 2026-11-12 with rdflib:

| Syntax | Bytes a triple | Triples in 5 MiB |
|---|---|---|
| Turtle or TriG, with prefixes | 36 to 50 | about 100,000 to 145,000 |
| N-Triples or N-Quads | 126 to 188 | about 28,000 to 41,000 |

A step is small beside that. As an estimate to be measured in SVA-P3, an aggregate of the facility sample is some tens of triples, and each write adds a version row, a receipt, a claim and, under a patch log, its delta, so a world of ten aggregates after twenty steps is a few thousand quads, 100 to 300 KB as TriG. The response is the step's delta alone, tens to hundreds of quads. The cost of (a) is that every step sends the whole world again and the worker parses it again, so twenty steps on a 300 KB world send 6 MB and parse it twenty times. Should that be measured as slow, the remedy is a worker that keeps a parsed world by its digest and is sent it again only when it has forgotten it, which stays a function of the request.

The simulator shows what the generated operations do to a small dataset. It does not estimate cost at size, which is BL-10, and it does not generate data from a baseline, which is BL-11. Its executor and its display are what those two would build on.

## 9. The surface canvas and simulator

The canvas draws each contract from its carrier class along its read path to what it instantiates.

| Contract | Drawn as | Instantiates |
|---|---|---|
| promotion | carrier, each hop of the read path, the promoted property | a row in the source's promoted partition |
| index | carrier, the indexed paths | the index's entries |
| projection | carrier, role bindings, the MORK mapping it lowers to (ADR-A18) | what the lowered mapping writes |

A read path is built on the canvas by clicking from class to class along the properties the ontology view of section 7 draws, which writes the same `srf:readProperty` or `srf:hasPathStep` the hop-by-hop control writes today.

The simulator reads the same sample world as the persistence simulator (SVA-Q13). A step runs the staged clear and each fill of the source's family over the world, and the projection's compiled queries, and returns the derived rows before and after. So one edit of a domain object shows the write and what the write maintains, which is how the studio's own writer keeps its promotions (PM-2). The display lists the rows retracted and asserted by contract, and names each contract whose read set the edit touched.

## 10. Mapping mode

### 10.1 The schemes on the left

The left list shows every mapping scheme of the workspace and every template library, each with its count of mappings, its review state and whether the last sample run wrote anything for it. Selecting one opens it. The `select` goes.

### 10.2 Template libraries

A library is a set of templates that other schemes instantiate. The model is SVA-Q14, and its facts are these.

- `mork:DataMapping` is a `skos:Concept`, and MORK's own comment says a mapping carries a `skos:note` explaining its logic. So annotating what a template is for needs no new term: `skos:prefLabel`, `skos:definition`, `skos:scopeNote` for when to use it, and `skos:example`.
- A mapping is a template only because another mapping names it (`isTemplate` in `rdf/mapping.ts`). A template nothing uses yet cannot be told from a mapping, so a library needs a statement that it is one.
- The compilers merge a template only inside the scheme being read. Reuse across schemes is a change to `mork_rdf`, `mork2rml` and `mork_transforms`, and to what MORK's README section 5.5 says.
- A mapping scheme is already a unit a workspace publishes and another follows or pins (ADR-A149). A published library is therefore shared across workspaces by a dependency, with no new mechanism.
- A scheme declares the prefixes its source paths use, which `mork_rdf` reads (`prefixes(g, scheme)`). A library declares its own the same way.

**Leaning.** MORK gains a class for a library, a kind of mapping scheme whose mappings are templates, and states that an instantiation may name a template of a library its scheme can read. The studio gains a Libraries section that edits one on the same canvas, with the annotations as form fields.

**Proposals read them as cards.** The proposer's tools and the MCP server gain a template cards tool, one line per template of the libraries the workspace can read, built from the annotations, beside the target and source cards. A library is given to a model as Turtle or as MCN. Whether MCN's codebook carries the annotations today is a fact to read in the slice, and a gap there is a change to MCN.

### 10.3 The sample pane

| Control | Offers |
|---|---|
| the scheme | a mapping scheme, with the libraries it instantiates from listed under it |
| the compiled form | each form the last compilation wrote for the scheme, with whether a runtime exists for it |
| the sample | a file or a text box, with its format |
| Run | compiles when the scheme has changed since the last compilation, then runs |

| Source | Compiled form | Runtime |
|---|---|---|
| RDF | SPARQL CONSTRUCT, by `mork_rdf` | yes |
| XML | XSLT 3.0 | yes |
| JSON | JOLT | yes |
| JSON, XML, CSV, YAML | RML | none. Shown as waiting on BL-25 |

The run happens when the author presses Run, and never by itself (SVA-Q15). The counts on the canvas and the tree come from the last run and are marked as out of date once the scheme changes. TD-151 bears on the RML form, since today one RML file is written for schemes of two formats.

### 10.4 Reading the output

The display has three renderings of what a run wrote, per mapping and stratum as today, and the same component serves the simulators.

| Rendering | For | Shows |
|---|---|---|
| canvas | RDF | a node-link graph of the output, on the canvas kit |
| canvas | JSON, XML | a collapsible tree |
| text | all | the source text. RDF is Turtle by default, with N-Triples offered |
| table | RDF | subject, predicate, object and graph, filterable |

The sample stays in the browser's storage, as today. Storing it beside the workspace's graphs is BL-08 and is not in this unit. The pane's sample control is written so a stored sample would be one more source.

## 11. Placement, and what is left out

All of this is tooling over the substrate and MORK, with no applied content, so its commits carry `Placement: T0`. The template cards serve mappings of structured sources.

Left out, each with where it lives: cost estimates at size (BL-10), generated test data and sizing (BL-11), stored samples (BL-08), an RML runtime (BL-25, added with this sketch), Oxigraph as a second simulation engine (BL-26), a catalog directory a deployment configures (BL-22), other layout libraries (BL-23), boundary edits on the persistence canvas (BL-24), other notifiers (BL-13), and the verification rig's views (`v-rig-studio`, which will use the same shell and canvas kit).

## 12. Questions

**SVA-Q1. How does a run's result reach the browser?** (a) Every run a job in the store. (b) A request that waits, as a transform does. (c) Accepted at once, with frames on the tab's events topic, relayed by the accepting instance, and the same frames collected into the response when a tab has no events. Section 4.1 compares them. This reopens XJ-Q8, whose answer was (b) for now with a push for long jobs, since a simulator's steps are many and short where a transform was one. Leaning (c), with compilation staying a job. **Answered 2026-11-12, (c).**

**SVA-Q2. May an event carry content?** The contract says a job's event holds its status and workspace, never its content. (a) Keep that for jobs, and allow content in a run's frames, which go only to the submitting tab and are checked at delivery. (b) Keep it for everything, which leaves (a) or (b) of SVA-Q1. Leaning (a). **Answered 2026-11-12, (a).**

**SVA-Q3. Where does a simulator's state live?** (a) In the tab, each step a function of the sample world and the edit. (b) In a worker's memory, with every step of a session routed to it. (c) In a scratch dataset on Fuseki. (b) needs affinity and loses the session with the worker. (c) adds writes and a second kind of data to the store. Leaning (a). **Answered 2026-11-12, (a).**

**SVA-Q4. Which runtime and engine execute a simulation?** (a) The Java run worker, on Jena's in-memory dataset, with the Java caller library. (b) The Python worker on rdflib. (c) The Python worker on Oxigraph. (a) evaluates as the studio's own store does and reuses what the writer uses. (b) is where the compilers are, and differs from Jena on recorded corners. (c) adds an engine the worker does not ship. Leaning (a), each display saying which engine it shows. **Answered 2026-11-12, (a), with (c) kept as an option to add later, BL-26.**

**SVA-Q5. Where is an import resolved?** (a) In the browser, from dropped files and their catalog, then held imports, then LATTICE's staged documents, and never the web. (b) In the service, from a catalog directory a deployment configures. (c) By fetching the IRI. (b) suits a shared deployment with a house set of ontologies and can be added beside (a) later. (c) is refused by default for the reason in section 5.1. Leaning (a). **Answered 2026-11-12, (a) now, with (b) later, BL-22.**

**SVA-Q6. How is an imported ontology held?** (a) Each document a fenced import. (b) Merged into the baseline part, as uploading everything together does today. (b) makes imported terms editable and lets them drift from their source. Leaning (a). **Answered 2026-11-12, (a).**

**SVA-Q7. Does a missing import block a save?** (a) No, it is a warning and a missing node. (b) Yes. Leaning (a), since LATTICE imposes a decision only where correctness needs one, and validation already reports an undeclared term. **Answered 2026-11-12, (a).**

**SVA-Q8. Which layout library?** (a) `elkjs`, which the lockfile already holds through mermaid, runs in a web worker, and is licensed EPL-2.0. (b) `dagre`, MIT, smaller, layered layouts only. (c) Our own layered layout, as the mapping canvas has. Leaning (a), as a hypothesis until its licence is checked against the dependency audit and its time is measured. **Answered 2026-11-12, (c), to keep the choice open, with (a) and (b) as options to add later, BL-23. The canvas kit therefore takes its layout through one function, so another layout is one more implementation of it.**

**SVA-Q9. Are a baseline's axioms edited in the studio?** (a) Rendered only. (b) Edited, for the workspace's own ontology. The request asks for rendering. (b) makes the studio an ontology editor, which Protege already is. Leaning (a). **Answered 2026-11-12, (a). The studio does not compete with Protege.**

**SVA-Q10. What scopes does the persistence canvas offer?** (a) Aggregate, profile and scope node. (b) Aggregate only. Leaning (a), with aggregate the default. **Answered 2026-11-12, (a).**

**SVA-Q11. May the persistence canvas edit an aggregate's boundary when the boundary shape is in the baseline?** (a) Yes, as an edit of the baseline part, shown as such. (b) No, the boundary is shown and edited where it is declared. Leaning (b) for the first slice, since it keeps a canvas to one part, with (a) reconsidered once the canvas is in use. **Answered 2026-11-12, (b), with a review once the canvas is in use, BL-24.**

**SVA-Q12. Where do a simulator's domain objects come from?** (a) A form derived from the boundary shape. (b) An uploaded instance. (c) Generated from the baseline. Leaning (a) and (b). (c) is BL-11. **Answered 2026-11-12, (a), (b) and (c), each offered. (c) here generates one small object from the boundary shape, and data at size stays BL-11.**

**SVA-Q13. Do the two simulators share a sample world?** (a) Yes, one per workspace and tab. (b) No. Leaning (a). **Answered 2026-11-12, (a).**

**SVA-Q14. How is a template library modelled?** (a) MORK gains a library class and cross-scheme template resolution, in its specification, shapes, README and three compilers, released as a MORK minor version. (b) The studio marks a scheme as a library in its own vocabulary, and the worker copies a library's templates into a scheme's compile input. (c) No library, templates stay in their scheme. (b) is smaller and leaves a mapping pack used outside the studio without reuse. Leaning (a). **Answered 2026-11-12, (a).**

**SVA-Q15. Does the sample ever run by itself?** (a) Only on Run. (b) On Run, with an automatic toggle. Leaning (a). **Answered 2026-11-12, (a).**

**SVA-Q16. Does `POST …/transforms` go?** (a) Deprecated when runs are built, removed a release later. (b) Kept beside runs. Leaning (a). **Answered 2026-11-12, (a) for the studio. A waiting transform route returns once a sidecar architecture is defined, which the `xslt-sidecar` unit plans.**

**The surface canvas, asked 2026-11-25 before SVA-S1.** Section 9 was written when a projection was a carrier, its role bindings and the mapping it lowers to. A projection now states one of five things on its result-target binding, an expression (`srf:derivedAs`), a constructed node (`srf:constructedAs`), a join (`srf:joinedAs`), an expansion (`srf:expandedAs`) or a node for each member, and the surface compile job lowers and compiles each into a MORK scheme. Today the surface part is edited in the generic form beside the drawing, with a hop-by-hop control for a promotion's read path, and nothing draws a contract.

**SVA-Q57. What does SVA-S1 build?** (a) The canvas draws every kind of contract, promotion, index and each projection kind, and edits by clicking what has a path or a property, a promotion's read path, an index's paths, a role binding's property and an expansion's members path. Each projection kind's own statement is drawn and still edited in the form, and editors of their own follow as slices. (b) As (a), with an editor on the canvas for every projection statement in SVA-S1. (c) Promotions and indexes only, as section 9 had them, with projections in a later slice. (a) keeps SVA-S1 within its size and gives SVA-S3 every contract drawn. (b) is several slices' work in one. (c) leaves the contracts the compile job now runs undrawn. Leaning (a), with two slices planned after SVA-S1, one for an expression editor and one for the construction, join and expansion editors. **Answered 2026-11-25, (b).** SVA-S1 builds an editor on the canvas for every projection statement, so its estimate grows.

**SVA-Q58. What is the canvas drawn from?** (a) The configuration as authored, so an edit shows at once, with what a contract instantiates read from the latest finished surface compilation and marked stale when the part or the baseline has changed since, as the persistence canvas marks it. (b) The compiled artefacts only, as the persistence canvas draws the compiled profile. (c) The configuration only. (b) cannot show an edit until a compilation finishes, which a canvas that edits cannot live with. (c) restates the lowering in the browser. Leaning (a). The browser draws what the author stated and never computes what it lowers to. **Answered 2026-11-25, (a).**

**SVA-Q59. How is each kind drawn?** One grammar for every kind, left to right: the carrier class, then what is read from it, then what is written. A promotion draws each hop of its read path to the promoted property. An index draws its paths. A projection draws each evidence binding as an edge from the carrier to its property, required solid and candidate dashed, and its result-target binding as the edge it writes. On that edge sits what the kind states:

| Kind | Drawn on the result edge |
|---|---|
| derivation | the expression as one line of infix text with its datatype, for example `round(commitment × margin, 2) : decimal` |
| graph construction | a box for the constructed node with its class, its identity (for each instance or by a key, the key's bindings named) and each property it writes, joined to the binding it is written from |
| join | a box for the second carrier, with an edge for each pair of the key, its comparison and datatype, and the link it writes with its two cardinality rules |
| expansion | the members path, drawn as its steps with a closure marked on its hop, to the member class |
| a node for each member | as an expansion, with the node's class, its stable name and what it writes from the member |

(a) This grammar, with an expression as text. (b) As (a), with an expression drawn as a tree of nodes. (c) Each kind drawn in a layout of its own. (a) keeps one reading order across kinds and keeps an expression small. (b) shows an expression's structure, which an editor needs and a reader rarely does. Leaning (a), with the expression editor's slice showing the tree. **Answered 2026-11-25, (a), with (b) as a rendering the author can switch to.**

**SVA-Q60. How is a path built by clicking?** (a) In path mode, the canvas shows the class at the end of the path with its properties, from the class graph the ontology view draws, outgoing for a forward hop and incoming for an inverse hop. A click on a property adds the hop, and a datatype property ends the path. An expansion's hop takes a closure, one-or-more or zero-or-more, from a toggle on the hop. Undo removes the last hop. (b) The whole class graph is shown, and a path is clicked out across it. (a) shows only what a next hop can be, so a large ontology stays readable. Leaning (a). It writes what the hop-by-hop control writes, `srf:readProperty` for one forward hop and `srf:hasPathStep` otherwise, and the SHACL path for a members path. **Answered 2026-11-25, (a).**

**SVA-Q61. Where are a contract's findings shown?** (a) On the element they concern, from the findings the form already shows, a shape's focus node and path placing each on a binding, an edge or a box, and a finding whose focus is the contract on the contract. (b) In a list beside the canvas only. Leaning (a). A finding the canvas cannot place stays in the form's list. **Answered 2026-11-25, (a).**

**SVA-Q62. What does a projection show of what it instantiates?** (a) A box at the right for the MORK scheme it lowers to, read from the compile job's `projections` group, with the number of its mappings and its review findings, that opens the scheme in the mapping canvas, read only. The mapping canvas draws a scheme of the mapping part, so SVA-S1 lets it draw one held by a compile job. (b) The lowered scheme drawn again on the surface canvas. (c) Nothing until SVA-S3. Leaning (a). The mapping canvas already draws a scheme, and the review findings are what an author must act on. **Reopened 2026-11-25.** The maintainer asked why the lowered scheme leads, when what a reader wants to see is the targets the source nodes are projected to. **Answered 2026-11-26.** The right-hand side draws the targets as types first, each target class and property a node from the ontology the workspace holds, marked where it is undeclared or its range disagrees with the contract, and beside them a small box for the lowered scheme that opens it in the mapping canvas, read only, with its review findings. The targets as instances, from the projection run over the sample world, follow in SVA-S3. SVA-S1 is built in four parts with a pause after each: the canvas with the drawing of every kind, the targets and the findings, then building a path by clicking, then the expression editor with the tree rendering, then the construction, join and expansion editors.

**What SVA-S3 builds, as read on 2026-11-28.** A surface step (SVA-S2) and a projection step (SVA-S2c) each take the same body, the sample world before an edit and the edit as the quads added and removed, so the delta of an applied persistence step can be sent to both as it stands. The surface run gives each contract's rows before and after, the rows asserted and retracted, and whether the edit touched its read set. The projection run gives each projection's rows before and after, the driver's findings, and the rows asserted and retracted. The persistence simulator pane (SVA-P4) holds the sample world in the tab, shown only in the persistence view, and the sample's persistence part has two targets, the facility and the borrower, so the sample's persistence steps write no branch, which the facility only references, and no vocabulary. A persistence step writes an aggregate of a target its persistence part configures, so a branch could be written by one if the sample gave branches a target of their own. The vocabulary graph holds the vocabulary configuration's concepts and is no aggregate. The plan's row asks that one edit in the persistence simulator shows the rows it retracts and asserts in the surface simulator.

**SVA-Q64. Where is the surface simulator, and what sends its runs?** (a) One pane for both simulators, shown in the persistence and the surface views, where an applied persistence step sends the surface and projection runs with its delta and the pane shows the three results in order. It is one place for one edit, but it mixes two simulators in one pane, as SVA-S2c noted, and the persistence view then needs a surface compilation. (b) A surface pane of its own in the surface view's dock, on the shared world, which lists the steps of that world and sends the two runs for a step the author picks, the last by default, when the author presses Run. It keeps each pane to one part, and the author switches views and presses Run to see what an edit maintained. (c) As (b), with the two runs sent for each applied persistence step as soon as it applies, while a finished surface compilation exists, so the surface pane already holds the result of the last edit when the author opens it. It costs two runs for each step whether the author looks or not, and a step that lost a race or was refused has no delta and sends nothing. Leaning (c), with a switch in the surface pane to stop sending them, since it gives the plan's acceptance with each pane kept to its own part. **Answered 2026-11-28, as leaned.**

**SVA-Q65. Can an author edit the world from the surface simulator?** (a) No. Every edit is a persistence step, which is the path the writer takes, and the surface pane only shows what it maintained. (b) Yes, as a hand edit, the quads to add and remove in a graph the author names, given in Turtle, sent to the two runs as a step's edit and applied to the shared world as a step the persistence pane lists too and can step back. Some of the sample's steps change graphs no persistence target writes, such as the vocabulary that makes a revolving drawdown a drawdown, and the branches a join reads have no target either, so without (b) the pane cannot show those edits. Leaning (b), marked in both panes as an edit by hand, since it is not one the writer can make. **Answered 2026-11-28, as leaned.**

**SVA-Q66. Where does the world's reference data come from?** A projection reads instances no persistence target of the sample writes, such as the branches a join names. (a) A world loaded from a TriG file, which replaces the shared world and its steps, with the facility sample shipping one that holds the branches, the vocabulary and two borrowers. (b) Hand edits alone (SVA-Q65 (b)), from the world the persistence pane starts from. (c) A world the studio generates from the baseline, which BL-11 holds and this unit leaves out. Leaning (a), with (b) for a change after it, since a join or an expansion over an empty second carrier shows nothing worth reading. **Answered 2026-11-28, as leaned.** The maintainer also chose on 2026-11-28 that the facility sample's persistence part gains a target for the branch, so a branch is written by a persistence step and a join can be shown through the writer's own path.

**SVA-Q67. Which compilation does a step run, and what happens when it is stale?** (a) The latest finished compilation of the surface part, marked stale when the surface part or the baseline changed after it, as the surface canvas marks its scheme box, with **Compile** in the pane, and a result kept with the job it ran on, so an author can run a step again after compiling. The projection run is sent only when that job holds a compiled projection, since one over a job without any fails. (b) A compilation started before each step when the latest is stale, which keeps the result current and makes each step wait on a compile. Leaning (a), as the persistence pane does with its own compilation. **Answered 2026-11-28, as leaned.**

**SVA-Q68. How does the pane show the two results?** (a) By contract, promotions, indexes and projections in one list, each with its kind, whether the edit touched it and the number of rows asserted and retracted, opening to its rows, asserted and retracted marked, and a projection's findings beside its contract. Each run's parts stay readable in the output explorer, as the persistence pane's four displays are. (b) Two tabs, one for each run, each showing its parts as the persistence pane shows a persistence step's. Leaning (a), since an author asks what an edit did to a contract, and a promotion and a projection are both contracts. **Answered 2026-11-28, as leaned.**

**SVA-Q69. How are the targets drawn as instances?** SVA-Q62 left the targets as instances to SVA-S3. (a) After a step each target node on the surface canvas shows how many rows it holds after the step, with the numbers asserted and retracted, and a click on it lists them in the pane, and the contracts the edit touched are lit, as the persistence canvas lights the places a step wrote. (b) The canvas also draws each row as a node beside its target type, an instance graph that grows with the world. (c) The numbers and the lighting alone, with the rows only in the pane. Leaning (a), since the rows of a world of a few thousand quads would crowd the drawing, and the list is one click away. **Answered 2026-11-28, as leaned.**

**What SVA-P2 builds, as read on 2026-11-30.** The persistence canvas draws `compiled-profile.ttl`, the output of the latest persistence compilation, and never the configuration, so where data lands is the compiler's word and not the browser's reading of five scope kinds and their precedence (section 8.1). Each resolved dimension of a target states the profile that won it (`dal:wonBy`) and the scope it applied through (`dal:wonThrough`), so each element of the drawing can name the configuration node that decided it. The boundary is edited where it is declared, in the baseline (SVA-Q11 (b), BL-24). Of the places, the data graph is configured (`dal:dataGraph` or `dal:graphIriTemplate`), the receipt and the patch log follow `dal:receiptModel`, and each key claim is a `dal:UniquenessConstraint`, while the infrastructure graphs, such as the version rows' meta graph, are the compiler's constants. The plan's row asks that each gesture makes the triples its form field makes and that one undo removes them.

**SVA-Q70. What does the canvas show after an edit, before a compilation?** (a) The compiled picture as it is, marked stale as now, with **Compile** beside it, so an edit shows only once compiled. (b) The compiled picture, with the element an edit was made from showing its new value marked as not yet compiled, and no place moved or added by the browser, with **Compile** beside it. (c) A compilation started by itself a moment after the last edit, so the picture follows the configuration with a delay of one compile job. (a) keeps the rule that the drawing is the compiler's and gives no feedback on the canvas, (b) gives feedback on the edited element without the browser resolving anything, and (c) gives the true picture at the cost of a job for each pause in editing and a picture that changes under the author. Leaning (b), with (c) reconsidered if compiling proves quick enough in use. **Answered 2026-12-01, as leaned.**

**SVA-Q71. Which gestures does the canvas offer?** Each is a menu on an element, since a drag moves an element for the layout and nothing else, and each makes one edit through the model's edit function. (a) A click on any element opens, in the dock, the configuration node that decided it, the profile that won its dimension, and nothing more. (b) As (a), with a menu on each place that offers the values of the dimension that decided it, closed choices taken from the `dal:` shapes, such as the receipt model on a receipt or patch log place and the concurrency and epoch guard on the version row, and the data graph or its template on the data graph place. (c) As (b), with **Add a key claim** on the root, which states a `dal:UniquenessConstraint` from key properties and a scope property picked from the root's properties in its boundary shape, and a menu on a key claim place to change or remove it. Leaning (c), since a key claim is the place an author most often adds, and each of its parts is a closed pick from what the boundary shape already states. **Answered 2026-12-01, as leaned.**

**SVA-Q72. Where does an edit of a dimension go when the profile that won it applies to other targets too?** A profile may apply through a profile, graph pattern, namespace or shape scope that matches several classes, so changing it in place changes them all. (a) The winning profile is edited in place, and the menu says how many targets it changes and names them, as the profile lens shows them. (b) A new profile for this target alone is stated, applied through a class scope that wins over the shared one by precedence, so the edit overrides here and nowhere else. (c) The menu offers both where the profile is shared, and edits in place without asking where it applies to this target alone. (a) can surprise an author who meant one target, (b) adds a profile and a scope for each override and so grows the configuration, and (c) asks only where the answer differs. Leaning (c), with the override's class scope given a priority one above the shared scope's and named after the target. **Answered 2026-12-01, as leaned.**

**What SVA-M2a builds, as read on 2026-12-01.** SVA-Q14 chose a library class in MORK with templates resolved across schemes, released as a MORK version (section 10.2). Today `mork:templateMapping` joins an instantiation to a template of the same scheme, `mork_rdf` merges a template only where it is among the mappings it read (`read.py`), and a shape keeps the graph of `mork:templateMapping`, `mork:compositeBroaderMapping`, `mork:broaderApplicative` and `mork:dependentMapping` free of cycles. MORK is a standalone module released on its own since ADR-A129's addendum of 2026-10-26, at 0.21.1, so a new term moves MORK's own version and no other module's. A scheme declares the prefixes its paths use, and a mapping scheme is a unit a workspace publishes and another follows or pins (ADR-A149).

**SVA-Q73. How does a library say it is one?** (a) A class, `mork:MappingLibrary`, a subclass of `mork:MappingScheme`, every mapping of which is a template, so a template nothing uses yet is still known as one. (b) A property on a scheme that marks it as a library. (c) Nothing, and an instantiation may name a mapping of any scheme. Leaning (a), as SVA-Q14 answered, since a class is what a shape, a compiler and the studio's list all read. **Answered 2026-12-01, (a).** The maintainer weighed (c), and a library class that only marks a scheme, against it. A class gives the studio and the proposer the templates to offer before anything uses them, and tells a compiler that a library's members are not compiled on their own. Its cost is that a template in a scheme that is not a library cannot be used from another scheme until it moves into one.

**SVA-Q74. How does a scheme say which libraries it reads?** (a) A property on the scheme naming each library by its IRI, and a template is resolved only from a library its scheme names, so a compiler given several libraries never picks one by accident. Which version of a library is read is the workspace's dependency (ADR-A149), not MORK's. (b) Any library in the compiler's input. (c) As (a), with the version IRI of the library named. Leaning (a), since (b) makes what a scheme means depend on what else is loaded, and (c) puts into MORK a choice the workspace already makes. **Answered 2026-12-01, as leaned.**

**SVA-Q75. How is a library's template read into a scheme that instantiates it?** The template's children, its matches and its paths come with it. (a) The template is read with the library's own declared prefixes, its children keep their IRIs, and the compiled queries are the same as for a template copied into the scheme, which the acceptance asks. (b) The template's paths are read with the instantiating scheme's prefixes. Leaning (a), since a template's paths mean what its author wrote, whoever reads them. **Answered 2026-12-01, as leaned.**

**SVA-Q76. What may a library hold, and what may its templates name?** (a) Templates only, which may themselves name a template of the same library or of a library their library reads, and a lookup through `mork:referenceDataMapping`, with the shape against cycles reading across libraries. (b) Templates only, naming nothing outside their own library. Leaning (a), since one library built on another is the reuse the slice exists for, and the cycle shape already reads the same edges. **Answered 2026-12-01, as leaned.**

**SVA-Q77. Which annotations does a library's template carry?** MORK's own comment says a mapping carries a `skos:note`, and the cards of SVA-M2e are built from the annotations. (a) `skos:prefLabel` and `skos:definition` required by a shape on a template of a library, as a warning, with `skos:scopeNote` for when to use it and `skos:example` optional. (b) All optional. (c) As (a), as a violation. Leaning (a), since a card without a label and a definition says nothing, and a warning lets a library be drafted before it is annotated. **Answered 2026-12-01, as leaned.**

**SVA-Q78. Which decisions does it change?** Leaning: a new decision record, Proposed, for a template library in MORK and its resolution across schemes, numbered from the catalogue when drafted, as the plan says, an addendum to ADR-A23 where `mork_rdf` resolves a library's template while `mork2rml` and `mork_transforms` wait for SVA-M2b, and a minor version of MORK alone by `mise run version:bump -- --layer-target mork --increment minor --with-shapes`, since the library also gains shapes. MORK's README section 5.5 gains the library with an example, and the examples are generic, such as a label template and a lookup of a code list. **Answered 2026-12-01, as leaned.**

**What SVA-M2c builds, as read on 2026-12-01.** A mapping compile merges the baseline, the target part and its context, which is the workspace's other parts, its held imports and each dependency's graph, and `mork_rdf` resolves a library's template from that merged graph as SVA-M2a built it. A dependency's graph is the version it names or the current version of the lineage it follows, and the service gives no version that one pins, although ADR-A149 decision 7 says a job reads the closure of its dependencies. Publishing pins every reference generically (`config_studio_publish.pin`), so a scheme's `mork:readsLibrary` to a published lineage becomes its current version, and its `mork:templateMapping` to a template a published version holds is kept and pinned. A published version's root is its version IRI, with `fnd:hasIdentity` to its lineage, so a draft that follows a library names the lineage while the dependency holds the library under its version, and `mork_rdf` reports the library as not given. `publication-units.ttl` names `mork:MappingScheme` as the mapping scheme unit's root class, which a library typed `mork:MappingLibrary` alone does not match, and the studio already has a part named `library`, which holds forms. The compile job also compiles a scheme over XML, JSON or CSV with `mork2rml` and `mork_transforms`, which resolve a library's template only from SVA-M2b.

**SVA-Q79. What kind of unit is a library?** (a) A unit of its own, labelled "Template library", authored in the mapping part, with `mork:MappingLibrary` as its root class and its members by `mork:mappingScheme`, so the registry, the Libraries section of SVA-M2d and the cards of SVA-M2e list libraries apart from schemes. (b) The mapping scheme unit with `mork:MappingLibrary` added as a root class. (c) A unit found through `rdfs:subClassOf`, which needs reasoning the studio's unit lookup does not do. Leaning (a), with "Template library" as its label so it is never confused with the forms of the `library` part. **Answered 2026-12-01, (a).** The maintainer added that an author must be able to write a template that refers flexibly to inputs not yet seen. MORK provides for it, since a template meant for many sources states no path of its own and each instantiation supplies the paths, its children standing in for the template's through `mork:templateBinding`. SVA-M2c tests it with one template instantiated over two sources it does not name, and SVA-M2e's cards say what an instantiation must supply.

**SVA-Q80. How does a draft that follows a library's lineage compile?** (a) The worker rewrites, in the copy it compiles and never in the saved part, each reference to a followed lineage to the version the dependency resolves to, with the same function publication pins by, so a draft compiles as its published version would. (b) `mork_rdf` matches a library named by its lineage to a version that states `fnd:hasIdentity` to it, which puts the studio's versioning into MORK's compiler. (c) An author always names a library's version, never its lineage. Leaning (a), since compile and publication then agree by construction and MORK stays unaware of the studio's versions. **Answered 2026-12-01, as leaned.**

**SVA-Q81. Does a job read the closure of its dependencies?** (a) Yes, as ADR-A149 decision 7 says. The service follows `cst:pins` from each dependency's version and gives the job each version it reaches once, so a library that reads another library compiles from a dependency on the first alone. (b) No. A workspace lists every library it needs as a dependency of its own. Leaning (a), since it is what the accepted decision says, and (b) makes an author restate what a published version already pins. **Answered 2026-12-01, as leaned.**

**SVA-Q82. What does the compile write for a scheme over XML, JSON or CSV that reads a library, before SVA-M2b?** (a) A finding on the scheme, that `mork2rml` and `mork_transforms` resolve no library's template yet, and no RML, XSLT or JOLT for it, while its SPARQL form is compiled as for any scheme. (b) What those backends write today, which leaves out every template the library holds. (c) Nothing until SVA-M2b is built first. Leaning (a), since (b) writes artefacts that are silently wrong. **Answered 2026-12-01, as leaned.**

**What SVA-M2b builds, as read on 2026-12-01.** The maintainer chose that SVA-M2b starts with a template's children that state no path, in `mork_rdf` first and then the other backends. `mork_rdf` skips a template's root when it classifies, since a root is classified only as part of each instantiation, but classifies a template's children on their own, so a child that states no path is refused with `NoValue` and the mappings that instantiate it are left unclassified, within one scheme as across a library. Its merge (`_merge` in `read.py`) puts an instantiation's own children beside the template's children that no own child names with `mork:templateBinding`, and a bound child keeps only its own values, so it takes no match from the template's child it stands for. `mork_transforms` plans through `mork_rdf`'s reader, so it reads a template as `mork_rdf` does and resolves a library from the graph it is given. `mork2rml` reads with an analyser of its own, which takes the union of an instantiation's and a template's children and so writes a bound template child twice, and resolves no library. MORK's definition of a template (the scope note of `mork:templateMapping`, stated whole in MORK's README section 5.5) names three ways to correlate the children, `mork:templateBinding`, the order of an ordered collection and `mork:mappingIndex`, and `mork_rdf` reads only the first. MCN has codes for `skos:definition`, `skos:scopeNote`, `skos:example` and `skos:note`, none for `skos:prefLabel`, `mork:MappingLibrary` or `mork:readsLibrary`. Once a backend resolves a library, the studio's `LibraryNotResolvedByBackend` finding of SVA-M2c is lifted for it.

**SVA-Q83. How does a child that stands for a template's child take what that child states?** (a) An instantiation's child that names a template's child with `mork:templateBinding` is merged with it as an instantiation is merged with its template, its own values first and the template child's where it gives none, through every level, and a template's children are classified only as part of each instantiation, never on their own. So a template states the matches and the shape, and an instantiation gives the paths. (b) A bound child replaces the template's child and inherits nothing, so it restates every match. Leaning (a), which is what MORK's README section 5.5 describes and what a template for inputs not yet seen needs. **Answered 2026-12-01, (a).**

**SVA-Q84. What does an instantiation that binds none of a template's children that state no path write for them?** (a) Nothing for that child, with a warning that names the instantiation and the child, so a template can offer parts a source may lack, such as a note that not every source holds. (b) An error on the instantiation, so every part a template offers must be given. Leaning (a), since an author writing for inputs not yet seen cannot know which parts each will hold, and the warning shows what was left out. **Answered 2026-12-01, (a).**

**SVA-Q85. Which ways of correlating children do the backends read?** (a) `mork:templateBinding` alone, in every backend, with a finding where a scheme relies on the order of an ordered collection or on `mork:mappingIndex`, which a later change reads. (b) All three ways of MORK's README section 5.5, in every backend, now. Leaning (a), since every template written so far binds by name, and the other two ways need their own cases and tests. **Answered 2026-12-01, (b).** All three ways are read, and since `mork_transforms` reads through `mork_rdf`'s reader and `mork2rml` compiles the scheme with its templates merged in (SVA-Q86 (a)), each is written once, in `mork_rdf`'s merge.

**SVA-Q86. How does `mork2rml` come to read templates and libraries as the others do?** (a) `mork_rdf` gains a function that writes a scheme with every template it instantiates, from its own part or a library, merged into its instantiations under their own IRIs, which is the "templates copied in" the acceptance of SVA-M2a compares with, and `mork2rml` compiles that graph unchanged. (b) `mork2rml`'s analyser is taught libraries, path-less children and binding by itself, a second reading of the same rules. (c) `mork2rml` reads through `mork_rdf`'s reader as `mork_transforms` does, which replaces the front end of a compiler of 1,742 lines and may change the RML it writes for schemes with no template. Leaning (a), since the three backends then agree by construction, `mork2rml` keeps its front end, and the RML of a scheme with no template cannot change. **Answered 2026-12-01, (a).** The maintainer asked that it suit an intermediate representation for MORK's compilers, should one come for formal methods work. Merging templates in is a step on the source, a MORK scheme in and an equivalent MORK scheme out, which such a representation's lowering would take first, so the function is kept pure, deterministic and free of any backend's choices, and each merged node records the instantiation and the template's child it came from.

**What SVA-M2d builds, as read on 2026-12-02.** Mapping mode lists the mapping part's schemes on the left (`MappingView`, a group "Schemes" read by `schemesOf`, which finds `mork:MappingScheme` alone), draws a scheme's mappings as a tree or on the canvas, and edits a picked mapping with the form's editor, its findings from compiling the part with `mork_rdf` as it is edited. A library typed `mork:MappingLibrary` alone is listed nowhere yet. The browser holds each dependency's graph (`dependencyGraphs`), as the baseline view reads it. A mapping already links to a template with the form's `mork:templateMapping` field, and the tree draws a template dashed. Section 10.1 names the list's second group "template library", and SVA-Q79 labelled the unit "Template library", since the `library` part holds forms. The compile reports a template's child that no child of the instantiation stands for (`TemplateChildNotBound`), and SVA-M2b's correlation reads a binding, a position and an index.

**SVA-Q87. Where are libraries listed and opened?** (a) A group "Template libraries" in mapping mode's left list, below "Schemes", holding the mapping part's libraries, which open on the same tree and canvas as a scheme and are edited there, and each dependency's libraries, read only, with the version it follows or pins. (b) A section of its own in the navigation. Leaning (a), as section 10.1 says, since a library is authored in the mapping part and a scheme and its libraries are read side by side. **Answered 2026-12-02, as leaned.**

**SVA-Q88. How is a library edited?** (a) With the tree, the canvas and the form's editor a scheme has. The library's form holds its prefixes (`sh:declare`), each template's form its label, definition, when to use it (`skos:scopeNote`) and examples as fields, with the compile's warning where a label or a definition is missing. A template's child that states no path is drawn as a slot, marked as given by each instantiation, and "Add a template" makes a mapping of the library. (b) An editor of its own for templates. Leaning (a), since a template is a mapping and the editors exist. **Answered 2026-12-02, as leaned.**

**SVA-Q89. How does an author instantiate a template from a scheme?** (a) On a scheme's mapping, "Use a template" lists the templates of every library the scheme can read, from the mapping part and from dependencies, each with its label and definition. Choosing one writes `mork:templateMapping`, and `mork:readsLibrary` on the scheme where it does not yet name the library. The tree then shows the template's children under the instantiation as slots, each offering "Give a path", which makes a child that binds it with `mork:templateBinding` and the path, and a slot left empty shows the compile's warning. (b) A template dragged from the list onto the canvas, as (a) does in one gesture. Leaning (a) now, with (b) when the canvas edits mappings. **Answered 2026-12-02, as leaned.**

**SVA-Q90. Which way of correlating children does the editor write?** (a) `mork:templateBinding` alone, the explicit way, while children a scheme pairs by position or by index are read and drawn in their slots, since the compile reads all three. (b) All three, chosen by the author. Leaning (a), since a binding says which slot a child fills where a position or an index leaves it to be counted. **Answered 2026-12-02, as leaned.**

**What SVA-M2e builds, as read on 2026-12-02.** A card is one line per term, `curie | kind | label | definition | places`, built from a graph's RDF in milliseconds and never stored (`mork_propose/cards.py`). The proposer's tools are `teaching_pack`, `target_cards`, `source_cards`, `candidate_terms`, `describe_term` and `check_mapping`, served by `tools/mork`'s MCP server over standard input and output, which reads a source by its file path, and offered to the language model by the studio's proposer (`config_studio_mapping_proposer.py`), whose tests drive the loop with a scripted model. The studio's own MCP server reaches some of them as tool jobs (`config_studio_mork_tools.py`). `check_mapping` decodes and compiles a proposal in MCN against the target layers and takes no library, so a proposal that instantiates one is reported as naming a library not given. A library's templates carry a label, a definition, when to use them and examples (SVA-Q77), MCN writes a library with them (SVA-M2b), and a template's child that states no path is a slot each instantiation fills (SVA-Q83, SVA-Q84). The plan's row asks that each card says what an instantiation must supply.

**SVA-Q91. What does a template card say?** (a) One line per template, as other cards are: its CURIE, its library, its label, its definition, when to use it, what it writes (its class and properties), and its slots, each with what it writes and that the instantiation gives its path. A template's child, which is a template too, is a line of its own placed as a part of its template. `describe_term` on a template gives its definition and examples in full and the template in MCN. (b) Its label and definition alone. Leaning (a), since the slots are what a model must fill, and the rest of a template is read with `describe_term` only when chosen. **Answered 2026-12-02, as leaned.**

**SVA-Q92. Which libraries do the cards read?** (a) Those a proposal can name. In the studio, the mapping part's libraries and the closure of the workspace's dependencies, as a compile reads them (SVA-Q81). In `tools/mork`'s MCP server, the library files the caller names by path, as `source_cards` names a source. (b) Every library the registry holds. Leaning (a), since a template the proposal's scheme cannot read would be refused by the compile. **Answered 2026-12-02, as leaned.**

**SVA-Q93. How does a proposal come to use a template?** (a) The tool `template_cards` is offered beside the others, the teaching pack gains a short part on instantiating a template, naming it with `mork:templateMapping`, the library with `mork:readsLibrary`, and each slot with `mork:templateBinding` and its path, and `check_mapping` is given the same libraries the cards read, so a proposal that uses one is checked and run with it. (b) The tool alone. Leaning (a), since a model that sees a template but not how to name it writes a mapping by hand, and a check that is not given the library refuses what the cards offered. **Answered 2026-12-02, as leaned.**

## 13. Slices

The [plan](../plans/studio-visual-authoring.md) lists them. Phase R, the run protocol, comes first since three panes rest on it. Phases B and O need no backend change beyond one route and can proceed beside it.
