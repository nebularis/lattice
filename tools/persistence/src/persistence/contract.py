# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""The contract of a generated operation (formal-methods track H, slice H2.6, ADR-A123 decisions 4 and 6, H2-Q5 and H2-Q6).

:func:`contract_of` reads an :class:`~persistence.ir.Operation` and returns what a caller, a relational realisation, a model
checker and the compiled profile need to know about it, with no SPARQL text: the logical kind of the operation, its
parameters, the logical resources it touches with the mode and key of each access, the columns an audit returns, the payload and
the request digest it takes, and whether its parameter guard is on. Everything is derived from the operation, apart from three
tables kept here and nowhere else (H2.6 step 1):

* :data:`OPERATION_KINDS`, the logical kind of each builder,
* :func:`resource_of`, which maps a graph role (and, where a role holds two resources, a predicate) to a logical resource,
* :data:`BUILDER_VERSIONS`, which a golden check ties to the text each builder renders.

The kinds are closed enumerations. The compiled profile will name their members as individuals, never as classes (H2.7), and
nothing here is SPARQL, so the contract stays valid for a realisation that is not SPARQL.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from lattice_persistence.contract import (  # the data classes moved to the caller library (ADR-A132 decision 3, H2.8a)
    DigestContract, EdgeContract, OperationKind, ParameterContract, PayloadContract,
)

from .ir import AccessMode, Bind, Const, Group, GraphBlock, Kind, NotExists, Operation, Optional_, PayloadRows, Projected, SLOT_KINDS, SubSelect, Union_, Var
from .ir_render import Access, term_text, access_sets
from .landing import PATCH_DIRECTIONS, Place, write_places
from .namespaces import PAT


class ResourceKind(Enum):
    """A logical resource an operation reads or writes. Its SPARQL realisation is the graph role the builders name, and its
    relational realisation is in the paper check of the H2.6 Validation Pack."""

    AGGREGATE = "Aggregate"
    VERSION_ROW = "VersionRow"
    TRANSACTION_CLAIM = "TransactionClaim"
    RECEIPT = "Receipt"
    EVENT = "Event"
    KEY_CLAIM = "KeyClaim"
    MERGE_RECORD = "MergeRecord"
    KEY_QUARANTINE = "KeyQuarantine"
    DATASET_EPOCH = "DatasetEpoch"
    RETENTION_MARK = "RetentionMark"
    PROPERTY_VALUE = "PropertyValue"
    PATCH_CONTENT = "PatchContent"


LOGICAL_KEYS: dict[ResourceKind, tuple[str, ...]] = {
    ResourceKind.AGGREGATE: ("root",),
    ResourceKind.VERSION_ROW: ("root",),
    ResourceKind.TRANSACTION_CLAIM: ("transaction id",),
    ResourceKind.RECEIPT: ("target", "epoch", "seq"),
    ResourceKind.EVENT: ("stream", "seq", "event"),
    ResourceKind.KEY_CLAIM: ("claim",),
    ResourceKind.MERGE_RECORD: ("owner",),
    ResourceKind.KEY_QUARANTINE: ("claim", "owner"),
    ResourceKind.DATASET_EPOCH: ("dataset",),
    ResourceKind.RETENTION_MARK: ("target",),
    ResourceKind.PROPERTY_VALUE: ("root", "property"),
    ResourceKind.PATCH_CONTENT: ("target", "epoch", "seq", "direction"),
}
"""The logical key of each resource, as the names of its parts. A stream is the root of its version row, and a bucket month is a
realisation and never part of a key (design review 2.2). An append writes all its events under one sequence number, so an event is
named by its IRI as well, which the caller library holds unique within an append."""

_KEY_CLAIM_PREDICATES = frozenset({
    "a", f"<{PAT.claimedBy}>", f"<{PAT.constraint}>", f"<{PAT.retiredBy}>", f"<{PAT.retiredAt}>",
})

