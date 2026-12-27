# Issue #1469 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1469 (P2 bug) -- POSOperations.pyi phantom GetGUID / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** label queue without PR: **none** (self-filed slice)
- Selected **new P2 #1469** (`POSOperations.pyi` drift; no open PR)

## RULING (binding)

1. Rewrite `flexicon/code/Grammar/POSOperations.pyi` so public method names
   match `POSOperations.py`; drop phantom `GetGUID`, obsolete
   `GetDescription`/`SetDescription`, and stale `GetSubPOS`/`CreateSubPOS`;
   declare accurate `Find`/`Exists`/`Create` and the full POS surface.
2. Add offline ratchet `tests/test_issue1469_pos_operations_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet only.
4. **Out of scope:** runtime behaviour changes; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1469_pos_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)