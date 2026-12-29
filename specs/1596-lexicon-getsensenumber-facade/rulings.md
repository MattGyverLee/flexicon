# Issue #1596 -- lex-lead ruling

**Date:** 2026-12-29  
**Issue:** #1596 (P2) -- LexiconGetSenseNumber facade stub annotates `-> Any` instead of `str`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1548 is `ready-for-human`, not a code bug)
- Open P2/P3 bugs with PRs on related reflection/facade slices: #1590/#1592/#1594 (open PRs)
- Filed and selected **#1596** (P2 bug; no open PR; author Cursor automation)

## RULING (binding)

1. Extend R5 `_shape` in `tests/test_ratchet_stub_annotation_parity.py` so
   `self.Senses.GetSenseNumber(...)` is evidently `str` (literal one-hop
   facade delegate only).
2. Set `-> str` on `FLExProject.LexiconGetSenseNumber` in `FLExProject.pyi`.
3. Add one **Fixed** bullet under `[Unreleased]` in `CHANGELOG.md` only; do
   not edit `MIGRATION_GUIDE` or `FUNCTION_REFERENCE` (runtime behaviour unchanged).

**Umbrella:** #1589 evident-precision hourly slices.

**Out of scope:** `LexSenseOperations.GetSenseNumber` reflection path (#1592);
`self.Senses.GetAnalysesCount` / other facade delegates; broad
`self.Senses.*` inference.

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -q`
- Live: N/A (stub + static ratchet only)
- Evidence: `specs/1596-lexicon-getsensenumber-facade/evidence/offline-1596.md`