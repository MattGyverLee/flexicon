# Issue #1461 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1461 (P2 bug) -- EtymologyOperations.pyi phantom CRUD/name helpers

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** label queue without PR: **none** (self-filed slice)
- Selected **new P2 #1461** (`EtymologyOperations.pyi` drift; no open PR)

## RULING (binding)

1. Rewrite `flexicon/code/Lexicon/EtymologyOperations.pyi` so public method names
   match `EtymologyOperations.py`; drop phantom `Find`/`Exists`/`GetGUID`/`GetName`/
   `SetName` and `__getattr__`.
2. Add offline ratchet `tests/test_issue1461_etymology_operations_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet only.
4. **Out of scope:** runtime behaviour changes; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1461_etymology_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)