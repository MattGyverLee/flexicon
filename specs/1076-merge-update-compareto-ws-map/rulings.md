# Issue #1076 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1076 (P2) -- `MergeOperations.update_object` CompareTo gate ignores `ws_map`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1076** this run; **#1074** has PR **#1075**)

## RULING (binding)

1. Add shared CompareTo/ws_map helpers on
   `flexicon.code.Shared.compare_to` (reusable by #1074 diff path later).
2. In `MergeOperations.update_object`, after `CompareTo()` returns
   differences, call `apply_ws_map_to_compareto_differences` when `ws_map`
   is set and recompute `is_different` before invoking `copy_properties`.
3. No behaviour change when `ws_map` is omitted.

**Out of scope:** Changing `DiffEngine` (#1074 / PR #1075); live LCM on cloud agent.

## Verification plan

- Offline: `flexicon/sync/tests/test_merge_ops_compareto_ws_map_1076.py`
- Offline: `tests/test_issue1076_merge_update_compareto_ws_map_offline.py`
  (AST ratchet)
- Live: **FAIL: unverified** on cloud agent (no FieldWorks)