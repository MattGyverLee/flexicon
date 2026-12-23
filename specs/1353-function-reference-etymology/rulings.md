# Issue #1353 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0**/**P1**/**P2**/**P3** **bug** issues without an open PR: **none** (no open `bug` issues).
- Filed and selected **P3 #1353** (new): `FUNCTION_REFERENCE` has no `EtymologyOperations`
  catalog for shipped `project.Etymology`.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy.

## RULING (binding)

1. Add `### EtymologyOperations` under **Phase 2** with catalog rows for CRUD, reorder, field
   accessors, and the sync trio; document **Source** → `LanguageNotes` (#325 / #826).
2. Offline ratchet: `tests/test_issue1353_function_reference_etymology_offline.py`.
3. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md`.

**Out of scope:** Operations code; `MIGRATION_GUIDE` / `API_ISSUES`; live LCM (docs-only).

## Verification plan

- `python3 -m pytest tests/test_issue1353_function_reference_etymology_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)