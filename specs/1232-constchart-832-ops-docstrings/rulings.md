# Issue #1232 -- lex-lead ruling

**Date:** 2026-12-21  
**Issue:** #1232 (P3) -- ConstChartClauseMarkerOperations docstrings promise unavailable 4.14.0 helper

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open issues each have a matching open fix PR)
- Filed **#1232** (P3): Operations docstrings still promised a #832 row-fields helper in 4.14.0 after #1226 corrected the migration guide on a parallel branch

## RULING (binding)

1. Update the `Warning:` blocks on `AddDependentClause` and `InsertDependentClause` in
   `ConstChartClauseMarkerOperations.py` to state there is **no** Operations helper in 4.14.0,
   that flexicon logs `[WARN]` on `Normal` `ClauseType` without setting group flags, and that
   callers must set `IConstChartRow.ClauseType` / group flags via raw LCM (aligned with #832 /
   #1226 migration text).
2. Add offline unittest ratchet
   `tests/test_issue1232_constchart_832_helper_docstrings_offline.py` banning the false
   "planned for 4.14.0" helper phrasing in that module.
3. **Out of scope:** behaviour changes, new APIs, live LCM (docstrings only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1232_constchart_832_helper_docstrings_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1232-constchart-832-ops-docstrings/evidence/offline-1232.md`