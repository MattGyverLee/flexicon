# Issue #1581 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1581 (P3) -- R5 `_shape` ignores unary minus on int literals

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1548 ready-for-human)
- **#1579** has open PR #1580 (CompareTo stub only; this slice fixes the R5 blind spot)
- Selected **new P3 #1581** (R5 + inherited CompareTo stub)

## RULING (binding)

1. Extend `tests/test_ratchet_stub_annotation_parity.py` `_shape()` so
   `ast.UnaryOp` with `UAdd`/`USub` delegates to the operand shape (covers
   `return -1` sort keys).
2. Annotate `PossibilityItemOperations.CompareTo` as `-> int` in
   `flexicon/code/Lists/possibility_item_base.pyi` (required once R5 sees
   the literals).
3. Minimal `[Unreleased]` **Fixed** `CHANGELOG.md` entry only; no
   `MIGRATION_GUIDE` / `FUNCTION_REFERENCE` edits (behaviour unchanged).
4. **Out of scope:** changing runtime compare logic; live LCM (typing +
   ratchet only).

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Live: N/A