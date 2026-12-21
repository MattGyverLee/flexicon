# Issue #1168 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`  
**Issue:** #1168 (P3) -- document 4.14.0 #1078 create `SyncChange.details` translation Guid remaps

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync fixes have open migration PRs)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1168** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for **#1078**: create
   `SyncChange` records from `SyncEngine.sync`, `SelectiveImport`, and
   `HierarchicalImporter` may include
   `details={"translation_guid_replacements": {payload_guid: assigned_guid, ...}}`
   when `details_for_last_translation_guid_replacements()` captured remaps for
   that create (#1071 parity).
2. Document the integrator contract: when auditing imports, inspect
   `change.details` on `operation=="create"` rows, not only cumulative
   `SyncResult.translation_guid_replacements` / `sync_engine` maps (#1046,
   #1060).
3. Cross-reference sibling **#1114** (broad ws_map / engine migration) and
   **#1166** / **#1046** (cumulative engine hand-off); cite offline ratchets
   `tests/test_issue1078_import_create_syncchange_guid_offline.py` and
   `flexicon/sync/tests/test_issue1078_import_create_syncchange_guid_offline.py`.
4. Offline ratchet: `tests/test_issue1168_migration_1078_syncchange_details_offline.py` pins required fragments.

**Out of scope:** Live LCM (docs-only); CHANGELOG prose (#1092 family).

## Verification plan

- `python -m pytest tests/test_issue1168_migration_1078_syncchange_details_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)