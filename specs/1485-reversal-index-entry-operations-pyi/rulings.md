# Issue #1485 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1485 (P2) -- `ReversalIndexEntryOperations` missing `.pyi` stub

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1485** this run; #1483 has open PR #1484)

## RULING (binding)

1. Add `ReversalIndexEntryOperations.pyi` declaring the runtime public method set on
   `ReversalIndexEntryOperations` (no inherited BaseOperations fiction such as `GetGUID`
   / `Duplicate` / template `Exists`).
2. Offline AST ratchet in
   `tests/test_issue1485_reversal_index_entry_operations_pyi_ratchet.py`: stub file must
   exist; `.py` and `.pyi` public method names must match exactly; stub must
   not declare `__getattr__` or template phantom members.
3. Minimal `[Unreleased]` CHANGELOG entry for #1485.

**Out of scope:** Runtime behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1485_reversal_index_entry_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)