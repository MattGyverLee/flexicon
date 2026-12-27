# Issue #1455 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1455 (P2 bug) -- LexSenseOperations.pyi phantom CRUD/name helpers

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** label queue without PR: **none** (self-filed slice)
- Selected **new P2 #1455** (`LexSenseOperations.pyi` drift; no open PR)

## RULING (binding)

1. Rewrite `flexicon/code/Lexicon/LexSenseOperations.pyi` so public method names
   match `LexSenseOperations.py`; drop phantom `Exists`/`GetGUID`/`GetName`/
   `SetName`/`AddSubsense`.
2. Add offline ratchet `tests/test_issue1455_lexsense_operations_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet only.
4. **Out of scope:** runtime behaviour changes; live LCM (typing-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1455_lexsense_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)