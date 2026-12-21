# Issue #1104 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086–#1102 each have open PRs)
- Filed and selected **P3 #1104** (new): `[Unreleased]` omits merged #826 grammar / entry-type sync slice (#872–#882)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Under `[Unreleased]` → **Fixed**, add one bullet summarizing the #826 completion slice (#872–#882). Cite `#872`, `#876`, and `#882` explicitly; group #874, #878, and #880 in prose (no six duplicate paragraphs).
2. Do not duplicate variant owner-entry notes (#1102 / #884–#1041) or merge-path homograph bullets (#1086/#1098).
3. Offline ratchet: `tests/test_issue1104_changelog_826_sync_offline.py` asserts the new entry lives under `[Unreleased]` and names `GetSyncableProperties` plus `#872` and `#882`.

**Out of scope:** Live LCM (docs-only); homograph / changelog dedupe work owned by sibling issues.

## Verification plan

- `python3 -m pytest tests/test_issue1104_changelog_826_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A