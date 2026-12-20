# Issue #1198 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1198 (P3) -- MIGRATION_GUIDE omits #1064 SyncEngine compare `ws_map`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1198** (docs; trustworthy author app/cursor automation)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` documenting **#1064**:
   - `SyncEngine.compare` accepts and forwards `ws_map` to `DiffEngine.compare`.
   - `SyncEngine.sync` passes the same `ws_map` into its internal `compare` call
     before create/update/delete (#1064).
2. Include before/after integrator examples: diff-only `compare`, and
   `sync(..., ws_map=...)` agreeing with merge apply paths that already used
   `ws_map` (#941).
3. Cross-link **#1114** (broad migration), **#1170** (#1074 CompareTo), **#1066**
   (FieldMatchStrategy), without duplicating their full text.
4. Add offline unittest ratchet `tests/test_issue1198_migration_1064_ws_map_offline.py`
   scoped to the new section anchor string.

**Out of scope:** Runtime code changes; live LCM (docs-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1198_migration_1064_ws_map_offline.py -q`
- Offline gate: `python3 -m pytest -m "not requires_live_project" -q` (optional smoke;
  ratchet is the deliverable for this slice)
- Live: **N/A** (documentation only)