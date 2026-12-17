# Issue #929 -- lex-lead ruling (HierarchicalImporter ws_map)

**Date:** 2026-12-17  
**Issue:** #929 (P2) -- writing-system map on sync paths

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** labeled bugs without an open PR: **none** (every labeled bug has a PR)
- **#929** remainder (MattGyverLee comment 2026-12-14): items 1--2 done in #964/#969;
  **HierarchicalImporter** still does not accept or forward ``ws_map``

## RULING (binding)

1. Add optional keyword-only ``ws_map`` to ``import_with_dependencies`` and
   ``import_related`` (same semantics as ``SyncEngine.sync`` / ``SelectiveImport``).
2. Thread ``ws_map`` through ``_import_objects`` into ``MergeOperations.create_object``
   and ``copy_properties`` (lexeme-form path included).
3. Default ``ws_map=None`` preserves match-by-Id behaviour; no API flag for
   behaviour that should be unconditional.
4. Close **#929** when merged (the issue's open scope is exhausted).

**Out of scope:** Changing ``ws_map`` resolution rules in ``MergeOperations``; live
hierarchical import matrix on cloud agent without LCM.

## Verification plan

- Offline: ``flexicon/sync/tests/test_issue929_hierarchical_importer_ws_map_offline.py``
- Live: N/A (plumbing only; same write path as #941 offline coverage)
- Evidence: ``specs/929-hierarchical-importer-ws-map/evidence/live-929.md`` (blocker note)