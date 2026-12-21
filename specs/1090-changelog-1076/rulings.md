# Issue #1090 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1090 (P3) -- `[Unreleased]` CHANGELOG omits merged **#1076** fix

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086 has open PR #1087)
- Open **P3** without PR: **none** (#1088 has open PR #1089); **#984** ignored (github-actions)
- Filed and selected **P3 #1090** (CHANGELOG gap for #1076 on `main`)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Add a **Fixed** bullet under `[Unreleased]` in `CHANGELOG.md` for **#1076**:
   merge `update_object` CompareTo gate honours `ws_map` like `DiffEngine` (#1074).
2. Place the bullet immediately after the **#1074** unreleased entry.
3. Offline AST ratchet: `tests/test_issue1090_changelog_1076_offline.py` pins the
   presence of the #1076 heading in `CHANGELOG.md`.

**Out of scope:** Code changes (#1076 already on `main`); live LCM (docs-only).

## Verification plan

- Offline: `python -m unittest tests.test_issue1090_changelog_1076_offline -v`
- Live: N/A per lex-lead ruling (docs-only)