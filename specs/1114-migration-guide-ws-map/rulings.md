# Issue #1114 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync defects each have open PRs)
- Filed and selected **P3 #1114** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 sync/import
  migration for ``ws_map``, shared ``sync_engine``, and ``translation_guid_replacements``

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Append a **New: cross-project writing-system map and translation Guid remaps (4.14.0)**
   section at the end of `docs/MIGRATION_GUIDE.md` covering:
   - optional ``ws_map`` on ``SyncEngine.compare`` / ``sync``, ``SelectiveImport``,
     ``HierarchicalImporter``, and ``MergeOperations`` paths;
   - ``sync_engine=`` / ``importer.sync_engine`` for cumulative
     ``translation_guid_replacements`` across import then compare;
   - ``translation_guid_replacements`` on ``SyncEngine.compare`` / ``sync``.
2. Offline ratchet: `tests/test_issue1114_migration_guide_ws_map_offline.py` requires
   the section anchor and key API names.

**Out of scope:** `CHANGELOG.md` (separate cron slices); live LCM (docs-only).

## Verification plan

- `python3 -m unittest tests.test_issue1114_migration_guide_ws_map_offline -v`
- Live: N/A