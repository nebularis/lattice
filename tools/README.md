<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Tools

Python 3.14+. The executable Python tools are sibling projects under `tools/`.
`tools/mork/`, `tools/mork_compilers/`, and `tools/surface/` each own a
`pyproject.toml` and a conventional `src/<package>/` layout. Run everything
from the repository root. For what each tool is for and when to reach for it,
see [`docs/developer/developer-guide.md`](../docs/developer/developer-guide.md).

## Python environment

The repository-level development environment is declared in `pyproject.toml`.
For a reproducible core validation environment, create a virtual environment
and install the pinned constraints with:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -c requirements-lock.txt ".[reasoning]"
```

The lock covers RDF parsing, SHACL validation, and OWL/RDFS reasoning. The
optional MORK community dependencies remain separate from the core validation
environment and can be installed with `.[community]` when needed.

## `tools/literate_extract.py`

Regenerates a layer's compiled Turtle from its README, which is the authoritative specification. Fenced blocks are extracted in document order: `turtle-spec` → `ontology/<layer>/spec/<last-segment>.ttl`, unless the block's first line is `# @output-file "spec/<file>.ttl"`, which sends it to that file in the layer, with `spec/<last-segment>.ttl`'s prefixes. A layer's spec documents share one version, or extraction fails (ADR-A120). `turtle-vocab` → `ontology/<layer>/vocab/<last-segment>-vocab.ttl`, with the same `@output-file` redirection and one-shared-version rule for several vocabulary documents (ADR-A120 addendum). `--layer` may be a nested module path (for example `applied/insurance/peril`), whose last segment names the default documents. `turtle-shapes` → the shape files the module's [repository catalogue](../repository-catalogue.md) entry names, in order (ADR-A121). `turtle-example` blocks are never extracted. `isabelle-spec` → a layer's closed Isabelle datatype only, at `<proofs-root>/<layer>/Kernel.thy` (`--proofs-root`, e.g. `tools/proofs`, see `tools/proofs/README.md`, ADR-A-FM2). Each output gains an SPDX header as its first line, naming the `data` licence under `[conventions.licences]` in the repository catalogue above the README, and a relative link in the README's published prose becomes that catalogue's `[conventions.links]` template filled with the module's release tag (ADR-A121).

```bash
mise exec -- python tools/literate_extract.py ontology/surface/README.md \
    --layer surface --root .
```

```bash
mise exec -- python tools/literate_extract.py ontology/applied/insurance/peril/README.md \
    --layer applied/insurance/peril --root .
```

`--check` writes nothing and exits non-zero if any target differs from what
would be written. Part of `mise run check:python-root` for Surface; run it
directly for any other layer.

The README layout, the markers and the extraction rules of ADR-A126 are described for authors in
[literate-specifications.md](../docs/architecture/literate-specifications.md). The scanner skips any
other fence and any ordinary HTML comment, so a tagged block or a marker shown inside one is text.
`<!-- start: {...} -->` and `<!-- end -->` regions, and `<!-- hidden` blocks, are parsed and checked, and
an `output-file` region or hidden block sends its blocks to that file. A README with a "Description
Logic Encoding" section is checked against the layout by section title. The tests are
`tools/test_literate_extract.py`, run by `mise run check:ontology-catalog`. A shape block that names no
file takes its target from the module's repository catalogue entry, and the extractor finds the catalogue
above the README, so it runs from any working directory.

## `tools/check_formal_freshness.py`

Checks that a layer's formal-methods artefacts have not silently drifted from
its literate README: every `tools/proofs/<layer>/Kernel.thy` is re-extracted
and compared byte for byte (the same discipline as `literate_extract.py
--check`, scoped to only the `isabelle-spec` output so it does not trip on
layers whose `spec`/`vocab`/`shapes` already drift for unrelated reasons,
TD-16), and every semantic law a README declares is confirmed named somewhere
in that layer's `tools/reference/<layer>/`, covered or explicitly disclaimed.
Run via `mise run check:formal-freshness`, part of the default `check`
aggregate. See `docs/developer/formal-methods-lifecycle.md`.

