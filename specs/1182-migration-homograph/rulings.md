# Issue #1182 -- lex-lead ruling

**Date:** 2026-12-20  
**HEAD:** `main` @ 41721433  
**Issue:** #1182 (P3) -- document 4.14.0 homograph NOT_COPIED merge/compare (#1037/#1086/#1096)

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086 PR #1087, #1096 PR #1097 open)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1182** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 behaviour section to `docs/MIGRATION_GUIDE.md` covering:
   - **#941** ``NOT_COPIED`` / ``HomographNumber`` on LexEntry merge apply.
   - **#1037** Variant sync payload includes owning-entry ``HomographNumber``.
   - **#1086** Variant merge apply forwards homograph while LexEntry merge still
     skips it.
   - **#1096** ``compareto_has_merge_actionable_differences`` for custom diff
     callers (LexEntry homograph-only drift is non-actionable; Variant homograph
     stays actionable).
2. Before/after examples: manual CompareTo iteration vs engine gates; Variant
   payload field on ``GetSyncableProperties``.
3. Cross-links: **#1122** / **#1082** CompareTo gates; **#1120** API_ISSUES
   #941 section sibling.
4. Offline ratchet:
   `tests/test_issue1182_migration_homograph_not_copied_offline.py`.

**Out of scope:** Live LCM (docs-only); code fixes in #1087 / #1097.

## Verification plan

- `python -m pytest tests/test_issue1182_migration_homograph_not_copied_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)