_ROLE_RESOURCE: dict[str, ResourceKind] = {
    "data": ResourceKind.AGGREGATE,
    "meta": ResourceKind.VERSION_ROW,
    "txn": ResourceKind.TRANSACTION_CLAIM,
    "log": ResourceKind.RECEIPT,
    "pinned": ResourceKind.RECEIPT,  # the SPARQL realisation of receipt retention, not a resource of its own (plan 4.3, NQ2)
    "event": ResourceKind.EVENT,
    "quarantine": ResourceKind.KEY_QUARANTINE,
    "retention": ResourceKind.RETENTION_MARK,
    "dataset": ResourceKind.DATASET_EPOCH,
    "patch": ResourceKind.PATCH_CONTENT,  # the add and del graphs of a patch log, named from the receipt (H2.6d)
}


def resource_of(role: str, predicate: str) -> ResourceKind:
    """The logical resource a pattern touches. The keys graph holds two resources, told apart by predicate: a claim's own
    predicates, and any other predicate, which can only be the adopter's merge relation. No other role holds two."""
    if role == "keys":
        return ResourceKind.KEY_CLAIM if predicate in _KEY_CLAIM_PREDICATES else ResourceKind.MERGE_RECORD
    return _ROLE_RESOURCE[role]


# The logical kind of each builder. A dataset-guard variant has the kind of its base operation.
_STEM_KIND: dict[str, OperationKind] = {
    "bootstrap-version-row": OperationKind.BOOTSTRAP,
    "append-event": OperationKind.APPEND,
    "append-version": OperationKind.APPEND_VERSION,
    "append-version-delta": OperationKind.APPEND_VERSION,
    "members": OperationKind.MEMBERS_READ,
    "payload-check": OperationKind.PAYLOAD_CHECK,
    # DR4: the recorded state digest, its write and its read (DR-Q3 (c)).
    "record-state-digest": OperationKind.STATE_DIGEST_RECORD,
    "state-digest-audit-named-graph": OperationKind.STATE_DIGEST_READ,
    "state-digest-audit-composite": OperationKind.STATE_DIGEST_READ,
    "create-if-absent-named-graph": OperationKind.CREATE,
    "create-if-absent-composite": OperationKind.CREATE,
    "cas-replace-named-graph": OperationKind.REPLACE,
    "cas-replace-composite-property": OperationKind.REPLACE,
    "cas-replace-value-guard": OperationKind.VALUE_GUARDED_REPLACE,
    "tombstone-delete-named-graph": OperationKind.TOMBSTONE,
    "tombstone-delete-composite": OperationKind.TOMBSTONE,
    "unconditional-write": OperationKind.UNCONDITIONAL_WRITE,
    "key-claim-write": OperationKind.KEY_CLAIM_WRITE,
    "key-claim-write-dual": OperationKind.KEY_CLAIM_WRITE_DUAL,
    "key-claim-retire": OperationKind.KEY_CLAIM_RETIRE,
    "key-claim-quarantine": OperationKind.QUARANTINE,
    "key-claim-merge-rewrite": OperationKind.MERGE_REWRITE,
    "key-claim-duplicate-audit": OperationKind.AUDIT,
    "fork-detection-audit": OperationKind.AUDIT,
    "gap-scan-audit": OperationKind.AUDIT,
    "revision-multi-txn-audit": OperationKind.AUDIT,
    "txn-multi-revision-audit": OperationKind.AUDIT,
}
# The patch-log and no-receipt variants of the in-place writes (H2.6d) have the kind of their base operation.
for _stem, _kind in tuple(_STEM_KIND.items()):
    if _stem.startswith(("create-if-absent-", "cas-replace-named", "cas-replace-composite", "tombstone-delete-")):
        _STEM_KIND[_stem + "-patch-log"] = _kind
        _STEM_KIND[_stem + "-no-receipt"] = _kind
