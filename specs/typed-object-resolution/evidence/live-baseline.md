# Live baseline: full live suite on unchanged code (#907)

- **Commit:** `44dfe498` (`main`, merge of PR #906). Run from a clean
  `git archive 44dfe498` export with the golden backups copied into
  `tests/fixtures/`, so no worktree edit could leak into the run.
- **Command** (from the export's root, detached with `Start-Process`):

  ```
  $env:FLEXLIBS_REQUIRE_LIVE = "1"
  python -m pytest -m requires_live_project -v -rfEs -p no:randomly -p no:cacheprovider --junitxml=<...>
  ```

- **Started / finished:** 2026-12-07 22:46:46 / 23:07:16 (1213.00 s).
- **`tests/live_status.json`:** `"run_mode": "live"`.
- **Result line:** `24 failed, 1268 passed, 41 skipped, 3920 deselected,
  2 xfailed, 59 warnings, 5 subtests passed in 1213.00s`
- **junit:** `live-baseline.junit.xml` in this folder (the final run is
  diffed against it test by test).

The gate for the finished branch is **no new failures** against this list.

## Failing live tests on unchanged code (24)

The same 24 that failed in decision 01's baseline
(`specs/collection-membership/evidence/live-baseline.md`):

- `tests.operations.test_issue664_check_duplicate_hvo_live.TestIssue664CheckDuplicateHvoLive::test_duplicate_insert_after_raw_object_view`
- `tests.operations.test_issue676_check_delete_hvo_live::test_issue676_delete_check_type_removes_by_hvo`
- `tests.operations.test_issue833_check_getlist_live::test_issue833_get_check_list_matches_created_checks`
- `tests.operations.test_issue844_phonfeature_deletevalue_except_live::test_issue844_delete_value_raises_when_not_in_valuesoc`
- `tests.operations.test_issue846_featurestructure_delete_hvo_live::test_issue846_feature_structure_delete_by_hvo`
- `tests.operations.test_issue850_infl_createvalue_except_live.TestIssue850Live::test_create_value_rejects_complex_feature`
- `tests.operations.test_issue852_phon_createvalue_closed_live.TestIssue852Live::test_create_value_rejects_value_handle_as_feature`
- `tests.operations.test_issue854_phon_applysync_closed_live::test_issue854_apply_sync_rejects_non_closed_feature_handle`
- `tests.operations.test_issue856_phon_createvaluefromentry_closed_live::test_issue856_create_value_from_entry_rejects_non_closed_parent`
- `tests.operations.test_issue858_infl_createvaluefromentry_closed_live::test_issue858_create_value_from_entry_rejects_non_closed_parent`
- `tests.operations.test_issue860_phon_getsync_closed_live::test_issue860_get_sync_rejects_non_closed_feature_handle`
- `tests.operations.test_issue862_infl_handle_children_closed_live::test_issue862_handle_entry_children_rejects_non_closed_parent`
- `tests.operations.test_issue864_phon_handle_children_closed_live::test_issue864_handle_entry_children_rejects_non_closed_parent`
- `tests.operations.test_issue866_phon_getvalues_closed_live.TestIssue866Live::test_get_values_rejects_value_handle_as_feature`
- `tests.operations.test_issue868_infl_featuregetvalues_closed_live.TestIssue868Live::test_feature_get_values_rejects_complex_feature`
- `tests.operations.test_issue868_infl_featuregetvalues_closed_live.TestIssue868Live::test_feature_get_values_rejects_value_handle_as_feature`
- `tests.operations.test_issue870_phon_applyvalues_closed_live::test_issue870_apply_values_branch_rejects_wrong_handle`
- `tests.operations.test_issue872_metathesis_strucchange_sync_live.TestIssue872Live::test_metathesis_strucchange_roundtrip`
- `tests.operations.test_issue874_morph_adjacency_sync_live.TestIssue874Live::test_adhoc_prohib_adjacency_roundtrip`
- `tests.operations.test_issue882_lexentrytype_type_sync_live.TestIssue882LexEntryTypeSyncLive::test_lex_entry_type_name_roundtrip`
- `tests.operations.test_issue886_variant_lexemeform_sync_live.TestIssue886Live::test_variant_ref_lexeme_form_roundtrip`
- `tests.operations.test_issue888_variant_citationform_sync_live.TestIssue888Live::test_variant_ref_citation_form_roundtrip`
- `tests.operations.test_segment_operations.TestSplitSegment::test_SplitSegment_creates_two_segments_at_offset`
- `tests.operations.test_segment_operations.TestSplitSegment::test_SplitSegment_preserves_analyses_on_seg1_portion`

## Runs that did not count

- First attempt (16:58, `-q`): reached 91 % and then stopped writing output
  at 21:41. The machine restarted at 22:27 (unplanned restart, System event
  1074), which killed it with no junit. It was rerun with `-v`, so that a
  future hang names its test. The rerun above did not hang.
