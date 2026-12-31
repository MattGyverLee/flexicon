# Issue #1689 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1689

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1687 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1689** -- `LexSenseOperations.GetImportResidue` had no `wsHandle` while
  `SetImportResidue` tags the bare `ITsString` run (umbrella #43 / #352; sibling #1687)

## RULING (binding)

1. **Scope:** Fix `GetImportResidue` in `LexSenseOperations.py`; update `.pyi`; offline ratchet + live gate;
   minimal CHANGELOG / FUNCTION_REFERENCE.
2. **Contract:** After `SetImportResidue(..., wsHandle)`, `GetImportResidue(..., same_wsHandle)` returns the stored
   text; explicit WS that does not match the run returns `""`. Omitting `wsHandle` defaults to analysis WS.
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1689_lexsense_getimportresidue_wshandle_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1689_lexsense_getimportresidue_wshandle_live.py -m requires_live_project -q`