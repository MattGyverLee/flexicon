# Issue #1239 -- lex-lead ruling

**Date:** 2026-12-21  
**Issue:** #1239 (P3) -- `API_ISSUES_CATEGORIZED.md` falsely promises a #832 4.14.0 row-fields helper

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open issues each have a matching open fix PR)
- Open **P3** **#984** (upstream-watch, `app/github-actions`) -- outside trusted reporters; not a flexicon code defect
- Filed **#1239** (P3): Category 8 table row for #832 still says integrators may wait for a 4.14.0 Operations helper; none exists on `main`

## RULING (binding)

1. In `docs/API_ISSUES_CATEGORIZED.md`, replace the #832 workaround cell's *until the 4.14.0 helper* phrasing with the current contract: no Operations helper in 4.14.0; set `ClauseType` and Start/End dependent-clause group flags on `IConstChartRow` via raw LCM (aligned with #832 / `MIGRATION_GUIDE` intent).
2. Add offline ratchet `tests/test_issue1239_api_issues_832_offline.py` forbidding the stale promise fragment in `API_ISSUES_CATEGORIZED.md`.
3. **Out of scope:** `MIGRATION_GUIDE.md` (#1226 / PR #1227), Operations modules (#1232 / PR #1233), `CHANGELOG.md`, `RELEASE_NOTES_v4.13.1.md`, new APIs, live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1239_api_issues_832_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1239-api-issues-832/evidence/offline-1239.md`