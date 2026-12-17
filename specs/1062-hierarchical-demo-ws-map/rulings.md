# Issues #929 / #1062 -- lex-lead ruling

**Date:** 2026-12-17  
**Issues:** #929 (P2 remainder), #1062 (P3 demos)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open labeled **P2/P3** bugs without an open PR: **none** on the tracker
- **MattGyverLee comment on #929 (2026-12-14):** hierarchical import still omits
  ``ws_map`` forwarding; demos never mention it — filed **#1062** for the demo gap

## RULING (binding)

1. Add keyword-only ``ws_map`` to ``import_with_dependencies`` and
   ``import_related``; thread through ``_import_objects`` into
   ``MergeOperations.create_object`` and ``copy_properties`` (#929).
2. Document ``ws_map`` in ``examples/hierarchical_import_demo.py`` and
   ``examples/sync_hierarchical_demo.py`` (#1062).
3. Default ``ws_map=None`` preserves match-by-Id behaviour.
4. Close **#929** when merged (open hierarchical scope). Close **#1062** with the
   same PR (demo half).

**Out of scope:** Changing ``ws_map`` resolution inside ``MergeOperations``; live
hierarchical import matrix on cloud agent without LCM.

## Verification plan

- Offline: ``python3 -m pytest tests/operations/test_issue1062_hierarchical_ws_map_offline.py -m \"not requires_live_project\" -q``
- Live: **FAIL: unverified** on cloud (plumbing; see evidence file)