## `tools/proofs/` — the prover programme's theories

Mechanised Isabelle/HOL theories for the `formal-methods` epic's track E
(ADR-A-FM1, ADR-A-FM2). One subdirectory per ontology layer with a
formalised law; see `tools/proofs/README.md` for the generated/hand-written
split (`Kernel.thy` generated, never hand-edited; everything built on it
hand-written) and `mise run check:proofs` to build and gate every layer
natively (no container image exists for Isabelle in this programme yet).

## `tools/models/` — the design-time models

Alloy/SMT design-time models for the `formal-methods` epic's track C. One
subdirectory per modelled law family; see `tools/models/README.md` for the
convention and `tools/models/vocabulary-scheme-composition/README.md` for
C2's checked model of binding resolution with scheme composition (ahead of
CCS's HQ-4 and insurml-alignment's IMA-D4a), run via Alloy Analyzer's own
`exec` sub-command (no container image or tracked JAR — see that README for
the install location).

## `tools/reference/` — the reference evaluator and its oracle

Hand-written, test-verified reference semantics for the `formal-methods`
epic's track B (ADR-A-FM3). One subdirectory per layer; see
`tools/reference/README.md` for the convention and
`tools/reference/eligibility/README.md` for track B1's logic kernel and
Eligibility denotation (laws L9-L16), ported from `tools/proofs/eligibility/`'s
Isabelle statements and verified by exhaustive and bounded test, not proved.
`mise run check:reference-eligibility` runs it; no dependency beyond
`pytest`.

## `tools/surface/` — the surface compiler

Compiles surface contracts into generated module packages. Structure follows
`tools/mork/src/mork2rml.py`: a `SurfaceGraphAnalyser` that transcribes declarations, a
`SurfaceCompiler` that folds a contract and its read set into a symbol
inventory, and a thin CLI over both.

| Module | Holds |
|---|---|
| `namespaces` | shared namespace bindings |
| `model` | specification dataclasses and `SurfaceGraphAnalyser` |
| `naming` | identifier minting and injectivity checking |
| `canonical` | canonicalisation and content hashing |
| `serialise` | deterministic Turtle output, and file loading |
| `compile` | `SurfaceCompiler` — contract plus read set to symbols |
| `parity` | the ontology/surface/source comparison discharging law `srf:R2` |
| `mork` | lifting to and lowering from `mrk:ProjectionMapping` |

### Compile

```bash
python3 -m surface compile \
    --contracts ontology/surface/examples/employment-job-family.ttl \
    --out ontology/surface/execution \
    --verify-determinism --parity
```

Writes `core.ttl`, `closure.ttl`, `assertions.ttl` and `manifest.ttl` under
`<out>/<contractKey>/`, omitting any module with no content. `--sources` adds
scheme or instance graphs held in separate files; `--contract` restricts the
run to one contract IRI; `--input-surface` supplies generated surfaces read as
input, which is what makes a surface stacked; `--now` fixes the production
timestamp, which is the only non-reproducible value emitted;
`--mork-mapping` additionally writes the `mrk:ProjectionMapping` record.

Each written module carries a content-addressed `owl:versionIRI`: its ontology
IRI followed by the first 16 hex digits of its canonical hash, taken without
the version IRI (ADR-A86 addendum, item 5).

`--verify-determinism` compiles twice, compares artefact hashes, fails the run
on mismatch, and records a discharge of law `srf:R1` on success. The production
timestamp sits outside the artefact hash precisely so that this comparison
means something.

`--parity` runs the `srf:R2` check before anything is written and records the
discharge on success, so a surface that disagrees with its source never reaches
the output directory.

### Check freshness

```bash
python3 -m surface check \
    --manifest ontology/surface/execution/job-family/manifest.ttl \
    --contracts ontology/surface/examples/employment-job-family.ttl
```

