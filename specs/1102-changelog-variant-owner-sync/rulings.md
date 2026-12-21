# Issue #1102 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086–#1098 each have open PRs)
- Filed and selected **P3 #1102** (new): `[Unreleased]` omits merged variant **ILexEntryRef** owner-entry sync (#884–#1041)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Under `[Unreleased]` → **Fixed**, add one bullet summarizing `VariantOperations` owner-entry sync delegation (#826 / #884–#1041). Cite `#884`, `#1037`, and `#1041` explicitly; group intervening slices in prose (no ten duplicate paragraphs).
2. Do not rewrite the legacy `#941` HomographNumber sub-bullet here (#1100 owns that wording).
3. Offline ratchet: `tests/test_issue1102_changelog_variant_owner_sync_offline.py` asserts the new entry lives under `[Unreleased]` and names `VariantOperations` plus `#1037`.

**Out of scope:** Live LCM (docs-only); homograph merge-path fixes (#1086/#1098).

## Verification plan

- `python -m pytest tests/test_issue1102_changelog_variant_owner_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A