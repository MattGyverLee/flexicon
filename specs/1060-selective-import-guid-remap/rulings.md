# Issue #1060 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** fix/1060-selective-import-guid from origin/main

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#998 has PR #1025; #929 has PR #1059)
- Filed and selected **P2 #1060**: `SelectiveImport` never surfaced
  `MergeOperations` translation Guid remaps (#1046 sibling). Untrusted issues
  (for example #984 from github-actions) ignored per automation policy.

## RULING (binding)

**Problem:** `import_new_objects` / `import_by_filter` call `create_object`, which
can record translation-row Guid replacements (#1012). Unlike `SyncEngine.sync`
and `HierarchicalImporter`, selective import dropped the merger map, so
`SyncResult.translation_guid_replacements` stayed empty and a later `compare()`
saw unexplained translation Guid drift.

**Fix:**

1. Optional `sync_engine` on `SelectiveImport.__init__`; create a dedicated
   `SyncEngine` for the pair when omitted (#1051 parity).
2. `_finalize_translation_guid_replacements`: copy merger map to `SyncResult`
   and merge into `sync_engine.translation_guid_replacements`.
3. Invoke finalize at the end of both public import methods (including error
   paths that still return a result).

**Out of scope:** Live LCM example import on cloud VM; hierarchical `ws_map` (#929).

**Verification:**

- Offline: `python -m pytest tests/operations/test_issue1060_selective_import_guid_offline.py -m "not requires_live_project" -q`
- Live: **FAIL: unverified** on cloud (no FLEx); evidence records blocker.