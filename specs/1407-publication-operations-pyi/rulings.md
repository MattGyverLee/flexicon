# Issue #1407 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open typing slices each have open PRs)
- Filed and selected **P2 #1407** (new): `PublicationOperations.pyi` lists `GetGUID` and omits
  publication layout/division/default helpers defined on `PublicationOperations`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Rewrite `flexicon/code/Lists/PublicationOperations.pyi` so public method names match
   `PublicationOperations.py` (seventeen methods on the class, including overridden `GetAll`).
2. Offline ratchet: `tests/test_issue1407_publication_operations_pyi_ratchet.py` -- AST
   parity on public methods; stub must not list `GetGUID`.
3. Minimal `CHANGELOG.md` [Unreleased] **Fixed** bullet for #1407.

**Out of scope:** Live LCM (typing-only); no `FUNCTION_REFERENCE.md` / `MIGRATION_GUIDE.md`
edits in this slice.

## Verification plan

- `python3 -m pytest tests/test_issue1407_publication_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A