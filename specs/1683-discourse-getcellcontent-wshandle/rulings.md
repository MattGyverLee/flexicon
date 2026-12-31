# Issue #1683 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1683

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1681 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1683** -- `DiscourseOperations.GetCellContent` bare ITsString
  fallbacks ignored resolved `wsHandle` after `SetCellContent` tags runs (umbrella #352)

## RULING (binding)

1. **Scope:** Fix `GetCellContent` bare-ITsString paths only; add `_BareTsStringTextForWs`;
   offline ratchet + live gate; minimal CHANGELOG / FUNCTION_REFERENCE.
2. **Contract:** After `SetCellContent(..., wsHandle)`, `GetCellContent(..., same_wsHandle)`
   returns the stored text; explicit WS that does not match the ITsString run returns `""`.
   Multistring `.get_String(wsHandle)` path unchanged.
3. **Live:** Required unattended run on FieldWorks host when a concrete bare-Comment cell is
   available; cron VM may record FAIL: unverified.

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1683_discourse_getcellcontent_wshandle_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1683_discourse_getcellcontent_wshandle_live.py -m requires_live_project -q`