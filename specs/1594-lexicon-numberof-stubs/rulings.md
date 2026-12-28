# Issue #1594 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1594 (P2) -- LexiconNumberOfEntries/OfSenses stubs annotate `-> Any` instead of `int`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1548 `ready-for-human`; #1590/#1592 have open PRs)
- Filed and selected **#1594** (P2 bug; no open PR)

## RULING (binding)

1. Extend R5 `_shape` in `tests/test_ratchet_stub_annotation_parity.py` so:
   - `self.ObjectCountFor(...)` is evidently `int`
   - `self.LexEntry.GetSenseCount(...)` is evidently `int`
   (literal delegate shapes only; no generic cross-class inference.)
2. Set `-> int` on `LexiconNumberOfEntries` and `LexiconNumberOfSenses` in
   `FLExProject.pyi`.
3. Add one **Fixed** bullet under `[Unreleased]` in `CHANGELOG.md` only.

**Out of scope:** reflection `GetProperty` stubs (#1590 / #1592 open PRs);
broader `LexEntry.*` delegate typing.

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -q`
- Offline gate: `python -m pytest -m "not requires_live_project" -q`
- Live: N/A (stub + static ratchet only)
- Evidence: `specs/1594-lexicon-numberof-stubs/evidence/offline-1594.md`