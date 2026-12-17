# Issue #997 -- lex-lead ruling

**Date:** 2026-12-17  
**Branch:** fix-997-ws-store (fresh PR superseding #1005)

## RULING (binding)

1. **`ExistsInStore` / `_GetWSByTag` / `_GetWSByHandle`** consult the LDML store via `WritingSystemManager.WritingSystems`, with mock-safe fallback to `AllWritingSystems` when the manager exposes no iterable collection.
2. **`GetAll()`** stays active-only; **`GetAllInStore()`** enumerates the full store.
3. **`GetSyncableProperties(..., include_stored_inactive=False)`** and **`GetMultiStringDict(..., include_stored_inactive=False)`** opt in to export stored-but-inactive multilingual alternatives; default unchanged for apply paths.
4. **`sync-stored-writing-systems`** on `flexicon.CAPABILITIES`.

## Verification

- Offline: `python -m pytest -m "not requires_live_project" -q` (3683 passed).
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue997_ws_store_live.py -m requires_live_project -q` ([PASS], evidence in `specs/997-ws-store/evidence/live-997.md`).