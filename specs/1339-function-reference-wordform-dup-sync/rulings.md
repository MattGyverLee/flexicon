# Issue #1339 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Filed and selected **new #1339** (app/cursor): `FUNCTION_REFERENCE.md` omits
  `WordformOperations` Duplicate and sync-engine trio.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Under Phase 1 **WordformOperations**, document `Duplicate` (`deep` analysis copy,
   ignored `insert_after`), `GetSyncableProperties`, `ApplySyncableProperties` (base loop),
   and `CompareTo`.
2. Offline ratchet:
   `tests/test_issue1339_function_reference_wordform_dup_sync_offline.py`.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1339_function_reference_wordform_dup_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A