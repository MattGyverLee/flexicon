# Live final: full live suite on the finished branch (#919)

- **Commit:** `2c4331d1` (`arch/typed-object-resolution`). Run from a
  clean `git archive 2c4331d1` export with the golden backups copied into
  `tests/fixtures/`, so no worktree edit could leak into the run.
- **Command** (from the export's root, detached with `Start-Process`):

  ```
  $env:FLEXLIBS_REQUIRE_LIVE = "1"
  python -m pytest -m requires_live_project -v -rfEs -p no:randomly -p no:cacheprovider --junitxml=<...>
  ```

- **Started / finished:** 2026-12-08 10:59:16 / 11:15:16 (934.60 s).
- **`tests/live_status.json`:** `"run_mode": "live"`.
- **Result line:** `24 failed, 1270 passed, 41 skipped, 3243 deselected,
  2 xfailed, 59 warnings, 5 subtests passed in 934.60s`
- **junit:** `live-final.junit.xml` in this folder, diffed test by test
  against `live-baseline.junit.xml`.

The gate (decision 02): **no new failures** against the 24 that fail on
unchanged code (`live-baseline.md`).

## Counts against the baseline

| Run | Commit | Failed | Errors | Passed | Skipped | xfailed |
|---|---|---|---|---|---|---|
| Baseline | `44dfe498` | 24 | 0 | 1268 | 41 | 2 |
| Final | `2c4331d1` | 24 | 0 | 1270 | 41 | 2 |

The two extra passes are the tests the branch adds (below). Deselected
counts differ because the branch changes the offline suite (new resolution
and contract tests, deleted source-grep ratchets); they are not live tests.

## Test-by-test diff

- **New failures:** none.
- **Baseline failures now passing:** none.
- **Tests only in the baseline:** none.
- **Tests only in the final run (both passed):**
  - `tests.operations.test_object_resolution_live.TestClassNameWalk::test_every_classname_in_sena3_resolves_to_a_castable_interface`
  - `tests.operations.test_object_resolution_live.TestClassNameWalk::test_is_a_rejects_unrelated_and_sibling_classes`

The failing set is identical to the baseline's 24:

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

## Changed outcomes explained

None: no test that ran in both runs changed outcome.

## Overlap during the run (accepted)

A watcher (`isolated-live.ps1`) started the run only after 90 s with no
other pytest, FieldWorks, FlexToolsMCP or pre-commit process, and polled
every 30 s for contenders while it ran. It recorded one overlap:

- **Window:** 11:12:41 to 11:15:17, the last ~2.5 minutes of the run.
- **Processes:** FlexToolsMCP pytest batches, PIDs 47704 / 52424, then
  48972 / 5484, 58668 / 23344 and 47888 / 52244 (venv and conda
  interpreter pairs), plus a FlexToolsMCP `.venv` temp script
  (PID 35532) at 11:15:17.
- **Selection:** `-m "not requires_flex"`, FlexToolsMCP's offline marker.
- **Source:** probably the user's own FlexToolsMCP worktree
  `.claude\worktrees\arch-1b-3-preflight-module`, not the FlexToolsMCP
  agent task, which was paused and started nothing during the window.
- **Timing:** after the #818 and #820 live gates had run and passed (at
  about 64 % of the run, before 11:12).

**Why it is accepted:** contention on the projects can only add failures
(a locked project or a slowed run fails or errors a test); it cannot make a
broken test pass. The diff against the baseline has exactly 0 new
failures, so the overlap cannot have hidden a regression. The isolated
reruns of #818 / #820 were skipped for the same reason: both passed before
the overlap began.

## Runs that did not count

Diagnostic full live runs on `7f61ed10`, `84169f8b`, `2943a0db` and
`a84d12c0` were overlapped by other programs' pytest runs. Their findings
were fixed in `d9020c3c`, `234c9114`, `9ca22c03` and `4e4628e7`; the
`a84d12c0` run's extra errors were all "Target ... in use by another
program" except 626 `test_read_only_donor_is_not_stamped` (a failure in
the test's own reflection helper), and both pass in the final run.