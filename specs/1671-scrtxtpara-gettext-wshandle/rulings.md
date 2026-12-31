# Issue #1671 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1671

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1669 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1671** -- `ScrTxtParaOperations.GetText` documented `wsHandle` and
  `SetText` honored it, but `GetText` read `para.Contents.Text` without resolving the handle

## RULING (binding)

1. **Scope:** Fix `GetText` only in `ScrTxtParaOperations.py`; offline ratchet + live gate; minimal
   CHANGELOG / FUNCTION_REFERENCE. No API signature changes.
2. **Contract:** After `SetText(..., wsHandle)`, `GetText(..., same_ws)` returns the stored text;
   explicit WS that does not match the ITsString run returns `""`. Omitted `wsHandle` keeps default
   vernacular WS via `__WSHandle` + `_ReadTsString`.
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1671_scrtxtpara_gettext_wshandle_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1671_scrtxtpara_gettext_wshandle_live.py -m requires_live_project -q`