Recomputes the recorded read set against the current sources and names each
entry that has moved. A surface is stale exactly when any entry's hash differs
from the recorded one; no change needs to be classified for that to be decided.
Exits non-zero when stale, so it drops into CI unchanged.

### Parity

```bash
python3 -m surface parity \
    --contracts ontology/surface/examples/employment-job-family.ttl
```

Asks the surface and the source the same question — membership per population
member, closure per member, promoted value per instance — and reports every
disagreement. Where the two differ the surface is wrong by construction: the
source is authoritative and the surface is a restatement of it.

Definition-only forms are reported as **skipped**, with the profile's declared
entailment regime named, rather than silently passed: their memberships are
entailments and rdflib is not a reasoner. Closing that gap needs a reasoner in
the loop, not more code here.

### MORK interoperation

```bash
# lift compiled surfaces into mrk:ProjectionMapping records
python3 -m surface mork \
    --contracts ontology/surface/examples/employment-job-family.ttl \
    --mapping-scheme https://example.org/mappings/employment
```

`lift` writes the mapping record accounting for a compiled surface, so a
generated class traces back through a mapping to an intent to the source text.
`lower` goes the other way, turning a proposed `mrk:ProjectionMapping` into a
`srf:` contract declaration — the path a MORK-proposed projection takes to
become a governed contract. MORK never generates symbols; generation sits
downstream of its validation gate and is fully deterministic.

Under `srf:WrappedSymbols` the lifted record wraps each generated class in an
`mrk:OwlClass` individual linked by `owl:sameAs`, matching MORK's existing
convention for toolchains that reject punning. Under `srf:PunnedSymbols` the
class IRI is referenced directly.

### Tests

```bash
python3 -m unittest surface.test_surface -v
```

Covers canonicalisation, naming, population enumeration, path evaluation,
closure, compilation, parity, MORK round-tripping, and the six deliberate-defect
fixtures in `ontology/surface/test/`. **Not yet executed** — the environment this
revision was written in has neither rdflib nor network access, so treat the
first run as part of review.

### What the compiler refuses

Refusals are deliberate and each names its law. Two population members minting
one identifier (`srf:S6`); a cyclic closure basis (`srf:R5`); a population over
its budget (`srf:S4`); a lossy promotion onto a property outside the contract's
target namespace, or a definition-only promotion onto an authored property
(`srf:X6`); both read-path forms declared at once, or neither (`srf:S1`); a
closure form without a basis, or a basis without a closure form (`srf:S3`); a
nominal-class definition over a read path containing an inverse step, which
would leave OWL 2 EL; a closure relation over a multi-hop path, which should
promote first and index the promoted property; a stack depth above the
profile's permitted depth (`srf:S10`).

## `tools/vocabulary/` — the scoped/temporal binding resolver

Reference resolver for the Vocabulary layer's scoped and temporal
`voc:SchemeBinding` resolution law (`ontology/vocabulary`, [ADR-A85](../docs/architecture/decisions/ADR-A85-vocabulary-scoped-temporal-binding-resolution.md)).
`vocabulary.resolver.resolve(graph, contract, context, at)` returns the one
`voc:ConceptScheme` that applies given a caller-supplied active context and
resolution time, or raises a named exception (`BindingConflictError`,
`NoApplicableBindingError`) rather than choosing silently. See
[`tools/vocabulary/README.md`](vocabulary/README.md) for the full precedence
law and what this package deliberately leaves to SHACL instead.

```bash
mise exec -- python -m pip install -e ./tools/vocabulary[test]
python -m pytest tools/vocabulary/tests -q
```

**Not yet executed** — this sandbox has no network access to install
`rdflib`/`pyshacl`/`pytest` (see `docs/developer/status/vocabulary-temporal-binding.md`);
treat the first run as part of review, same as `tools/surface`'s own test
suite above.


## `tools/test_eligibility_examples.py` — Eligibility example checks

