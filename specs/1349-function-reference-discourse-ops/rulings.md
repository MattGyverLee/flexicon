# Issue #1349 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug` (#984 upstream-watch ignored).
- Phase 9 slices **#1345**–**#1347** already have open PRs (**#1346**–**#1348**).
- Filed and selected **new #1349** (app/cursor): Phase 9 **DiscourseOperations** stub
  misorders `CreateChart`, omits `text_or_hvo` on `GetAllCharts`, and lacks row/cell/sync docs.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Replace Phase 9 **DiscourseOperations** stub with a catalog matching
   `flexicon.code.TextsWords.DiscourseOperations` (`project.Discourse.*`), including
   project-level chart ownership, `chart_type` limits, row/cell helpers, `Duplicate`,
   and sync pair (`GetSyncableProperties` / `CompareTo`; no `ApplySyncableProperties`).
2. Offline ratchet:
   `tests/test_issue1349_function_reference_discourse_ops_offline.py`.
3. Minimal **CHANGELOG** `[Unreleased]` documentation note.

**Out of scope:** Discourse runtime code; live LCM (documentation-only change).

## Verification plan

- `python -m pytest -m "not requires_live_project" -q`
- `python -m pytest tests/test_issue1349_function_reference_discourse_ops_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only).