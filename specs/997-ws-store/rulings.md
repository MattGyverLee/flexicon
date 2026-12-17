# Issue #997 -- lex-lead ruling

**Date:** 2026-12-17  
**Branch:** fix-997-ws-store (PR #1053)

## RULING (binding)

1. **`ExistsInStore` / `_GetWSByTag` / `_GetWSByHandle`** consult the LDML store via `WritingSystemManager.WritingSystems`, with mock-safe fallback to `AllWritingSystems` when the manager exposes no iterable collection.
2. **`GetAll()`** stays active-only; **`GetAllInStore()`** enumerates the full store.
3. **Every** `GetSyncableProperties` override accepts **`include_stored_inactive=False`** (enforced by `test_issue997_syncable_signature_ratchet_offline.py`); bodies route multilingual reads through `_WritingSystemsForSyncExport` / `GetMultiStringDict`, not `WritingSystems.GetAll()` directly.
4. **`sync-stored-writing-systems`** on `flexicon.CAPABILITIES`.

## Verification

- Offline: `python -m pytest -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue997_ws_store_live.py tests/operations/test_issue250_defects123_ws_activation_live.py -m requires_live_project -q`
- Evidence: `specs/997-ws-store/evidence/live-997.md`
