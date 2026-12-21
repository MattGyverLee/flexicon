# Issue #1094 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1094 (P3) -- `[Unreleased]` incomplete for 4.14.0 (#1076, #1084, #1012 Added)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086 has PR #1087)
- Open **P3** bugs without an open PR: filed **#1094** (rollup of on-main changelog debt)

## RULING (binding)

1. Under `[Unreleased]` / **Fixed**, add bullets for merged **#1076** and **#1084**
   immediately after their logical predecessors (#1074, #1082).
2. Collapse the **Added** #1012 bullet to one coherent paragraph (remove stacked
   `HierarchicalImporter` / `MergeOperations` / orphan ``payload Guid`` text).
3. Offline ratchet: `tests/test_issue1094_changelog_4140_offline.py` (no flexicon import).

**Out of scope:** Live LCM; code changes to merge/sync (`main` already has #1076/#1084).

## Verification plan

- Offline: `python3 -m unittest tests.test_issue1094_changelog_4140_offline -v`
- Live LCM: N/A (docs-only)