# Issue #1399 -- lex-lead ruling

**Date:** 2026-12-24  
**Issue:** #1399 (P2) -- `AnnotationDefOperations.pyi` phantom GetGUID / incomplete surface

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1399** this run)

## RULING (binding)

1. Replace the stale partial stub in `AnnotationDefOperations.pyi` with the
   runtime public method set on `AnnotationDefOperations`.
2. Offline AST ratchet in
   `tests/test_issue1399_annotation_def_operations_pyi_ratchet.py`:
   `.py` and `.pyi` public method names must match exactly; stub must not list
   `GetGUID` (runtime exposes `GetGuid`).
3. Minimal `[Unreleased]` CHANGELOG entry for #1399.

**Out of scope:** Runtime behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1399_annotation_def_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)