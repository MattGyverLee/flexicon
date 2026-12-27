# Issue #1497 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1497 (P2) -- ConstChartWordGroupOperations missing `.pyi` stub

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none** (no open `bug`-labeled queue)
- Open **P2** / **P3** bugs without an open PR: **none** among trusted slices with labels;
  discourse `.pyi` slices through #1495 already have open PRs
- **Filed and selected #1497** (app/cursor; no open PR mentions ConstChartWordGroupOperations pyi)

## RULING (binding)

1. Add `flexicon/code/Discourse/ConstChartWordGroupOperations.pyi` listing exactly the
   runtime public methods on `ConstChartWordGroupOperations` (CRUD plus segment/column
   accessors). No phantom BaseOperations members (`GetGUID`, `Exists`, `Duplicate`,
   `CompareTo`) and no `__getattr__`.
2. Add offline AST ratchet `tests/test_issue1497_const_chart_word_group_operations_pyi_ratchet.py`.
3. Minimal `CHANGELOG.md` entry under `[Unreleased]` / `### Fixed`.
4. **Out of scope:** runtime behaviour changes; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1497_const_chart_word_group_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A (typing-only)