# Issue #1499 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1499 (P2) -- `ConstChartMovedTextOperations` missing `.pyi` stub

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1499** this run)

## RULING (binding)

1. Add `ConstChartMovedTextOperations.pyi` declaring the runtime public method set on
   `ConstChartMovedTextOperations` (no inherited BaseOperations fiction such as `GetGUID`
   / `Exists` / `Duplicate` / `GetName` / `SetName`).
2. Offline AST ratchet in
   `tests/test_issue1499_const_chart_moved_text_operations_pyi_ratchet.py`: stub file must
   exist; `.py` and `.pyi` public method names must match exactly; stub must
   not declare `__getattr__` or template phantom members.
3. Minimal `[Unreleased]` CHANGELOG entry for #1499.

**Out of scope:** Runtime behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1499_const_chart_moved_text_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)