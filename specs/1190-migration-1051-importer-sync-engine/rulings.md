# Issue #1190 -- lex-lead ruling

**Date:** 2026-12-20  
**Branch:** fix/1190-migration-1051

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (all code fixes have open PRs)
- Filed and selected **P3 #1190** — `MIGRATION_GUIDE.md` omits **#1051**
  `HierarchicalImporter` default `sync_engine` integrator contract

## RULING (binding)

1. **Docs-only:** Append a 4.14.0 behaviour-change section at the end of
   `docs/MIGRATION_GUIDE.md`. Do not change runtime code.
2. **Scope:** Explain that omitting `sync_engine` no longer drops translation-row
   Guid remaps (#1046 path); the importer always owns or accepts a
   pair-scoped `SyncEngine` and exposes `importer.sync_engine` for follow-on
   `compare()` / `sync()`. Document passing an explicit engine to share the
   cumulative map across import and sync workflows.
3. **Cross-links:** Point to `examples/hierarchical_import_demo.py`,
   `examples/sync_hierarchical_demo.py`, and offline ratchets
   `tests/operations/test_issue1051_importer_sync_engine_offline.py` and
   `flexicon/sync/tests/test_sync_engine_translation_guid_remap.py`.
4. **Sibling slices:** **#1166** / **#1176** cover #1046 merge reach and #1060
   selective import; this section must not duplicate their import-by-filter
   detail — focus on the **#1051** default-engine decision and attribute.
5. **Verification:** Offline ratchet in `tests/test_issue1190_migration_1051_*`;
   live LCM **N/A**.

## Verification plan

```
python3 -m pytest tests/test_issue1190_migration_1051_importer_sync_engine_offline.py -m "not requires_live_project" -q
```

Evidence: `specs/1190-migration-1051-importer-sync-engine/evidence/offline-1190.md`