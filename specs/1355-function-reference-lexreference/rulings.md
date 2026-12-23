# Issue #1355 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0**/**P1**/**P2**/**P3** **bug** issues without an open PR: **none** (no open `bug` issues).
- Filed and selected **P3 #1355** (new): `FUNCTION_REFERENCE` has no `LexReferenceOperations`
  catalog for shipped `project.LexReferences`.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy.

## RULING (binding)

1. Add `### LexReferenceOperations` under **Phase 2** with catalog rows for relation-type CRUD,
   reference CRUD, target helpers, complex-form navigation, and the sync trio; document
   `owner_guid` / `targets_rs` (no `ReferenceTypeRA` on `ILexReference`).
2. Offline ratchet: `tests/test_issue1355_function_reference_lexreference_offline.py`.
3. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md`.

**Out of scope:** Operations code; `MIGRATION_GUIDE` / `API_ISSUES`; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1355_function_reference_lexreference_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)