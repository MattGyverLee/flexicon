# Issue #1120 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1120 (P3) -- API_ISSUES #941 omits HomographNumber NOT_COPIED vs Variant

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync homograph fixes have open PRs)
- Selected **P3 #1120** (filed this run; no open PR)

## RULING (binding)

1. Extend `docs/API_ISSUES_CATEGORIZED.md` **Issues #941 / #952** with homograph
   bullets: global `NOT_COPIED`, LexEntry intent, Variant #1037 vs merge skip (#1086),
   LexEntry CompareTo churn (#1096 / #1098).
2. Do not change merge/sync code here (#1086 / #1096 have open fix PRs).
3. Do not duplicate CompareTo gate bullets reserved for #1118 or translation-guid
   thread for #1116 (those have open PRs).
4. **Out of scope:** live LCM (docs-only).

## Verification plan

- Offline: `tests/test_issue1120_api_issues_homograph_not_copied_offline.py`
- Live: N/A (documentation only)