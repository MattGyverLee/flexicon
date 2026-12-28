# Issue #1571 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1571 (P2 bug) -- WritingSystemOperations.pyi Ensure return type

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** issues without PR (#1559–#1569 typing/docs slices, #1274–#1276): all have open PRs
- Selected **new P2 #1571** (`WritingSystemOperations.Ensure` stub `-> Any` vs runtime/doc `(ws, created)` tuple)

## RULING (binding)

1. Change `flexicon/code/System/WritingSystemOperations.pyi` so `Ensure` returns
   `Tuple[Any, bool]`.
2. Add offline ratchet `tests/test_issue1571_writingsystem_ensure_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG **Fixed** bullet only.
4. **Out of scope:** runtime behaviour; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1571_writingsystem_ensure_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)