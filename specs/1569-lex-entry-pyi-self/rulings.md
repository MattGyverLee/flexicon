# Issue #1569 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1569 (P2 bug) -- LexEntryOperations.pyi omits `self` on instance methods

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** label queue without PR: **none** (self-filed slice)
- Selected **new P2 #1569** (unique repo-wide: only `LexEntryOperations.pyi`
  still omits `self` on all 65 public methods after #1473 name alignment)

## RULING (binding)

1. Add `self` as the first parameter on every instance method in
   `flexicon/code/Lexicon/LexEntryOperations.pyi`. Do not change return types
   or method names in this slice.
2. Add offline ratchet
   `tests/test_issue1569_lex_entry_operations_pyi_self_ratchet.py` (AST:
   every public method's first arg is `self`; parity with runtime method set
   unchanged).
3. Minimal `[Unreleased]` → **Fixed** `CHANGELOG.md` bullet only.
4. **Out of scope:** runtime behaviour; other Operations stubs; live LCM
   (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1569_lex_entry_operations_pyi_self_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)