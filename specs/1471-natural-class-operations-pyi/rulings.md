# Issue #1471 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1471 (P2 bug) -- NaturalClassOperations.pyi phantom GetGUID / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** label queue without PR: **none** (self-filed slice)
- Selected **new P2 #1471** (`NaturalClassOperations.pyi` drift; no open PR for `.pyi` alignment; #1428 is runtime `SetAbbreviation` only)

## RULING (binding)

1. Rewrite `flexicon/code/Grammar/NaturalClassOperations.pyi` so public method names
   match `NaturalClassOperations.py`; drop phantom `GetGUID` and `__getattr__`;
   declare accurate `Find`/`Exists`/`Create` and the full natural-class surface.
2. Add offline ratchet `tests/test_issue1471_natural_class_operations_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet only.
4. **Out of scope:** runtime behaviour changes (including #1427 `SetAbbreviation`); live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1471_natural_class_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)