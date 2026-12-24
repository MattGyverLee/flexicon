# Issue #1397 -- lex-lead ruling

**Date:** 2026-12-24  
**Issue:** #1397 (P2) -- `EnvironmentOperations.pyi` phantom Find/Exists/GetGUID

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1397** this run)

## RULING (binding)

1. Replace the generic CRUD template in `EnvironmentOperations.pyi` with the
   runtime public method set on `EnvironmentOperations`.
2. Offline AST ratchet in `tests/test_issue1397_environment_operations_pyi_ratchet.py`:
   `.py` and `.pyi` public method names must match exactly; stub must not list
   `Find`, `Exists`, or `GetGUID`.
3. Minimal `[Unreleased]` CHANGELOG entry for #1397.

**Out of scope:** Runtime behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1397_environment_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)