# Issue #1443 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1443 (P2) -- `WfiMorphBundleOperations.pyi` phantom generic CRUD / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** / **P3** bugs without an open PR: **none** (trusted open bug slices all had open PR mentions)
- Self-filed **P2 #1443** (typing stub drift; no open PR for `.pyi` alignment; docs slice #1345 is separate root cause)

## RULING (binding)

1. Rewrite `flexicon/code/TextsWords/WfiMorphBundleOperations.pyi` so public method **names** match
   `WfiMorphBundleOperations.py` (25 `@OperationsMethod` methods).
2. Remove phantom `GetName`, `SetName`, `GetGUID`, and catch-all `__getattr__`.
3. Add offline ratchet `tests/test_issue1443_wfi_morph_bundle_operations_pyi_ratchet.py`.
4. Minimal `CHANGELOG.md` `[Unreleased]` bullet under **Fixed**.
5. **Out of scope:** live LCM (typing-only); `FUNCTION_REFERENCE` catalog (#1345).

## Verification plan

- Offline: `python -m pytest tests/test_issue1443_wfi_morph_bundle_operations_pyi_ratchet.py -q`
- Live: N/A (typing-only)