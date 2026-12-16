# Issue #997 -- lex-lead ruling

**Date:** 2026-12-16  
**HEAD:** fix/997-ws-store from origin/main

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **#997** (#988/#990 merged via PR #999)
- Selected **P1 #997**: store-wide writing-system lookup and sync read surfaces.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. **`ExistsInStore` / `_GetWSByTag` / `_GetWSByHandle`** must consult the LDML store via `WritingSystemManager.WritingSystems`, not `ServiceLocator.WritingSystems.AllWritingSystems` (active union only on live LCM).
2. **`GetAll()`** stays active-only; add **`GetAllInStore()`** for the full store enumeration.
3. **`FLExProject.GetMultiStringDict(..., include_stored_inactive=False)`** — opt-in reads store WS for sync export; default unchanged so `ApplySyncableProperties` write targets stay active-only.
4. Advertise behaviour with **`sync-stored-writing-systems`** on `flexicon.CAPABILITIES`.
5. Offline tests with deliberately split active vs store mocks; live proof on `target_sandbox` when FieldWorks present.

**Out of scope:** Changing `GetAll()` semantics; auto-widening apply paths; GramTrans consumer changes.

## Verification plan

- Offline: `python3 -m pytest tests/operations/test_issue997_ws_store_offline.py tests/operations/test_issue250_defects123_ws_activation.py tests/write_path_transactions/test_capabilities.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue997_ws_store_live.py -m requires_live_project -q`