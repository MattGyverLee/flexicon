# Issue #1642 -- lex-lead ruling

**Date:** 2026-12-29  
**Branch:** cursor/issue-1642

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none** (#1548 `ready-for-human`)
- Open **P2** bug slices without an open PR: **none** (1634--1640 have open PRs)
- **Filed and selected P2 #1642** -- missing `SetNumber` matching `GetNumber` / `Create`
  (#352 semantic-domain write-path parity)

## RULING (binding)

1. **Scope:** Add `SemanticDomainOperations.SetNumber` only (plus `.pyi`, offline/live
   tests, minimal `CHANGELOG` / `FUNCTION_REFERENCE`). No `SetAbbreviation` duplication
   beyond sharing the same LCM field.
2. **Contract:** Write hierarchical number to `Abbreviation` for one WS (default analysis
   when omitted); reject empty number; reject assigning a number owned by a different
   domain (`Find` + HVO compare, same as `Create` uniqueness).
3. **Live:** Required unattended run on FieldWorks host (`target_sandbox` round-trip).

## Verification plan

- Offline:
  `python -m pytest -m "not requires_live_project" tests/operations/test_issue1642_semanticdomain_setnumber_offline.py tests/test_ratchet_stub_parity.py tests/test_ratchet_stub_annotation_parity.py -q`
- Live:
  `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1642_semanticdomain_setnumber_live.py -m requires_live_project -q`