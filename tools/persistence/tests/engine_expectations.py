# SPDX-License-Identifier: MPL-2.0
# NB: This module has been produced using GenAI

"""The tests that are expected to fail on one engine, and the findings that say why (ADR-A157, decision 5).

A test that runs generated SPARQL on every engine we have can fail on one of them because that engine departs from SPARQL 1.1, which the
store-discovery record holds as a finding (``docs/architecture/triple-store-discovery.md``). :data:`TABLE` names each such test for each engine, with the
findings that explain it, and ``conftest.py`` marks the test as a strict expected failure on that engine and no other. A test that starts to pass
there fails the run, so the row is removed, and a test that fails for another reason fails as well, when the row names the exception type.

A row is keyed by the engine and by the test's id without the engine, as :func:`key_of` writes it, such as ``test_builders.py::test_x[guards]``. A test
that never opts in with ``engines.each_engine`` has no engine in its id, and runs on ``engines.CURRENT``, the first engine of ``PERSISTENCE_ENGINES``.
Use :func:`apply` from ``pytest_collection_modifyitems`` and nothing else. The README of this suite says how to add and remove a row. To assert an engine's own
correct result, as opposed to a failure, a test uses ``_pick`` and ``engines.CURRENT`` and no row.

:func:`apply` refuses the table, with a ``pytest.UsageError`` at collection, when a row names no finding, names a finding that is not a heading of the
record, names an engine we do not have, or names a test that no longer exists. The last check reads every engine's rows against the tests collected,
whichever engine runs, so a stale row is found in every run of the suite.
"""

from __future__ import annotations

import builtins
import importlib
import re
import sys
from pathlib import Path
from typing import NamedTuple

import pytest

import engines


class Expected(NamedTuple):
    """One row. ``findings`` are the ``TSD-nn`` identifiers of the findings that explain the failure, at least one. ``raises`` names the exception type
    the failure raises, as ``AssertionError`` or a dotted ``module.Name``, and is left out where the type is not worth stating."""

    findings: tuple[str, ...]
    raises: str | None = None


