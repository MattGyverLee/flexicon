# Issue #1411 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open typing slices each have open PRs)
- Filed and selected **P2 #1411** (new): `PossibilityListOperations.pyi` lists phantom generic CRUD
  and `GetGUID` and omits list/item/hierarchy helpers defined on `PossibilityListOperations`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Rewrite `flexicon/code/Lists/PossibilityListOperations.pyi` so public method names match
   `PossibilityListOperations.py` (twenty-eight methods on the class).
2. Offline ratchet: `tests/test_issue1411_possibility_list_operations_pyi_ratchet.py` -- AST
   parity on public methods; stub must not list `GetGUID` or phantom generic CRUD.
3. Minimal `CHANGELOG.md` [Unreleased] **Fixed** bullet for #1411.

**Out of scope:** Live LCM (typing-only); no `FUNCTION_REFERENCE.md` / `MIGRATION_GUIDE.md`
edits in this slice.

## Verification plan

- `python -m pytest tests/test_issue1411_possibility_list_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A