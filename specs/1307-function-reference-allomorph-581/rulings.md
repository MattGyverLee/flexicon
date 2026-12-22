# Issue #1307 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2 bug** issues without an open PR: **none**
- Open **P2** `ready-for-agent` items are **enhancements** (#1274-#1280); skipped
- Open documentation slices **#1283-#1305** already have open PRs; skipped
- Filed and selected **P3 #1307**: Phase 11 `AllomorphOperations` omits #581
  `GetOwningEntry` / `GetRequiredFeatures` / `SetRequiredFeatures` catalog rows

**#984** (upstream-watch bot) ignored per automation policy.

## RULING (binding)

1. After morph-type entries under Phase 11 `AllomorphOperations`, add:
   - `GetOwningEntry` with `OwnerOfClass` climb vs pronunciation one-hop note
   - #581 affix-only `MsEnvFeaturesOA` contract
   - `GetRequiredFeatures` / `SetRequiredFeatures` rows (`MakeFeatStruc` round-trip)
2. Offline ratchet:
   `tests/test_issue1307_function_reference_allomorph_581_offline.py`

**Out of scope:** code, `CHANGELOG` / `MIGRATION_GUIDE`, live LCM.

## Verification plan

- `python3 -m pytest tests/test_issue1307_function_reference_allomorph_581_offline.py -m "not requires_live_project" -q`
- Live: N/A