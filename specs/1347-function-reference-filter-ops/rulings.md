# Issue #1347 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug` (#984 upstream-watch ignored).
- Open slice **#1345** already has PR **#1346** (WfiMorphBundle catalog).
- Filed and selected **new #1347** (app/cursor): Phase 9 **FilterOperations** stub
  misdocuments LCM `ICmFilter` and omits most of `project.Filters`.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Replace Phase 9 **FilterOperations** stub with a catalog matching
   `flexicon.code.Shared.FilterOperations` (`project.Filters.*`), including
   dict semantics, `FilterTypes`, CRUD/query, import/export, `Duplicate`, and
   sync pair (`GetSyncableProperties` / `CompareTo`; no `ApplySyncableProperties`).
2. Offline ratchet:
   `tests/test_issue1347_function_reference_filter_ops_offline.py`.
3. Minimal **CHANGELOG** `[Unreleased]` documentation note.

**Out of scope:** Filter runtime code; live LCM (docs-only; filters are not LCM objects).

## Verification plan

- `python -m pytest -m "not requires_live_project" -q`
- `python -m pytest tests/test_issue1347_function_reference_filter_ops_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only).