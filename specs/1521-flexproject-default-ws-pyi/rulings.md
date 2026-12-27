# Issue #1521 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1521 (P2) -- `FLExProject.pyi` missing default writing-system accessors

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none** (queue empty or covered by open PRs)
- Open **P2** bugs without an open PR: **none** among pre-filed slices (all paired with open PRs)
- Self-filed **P2 #1521** (no open PR; branch `cursor/issue-1521` created this run)

## RULING (binding)

1. Add to `flexicon/code/FLExProject.pyi` only:
   - `DefaultVernacularWs` / `DefaultAnalysisWs` as `int` properties
   - `GetDefaultVernacularWS` / `GetDefaultAnalysisWS` returning `Tuple[str, str]`
   - `GetDefaultVernacularWSHandle` / `GetDefaultAnalysisWSHandle` returning `int`
2. Offline ratchet: `tests/test_issue1521_flexproject_default_ws_pyi_ratchet.py` pins the six names and return annotations via AST parse of the stub.
3. Minimal `[Unreleased]` CHANGELOG **Fixed** bullet referencing #1521.
4. **Out of scope:** runtime changes; `FUNCTION_REFERENCE` / `MIGRATION_GUIDE` (no behaviour change); live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1521_flexproject_default_ws_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A (typing-only)