# A composite family written in place has no receipt-only write (H2.9, D-12 (a)), so only its two variants are builders.
for _stem in ("create-if-absent-composite", "cas-replace-composite-property", "tombstone-delete-composite"):
    del _STEM_KIND[_stem]
# The rows replace of each family (H2.12), with the receipt variants its family has.
_ROWS_STEMS = (
    "cas-replace-named-graph-rows", "cas-replace-named-graph-rows-patch-log", "cas-replace-named-graph-rows-no-receipt",
    "cas-replace-composite-property-rows-patch-log", "cas-replace-composite-property-rows-no-receipt",
)
for _stem in _ROWS_STEMS:
    _STEM_KIND[_stem] = OperationKind.REPLACE
# The delta replace of each family (persistence-delta-replace DR1), a kind of its own, since the request carries a change and not a state.
_DELTA_STEMS = (
    "cas-replace-named-graph-delta", "cas-replace-named-graph-delta-patch-log", "cas-replace-named-graph-delta-no-receipt",
    "cas-replace-composite-property-delta-patch-log", "cas-replace-composite-property-delta-no-receipt",
)
for _stem in _DELTA_STEMS:
    _STEM_KIND[_stem] = OperationKind.DELTA_REPLACE
OPERATION_KINDS = _STEM_KIND
DATASET_GUARD_SUFFIX = "-dataset-guard"


def _carries_rows(group) -> bool:
    """Whether an operation's ``WHERE`` carries a payload as rows (H2.12), which is how every ``Payload`` slot of it is then written."""
    for el in group.elements:
        if isinstance(el, PayloadRows):
            return True
        if isinstance(el, (GraphBlock, Group)) and _carries_rows(el):
            return True
        if isinstance(el, (Optional_, NotExists)) and _carries_rows(el.group):
            return True
        if isinstance(el, Union_) and any(_carries_rows(g) for g in el.groups):
            return True
    return False


def stem_of(operation_id: str) -> str:
    """The builder an operation id belongs to, without the dataset-guard suffix."""
    return operation_id.removesuffix(DATASET_GUARD_SUFFIX)


_NOT_EXISTS_NAMES_ITS_GRAPH = (
    "append-version", "append-version-delta", "members",
    *(f"{base}{tag}" for base in ("cas-replace-named-graph", "tombstone-delete-named-graph") for tag in ("", "-no-receipt", "-patch-log")),
    *(f"{base}{tag}" for base in ("cas-replace-composite-property", "tombstone-delete-composite") for tag in ("-no-receipt", "-patch-log")),
)
"""The builders whose `NOT EXISTS` inside a `GRAPH` block gained a `GRAPH` of its own in H2.6g (TSD-34). Each is one version above where it was."""

_WRITES_NO_STORE_VOCABULARY = ("cas-replace-value-guard", "payload-check", "unconditional-write")
"""The builders whose text names no `pat:` term. Every other builder is one higher since the store vocabulary moved to the published
`persistence-store` namespace (OR-6), which its text names in full."""

