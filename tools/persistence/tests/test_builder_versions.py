# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""H2.6: a builder's version follows the text it renders (plan 4.4). The record is fixtures/ir/builder-goldens.json, kept by
`builder_goldens.py`. Validation Pack: docs/developer/validation/FMH-H2-6.md. Test IDs are H2.6-Tn."""

from __future__ import annotations

import dataclasses

import pytest

import builder_goldens as goldens
from persistence.builders import BUILDERS
from persistence.contract import BUILDER_VERSIONS, OPERATION_KINDS, stem_of


def test_h2_6_t12_every_builder_has_a_version_and_a_logical_kind():
    stems = {stem_of(key) for key in BUILDERS}
    assert set(BUILDER_VERSIONS) == set(OPERATION_KINDS) == stems  # every operation has a builder since H2.7 ported the value guard (TD-43)


@pytest.mark.parametrize("key", sorted(BUILDERS))
def test_h2_6_t13_the_recorded_version_and_digest_of_a_builder_are_those_of_its_rendered_text(key):
    """A changed text fails here until `BUILDER_VERSIONS` is bumped and `builder_goldens.py --update` records it."""
    assert goldens.current()[key] == goldens.recorded()[key], (
        f"{key}: the text it renders changed, or its version did. Bump BUILDER_VERSIONS and run "
        "mise run build:persistence-builder-goldens"
    )


def test_h2_6_t14_the_record_names_no_builder_that_does_not_exist():
    assert set(goldens.recorded()) == set(BUILDERS)


def test_h2_6_t15_the_update_refuses_a_changed_text_under_an_unchanged_version(monkeypatch, capsys):
    now = goldens.current()
    key = next(iter(now))
    tampered = {**now, key: {**now[key], "sha256": "0" * 64}}
    monkeypatch.setattr(goldens, "recorded", lambda: tampered)
    assert goldens.main(["--update"]) == 1
    assert key in capsys.readouterr().out
    bumped = {**now, key: {"version": now[key]["version"] - 1, "sha256": "0" * 64}}
    monkeypatch.setattr(goldens, "recorded", lambda: bumped)
    monkeypatch.setattr(goldens.GOLDEN.__class__, "write_text", lambda self, *a, **k: 0)
    assert goldens.main(["--update"]) == 0


def test_h2_9_t1_a_builders_recorded_text_belongs_to_its_operation_and_no_fixture_can_move_it(monkeypatch):
    """H2.9-Q2 (the finding of H2.6c). The goldens are rendered from one canonical context, so adding, removing or changing a fixture moves no
    builder's text. Taking every fixture away leaves the record as it is."""
    from persistence import witness

    def no_fixtures(*_a, **_k):
        raise AssertionError("a golden read a fixture")

    monkeypatch.setattr(witness, "compile_fixtures", no_fixtures)
    monkeypatch.setattr(witness, "_load_fixture", no_fixtures)
    assert goldens.current() == goldens.recorded()


def _tests_alone_in_a_block(node, inside=False):
    """Each `NotExists` inside a `GraphBlock`, at any depth, that shares no variable with the elements beside it."""
    from persistence.ir import GraphBlock, NotExists
    from persistence.ir_render import _var_names

    if isinstance(node, NotExists):
        return
    if dataclasses.is_dataclass(node) and not isinstance(node, type):
        inside = inside or isinstance(node, GraphBlock)
        for field in dataclasses.fields(node):
            yield from _tests_alone_in_a_block(getattr(node, field.name), inside)
    elif isinstance(node, (tuple, list)):
        for item in node:
            if inside and isinstance(item, NotExists) and not _var_names(item) & _var_names(tuple(i for i in node if i is not item)):
                yield item
            yield from _tests_alone_in_a_block(item, inside)


@pytest.mark.parametrize("key", sorted(BUILDERS))
def test_msa_f18_no_builder_places_a_test_that_names_no_variable_of_a_block_inside_it(key):
    """dotNetRDF lets a write through where a `FILTER NOT EXISTS` over a ground pattern stands inside the `GRAPH` block it guards
    (TSD-81, probe MSC5-25). Every builder keeps such a test after the block, at the top of the `WHERE` or in a group with the block."""
    assert not list(_tests_alone_in_a_block(goldens.build(key, dict(goldens.CANONICAL_CONTEXT))))


def test_msa_f18_the_walk_finds_a_ground_test_inside_a_block():
    from persistence.ir import Const, GraphBlock, Group, NotExists, Triple
    from persistence.terms import Iri

    c = Const(Iri.encode("urn:x"))
    test = NotExists(Group((GraphBlock(None, (Triple(c, c, c),)),)))
    assert list(_tests_alone_in_a_block(Group((GraphBlock(None, (Triple(c, c, c), test)),)))) == [test]
    assert not list(_tests_alone_in_a_block(Group((GraphBlock(None, (Triple(c, c, c),)), test))))


def test_msa_f18_the_refusal_of_a_ground_test_inside_a_block_names_the_finding_it_protects_against():
    """The rule forbids a legal SPARQL form for one engine's sake, so its error says which engine and which finding (ADR-A123's addendum of 2026-12-05, point 8)."""
    from persistence.ir import Const, Graph, GraphBlock, GraphRole, Group, IrError, NotExists, Operation, Triple
    from persistence.ir_render import check
    from persistence.terms import Iri

    c = Const(Iri.encode("urn:x"))
    meta = Graph(GraphRole.META, c)
    test = NotExists(Group((GraphBlock(meta, (Triple(c, c, c),)),)))
    operation = Operation.build("ground", (), Group((GraphBlock(meta, (Triple(c, c, c), test)),)), insert=(GraphBlock(meta, (Triple(c, c, c),)),))
    with pytest.raises(IrError) as caught:
        check(operation)
    assert caught.value.rule == "GroundTestInsideBlock"
    assert all(word in str(caught.value) for word in ("TSD-81", "dotNetRDF", "legal SPARQL", "after the block"))
