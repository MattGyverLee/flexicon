# Issue #1598 -- lex-lead ruling

**Date:** 2026-12-29  
**Issue:** #1598 (P2) -- LexiconFieldIsMultiType facade stub annotates `-> Any` instead of `bool`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1548 is `ready-for-human`; #1590/#1592/#1594/#1596 have open PRs)
- Filed and selected **#1598** (P2 bug; no open PR; author Cursor automation)

## RULING (binding)

1. Extend R5 `_shape` in `tests/test_ratchet_stub_annotation_parity.py` so
   `self.CustomFields.IsMultiString(...)` is evidently `bool` (literal one-hop
   facade delegate only).
2. Set `-> bool` on `FLExProject.LexiconFieldIsMultiType` in `FLExProject.pyi`.
3. Add one **Fixed** bullet under `[Unreleased]` in `CHANGELOG.md` only; do
   not edit `MIGRATION_GUIDE` or `FUNCTION_REFERENCE` (runtime behaviour unchanged).

**Umbrella:** #1589 evident-precision hourly slices.

**Out of scope:** `CustomFieldOperations.IsMultiString` runtime body (already
`-> bool` on stub); other `self.CustomFields.*` delegates; broad CustomFields
inference.

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -q`
- Live: N/A (stub + static ratchet only)
- Evidence: `specs/1598-lexicon-fieldismultitype-facade/evidence/offline-1598.md`