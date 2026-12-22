# Issue #1317 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Filed and selected **P3 #1317** (new): `FUNCTION_REFERENCE.md` omits
  `LexSenseOperations` `Find`, `Duplicate`, and sync-engine trio.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Under Phase 7 **LexSenseOperations**, document `Find`, `Duplicate` (#646
   `insert_after`), `GetSyncableProperties`, `ApplySyncableProperties`, and
   `CompareTo` (#251) with `DoNotPublishInRC` / `fill_gaps` and #325 omission note.
2. Offline ratchet: `tests/test_issue1317_function_reference_lexsense_find_dup_sync_offline.py`.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1317_function_reference_lexsense_find_dup_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A