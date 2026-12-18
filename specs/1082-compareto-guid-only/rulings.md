# Issue #1082 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1082 (P2) -- CompareTo `guid_only_keys` ignored on merge/diff gates

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1074-#1080 have open PRs)
- Filed and selected **P2 #1082** (guid-only CompareTo drift; trustworthy author cursor)

## RULING (binding)

1. Add `compareto_has_substantive_differences()` on `Shared.compare_to`.
2. `MergeOperations.update_object`: after CompareTo, skip `copy_properties` when
   only `guid_only_keys` properties differ.
3. `DiffEngine._compare_objects`: return unchanged when only guid-only CompareTo
   drift remains and #1012 remap logic does not apply.

**Out of scope:** Live LCM on cloud agent; ws_map CompareTo reconciliation (#1074/#1076).

## Verification plan

- Offline: `flexicon/sync/tests/test_merge_ops_compareto_guid_only_1082.py`
- Offline: `flexicon/sync/tests/test_diff_compareto_guid_only_1082.py`
- Offline: existing `flexicon/sync/tests/test_diff_translation_guid_remap.py`
- Live: **FAIL: unverified** (no FieldWorks on cloud VM)