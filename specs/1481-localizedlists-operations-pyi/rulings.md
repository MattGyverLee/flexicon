# Issue #1481 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1481 (P2) -- `LocalizedListsOperations` missing `.pyi` stub

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1481** this run)

## RULING (binding)

1. Add `LocalizedListsOperations.pyi` declaring the runtime public method set on
   `LocalizedListsOperations` (no inherited BaseOperations fiction such as
   `GetGUID` / `Find` / `GetAll`).
2. Offline AST ratchet in
   `tests/test_issue1481_localizedlists_operations_pyi_ratchet.py`: stub file
   must exist; `.py` and `.pyi` public method names must match exactly; stub
   must not declare `__getattr__` or template phantom members.
3. Minimal `[Unreleased]` CHANGELOG entry for #1481.

**Out of scope:** Runtime behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1481_localizedlists_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)