# Issue #1078 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1078 (P2) -- import create `SyncChange` omits per-object translation Guid remaps

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1074/#1076 have open PRs)
- Filed and selected **P2 #1078** (#1071 sibling; trustworthy author cursor)

## RULING (binding)

1. Add `MergeOperations.details_for_last_translation_guid_replacements()` returning
   the same `SyncChange.details` shape as `SyncEngine.sync` (#1071).
2. `SelectiveImport.import_new_objects` and `import_by_filter`: pass that
   fragment on each successful create `SyncChange`.
3. `HierarchicalImporter`: same on create `SyncChange` records (including lexeme-form
   `copy_properties` path when remaps exist).
4. Refactor `SyncEngine.sync` create/update to call the helper (no behaviour change).

**Out of scope:** Live LCM on cloud agent; cumulative `SyncResult` semantics (#1060).

## Verification plan

- Offline: `flexicon/sync/tests/test_issue1078_import_create_syncchange_guid_offline.py`
- Offline: `tests/test_issue1078_import_create_syncchange_guid_offline.py`
- Live: **FAIL: unverified** (no FieldWorks on cloud VM)