# Issue #1206 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1206 (P3) -- MIGRATION_GUIDE omits #1007 CompareToDifferences contract

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (closed #1007 code fix; no open migration issue)
- Filed and selected **P3 #1206** (docs; cursor automation author)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy (#984 upstream-watch excluded).

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` documenting **#1007**:
   - `CompareTo()` returns `CompareToDifferences`; keys are always `{prop: (v1, v2)}`.
   - Guid-only metadata is on `differences.guid_only_keys`, not a magic dict key.
   - Safe iteration idiom vs legacy `__guid_only_keys__` pitfall.
2. Cross-link **#1082** (substantive-diff gate) and **#995** without duplicating
   their sections.
3. Add offline unittest ratchet
   `tests/test_issue1206_migration_1007_compareto_differences_offline.py`.

**Out of scope:** Runtime code changes; live LCM (docs-only).

## Verification plan

- Offline: `python3 -m unittest tests.test_issue1206_migration_1007_compareto_differences_offline -v`
- Live: **N/A** (documentation only)