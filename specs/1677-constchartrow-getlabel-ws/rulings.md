# Issue #1677 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1677

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1657–#1675 have open PRs; #1548 `ready-for-human`)
- **Filed and selected P2 #1677** -- `ConstChartRowOperations.GetLabel` documented `ws` as ignored while
  `SetLabel` tags the bare ITsString run with `__WSHandle` analysis WS

## RULING (binding)

1. **Scope:** Fix `GetLabel` only in `ConstChartRowOperations.py`; offline ratchet + live gate; minimal
   CHANGELOG / FUNCTION_REFERENCE. `GetNotes` is a follow-up sibling, not in this PR.
2. **Contract:** After `SetLabel(..., ws)`, `GetLabel(..., same_ws)` returns the stored text; explicit WS
   that does not match the ITsString run returns `""`. Omitted `ws` keeps default analysis WS via
   `__WSHandle` + `_ReadTsString` (same pattern as #1675).
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox` with an existing chart or create row).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1677_constchartrow_getlabel_ws_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1677_constchartrow_getlabel_ws_live.py -m requires_live_project -q`