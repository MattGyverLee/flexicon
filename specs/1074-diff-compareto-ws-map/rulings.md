# Issue #1074 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1074 (P2) -- CompareTo diff path ignores `ws_map`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1074** this run)

## RULING (binding)

1. After `Operations.CompareTo()` returns differences, drop any property
   whose values are equal under `_same_value(..., ws_map)` when `ws_map` is
   set (multistring dicts).
2. For `TranslationsOC`, compare each row's `Translation` multistring through
   `ws_map`; other row fields stay strict equality.
3. Recompute `is_different` from the filtered difference dict before
   translation-guid remap handling (#1012).
4. Do not change the getter fallback path (#949) or `SyncEngine` plumbing (#1064).

**Out of scope:** Mapping ws inside nested C4 feature structs; live LCM on cloud
agent (`FAIL: unverified`).

## Verification plan

- Offline: `flexicon/sync/tests/test_diff_compareto_ws_map_1074.py`
- Offline: `tests/test_issue1074_diff_compareto_ws_map_offline.py`
- Live: **FAIL: unverified** (compare logic only; no write path change)