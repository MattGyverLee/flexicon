# Issue #1592 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1592 (P2) -- GetSenseNumber reflection stub annotates `-> Any` instead of `str`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1548 `ready-for-human`; #1590 has open PR #1591)
- Filed and selected **#1592** (P2 bug; no open PR)

## RULING (binding)

1. Extend R5 `_shape` in `tests/test_ratchet_stub_annotation_parity.py` so
   `ReflectionHelper.GetProperty(<obj>, "SenseNumber")` is evidently `str`
   (literal property name only).
2. Set `-> str` on `LexSenseOperations.GetSenseNumber` in `LexSenseOperations.pyi`.
3. Add one **Fixed** bullet under `[Unreleased]` in `CHANGELOG.md` only.

**Out of scope:** reflection `*Count` int members (#1590 / PR #1591); other
`*Number` properties without a verified LCM type.

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -q`
- Live: N/A (stub + static ratchet only)
- Evidence: `specs/1592-getsensenumber-reflection-stub/evidence/offline-1592.md`