# Issue #1100 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `fix/1100-changelog-941-homograph` from `main` (`41721433`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted sync/changelog issues each have open PRs; #1098→#1099)
- Filed and selected **P3 #1100** (new): `[Unreleased]` #941 `NOT_COPIED` changelog overgeneralizes `HomographNumber` vs Variant #1037 payloads / #1086 merge gap.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Under the existing `#941 / #952` Fixed bullet in `CHANGELOG.md`, replace the blanket `HomographNumber` "Not copied" phrasing with text that:
   - Keeps LexEntry merge skip (target-local numbering).
   - Notes Variant refs emit owning-entry `HomographNumber` (#1037).
   - Notes merge `NOT_COPIED` still drops variant homograph on `main` until #1086 / #1098 land (no claim that behaviour is already fixed).
2. Do **not** change `flexicon.sync` or Operations code in this PR.
3. Add an offline unittest ratchet under `tests/test_issue1100_changelog_941_homograph_offline.py`.

**Out of scope:** Implementing #1086 / #1098 merge fixes (open PR #1099); dedupe #1012 Added (#1092→#1093) or #1076/#1084 Fixed bullets (#1090/#1094 PRs).

## Verification plan

- Offline: `PYTHONPATH=. python3 tests/test_issue1100_changelog_941_homograph_offline.py`
- Live: N/A (docs-only)
- Evidence: `specs/1100-changelog-941-homograph/evidence/offline-1100.md`