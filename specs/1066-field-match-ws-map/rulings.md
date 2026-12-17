# Issue #1066 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1066 (P2) -- compare-level `ws_map` not applied to `FieldMatchStrategy`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1066** this run)

## RULING (binding)

1. `SyncEngine.compare` accepts optional `ws_map` and forwards it to
   `DiffEngine.compare` (same as #1064).
2. `SyncEngine.sync` passes its `ws_map` into `compare`.
3. When `ws_map` is provided and the resolved strategy is a
   `FieldMatchStrategy` with `ws_map` unset/empty, build a new strategy
   instance carrying the compare-level map. **Do not** mutate strategies
   from `register_strategy` or shared singletons.
4. If the strategy already has a `ws_map`, leave it unchanged (explicit
   strategy map wins).

**Out of scope:** Auto-merging partial maps, non-field strategies, or
hierarchical importer demo docs (#1062).

## Verification plan

- Offline: `tests/test_issue1066_field_match_ws_map_offline.py` (AST)
- Offline: `flexicon/sync/tests/test_issue1066_field_match_ws_map_offline.py`
- Live: N/A for match wiring; cloud agent reports **FAIL: unverified** for LCM.