BUILDER_VERSIONS: dict[str, int] = {
    stem: {"append-event": 2, "append-version": 2, "cas-replace-named-graph": 2, "cas-replace-value-guard": 2, "members": 2}.get(stem, 1)
    + (stem in _NOT_EXISTS_NAMES_ITS_GRAPH) + (stem not in _WRITES_NO_STORE_VOCABULARY)
    for stem in sorted(_STEM_KIND)
}
# The rows replaces were written after both increments above, so each starts at 1 (H2.12).
BUILDER_VERSIONS.update({stem: 1 for stem in _ROWS_STEMS})
BUILDER_VERSIONS.update({stem: 1 for stem in _DELTA_STEMS})
# Every builder is one higher since the parameter guard's group binds a variable and the tombstone test stands after its block (MSA-F18, TSD-81).
BUILDER_VERSIONS = {stem: version + 1 for stem, version in BUILDER_VERSIONS.items()}
# The rows replaces are one higher again since the last branch of their `UNION` binds a variable (MSA-F18, TSD-91).
BUILDER_VERSIONS.update({stem: BUILDER_VERSIONS[stem] + 1 for stem in _ROWS_STEMS})
# The gap scan is one higher again since it counts the receipts in a sub-select and tests the count outside it (MSA-F18, TSD-83, TSD-88).
BUILDER_VERSIONS["gap-scan-audit"] += 1
# The replaces and tombstones are one higher again since the version row's block, the tombstone test and the claim test stand in a group of their own (MSA-F18, TSD-93).
BUILDER_VERSIONS.update({stem: version + 1 for stem, version in BUILDER_VERSIONS.items() if stem.startswith(("cas-replace-named-graph", "cas-replace-composite-property", "tombstone-delete-"))})
"""The version of each builder, which any change to the text it renders must bump. A golden check
(`tests/test_builder_versions.py`) holds the version to the text, and it is a number kept here, never computed, so that a
change to a builder is a change a reviewer sees. A dataset-guard variant shares its base operation's version. `append-event` is at 2
since its events became request-time slots (formal-methods H2.6b). `append-version` is at 2 since it links versions with `pat:previousVersion`
(R2, H2.6d), and `cas-replace-named-graph` since it no longer names delta graphs from caller parameters, which a patch-log variant now writes.
`cas-replace-value-guard` is at 2 since its patterns moved from the default graph into the family's data graph (H2.7, TD-43), and `members`
since its nearest checkpoint is found in a sub-select (H2.8c, TD-68). The builders in
`_NOT_EXISTS_NAMES_ITS_GRAPH` are one higher since a `NOT EXISTS` inside a `GRAPH` block names its graph (H2.6g, TSD-34)."""


class GuardStatus(Enum):
    GUARDED = "Guarded"
    GUARDS_OFF = "GuardsOff"
    NO_REQUIRED_PARAMETER = "NoRequiredParameter"
    NOT_GENERATED = "NotGenerated"


class GraphNaming(Enum):
    QUERY_NAMED = "QueryNamed"
    CALLER_NAMED = "CallerNamed"


class DeclarationSource(Enum):
    BUILDER_DERIVED = "BuilderDerived"
    HAND_DECLARED = "HandDeclared"


@dataclass(frozen=True, order=True)
class AccessContract:
    """One logical resource an operation reads or writes, with the mode and key of the access. A write access also states the
    ``place`` where it lands, and a patch log's the ``direction`` of its graph, ``Added`` or ``Removed``, the constant part of its
    logical key (:data:`LOGICAL_KEYS`). A read access has neither."""

    resource: str
    mode: str
    keyed_by: Optional[str] = None
    place: Optional[Place] = None
    direction: Optional[str] = None


@dataclass(frozen=True, order=True)
class ResultColumn:
    name: str
    kind: str
    separator: Optional[str] = None


def edge_contracts(tree) -> tuple:
    """The edges of an ownership tree (``persistence.boundary.OwnershipTree``) that lead to a node, as contracts, in a total order."""
    if tree is None:
        return ()
    return tuple(sorted(
        (
            EdgeContract(
                str(e.source_shape), str(e.step.predicate), e.step.inverse, e.kind,
                None if e.target_class is None else str(e.target_class), e.reference_mode,
                None if e.target_shape is None else str(e.target_shape),
            )
            for e in tree.node_edges()
        ),
        key=lambda c: tuple("" if v is None else str(v) for v in dataclasses.astuple(c)),
    ))


@dataclass(frozen=True)
class OperationContract:
    id: str
    kind: OperationKind
    version: int
    guard_status: GuardStatus
    graph_naming: Optional[GraphNaming]
    parameters: tuple
    accesses: tuple
    results: tuple
    payload: Optional[PayloadContract]
    digest: Optional[DigestContract]
    source: DeclarationSource = DeclarationSource.BUILDER_DERIVED
    examines: Optional[str] = None
    """For an audit that reads the graphs a caller lists, the parameter that lists them (H2.8b). An audit that examines nothing when it is empty."""


