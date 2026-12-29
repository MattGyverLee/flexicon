# Issue #1646 -- lex-lead ruling

**Date:** 2026-12-29  
**Branch:** cursor/issue-1646

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1548 `ready-for-human`)
- Open **P2** bug slices without an open PR: **none** (recent #352 slices closed in #1644)
- **Filed and selected P2 #1646** -- `SetAbbreviation` / `SetDescription` pass raw
  `str` to `set_String` instead of `TsStringUtils.MakeString` (#352 parity)

## RULING (binding)

1. **Scope:** Wrap user text with `TsStringUtils.MakeString` in
   `SetAbbreviation` and `SetDescription` only; offline/live tests; minimal
   CHANGELOG / FUNCTION_REFERENCE. No signature changes.
2. **Contract:** Same `wsHandle` defaulting and transaction pattern as `SetName`
   / `SetNumber`; readback via existing getters.
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox`).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" tests/operations/test_issue1636_semanticdomain_setabbreviation_offline.py tests/operations/test_issue1646_semanticdomain_makestring_offline.py -q`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1646_semanticdomain_makestring_live.py -m requires_live_project -q`