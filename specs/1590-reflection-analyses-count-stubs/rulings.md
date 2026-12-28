# Issue #1590 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1590 (P2) -- analyses-count reflection stubs annotate `-> Any` instead of `int`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1548 is `ready-for-human`, not a code bug)
- Filed and selected **#1590** (P2 bug; no open PR; author Cursor automation)

## RULING (binding)

1. Extend R5 `_shape` in `tests/test_ratchet_stub_annotation_parity.py` so
   `ReflectionHelper.GetProperty(<obj>, "<literal>")` is evidently `int` when
   the property name string ends with `Count` (same contract as LCM `.Count`).
2. Set `-> int` on:
   - `LexSenseOperations.GetAnalysesCount` in `LexSenseOperations.pyi`
   - `FLExProject.LexiconEntryAnalysesCount` and
     `LexiconSenseAnalysesCount` in `FLExProject.pyi`
3. Add one **Fixed** bullet under `[Unreleased]` in `CHANGELOG.md` only; do
   not edit `MIGRATION_GUIDE` or `FUNCTION_REFERENCE` (runtime behaviour unchanged).

**Out of scope:** `GetSenseNumber` (`-> str` via reflection); broader
`GetProperty` typing for arbitrary property names (#1589 umbrella already
landed `.Count`; this slice closes the reflection `*Count` gap only).

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -q`
- Live: N/A (stub + static ratchet only)
- Evidence: `specs/1590-reflection-analyses-count-stubs/evidence/offline-1590.md`