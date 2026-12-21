# Issue #1106 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086–#1104 each have open PRs)
- Filed and selected **P3 #1106** (new): `[Unreleased]` omits merged **#998/#1025**
  C4 ``SpecGuid`` apply preservation and **#1048/#1057** shared translation-row
  compare helper

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy. **#984** (upstream-watch bot) is informational,
not a flexicon defect.

## RULING (binding)

1. Under `[Unreleased]` → **Fixed**, add:
   - One bullet for **#998** / **#1025** ``SpecGuid`` apply on C4 feature-spec
     rows (cite #998; mention #1025 in prose). Place adjacent to the existing
     #1068 export bullet without merging the two into one paragraph.
   - One bullet for **#1048** / **#1057**
     ``translation_rows_equal_modulo_guid`` (cite #1048).
2. Do not restate #1012 / #1082 Guid-only drift mechanics beyond a short cross-ref
   if needed; those bullets already own that story.
3. Offline ratchet: ``tests/test_issue1106_changelog_998_1048_offline.py``.

**Out of scope:** Live LCM (docs-only); sibling changelog PRs (#1090–#1105).

## Verification plan

- ``python -m pytest tests/test_issue1106_changelog_998_1048_offline.py -m "not requires_live_project" -q``
- Live: N/A