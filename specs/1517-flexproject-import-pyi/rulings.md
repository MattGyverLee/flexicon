# Issue #1517 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1517 (P2) -- `FLExProject.pyi` wrong Operations import paths

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1517** this run)

## RULING (binding)

1. Correct `FLExProject.pyi` imports for `AllomorphOperations`,
   `MediaOperations`, and `FilterOperations` to match runtime lazy-import
   packages (`Lexicon`, `Shared`).
2. Offline ratchet in
   `tests/test_issue1517_flexproject_import_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG entry for #1517.

**Out of scope:** `.pyi` bodies for those Operations classes; accessor return
type rewrites; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_issue1517_flexproject_import_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)