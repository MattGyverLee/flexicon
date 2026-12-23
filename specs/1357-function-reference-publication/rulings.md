# Issue #1357 -- lex-lead ruling

**Date:** 2026-12-23  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0**/**P1**/**P2**/**P3** **bug** issues without an open PR: **none** (no open `bug` issues).
- Filed and selected **P3 #1357** (new): `FUNCTION_REFERENCE` has no `PublicationOperations`
  catalog for shipped `project.Publications`.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy.

## RULING (binding)

1. Add `### PublicationOperations` under **Phase 12** with catalog rows for hierarchical CRUD,
   layout helpers (documenting Abbreviation / SortKey / SortKey2 / Comment / list-order default
   semantics), and inherited sync/compare from `PossibilityItemOperations`.
2. Offline ratchet: `tests/test_issue1357_function_reference_publication_offline.py`.
3. Minimal `[Unreleased]` → **Documentation** bullet in `CHANGELOG.md`.

**Out of scope:** Operations code; `MIGRATION_GUIDE` / `API_ISSUES`; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1357_function_reference_publication_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)