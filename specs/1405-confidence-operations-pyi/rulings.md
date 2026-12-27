# Issue #1405 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open slices each have open PRs)
- Filed and selected **P2 #1405** (new): `ConfidenceOperations.pyi` lists `GetGUID` and omits
  domain public methods on `ConfidenceOperations`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Rewrite `flexicon/code/Lists/ConfidenceOperations.pyi` so public method names on the
   class match `ConfidenceOperations.py` (`GetAnalysesWithConfidence`,
   `GetGlossesWithConfidence`, `GetDefault`).
2. Offline ratchet: `tests/test_issue1405_confidence_operations_pyi_ratchet.py` — AST
   parity on public methods; stub must not list `GetGUID`.
3. Minimal `CHANGELOG.md` [Unreleased] **Fixed** bullet for #1405.

**Out of scope:** Live LCM (typing-only); no `FUNCTION_REFERENCE.md` / `MIGRATION_GUIDE.md`
edits in this slice.

## Verification plan

- `python3 -m pytest tests/test_issue1405_confidence_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A