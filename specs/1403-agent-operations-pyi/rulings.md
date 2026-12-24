# Issue #1403 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open slices each have open PRs)
- Filed and selected **P2 #1403** (new): `AgentOperations.pyi` lists `GetGUID` and omits
  most runtime public methods on `AgentOperations`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Rewrite `flexicon/code/Lists/AgentOperations.pyi` so public method names match
   `AgentOperations.py`; document overridden CRUD, sync snapshot, and human/parser helpers.
2. Offline ratchet: `tests/test_issue1403_agent_operations_pyi_ratchet.py` — AST
   parity on public methods; stub must not list `GetGUID`.
3. Minimal `CHANGELOG.md` [Unreleased] **Fixed** bullet for #1403.

**Out of scope:** Live LCM (typing-only); no `FUNCTION_REFERENCE.md` / `MIGRATION_GUIDE.md`
edits in this slice.

## Verification plan

- `python3 -m pytest tests/test_issue1403_agent_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A