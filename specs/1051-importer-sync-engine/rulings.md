# Issue #1051 -- lex-lead ruling

**Date:** 2026-12-17  
**Branch:** fix/1051-importer-sync-engine

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#998 has PR #1025)
- Selected **P3 #1051** (only open bug without a PR)

## RULING (binding)

1. **Unconditional feed:** Every import run must update a `SyncEngine.translation_guid_replacements` map, not only when the caller remembered `sync_engine=`.
2. **Default engine:** When `sync_engine` is omitted, construct `SyncEngine(source_project, target_project)` on the importer and expose it as `importer.sync_engine`.
3. **Shared engine:** An explicit `sync_engine` argument still wins (import + sync workflows share one cumulative map).
4. **Demos:** `examples/sync_hierarchical_demo.py` wires a shared `SyncEngine`; `examples/hierarchical_import_demo.py` documents `importer.sync_engine` / optional sharing.

**Out of scope:** Making `HierarchicalImporter` require a mandatory `sync_engine` parameter (breaks call sites); changing merge or diff semantics beyond the existing #1046 path.

## Verification plan

- Offline: `flexicon/sync/tests/test_sync_engine_translation_guid_remap.py`, `tests/operations/test_issue1051_importer_sync_engine_offline.py`
- Live: `tests/operations/test_issue1046_1047_translation_guid_live.py` (`FLEXLIBS_REQUIRE_LIVE=1`) — same finalize path
- Evidence: `specs/1051-importer-sync-engine/evidence/live-1051.md`