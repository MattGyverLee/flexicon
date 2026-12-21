# Issue #1208 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1208 (P3) -- MIGRATION_GUIDE omits #970 ws_id payload shape

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** bugs without an open PR: **none** (#984 upstream-watch excluded; not actionable code)
- Filed and selected **P3 #1208** (docs; extends #957 / open #1156 with #970 fields)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` documenting **#970**:
   - `PronunciationOperations.GetSyncableProperties` returns `CVPattern` and
     `Tone` as `{ws_id: text}` (`{}` when empty), not plain `str`.
   - `DataNotebookOperations.GetSyncableProperties` returns record `Title` in
     the same shape.
   - `ApplySyncableProperties` writes those dicts in the resolved writing
     system (plain `str` still accepted as legacy on apply, as for #957).
2. Cross-link **#957** and open migration issue **#1156** without duplicating
   their LexSense / LexEntry / Example field list.
3. Add offline unittest ratchet
   `tests/test_issue1208_migration_970_ws_id_shape_offline.py`.

**Out of scope:** Runtime code changes (#970 landed in PR #982); live LCM
(docs-only).

## Verification plan

- Offline: `python -m unittest tests.test_issue1208_migration_970_ws_id_shape_offline -v`
- Live: **N/A** (documentation only)