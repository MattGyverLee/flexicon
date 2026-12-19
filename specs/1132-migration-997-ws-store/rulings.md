# Issue #1132 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync defects each have open PRs)
- Filed and selected **P3 #1132** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for #997
  writing-system store lookups, `GetAllInStore`, and `include_stored_inactive` sync export

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append a **Behaviour change: writing-system store vs active union (#997, 4.14.0)** section to
   `docs/MIGRATION_GUIDE.md` after the existing 4.14.0 merge-error section, documenting:
   - `ExistsInStore` / store-backed tag resolution vs active-only `GetAll()`
   - `GetAllInStore()` for full LDML store enumeration
   - `include_stored_inactive=True` on `GetSyncableProperties` and
     `FLExProject.GetMultiStringDict` for sync export
   - `sync-stored-writing-systems` on `flexicon.CAPABILITIES`
2. Keep examples integrator-focused; do not duplicate the full API_ISSUES narrative.
3. Offline ratchet: `tests/test_issue1132_migration_997_ws_store_offline.py` asserts the section
   anchor, `#997`, `GetAllInStore`, and `include_stored_inactive` under the file tail.

**Out of scope:** Live LCM (docs-only); `ws_map` / translation-guid migration owned by #1114 and
siblings.

## Verification plan

- `python -m pytest tests/test_issue1132_migration_997_ws_store_offline.py -m "not requires_live_project" -q`
- Live: N/A