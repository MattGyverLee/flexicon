# Issue #1441 -- lex-lead ruling

**Date:** 2026-12-25  
**Issue:** #1441 (P2) -- `WfiGlossOperations.pyi` phantom generic CRUD / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** / **P3** bugs without an open PR: **none** (trusted open bug slices all had open PR mentions)
- Self-filed **P2 #1441** (typing stub drift; no open PR for `.pyi` alignment; docs slice #1343 is separate root cause)

## RULING (binding)

1. Rewrite `flexicon/code/TextsWords/WfiGlossOperations.pyi` so public method **names** match
   `WfiGlossOperations.py` (17 `@OperationsMethod` methods).
2. Remove phantom `GetName`, `SetName`, `GetGUID`, and catch-all `__getattr__`.
3. Add offline ratchet `tests/test_issue1441_wfi_gloss_operations_pyi_ratchet.py`.
4. Minimal `CHANGELOG.md` `[Unreleased]` bullet under **Fixed**.
5. **Out of scope:** live LCM (typing-only); `FUNCTION_REFERENCE` catalog (#1343).

## Verification plan

- Offline: `python -m pytest tests/test_issue1441_wfi_gloss_operations_pyi_ratchet.py -q`
- Live: N/A (typing-only)