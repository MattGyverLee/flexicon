# Issue #1327 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Filed and selected **new #1327** (app/cursor): `FUNCTION_REFERENCE.md` omits
  `ExampleOperations` Duplicate, Reorder, and sync-engine trio.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Under Phase 6 **ExampleOperations**, document `Duplicate` (HVO insert_after #552,
   deep translations #989), `Reorder`, `GetSyncableProperties`, `ApplySyncableProperties`
   (translation GUID remaps #1012), and `CompareTo` (`guid_only_keys` #995).
2. Offline ratchet:
   `tests/test_issue1327_function_reference_example_dup_sync_offline.py`.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1327_function_reference_example_dup_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A