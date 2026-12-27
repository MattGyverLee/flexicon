# Issue #1513 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1513 (P2) -- `BaseOperations.pyi` phantom generic CRUD

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1513** this run)

## RULING (binding)

1. Trim `BaseOperations.pyi` so `BaseOperations` declares only the runtime public
   methods on `BaseOperations` in `BaseOperations.py` (reordering + sync/compare
   helpers). Remove phantom template CRUD (`GetAll`, `Find`, `Exists`, `Create`,
   `Delete`, name/GUID accessors), `GetGUID`, and `__getattr__`.
2. Offline AST ratchet in
   `tests/test_issue1513_base_operations_pyi_ratchet.py`: public method names on
   `.py` and `.pyi` must match exactly; stub must not declare phantom template
   members or `__getattr__`.
3. Minimal `[Unreleased]` CHANGELOG entry for #1513.

**Out of scope:** Runtime behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1513_base_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)