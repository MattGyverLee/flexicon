# Issue #1341 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Filed and selected **new #1341** (app/cursor): `FUNCTION_REFERENCE.md` Phase 9
  uses wrong `project.WfiAnalysis` accessor and omits Duplicate / sync pair.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Correct Phase 9 **WfiAnalysisOperations** rows to `project.WfiAnalyses.*`;
   rename documented `Approve` to `ApproveAnalysis`.
2. Document `Duplicate`, `GetSyncableProperties`, and `CompareTo` (no
   `ApplySyncableProperties` on this class).
3. Offline ratchet:
   `tests/test_issue1341_function_reference_wfi_analysis_offline.py`.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1341_function_reference_wfi_analysis_offline.py -m "not requires_live_project" -q`
- Live: N/A