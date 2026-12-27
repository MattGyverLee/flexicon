# Issue #1360 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0**/**P1**/**P2**/**P3** **bug** issues without an open PR: **none** (no open `bug` issues).
- Filed and selected **P3 #1360** (new): `FUNCTION_REFERENCE` has no `ConfidenceOperations`
  catalog for shipped `project.Confidence`.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy. **#984** (upstream-watch bot) ignored.

## RULING (binding)

1. Add `### ConfidenceOperations` under **Phase 11** with catalog rows for inherited
   possibility-list CRUD, notebook usage query, `GetGlossesWithConfidence` rejection,
   `GetDefault`, sync export, and cross-link to `DataNotebook` confidence setters.
2. Offline ratchet: `tests/test_issue1360_function_reference_confidence_offline.py`.
3. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md`.

**Out of scope:** Operations code; `MIGRATION_GUIDE` / `API_ISSUES`; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1360_function_reference_confidence_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)