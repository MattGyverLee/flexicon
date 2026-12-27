# Issue #1272 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1272** (documentation): Category 8 `MediaFilesOS` row names
  pronunciation only; notebook `IRnGenericRec` parity (#1259) missing from **Correct access**.

**#984** (upstream-watch, github-actions) ignored per automation policy.

## RULING (binding)

1. Extend the Category 8 `MediaFilesOS` **Correct access** cell to document
   `DataNotebookOperations` on `IRnGenericRec` (`GetMediaFiles` / `AddMediaFile` /
   `RemoveMediaFile`), same `ICmMedia` + `MediaFileRA` pattern (#828, #1259).
2. Offline ratchet: `tests/test_issue1272_api_issues_datanotebook_828_offline.py` scoped
   to the Category 8 subsection (`issues #828, #829`).

**Out of scope:** Duplicate `DependentClausesRS` rows (#832); CHANGELOG / MIGRATION_GUIDE /
FUNCTION_REFERENCE (already updated #1257, #1265–#1270); live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1272_api_issues_datanotebook_828_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (documentation only)