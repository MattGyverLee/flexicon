# Issue #1071 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1071 (P2) -- sync create `SyncChange` omits translation Guid remaps

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1071** this run)

## RULING (binding)

1. Before `copy_properties` inside `MergeOperations.create_object`, reset
   `_last_update_translation_guid_replacements` and discard lingering
   `ExampleOperations` per-apply remap state (same prelude as
   `update_object`).
2. After a successful `create_object` in `SyncEngine.sync`, attach
   `GetLastUpdateTranslationGuidReplacements()` to the create
   `SyncChange.details` when non-empty (symmetry with the update branch).
3. Do not change cumulative `SyncResult.translation_guid_replacements`
   semantics (#1012).

**Out of scope:** SelectiveImport result surfacing (#1060); hierarchical
importer; live LCM on cloud agent.

## Verification plan

- Offline: `flexicon/sync/tests/test_sync_engine_translation_guid_remap.py`
- Offline: `tests/test_issue1071_sync_create_translation_guid_offline.py`
  (AST ratchet)
- Live: **FAIL: unverified** on cloud agent (no FieldWorks)