# Issue #1687 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1687

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1685 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1687** -- `LexSenseOperations.GetSource` had no `wsHandle` while
  `SetSource` tags the bare `ITsString` run (umbrella #43 / #352; sibling #1677)

## RULING (binding)

1. **Scope:** Fix `GetSource` in `LexSenseOperations.py`; update `.pyi`; offline ratchet + live gate;
   minimal CHANGELOG / FUNCTION_REFERENCE; adjust #1319 FUNCTION_REFERENCE ratchet fragment.
2. **Contract:** After `SetSource(..., wsHandle)`, `GetSource(..., same_wsHandle)` returns the stored
   text; explicit WS that does not match the run returns `""`. Omitting `wsHandle` defaults to analysis WS.
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1687_lexsense_getsource_wshandle_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1687_lexsense_getsource_wshandle_live.py -m requires_live_project -q`