# Issue #1345 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Open slices **#1343** / **#1341** already have PRs **#1344** / **#1342**.
- Filed and selected **new #1345** (app/cursor): Phase 9 lacks any
  **WfiMorphBundleOperations** catalog.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add Phase 9 **WfiMorphBundleOperations** catalog rows under
   `project.WfiMorphBundles.*` covering CRUD, lexicon linkage helpers,
   `Reorder`, `Duplicate`, and sync pair (`GetSyncableProperties` /
   `CompareTo`; no `ApplySyncableProperties`).
2. Offline ratchet:
   `tests/test_issue1345_function_reference_wfi_morph_bundle_offline.py`.
3. Minimal **CHANGELOG** `[Unreleased]` documentation note.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest -m "not requires_live_project" -q`
- `python -m pytest tests/test_issue1345_function_reference_wfi_morph_bundle_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only).