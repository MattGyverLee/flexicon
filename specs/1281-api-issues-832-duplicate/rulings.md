# Issue #1281 -- lex-lead ruling

**Date:** 2026-12-22  
**Branch:** `cursor/issue-1281` from `origin/main` @ 61ee97f6

## Triage (cron)

- Open **P0/P1/P2** bugs without an open PR: **none**
- Open **P3** without PR: **#984** (upstream-watch, untrusted reporter); **#1272** has open PR **#1273**
- **Filed and selected P3 #1281** -- duplicate Category 8 #832 `DependentClausesRS` table row after #1239

## RULING (binding)

1. **Scope:** `docs/API_ISSUES_CATEGORIZED.md` only -- merge the two #832 rows into one
   **Correct access** cell (retain #1239 `no Operations helper sets those row fields in
   4.14.0`, plus warn-only + `MIGRATION_GUIDE.md` #832).
2. **Ratchet:** `tests/test_issue1281_api_issues_832_duplicate_offline.py` (single row +
   merged fragments; still forbids #1239 stale promise).
3. **Out of scope:** `MIGRATION_GUIDE.md`, Operations code, live LCM.

## Verification plan

- Offline:
  `python3 -m pytest tests/test_issue1281_api_issues_832_duplicate_offline.py tests/test_issue1239_api_issues_832_offline.py -m "not requires_live_project" -q`
- Live: **N/A** (documentation only)

## Verdict

**GO** -- Category 8 hygiene; no behaviour change.