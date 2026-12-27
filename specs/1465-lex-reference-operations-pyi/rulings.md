# Issue #1465 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1465 (P2 bug) -- LexReferenceOperations.pyi phantom CRUD/name helpers

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** label queue without PR: **none** (all trusted slices had open PR mentions)
- Selected **new P2 #1465** (`LexReferenceOperations.pyi` drift; no open PR for `.pyi` root cause)

## RULING (binding)

1. Rewrite `flexicon/code/Lexicon/LexReferenceOperations.pyi` so public method
   names match `LexReferenceOperations.py`; drop phantom `Find`/`Exists`/
   `GetGUID`/`GetName`/`SetName` and `__getattr__`.
2. Add offline ratchet `tests/test_issue1465_lex_reference_operations_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet only.
4. **Out of scope:** runtime behaviour changes; live LCM (typing-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1465_lex_reference_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)