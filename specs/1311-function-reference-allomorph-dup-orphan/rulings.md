# Issue #1311 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0/P1/P2 bug** issues without an open PR: **none** (no open `bug` issues)
- Open **P2** `ready-for-agent` items are **enhancements** (#1274-#1280); skipped
- Open documentation slices **#1283-#1309** already have open PRs; skipped
- Filed and selected **P3 #1311**: Phase 11 `AllomorphOperations` omits #646 `Duplicate` and
  #231 `RemoveOrphaned` catalog rows

**#984** (upstream-watch bot) ignored per automation policy.

## RULING (binding)

1. After morph-type entries under Phase 11 `AllomorphOperations`, add:
   - `Duplicate` with factory dispatch, #646 HVO `insert_after`, and `deep` no-op note
   - `RemoveOrphaned` with #231 duplicate-lexeme / invalid-stale scope and result type
2. Offline ratchet:
   `tests/test_issue1311_function_reference_allomorph_dup_orphan_offline.py`

**Out of scope:** code, `CHANGELOG` / `MIGRATION_GUIDE`, live LCM.

## Verification plan

- `python -m pytest tests/test_issue1311_function_reference_allomorph_dup_orphan_offline.py -m "not requires_live_project" -q`
- Live: N/A