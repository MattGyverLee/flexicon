# Issue #1064 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1064 (P2) -- SyncEngine omits `ws_map` on the diff step

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1064** this run)

## RULING (binding)

1. Add optional `ws_map` to `SyncEngine.compare`, forwarding it to
   `DiffEngine.compare` (which already supports it per #949).
2. `SyncEngine.sync` must pass the same `ws_map` into `compare` before
   create/update so diff and apply agree.
3. No behaviour change when `ws_map` is omitted (default `None`).

**Out of scope:** Changing match strategies, merger ws_map plumbing (#941
already covers create/update), or hierarchical importer ws_map (#929).

## Verification plan

- Offline: `tests/sync/test_issue1064_sync_engine_compare_ws_map_offline.py`
  (or under `flexicon/sync/tests/` per repo layout)
- Live: optional smoke if a live suite already exercises ws_map diff; cloud
  agent has no LCM -- report **FAIL: unverified** for live.