# Issue #1519 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1519 (P2) -- `FLExProject.pyi` missing lazy accessors

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1519** this run)

## RULING (binding)

1. Extend `FLExProject.pyi` with imports and `@property` accessors for the
   runtime lazy surfaces pinned in #1519: `PhonFeatures`, `Strata`, `Features`,
   `MSA`, `LocalizedLists`, `StStyles`, and the constituent-chart accessors
   (`ConstCharts` through `ConstChartClauseMarkers`).
2. Offline AST ratchet in
   `tests/test_issue1519_flexproject_accessors_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG entry for #1519.

**Out of scope:** Runtime behaviour changes; individual Operations `.pyi` stubs
still tracked by their own slices; live LCM (typing-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1519_flexproject_accessors_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)