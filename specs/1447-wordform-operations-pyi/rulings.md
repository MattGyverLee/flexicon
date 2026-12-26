# Issue #1447 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1447 (P2) -- `WordformOperations.pyi` phantom GetName/SetName/GetGUID / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** / **P3** bugs without an open PR: **none** (trusted open bug slices all had open PR mentions)
- Self-filed **P2 #1447** (typing stub drift; no open PR for `.pyi` alignment; docs slice #1341 is separate root cause)

## RULING (binding)

1. Rewrite `flexicon/code/TextsWords/WordformOperations.pyi` so public method **names** match
   `WordformOperations.py` (22 `@OperationsMethod` methods).
2. Remove phantom `GetName`, `SetName`, `GetGUID`, and catch-all `__getattr__`.
3. Add offline ratchet `tests/test_issue1447_wordform_operations_pyi_ratchet.py`.
4. Minimal `CHANGELOG.md` `[Unreleased]` bullet under **Fixed**.
5. **Out of scope:** live LCM (typing-only); `FUNCTION_REFERENCE` catalog (#1341).

## Verification plan

- Offline: `python -m pytest tests/test_issue1447_wordform_operations_pyi_ratchet.py -q`
- Offline (existing): `python -m pytest tests/operations/test_576_wordform_parser_counts.py -q`
- Live: N/A (typing-only)