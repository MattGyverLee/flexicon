# Issue #1409 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open typing slices each have open PRs)
- Filed and selected **P2 #1409** (new): `TranslationTypeOperations.pyi` lists `GetGUID` and omits
  translation-type abbreviation/WS/predefined-type helpers defined on `TranslationTypeOperations`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational.

## RULING (binding)

1. Rewrite `flexicon/code/Lists/TranslationTypeOperations.pyi` so public method names match
   `TranslationTypeOperations.py` (twelve methods on the class).
2. Offline ratchet: `tests/test_issue1409_translation_type_operations_pyi_ratchet.py` -- AST
   parity on public methods; stub must not list `GetGUID`.
3. Minimal `CHANGELOG.md` [Unreleased] **Fixed** bullet for #1409.

**Out of scope:** Live LCM (typing-only); no `FUNCTION_REFERENCE.md` / `MIGRATION_GUIDE.md`
edits in this slice.

## Verification plan

- `python3 -m pytest tests/test_issue1409_translation_type_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A