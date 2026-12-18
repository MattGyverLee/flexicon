# Issue #1084 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1084 (P2) -- `update_object` CompareTo gate ignores `translation_guid_replacements`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1074-#1082 have open PRs)
- Filed and selected **P2 #1084** (apply-path parity with diff #1012)

## RULING (binding)

1. Add optional `translation_guid_replacements` to `MergeOperations.update_object`.
2. After `CompareTo()`, when `guid_only_keys` is `("TranslationsOC",)` and
   remapping source rows through the map makes them equal-modulo-guid to the
   target rows, skip `copy_properties` (same rule as `DiffEngine._compare_objects`).
3. `SyncEngine.sync` resolves the run map (explicit arg or cumulative engine
   field) once per run and passes it to `update_object`.

**Out of scope:** `guid_only_keys` without a replacement map (#1082); ws_map
CompareTo reconciliation (#1074/#1076); live LCM on cloud agent.

## Verification plan

- Offline: `flexicon/sync/tests/test_merge_ops_update_translation_guid_gate.py`
- Offline: `tests/test_issue1084_update_translation_guid_gate_offline.py`
- Live: **FAIL: unverified** (no FieldWorks on cloud VM)