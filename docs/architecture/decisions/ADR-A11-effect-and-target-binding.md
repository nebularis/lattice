<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A11: Effect payload and target binding contract

**Status:** Accepted
**Amended by:** [ADR-A106](https://github.com/nebularis/lattice/blob/main/docs/architecture/decisions/ADR-A106-behaviour-configuration-runtime-occasions-and-records.md) decision 2 (2026-10-01), for target binding. A target is any resource through `bhv:targets`, checked by the shapes of the layer that declares the target kind.
**Described in:** [Behaviour README](../../../ontology/behaviour/README.md)

## Context

Behaviour effects write across layers. Without an explicit target and payload contract, a transition may be declared but remain operationally uninterpretable.

## Decision

Each `bhv:EffectDefinition` declares:

- one `bhv:targetKind`
- at least one explicit target binding to Instrument or Party
- an optional payload space or quantity binding where the effect carries quantified state

Behaviour defines allowance effects only for `bhv:Sequential` absorption. `bhv:Proportional` is declared in vocabulary but rejected by Behaviour's constraints, making the deferred status visible.

## Consequences

- Effects can be validated before runtime.
- Cross-layer writes remain projection-driven and auditable.
- The extent profile is usable now for sequential consumption and explicitly not yet usable for proportional consumption.

## Provenance

Accepted when Behaviour was first specified. No acceptance date was recorded, so it takes the date of the commit that added it, 2026-09-17, followed across a later move. Gate 3 was the delivery stage that specified it.