HAND_DECLARED: dict[str, OperationContract] = {}
"""The contracts of operations that have no builder, written by hand and marked ``dal:HandDeclared``. Empty since H2.7, which gave the one
operation that had none, the value-based compare-and-set of a ``dal:NoBoundary`` family, a builder (TD-43). A new entry needs a reason a
builder cannot express the operation, and the vocabulary keeps ``dal:HandDeclared`` for it."""


def _access_order(a: AccessContract) -> tuple:
    """A total order over accesses, which an absent key, place or direction would otherwise leave to a comparison of ``None`` with a value."""
    return (a.resource, a.mode, a.keyed_by or "", a.place or Place("", graph="-"), a.direction or "")


def _keyed_by(access: Access, resource: ResourceKind, params: dict) -> Optional[str]:
    """The parameter whose value is the key of the resource, when the pattern is about one given subject. A computed or minted
    subject (a receipt, an event) and a scan have none."""
    if resource is ResourceKind.AGGREGATE:
        return "root" if "root" in params else None
    if access.subject.startswith("$"):
        name = access.subject[1:]
        if name in params and params[name].kind not in SLOT_KINDS and resource in (
            ResourceKind.VERSION_ROW, ResourceKind.TRANSACTION_CLAIM, ResourceKind.KEY_CLAIM, ResourceKind.PROPERTY_VALUE,
        ):
            return name
    return None


def _counts(operation: Operation) -> set:
    """The names of the variables that carry a count out of a sub-select: its `COUNT` column, and a variable bound beside it to that
    column or to its `COALESCE` with constants, which is how a count over no rows is read as zero on every engine (TSD-83)."""
    elements = operation.where.elements
    names = {
        item.var.name for element in elements if isinstance(element, SubSelect)
        for item in element.select.projection if isinstance(item, Projected) and getattr(item.expr, "name", "") == "COUNT"
    }
    for element in elements:
        if isinstance(element, Bind):
            source = element.expr
            if getattr(source, "name", "") == "COALESCE" and all(isinstance(a, Const) for a in source.args[1:]):
                source = source.args[0]
            if isinstance(source, Var) and source.name in names:
                names.add(element.var.name)
    return names


def _result_columns(operation: Operation) -> tuple:
    if operation.select is None:
        return ()
    columns = []
    counts = _counts(operation)
    for item in operation.select.projection:
        if isinstance(item, Var):
            kind = "Count" if item.name in counts else {Kind.IRI: "Iri", Kind.POSITION: "Position", Kind.STRING: "String"}.get(item.kind, "Term")
            columns.append(ResultColumn(item.name, kind))
        else:
            assert isinstance(item, Projected)
            expr = item.expr
            name = getattr(expr, "name", "")
            if name == "COUNT":
                columns.append(ResultColumn(item.var.name, "Count"))
            elif name == "GROUP_CONCAT":
                columns.append(ResultColumn(item.var.name, "Concatenation", expr.separator if expr.separator is not None else " "))
            else:
                columns.append(ResultColumn(item.var.name, "Term"))
    return tuple(columns)


