# Issue #1681 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1681

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1679 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1681** -- `DataNotebookOperations.GetTitle` documented `wsHandle` while
  `SetTitle` tags the bare ITsString run with `__WSHandle` (umbrella #352)

## RULING (binding)

1. **Scope:** Fix `GetTitle` only in `DataNotebookOperations.py`; offline ratchet + live gate; minimal
   CHANGELOG / FUNCTION_REFERENCE.
2. **Contract:** After `SetTitle(..., wsHandle)`, `GetTitle(..., same_wsHandle)` returns the stored text;
   explicit WS that does not match the ITsString run returns `""`. Omitted `wsHandle` keeps default
   analysis WS via `__WSHandle` + `_ReadTsString` (same pattern as #1677).
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1681_datanotebook_gettitle_wshandle_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1681_datanotebook_gettitle_wshandle_live.py -m requires_live_project -q`