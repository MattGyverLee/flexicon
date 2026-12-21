# Issue #1136 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open sync defects each have open PRs)
- Filed and selected **P3 #1136** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for **#1045**
  `FLExProject.StStyles` paragraph-style transfer surface

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Added: paragraph style operations (`StStyles`, #1045, 4.14.0)** to
   `docs/MIGRATION_GUIDE.md` after the last 4.14.0 section on `main`, documenting:
   - `project.StStyles` entry point (`FindByName`, `GetAll(user_created_only=True)`)
   - property sync via `GetSyncableProperties` / `ApplySyncableProperties` (scalar +
     `BasedOnGuid` / `NextGuid`; `Rules` not flattened)
   - `CopyFromStyle` for full in-process copy including `Rules`; `IStStyleFactory` requirement
2. Before / after snippet: raw `StylesOC` enumeration vs `StStyles` transfer path.
3. Offline ratchet: `tests/test_issue1136_migration_1045_ststyles_offline.py`.

**Out of scope:** Live LCM (docs-only); `API_ISSUES` table updates (follow-up hygiene).

## Verification plan

- `python -m pytest tests/test_issue1136_migration_1045_ststyles_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)