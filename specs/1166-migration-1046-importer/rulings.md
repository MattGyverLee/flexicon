# Issue #1166 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`  
**Issue:** #1166 (P3) -- document 4.14.0 #1046 importer translation Guid remap reach

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync homograph issues have open PRs)
- Open **P3** bugs without an open PR: **none** trusted until this run (#984 upstream-watch ignored)
- Filed and selected **P3 #1166** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for **#1046**: public import paths (`HierarchicalImporter`, `SelectiveImport`) copy merger translation-row Guid remaps onto `SyncResult.translation_guid_replacements` and update the paired `SyncEngine.translation_guid_replacements` map (#1051/#1060 parity).
2. Document the integrator contract: use `import_with_dependencies` / `import_new_objects` with `sync_engine=` shared across import and later `compare()`; do **not** call private `_finalize_translation_guid_replacements`.
3. Cross-reference sibling **#1114** (ws_map / broader remap migration) and **#1164** / **#1047** (stale ops discard on manual merge); cite live test `tests/operations/test_issue1046_1047_translation_guid_live.py` and offline #1052 ratchet.
4. Offline ratchet: `tests/test_issue1166_migration_1046_importer_remap_offline.py` pins required fragments.

**Out of scope:** Live LCM (docs-only); CHANGELOG prose (#1092 / #1106 family).

## Verification plan

- `python -m pytest tests/test_issue1166_migration_1046_importer_remap_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)