Validates each example under `ontology/eligibility/examples/` against the
layer's shape files, with the layer's spec as ontology graph so class targets
reach subclass instances, and expects no result at all. Probe cases remove a
declared concept and check that `elg:ConceptConditionDeclarationShape` warns
where [ADR-A87](../docs/architecture/decisions/ADR-A87-eligibility-concept-inclusion-and-exclusion.md)
says it should, and nowhere else.

```bash
mise run check:ontology-catalog
```

## `tools/instrument_instantiator.py` — the reference instantiator

Generates one instrument's bound meaning from its form's stated meaning and the instance's
assembled wording, values and parties (CCS C8, Instrument README §16.3 and §18.6). Each stated term
is bound once for each group of sections whose words and values resolve alike. Words resolve through
the definitions applying in each section, and placeholders (`ins:valueFrom`) through their variable
or value word. A stated node holding neither is shared, and one that does is generated anew with the
path down to its value, under a deterministic IRI.

It reports instead of guessing: an unresolved word, a variable with no value, an overlap of
definitions (law I16), and a **cycle** of words or variables, whose report lists every hop in order
with the clause stating it and the section where it closes. A word may loop in one section and not
in another, so the instantiator checks each section, where the form's shapes cannot. It does not evaluate,
cache or share across instruments (C12, C13, C16b).

```bash
python tools/instrument_instantiator.py ontology/instrument/examples/facility-parameters.ttl \
    https://example.org/lattice/instrument/facility-parameters/halden-v1
```

`tools/test_parameter_bindings.py` regenerates every C7c and C8 example's generated part and
compares it with the expected output, up to the names of generated nodes.

## `tools/ontology_catalog.py` — import resolution

Generates `ontology/catalog-v001.xml` and the stub catalogs in every `spec/` and `vocab/` directory, checks that every `owl:imports` target under `ontology/` resolves, and loads an import closure into `rdflib` through a catalog chain ([ADR-A88](../docs/architecture/decisions/ADR-A88-ontology-import-resolution-for-consumers.md)). `--root` defaults to the root the catalogue reader finds from the working directory. `check:ontology-catalog` first runs every `tools/test_*.py`.

```bash
mise run build:ontology-catalog
mise run check:ontology-catalog
python tools/ontology_catalog.py closure https://www.nebularis.org/neuro-semantic/behaviour
```

## `tools/ontology_version_check.py` — version hygiene

Fails when an ontology document's content changed without its version IRI,
or when a document under `spec/` or `vocab/` has no version IRI
([ADR-A86](../docs/architecture/decisions/ADR-A86-ontology-semantic-versioning.md)).

It also fails when a file in a layer's `shapes/` or `projection/` directory
changed without that directory's `.version`, or when the `.version` is missing.

```bash
mise run check:ontology-versioning
```

## `tools/ontology_releases.py` — release register

Keeps the release register, [docs/architecture/ontology-releases.md](../docs/architecture/ontology-releases.md) in LATTICE, at the path and with the raw address `[conventions.register]` in the root's repository catalogue states: one row per released version of an ontology document or artefact directory, with its tag `<name>-vX.Y.Z` and raw links to its files at that tag. `write` adds rows for unreleased current versions. `check` fails for a current version with no row, or a tag naming a commit with another version. Both list the tags a person still has to create. `--root` defaults to the root the catalogue reader finds from the working directory, and `extract_bumped.py` passes the root it found to this tool and to `ontology_catalog.py`.

```bash
mise run build:ontology-releases
```

## `tools/test_provenance_alignment.py` — PROV-O alignment

Checks Foundation's derived-artefact contract, Surface's alignment to it, and
Executable's direct alignment to PROV-O, including an RDFS entailment run over
a compiled plan ([ADR-A92](../docs/architecture/decisions/ADR-A92-derived-artefact-contract-and-prov-o-alignment.md)).

```bash
mise run check:ontology-catalog
```
