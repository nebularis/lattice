<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# ADR-A09: Behaviour selection policy

**Status:** Accepted
**Described in:** [Behaviour README](../../../ontology/behaviour/README.md)

## Context

A trigger may make several transitions eligible at once. Behaviour needs a declared selection rule so execution is deterministic and auditable.

## Decision

Behaviour declares selection policy explicitly on a transition definition via `bhv:selectionPolicy`, using mechanism vocabulary rather than implementation-local logic. Baseline policies are:

- `bhv:SingleMatch`
- `bhv:AllMatches`
- `bhv:PriorityOrdered`

When `PriorityOrdered` is used, transition definitions must also declare one integer `bhv:priority`.

## Consequences

- Ambiguity is visible in authored data rather than hidden in an engine.
- Deterministic selection can be validated structurally.
- Multi-profile conformance can compare outcomes across evaluators.

## Provenance

Accepted when Behaviour was first specified. No acceptance date was recorded, so it takes the date of the commit that added it, 2026-09-17, followed across a later move.