TABLE: dict[str, dict[str, Expected]] = {
    "dotnetrdf": {
        'test_builders.py::test_h2_2_t13_the_bootstrap_dataset_guard_variant_needs_a_matching_dataset_epoch[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_composite_lifecycle.py::test_ho7_t6_a_stale_sequence_changes_nothing[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_composite_lifecycle.py::test_ho7_t6_a_stale_sequence_changes_nothing[no-guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_composite_sweep.py::test_ho1_t6_a_stale_sequence_changes_nothing[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_composite_sweep.py::test_ho1_t6_a_stale_sequence_changes_nothing[no-guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_contract_emission.py::test_h2_7_t20_a_stale_old_value_writes_nothing[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[guards-named-graph-dataset-guard]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[guards-named-graph-no-receipt-dataset-guard]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[guards-named-graph-no-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[guards-named-graph-patch-log-dataset-guard]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[guards-named-graph-patch-log]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[no-guards-named-graph-dataset-guard]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[no-guards-named-graph-no-receipt-dataset-guard]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[no-guards-named-graph-no-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[no-guards-named-graph-patch-log-dataset-guard]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[no-guards-named-graph-patch-log]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t8_the_delta_replace_leaves_what_the_whole_state_replace_leaves_under_each_receipt_model_and_guard[no-guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t9_a_lost_race_writes_nothing_in_any_graph[guards-composite]': Expected(('TSD-81',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t9_a_lost_race_writes_nothing_in_any_graph[guards-named-graph]': Expected(('TSD-81',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t9_a_lost_race_writes_nothing_in_any_graph[no-guards-composite]': Expected(('TSD-81',), 'AssertionError'),
        'test_delta_replace.py::test_dr1_t9_a_lost_race_writes_nothing_in_any_graph[no-guards-named-graph]': Expected(('TSD-81',), 'AssertionError'),
        'test_graph_naming.py::test_ho8_t1_two_roots_with_one_local_name_name_two_graphs': Expected(('TSD-82',), 'AssertionError'),
        'test_graph_naming.py::test_ho8_t2_text_after_the_id_is_kept': Expected(('TSD-82',), 'AssertionError'),
        'test_graph_naming.py::test_ho8_t2b_a_root_with_reserved_characters_is_encoded_and_a_family_with_no_template_gets_a_token': Expected(('TSD-82',), 'AssertionError'),
        'test_key_claims_and_audits.py::test_h2_5_t20_another_owner_cannot_retire_a_claim[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_key_claims_and_audits.py::test_h2_5_t36_the_gap_scan_reports_a_target_whose_receipts_do_not_number_s_minus_l_plus_one[a gap above the low-water mark-----]': Expected(('TSD-88',), 'AssertionError'),
        'test_key_claims_and_audits.py::test_h2_5_t36_the_gap_scan_reports_a_target_whose_receipts_do_not_number_s_minus_l_plus_one[a missing receipt-----]': Expected(('TSD-88',), 'AssertionError'),
        'test_key_claims_and_audits.py::test_h2_5_t36_the_gap_scan_reports_a_target_whose_receipts_do_not_number_s_minus_l_plus_one[no receipt at all-----]': Expected(('TSD-83',), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t1_a_bulk_load_creates_the_new_aggregate_and_replaces_the_existing_one_in_one_request[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t1_a_bulk_load_creates_the_new_aggregate_and_replaces_the_existing_one_in_one_request[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t2_an_aggregate_whose_row_moved_is_left_as_it_was_and_the_others_load[guards]': Expected(('TSD-81', 'TSD-82'), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t2_an_aggregate_whose_row_moved_is_left_as_it_was_and_the_others_load[no-guards]': Expected(('TSD-81', 'TSD-82'), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t3_a_recorded_state_digest_matches_the_state_and_an_edit_outside_the_operations_is_found[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t3_a_recorded_state_digest_matches_the_state_and_an_edit_outside_the_operations_is_found[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t4_a_digest_after_a_stale_write_records_nothing[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_load_whole_and_state_digest.py::test_dr2_t4_a_digest_after_a_stale_write_records_nothing[no-guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_membership.py::test_h2_6f_t10_a_version_with_no_checkpoint_before_it_has_no_members_and_a_missing_parameter_returns_nothing_where_the_guard_is_on[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_membership.py::test_h2_6f_t4_a_stale_seq_or_a_retried_transaction_writes_nothing_and_no_delta[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_membership.py::test_h2_6f_t4_a_stale_seq_or_a_retried_transaction_writes_nothing_and_no_delta[no-guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_membership.py::test_h2_6f_t7_a_member_dropped_and_added_again_is_a_member_and_one_added_and_dropped_is_not[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t10_a_replace_at_the_wrong_seq_writes_nothing[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t10_a_replace_at_the_wrong_seq_writes_nothing[no-guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t13_a_replace_of_one_root_leaves_another_roots_graph_alone[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t13_a_replace_of_one_root_leaves_another_roots_graph_alone[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t16_a_replace_with_no_root_writes_nothing_where_without_the_guard_it_writes_every_aggregate_at_that_seq': Expected(('TSD-89',), 'lattice_testing_dotnetrdf.DotNetRdfError'),
        'test_named_graph_builders.py::test_h2_3_t20_a_tombstone_with_a_required_parameter_missing_writes_nothing[root]': Expected(('TSD-89',), 'lattice_testing_dotnetrdf.DotNetRdfError'),
        'test_named_graph_builders.py::test_h2_3_t21_with_the_right_g_a_replace_gives_the_same_result_as_the_query_naming_the_graph[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t21_with_the_right_g_a_replace_gives_the_same_result_as_the_query_naming_the_graph[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t22_with_the_right_g_each_naming_operation_equals_its_default_form[create-if-absent-named-graph-args0]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t22_with_the_right_g_each_naming_operation_equals_its_default_form[tombstone-delete-named-graph-args1]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t22_with_the_right_g_each_naming_operation_equals_its_default_form[unconditional-write-args2]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t25_a_caller_that_substitutes_text_gets_a_constant_graph_and_the_same_result[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t25_a_caller_that_substitutes_text_gets_a_constant_graph_and_the_same_result[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t3_a_create_writes_the_payload_into_the_roots_own_graph_and_a_version_row_at_seq_1[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t3_a_create_writes_the_payload_into_the_roots_own_graph_and_a_version_row_at_seq_1[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t6_a_create_under_the_dataset_guard_needs_the_matching_dataset_epoch[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t6_a_create_under_the_dataset_guard_needs_the_matching_dataset_epoch[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t7_an_unconditional_write_writes_into_the_roots_graph_and_nowhere_else[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t7_an_unconditional_write_writes_into_the_roots_graph_and_nowhere_else[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t8_a_literal_root_builds_a_graph_name_only_without_the_guard_and_a_missing_root_never_names_a_graph': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t9_a_replace_leaves_exactly_the_payload_and_moves_the_row[guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_named_graph_builders.py::test_h2_3_t9_a_replace_leaves_exactly_the_payload_and_moves_the_row[no-guards]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t10_the_chain_of_receipts_lets_the_log_rebuild_the_aggregate_from_its_deltas[guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t10_the_chain_of_receipts_lets_the_log_rebuild_the_aggregate_from_its_deltas[no-guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[guards-dataset-guard-named-graph-create]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[guards-dataset-guard-named-graph-replace]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[guards-dataset-guard-named-graph-tombstone]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[guards-row-guard-named-graph-create]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[guards-row-guard-named-graph-replace]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[guards-row-guard-named-graph-tombstone]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[no-guards-dataset-guard-named-graph-create]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[no-guards-dataset-guard-named-graph-replace]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[no-guards-dataset-guard-named-graph-tombstone]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[no-guards-row-guard-named-graph-create]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[no-guards-row-guard-named-graph-replace]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t11_a_write_under_no_receipt_writes_no_receipt_no_log_bucket_and_no_head_but_keeps_the_claim[no-guards-row-guard-named-graph-tombstone]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t12_a_retry_and_a_lost_race_under_no_receipt_write_nothing[guards-composite-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t12_a_retry_and_a_lost_race_under_no_receipt_write_nothing[guards-composite-tombstone]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t12_a_retry_and_a_lost_race_under_no_receipt_write_nothing[guards-named-graph-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t12_a_retry_and_a_lost_race_under_no_receipt_write_nothing[no-guards-composite-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t12_a_retry_and_a_lost_race_under_no_receipt_write_nothing[no-guards-named-graph-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t1_a_replace_writes_exactly_the_callers_delta_into_the_two_graphs_the_receipt_names[guards-dataset-guard-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t1_a_replace_writes_exactly_the_callers_delta_into_the_two_graphs_the_receipt_names[guards-row-guard-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t1_a_replace_writes_exactly_the_callers_delta_into_the_two_graphs_the_receipt_names[no-guards-dataset-guard-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t1_a_replace_writes_exactly_the_callers_delta_into_the_two_graphs_the_receipt_names[no-guards-row-guard-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t3_a_tombstones_del_graph_holds_the_old_aggregate_copied_from_its_sweep_and_nothing_else[guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t3_a_tombstones_del_graph_holds_the_old_aggregate_copied_from_its_sweep_and_nothing_else[no-guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t4_a_creates_add_graph_holds_its_payload_and_the_receipt_names_it[guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t4_a_creates_add_graph_holds_its_payload_and_the_receipt_names_it[no-guards-named-graph]': Expected(('TSD-82',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[guards-composite-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[guards-composite-tombstone]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[guards-named-graph-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[guards-named-graph-tombstone]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[no-guards-composite-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[no-guards-composite-tombstone]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[no-guards-named-graph-replace]': Expected(('TSD-81',), 'AssertionError'),
        'test_patch_log.py::test_h2_6d_t6_a_write_that_loses_the_race_writes_nothing_and_neither_does_its_delta[no-guards-named-graph-tombstone]': Expected(('TSD-81',), 'AssertionError'),
        'test_payload_check.py::test_h2_8b_t5_the_generated_query_and_the_library_walk_return_the_same_subjects_on_random_payloads[composite]': Expected(('TSD-81', 'TSD-90'), 'AssertionError'),
        'test_payload_check.py::test_h2_8b_t5_the_generated_query_and_the_library_walk_return_the_same_subjects_on_random_payloads[named-graph-values-only]': Expected(('TSD-81',), 'AssertionError'),
        'test_payload_check.py::test_h2_8b_t5_the_generated_query_and_the_library_walk_return_the_same_subjects_on_random_payloads[named-graph]': Expected(('TSD-81',), 'AssertionError'),
        'test_payload_check.py::test_h2_8b_t6_a_payload_with_a_subject_outside_the_aggregate_is_returned_and_a_literal_that_looks_like_a_query_is_a_literal': Expected(('TSD-81',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[guards-dataset-guard-named-graph-no-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[guards-dataset-guard-named-graph-patch-log]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[guards-dataset-guard-named-graph-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[guards-row-guard-named-graph-no-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[guards-row-guard-named-graph-patch-log]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[guards-row-guard-named-graph-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[no-guards-dataset-guard-named-graph-no-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[no-guards-dataset-guard-named-graph-patch-log]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[no-guards-dataset-guard-named-graph-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[no-guards-row-guard-named-graph-no-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[no-guards-row-guard-named-graph-patch-log]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t4_the_rows_replace_leaves_what_the_template_replace_leaves_under_each_receipt_model[no-guards-row-guard-named-graph-receipt]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t5_a_lost_race_and_a_retry_write_nothing[guards-composite]': Expected(('TSD-81',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t5_a_lost_race_and_a_retry_write_nothing[guards-named-graph]': Expected(('TSD-81',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t5_a_lost_race_and_a_retry_write_nothing[no-guards-composite]': Expected(('TSD-81',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t5_a_lost_race_and_a_retry_write_nothing[no-guards-named-graph]': Expected(('TSD-81',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[guards-composite-E3]': Expected(('TSD-91',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[guards-named-graph-E1]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[guards-named-graph-E2]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[guards-named-graph-E3]': Expected(('TSD-91',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[no-guards-composite-E3]': Expected(('TSD-91',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[no-guards-named-graph-E1]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[no-guards-named-graph-E2]': Expected(('TSD-82',), 'AssertionError'),
        'test_rows_replace.py::test_h2_12_t6_the_four_empty_cases_leave_what_the_template_form_leaves[no-guards-named-graph-E3]': Expected(('TSD-91',), 'AssertionError'),
        'test_tsd_34_builders.py::test_h2_6g_t2_a_write_to_a_tombstoned_row_changes_nothing_on_any_of_sixteen_hash_seeds_and_on_oxigraph_and_a_live_row_is_written': Expected(('TSD-81',), 'AssertionError'),
        'test_write_disciplines.py::test_h2_6c_t6_a_stale_seq_writes_nothing[guards]': Expected(('TSD-81',), 'AssertionError'),
        'test_write_disciplines.py::test_h2_6c_t6_a_stale_seq_writes_nothing[no-guards]': Expected(('TSD-81',), 'AssertionError'),
    },
}
"""Rows by engine name, then by :func:`key_of`."""

_HEADING = re.compile(r"^### (TSD-\d+)\.", re.MULTILINE)


def discovery_record() -> Path:
    """The store-discovery record, found through the repository catalogue's reader (STD-273). ``tools/`` is put on the path to import the reader."""
    tools = Path(__file__).resolve().parents[2]
    if str(tools) not in sys.path:
        sys.path.insert(0, str(tools))
    import lattice_repo_catalogue

    catalogue = lattice_repo_catalogue.load(lattice_repo_catalogue.root_above(Path(__file__)))
    return catalogue.root / catalogue.area("architecture") / "triple-store-discovery.md"


def known_findings(record: Path | None = None) -> set[str]:
    """The identifiers that head a finding of the record."""
    return set(_HEADING.findall((record or discovery_record()).read_text(encoding="utf-8")))


def problems_in(table: dict[str, dict[str, Expected]], known: set[str]) -> list[str]:
    """What is wrong with ``table`` before any test is looked at."""
    found = []
    for engine, rows in table.items():
        if engine not in engines.REGISTRY:
            found.append(f"{engine!r} is not an engine we have, {sorted(engines.REGISTRY)}")
        for key, row in rows.items():
            if not row.findings:
                found.append(f"{engine} {key} names no finding. Every row says why with a TSD-nn that heads a finding of the record")
            for finding in row.findings:
                if finding not in known:
                    found.append(f"{engine} {key} names {finding}, which is not a heading of triple-store-discovery.md")
    return found


def engine_of(item) -> str:
    """The engine ``item`` runs on. A test with an ``engine`` parameter runs on it. One without runs on ``engines.CURRENT``, or on rdflib where it is pinned
    there by the ``rdflib`` mark (``engines.rdflib_only``)."""
    callspec = getattr(item, "callspec", None)
    if callspec is not None and "engine" in callspec.params:
        return callspec.params["engine"]
    return "rdflib" if item.get_closest_marker("rdflib") is not None else engines.CURRENT


def key_of(item) -> str:
    """The key of ``item`` in a table, its file and name with the ids of its parameters, the engine left out of them."""
    callspec = getattr(item, "callspec", None)
    if callspec is None:
        return f"{item.path.name}::{item.name}"
    ids = list(getattr(callspec, "_idlist", None) or callspec.id.split("-"))
    if "engine" in callspec.params and callspec.params["engine"] in ids:
        ids.remove(callspec.params["engine"])
    name = getattr(item, "originalname", None) or item.name.split("[")[0]
    return f"{item.path.name}::{name}" + (f"[{'-'.join(ids)}]" if ids else "")


def _resolve(name: str) -> type[BaseException]:
    """An exception type by name, a built-in one or ``module.Name``."""
    if hasattr(builtins, name):
        return getattr(builtins, name)
    module, _, attribute = name.rpartition(".")
    return getattr(importlib.import_module(module), attribute)


def apply(items, table: dict[str, dict[str, Expected]] | None = None, known: set[str] | None = None, tests: Path | None = None) -> None:
    """Mark each item that a row of its engine names as a strict expected failure, and refuse a table that has rotted.

    Call it first among the ``pytest_collection_modifyitems`` hooks, so ``items`` is every test collected before ``-k`` and ``-m`` leave some out.
    A row whose file was not collected is left alone when the file exists, since a run of one file collects no other.
    """
    table = TABLE if table is None else table
    tests = tests or Path(__file__).resolve().parent
    known = known_findings() if known is None else known
    found = problems_in(table, known)
    keys = {key_of(item) for item in items}
    collected = {key.split("::")[0] for key in keys}
    for engine, rows in table.items():
        for key in rows:
            module = key.split("::")[0]
            if module in collected and key not in keys:
                found.append(f"{engine} {key} matches no test collected. Remove the row, or correct its id if the test was renamed or its parameters changed")
            elif module not in collected and not (tests / module).is_file():
                found.append(f"{engine} {key} names {module}, which is not a file of the suite")
    if found:
        raise pytest.UsageError("engine_expectations.py is out of step with the suite:\n  " + "\n  ".join(found))
    for item in items:
        row = table.get(engine_of(item), {}).get(key_of(item))
        if row is not None:
            options = {"raises": _resolve(row.raises)} if row.raises else {}
            item.add_marker(pytest.mark.xfail(strict=True, reason=", ".join(row.findings), **options))