def contract_of(operation: Operation, shape: Optional[str] = None) -> OperationContract:
    """The contract of ``operation``, derived from it and from the three tables of this module. ``shape`` is the family's boundary shape, which
    an operation cannot know, carried on the payload contract of an operation that has one. The family's edges are not copied onto it. The
    compiled profile states them once and the payload contract points at them (H2.8c), so a contract derived here has none."""
    stem = stem_of(operation.id)
    params = {p.name: p for p in operation.params}
    sets = access_sets(operation)
    places = write_places(operation, term_text)
    accesses = set()
    for access in sets.reads | sets.writes:
        resource = resource_of(access.role, access.predicate)
        if stem == "cas-replace-value-guard" and resource is ResourceKind.AGGREGATE:
            resource = ResourceKind.PROPERTY_VALUE  # a family with no boundary has no aggregate. Its data graph holds one value per (root, property)
        written = access in sets.writes
        direction = PATCH_DIRECTIONS[access.graph.lstrip("?$")] if written and resource is ResourceKind.PATCH_CONTENT else None
        accesses.add(AccessContract(
            resource.value, access.mode, _keyed_by(access, resource, params), places[(access.role, access.graph)] if written else None, direction,
        ))
    graph_texts = {a.graph for a in sets.reads | sets.writes}
    naming = (
        GraphNaming.CALLER_NAMED if "$g" in graph_texts
        else GraphNaming.QUERY_NAMED if "?g" in graph_texts else None
    )
    guard = operation.guard
    if guard is not None and guard.off:
        status = GuardStatus.GUARDS_OFF
    elif guard is not None and guard.params:
        status = GuardStatus.GUARDED
    else:
        status = GuardStatus.NO_REQUIRED_PARAMETER
    parameters = tuple(sorted(
        ParameterContract(
            p.name, p.kind.value, p.required, p.equals is not None, p.kind is Kind.REGISTRY_LIST,
        )
        for p in operation.params
    ))
    kind = _STEM_KIND[stem]
    payload_name = next((p.name for p in operation.params if p.kind is Kind.PAYLOAD), None)
    # An append's triples slot holds its events' domain triples, which are not the aggregate's payload and have no boundary shape.
    event = tuple(sorted(p.name for p in operation.params if p.kind in SLOT_KINDS and p.kind is not Kind.REGISTRY_LIST)) if kind is OperationKind.APPEND else ()
    payload_name = None if kind is OperationKind.APPEND else payload_name
    # The payload of a new version is rooted at the version, whose own triples it holds, and not at the identity (H2.8b).
    root_name = "newVersion" if kind is OperationKind.APPEND_VERSION else "root" if "root" in params else None
    encoding = "TripleRows" if _carries_rows(operation.where) else "GroundNTriples"
    payload = PayloadContract(payload_name, root_name, (), shape, (), encoding) if payload_name else None
    digest = None
    if "requestDigest" in params:
        target = next((a.keyed_by for a in sorted(accesses, key=_access_order) if a.resource == ResourceKind.VERSION_ROW.value and a.keyed_by), None)
        # A delta replace digests the change alone, its add and del parts, and has no payload part (DR-Q3).
        digest = DigestContract(
            target, "expectedSeq" if "expectedSeq" in params else None, None if kind is OperationKind.DELTA_REPLACE else payload_name, event,
            "assertTriples" if "assertTriples" in params else "addedMembers" if "addedMembers" in params else None,
            "retractTriples" if "retractTriples" in params else "droppedMembers" if "droppedMembers" in params else None,
        )
    return OperationContract(
        id=operation.id, kind=kind, version=BUILDER_VERSIONS[stem], guard_status=status, graph_naming=naming,
        parameters=parameters, accesses=tuple(sorted(accesses, key=_access_order)), results=_result_columns(operation), payload=payload, digest=digest,
        examines=next((p.name for p in operation.params if p.kind is Kind.REGISTRY_LIST), None) if kind is OperationKind.AUDIT else None,
    )


__all__ = [
    "OperationKind", "ResourceKind", "AccessMode", "LOGICAL_KEYS", "OPERATION_KINDS", "BUILDER_VERSIONS", "GuardStatus",
    "GraphNaming", "DeclarationSource", "ParameterContract", "AccessContract", "ResultColumn", "PayloadContract",
    "DigestContract", "EdgeContract", "edge_contracts", "OperationContract", "HAND_DECLARED", "resource_of", "stem_of", "contract_of",
]
