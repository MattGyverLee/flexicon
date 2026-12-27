# Issue #1283 -- lex-lead ruling

**Date:** 2026-12-22  
**Issue:** #1283 (P3) -- `FUNCTION_REFERENCE.md` omits `ConstChartClauseMarkerOperations` / #832

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted `P2` items are enhancements with no in-flight fix PR in scope)
- Open **P3** **#984** (`app/github-actions`) -- outside trusted reporters
- Issues **#1281** / **#1272** already have open PRs **#1282** / **#1273**
- Filed **#1283** (P3): Phase 9 documents `DiscourseOperations` only; no `ConstChartClauseMarkerOperations` or #832 dependent-clause contract

## RULING (binding)

1. Under Phase 9 in `docs/FUNCTION_REFERENCE.md`, insert a minimal `ConstChartClauseMarkerOperations` subsection after `DiscourseOperations`:
   - #832: `DependentClausesRS` = `IConstChartRow`; not clause markers
   - No 4.14.0 helper for row `ClauseType` / group flags; raw LCM + pointer to `MIGRATION_GUIDE.md` #832
   - Document `GetDependentClauses`, `AddDependentClause`, `InsertDependentClause`, `RemoveDependentClause`
2. Add offline ratchet `tests/test_issue1283_function_reference_832_offline.py`.
3. **Out of scope:** Operations code, `MIGRATION_GUIDE`, `API_ISSUES_CATEGORIZED`, `CHANGELOG`, live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1283_function_reference_832_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1283-function-reference-832/evidence/offline-1283.md`