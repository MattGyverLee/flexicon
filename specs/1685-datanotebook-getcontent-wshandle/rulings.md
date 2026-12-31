# Issue #1685 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1685

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1683 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1685** -- `DataNotebookOperations.GetContent` documented `wsHandle` while
  `SetContent` tags each paragraph's bare `ITsString` run with `__WSHandle` (umbrella #352; sibling #1681)

## RULING (binding)

1. **Scope:** Fix `GetContent` and `_ReadRecordContent` in `DataNotebookOperations.py`; offline ratchet +
   live gate; minimal CHANGELOG / FUNCTION_REFERENCE.
2. **Contract:** After `SetContent(..., wsHandle)`, `GetContent(..., same_wsHandle)` returns the stored body;
   explicit WS that does not match the paragraph run returns `""`. `GetSyncableProperties` keeps calling
   `_ReadRecordContent(record)` without a WS filter (export all text).
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1685_datanotebook_getcontent_wshandle_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1685_datanotebook_getcontent_wshandle_live.py -m requires_live_project -q`