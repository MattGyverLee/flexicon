# Issue #1196 -- lex-lead ruling

**Date:** 2026-12-20  
**HEAD:** `main` @ 41721433  
**Issue:** #1196 (P3) -- MIGRATION_GUIDE omits #1071 per-create translation Guid remap bucket

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086/#1096/#1098 have open fix PRs)
- Open **P3** bugs without an open PR: **none** trusted in the 1090–1194 migration queue (each has open PR N+1)
- Filed and selected **P3 #1196** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy (#984 upstream-watch ignored).

## RULING (binding)

1. Append a **Behaviour change** section to `docs/MIGRATION_GUIDE.md` for **#1071**:
   - `begin_per_object_translation_guid_capture` before each `create_object`
     `copy_properties` pass (#1047 stale ops discard).
   - Per-create `SyncChange.details["translation_guid_replacements"]` vs cumulative
     `SyncResult.translation_guid_replacements` (#1012 / #1082).
2. Migration examples: walk `result.changes`; warn on `GetLast…` / thread-local
   (#1019, #1050). Cross-reference **#1078** / **#1114** / **#1168** without
   duplicating their full sections.
3. Offline ratchet: `tests/test_issue1196_migration_1071_create_remap_offline.py`.
4. Evidence: `specs/1196-migration-1071-create-remap/evidence/offline-1196.md`.

**Out of scope:** Live LCM (docs-only); code changes to merge engine.

## Verification plan

- `python3 -m unittest tests.test_issue1196_migration_1071_create_remap_offline -v`
- Live: N/A (docs-only)