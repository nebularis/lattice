<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A01: Layer Dependency Order and Import Direction

**Status:** Accepted
**Described in:** [Ontology architecture](../ontology-architecture.md)
**Date:** 2026-09-17

## Context

The repository's own documents have stated more than one dependency order at different times. The root README and `docs/architecture/ontology-architecture.md` describe a six-layer picture with Instrument and Eligibility as independent siblings under Party. The Quantification layer's own README states a seven-layer order with Quantification third, between Vocabulary and Party. Neither `ontology/party/spec/party.ttl` nor `ontology/quantification/spec/quantification.ttl` declares the imports needed to make either version machine-checkable: Quantification's compiled ontology carries no `owl:Ontology` header at all, and Party imports only Foundation.

A layer dependency order is not cosmetic. It determines which layer may name which other layer's terms, what a `projection/` file is allowed to reference, and what an import-closure check in CI is checking against. Leaving it inconsistently stated means every future contribution has to guess which of several stated orders is current.

## Decision

The dependency order is:

```
Foundation
  └── Vocabulary
        └── Quantification
              └── Party
                    ├── Eligibility
                    │     └── Instrument
                    └── Behaviour   (imports Instrument, Eligibility, Party, Quantification)
```

Concretely:

- Quantification imports Foundation and Vocabulary. It is imported by Party, Eligibility, Instrument, and Behaviour. It imports none of them and references none of their terms.
- Party imports Foundation, Vocabulary, and Quantification.
- Eligibility imports Foundation, Vocabulary, Quantification, and Party.
- Instrument imports Foundation, Vocabulary, Party, and Eligibility directly. Instrument does not sit behind a separate composition module — an Instrument element may carry an Eligibility condition without an intermediate layer.
- Behaviour imports Foundation, Vocabulary, Quantification, Party, Eligibility, and Instrument. Behaviour is the top substrate layer. Nothing in the substrate imports Behaviour.
- No layer imports upward. A lower layer never names a term from a higher one; cross-layer composition that a lower layer needs is declared from the higher layer's own `projection/` directory.

**Rejected alternative.** An independent Instrument layer with a separate composition module mediating its relationship to Eligibility was considered and rejected. It adds an indirection with no demonstrated benefit over Instrument importing Eligibility directly, and it would leave two ways to attach a condition to a document element rather than one.

**SPC is not part of this dependency chain.** `spc/` contains a substantial, independently developed ontology (`ontology/spc/spec/spc.ttl`, `ontology/spc/README.md`) under a placeholder namespace (`http://example.org/spc#`), with no populated `projection/` directory. It is not imported by, and does not import, any layer in the order above. Integrating it — namespace harmonisation, projection contracts to Party and Behaviour — is out of scope for this ADR and is left as separate, future work.

**Convention note.** A layer's ontology header is authored inside its README's `turtle-spec` fence, as the first block, and extracted into `spec/<layer>.ttl` like the rest of the T-box.

## Consequences

- `ontology/quantification/spec/quantification.ttl` gains an `owl:Ontology` header importing Foundation and Vocabulary, matching what its own README already claimed.
- `ontology/party/spec/party.ttl` gains an `owl:imports` of Quantification.
- The root README and `docs/architecture/ontology-architecture.md` are corrected to state this same seven-link order, so the layer table, the dependency diagram, and the compiled imports agree.
- The import guard (`mise run check:import-guard`) verifies import closure mechanically for every layer.

  **Implementation note (2026-10-01):** built as `mise run check:import-guard` (`tools/import_guard.py`), part of `mise run check`. It checks each substrate layer's imports and the namespaces its Turtle names against the order as this ADR's addendum states it, and fails on a higher layer, a sibling (Wording and Behaviour) or an applied module. Applied modules, MORK, SPC, Surface and Persistence are outside the order and not checked.

## Addendum (2026-10-01): Wording, and Behaviour below Instrument

**Status:** Accepted 2026-10-01, with [ADR-A112](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A112-wording-layer.md).

The dependency order becomes:

```
Foundation
  └── Vocabulary
        └── Quantification
              └── Party
                    └── Eligibility
                          ├── Wording
                          │     └── Instrument   (also imports Behaviour configuration)
                          └── Behaviour configuration
                                └── Behaviour runtime
```

- Wording imports Foundation, Vocabulary, Quantification and Eligibility.
- Behaviour imports Foundation, Vocabulary, Quantification, Party and Eligibility, and no longer Instrument. Its configuration and runtime documents are [ADR-A106](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md)'s.
- Instrument also imports Wording and Behaviour configuration. Behaviour is no longer the top
  substrate layer.

Every other decision stands.

## Addendum (2026-10-17, ADR-A126): where the ontology header is written

The convention note above places a layer's ontology header in its README's first `turtle-spec` block. A
README migrated to the layout of [ADR-A126](ADR-A126-literate-specification-layout-and-grammar.md) states
its header in section 2's header table instead, and the extractor writes it from there. A README not yet
migrated keeps the note above. The dependency order is unchanged.

## Addendum (2026-10-18): Ensemble above Instrument and Behaviour

**Status:** Proposed, with [ADR-A130](ADR-A130-ensemble-layer.md).

The dependency order becomes:

```
Foundation
  └── Vocabulary
        └── Quantification
              └── Party
                    └── Eligibility
                          ├── Wording
                          │     └── Instrument   (also imports Behaviour configuration)
                          └── Behaviour configuration
                                └── Behaviour runtime

Instrument and Behaviour runtime
  └── Ensemble   (the top substrate layer)
```

- Ensemble imports Instrument and Behaviour's runtime document, and through them every layer below.
- Ensemble is the top substrate layer. Nothing in the substrate imports it, and no lower layer names
  its terms.
- Ensemble's README carries its catalogue entry with its imports, and the root catalogue lists it
  after Instrument (ADR-A121), so `mise run check:import-guard` checks it with no change to the guard.

## Addendum (2026-10-19): Ledger above Quantification

**Status:** Accepted 2026-10-21, with [ADR-A131](ADR-A131-ledger-layer.md).

With the 2026-10-18 addendum, the dependency order becomes:

```
Foundation
  └── Vocabulary
        └── Quantification
              ├── Ledger
              └── Party
                    └── Eligibility
                          ├── Wording
                          │     └── Instrument   (also imports Behaviour configuration)
                          └── Behaviour configuration   (also imports Ledger)
                                └── Behaviour runtime

Instrument and Behaviour runtime
  └── Ensemble   (the top substrate layer)
```

- Ledger imports Foundation, Vocabulary and Quantification only.
- Behaviour's configuration document imports Ledger, and every layer above reaches it through
  Behaviour. Party, Eligibility and Wording do not import it, and Ledger names none of their terms.
- Ledger's README carries its catalogue entry with its imports, the root catalogue lists it after
  Quantification, and Behaviour's entry adds it to its imports (ADR-A121), so
  `mise run check:import-guard` checks them with no change to the guard.

## Provenance

**Unit:** [`computable-contract-substrate`](../../developer/plans/computable-contract-substrate.md) (plan), addendum 2026-10-01, [`ensemble`](../../developer/plans/ensemble.md) (plan), addendum 2026-10-18, [`ledger`](../../developer/plans/ledger.md) (plan), addendum 2026-10-19

The import guard was built as slice C10a of the computable contract substrate plan. The 2026-10-01 addendum was accepted at that plan's Gate A.
