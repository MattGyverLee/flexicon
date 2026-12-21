# Issue #1158 -- lex-lead ruling

**Date:** 2026-12-19  
**Issue:** #1158 (P3) -- document 4.14.0 variant `ILexEntryRef` owner-entry sync (#884-#1041)

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync homograph issues have PRs #1087, #1097, #1099)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1158** (this run; no open PR)

## RULING (binding)

1. Append a **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` covering the #826 variant sync slice:
   - #884 RS GUID list keys (snake_case wire names)
   - #886 / #888 / #1029-#1035 / #1037 / #1039 / #1041 owner-entry fields
   - apply delegation to `LexEntryOperations` with `ws_map` / `fill_gaps`
   - brief LexEntry `NOT_COPIED` homograph vs variant `HomographNumber` note (#941 / #1037)
2. **CHANGELOG:** no edit required (release note gap tracked separately as #1102).
3. Offline ratchet: `tests/test_issue1158_migration_variant_sync_offline.py`
4. **Out of scope:** behaviour changes; live LCM (docs-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1158_migration_variant_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)