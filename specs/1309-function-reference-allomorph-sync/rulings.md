# Issue #1309 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2 bug** issues without an open PR: **none** (no open `bug` issues)
- Open **P2** `ready-for-agent` items are **enhancements** (#1274-#1280); skipped
- Open documentation slices **#1283-#1307** already have open PRs; skipped
- Filed and selected **P3 #1309**: Phase 11 `AllomorphOperations` omits #251
  `GetSyncableProperties` / `ApplySyncableProperties` / `CompareTo` catalog rows

**#984** (upstream-watch bot) ignored per automation policy.

## RULING (binding)

1. After morph-type entries under Phase 11 `AllomorphOperations`, add one combined
   sync catalog entry documenting #251 export/apply and `CompareTo` pairing (affix-only
   `MsEnvFeatures` key-pair called out).
2. Offline ratchet:
   `tests/test_issue1309_function_reference_allomorph_sync_offline.py`

**Out of scope:** code, `CHANGELOG` / `MIGRATION_GUIDE`, live LCM.

## Verification plan

- `python -m pytest tests/test_issue1309_function_reference_allomorph_sync_offline.py -m "not requires_live_project" -q`
- Live: N/A