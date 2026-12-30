# Issue #1652 -- lex-lead ruling

**Date:** 2026-12-30  
**Branch:** cursor/issue-1652

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1548 `ready-for-human`)
- Open **P2** bug slices without an open PR: **none** (#1646/#1648/#1650 have open PRs)
- **Filed and selected P2 #1652** -- `SetQuestions` clear loop passes raw `""` to
  `set_String` instead of `TsStringUtils.MakeString` (#352 parity)

## RULING (binding)

1. **Scope:** Wrap the clear path with `TsStringUtils.MakeString("", wsHandle)` in
   `SetQuestions` only; offline/live tests; minimal CHANGELOG / FUNCTION_REFERENCE.
   No signature changes.
2. **Contract:** Same `wsHandle` defaulting and transaction pattern as the populate
   loop; readback via `GetQuestions`.
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1652_semanticdomain_setquestions_clear_offline.py`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1652_semanticdomain_setquestions_clear_live.py -m requires_live_project -q`