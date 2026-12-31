# Issue #1669 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1669

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1667 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1669** -- `ScrNoteOperations.GetText` resolved `wsHandle` but read
  `para.Contents.Text`, ignoring the requested writing system

## RULING (binding)

1. **Scope:** Fix `GetText` only in `ScrNoteOperations.py`; offline ratchet + live gate; minimal
   CHANGELOG / FUNCTION_REFERENCE. No API signature changes.
2. **Contract:** After `SetText(..., wsHandle)`, `GetText(..., same_ws)` returns the stored text;
   explicit WS that does not match the ITsString run returns `""`. Omitted `wsHandle` keeps default
   analysis WS via `__WSHandle` + `_ReadTsString`.
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1669_scrnote_gettext_wshandle_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1669_scrnote_gettext_wshandle_live.py -m requires_live_project -q`