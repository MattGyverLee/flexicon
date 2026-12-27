# Issue #1449 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1449 (P2) -- `InflectionFeatureOperations.pyi` phantom generic CRUD / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** / **P3** bugs without an open PR: **none** (trusted open bug slices all had open PR mentions)
- Self-filed **P2 #1449** (typing stub drift; no open PR for `.pyi` alignment)

## RULING (binding)

1. Rewrite `flexicon/code/Grammar/InflectionFeatureOperations.pyi` so public method **names** match
   `InflectionFeatureOperations.py` (40 `@OperationsMethod` methods).
2. Remove phantom `GetName`, `SetName`, `GetGUID`, generic `Find`/`Exists`/`Create`/`Delete` shapes, and catch-all `__getattr__`.
3. Add offline ratchet `tests/test_issue1449_inflection_feature_operations_pyi_ratchet.py`.
4. Minimal `CHANGELOG.md` `[Unreleased]` bullet under **Fixed**.
5. **Out of scope:** live LCM (typing-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1449_inflection_feature_operations_pyi_ratchet.py -q`
- Live: N/A (typing-only)