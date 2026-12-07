# Live baseline: full live suite on unchanged code (#893)

- **Commit:** `c89f6b65` (library code identical to `43ce68eb` on `main`;
  the commits after it add docs and the inventory script only). Run from a
  clean `git archive c89f6b65` export, so later edits in the worktree could
  not leak into the run.
- **Command** (from the export's root, detached with `Start-Process`):

  ```
  $env:FLEXLIBS_REQUIRE_LIVE = "1"
  python -m pytest -m requires_live_project -q -rfEs -p no:randomly -p no:cacheprovider --junitxml=<...>
  ```

- **Started / finished:** 2026-12-07 11:35:32 / 12:08:52 (1952.86 s).
- **`tests/live_status.json`:** `"run_mode": "live"`, 1330 live tests
  recorded.
- **Result line:** `24 failed, 1263 passed, 41 skipped, 4077 deselected,
  2 xfailed, 59 warnings, 5 subtests passed in 1952.86s`
- **junit:** `live-baseline.junit.xml` in this folder (the after-run is diffed
  against it test by test).

The gate for the finished branch is **no new failures** against this list.

## Failing live tests on unchanged code (24)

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
- `tests.operations.test_issue868_infl_featuregetvalues_closed_live.TestIssue868Live::test_feature_get_values_rejects_value_handle_as_feature`
- `tests.operations.test_issue868_infl_featuregetvalues_closed_live.TestIssue868Live::test_feature_get_values_rejects_complex_feature`
- `tests.operations.test_issue870_phon_applyvalues_closed_live::test_issue870_apply_values_branch_rejects_wrong_handle`
- `tests.operations.test_issue872_metathesis_strucchange_sync_live.TestIssue872Live::test_metathesis_strucchange_roundtrip`
- `tests.operations.test_issue874_morph_adjacency_sync_live.TestIssue874Live::test_adhoc_prohib_adjacency_roundtrip`
- `tests.operations.test_issue882_lexentrytype_type_sync_live.TestIssue882LexEntryTypeSyncLive::test_lex_entry_type_name_roundtrip`
- `tests.operations.test_issue886_variant_lexemeform_sync_live.TestIssue886Live::test_variant_ref_lexeme_form_roundtrip`
- `tests.operations.test_issue888_variant_citationform_sync_live.TestIssue888Live::test_variant_ref_citation_form_roundtrip`
- `tests.operations.test_segment_operations.TestSplitSegment::test_SplitSegment_creates_two_segments_at_offset`
- `tests.operations.test_segment_operations.TestSplitSegment::test_SplitSegment_preserves_analyses_on_seg1_portion`

## Offline baseline (14)

`python -m pytest -m "not requires_live_project" -q` on unchanged code
(`c89f6b65`) fails these 14 tests. They are unrelated to collection
membership (an `IFsClosedFeature` cast in the #334 seam, the #878 sync
emitter, and one pre-existing unbracketed method in
`VariantOperations.__ApplyEntryRefReferenceSequence`):

- `tests/operations/test_issue334_guid_parse_formatexception.py::TestPhonFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[not-a-guid]`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestPhonFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[]`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestPhonFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestPhonFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[d7f713e8-1234]`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestPhonFeatureCreateValueFromEntry::test_malformed_catalog_guid_preserves_clr_exception_as_cause`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestPhonFeatureCreateValueFromEntry::test_valid_catalog_guid_reaches_transaction`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestInflectionFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[not-a-guid]`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestInflectionFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[]`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestInflectionFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestInflectionFeatureCreateValueFromEntry::test_malformed_catalog_guid_raises_before_transaction[d7f713e8-1234]`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestInflectionFeatureCreateValueFromEntry::test_malformed_catalog_guid_preserves_clr_exception_as_cause`
- `tests/operations/test_issue334_guid_parse_formatexception.py::TestInflectionFeatureCreateValueFromEntry::test_valid_catalog_guid_reaches_transaction`
- `tests/operations/test_issue878_infltype_gloss_sync_offline.py::test_issue878_get_type_syncable_properties_emits_gloss_fields`
- `tests/write_path_transactions/test_unbracketed_mutations.py::TestUnbracketedMutationRatchet::test_no_new_unbracketed_mutations`
