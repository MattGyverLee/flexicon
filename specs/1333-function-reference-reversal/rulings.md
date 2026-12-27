# Issue #1333 -- lex-lead ruling

## Selection

- **No open trusted P0/P1/P2/P3 bug issues** without an open PR (cron 2026-12-23).
- **Filed and selected P3 #1333** (new): `FUNCTION_REFERENCE.md` Phase 3 documents
  `project.ReversalIndexes` / `project.ReversalEntries` instead of removal-only text.

## Scope

1. **Docs:** Phase 3 catalog for all public `@OperationsMethod` entries on
   `ReversalIndexOperations` and `ReversalIndexEntryOperations`.
2. **Ratchet:** `tests/test_issue1333_function_reference_reversal_offline.py`.
3. **CHANGELOG:** one [Unreleased] bullet.

## Verification

- Offline: `python -m pytest tests/test_issue1333_function_reference_reversal_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A (docs-only per lex-lead ruling)