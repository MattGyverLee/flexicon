# Issue #1088 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1088 (P3) -- `[Unreleased]` CHANGELOG omits merged **#1084** fix

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086 has open PR #1087)
- Open **P3** without PR: **none**; **#984** (upstream-watch) ignored (untrusted author github-actions)
- Filed and selected **P3 #1088** (CHANGELOG gap for #1084 on `main`)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Add a **Fixed** bullet under `[Unreleased]` in `CHANGELOG.md` for **#1084**,
   aligned with PR #1085 commit message: merge `update_object` CompareTo gate
   honours `translation_guid_replacements` like `DiffEngine`.
2. Place the bullet adjacent to **#1080** / **#1082** sync release notes.
3. Offline AST ratchet: `tests/test_issue1088_changelog_1084_offline.py` pins the
   presence of the #1084 heading in `CHANGELOG.md`.

**Out of scope:** Code changes (#1084 already on `main`); live LCM (docs-only).

## Verification plan

- Offline: `python -m unittest tests.test_issue1088_changelog_1084_offline -v`
- Live: N/A per lex-lead ruling (docs-only)