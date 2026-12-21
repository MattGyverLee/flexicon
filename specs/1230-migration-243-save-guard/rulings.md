# Issue #1230 -- lex-lead ruling

**Date:** 2026-12-21  
**Issue:** #1230 (P3) -- MIGRATION_GUIDE omits #243 SaveChanges / CloseProject contract

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open issues each have a
  matching open fix/* PR)
- Filed **#1230** (P3): migration guide gap for #243 session envelope / save guard

## RULING (binding)

1. Append one **Behaviour change** section at the bottom of `docs/MIGRATION_GUIDE.md`
   for issue **#243**: `SaveChanges()` refuses when `CurrentDepth > 0`
   (`FP_TransactionError`), `undoable=False` callers persist via `CloseProject()`,
   and owned-project `CloseProject()` guards `EndNonUndoableTask()` so `usm.Save()`
   still runs.
2. Cross-link the existing 4.14.0 `Transaction()` section and
   `docs/TRANSACTION_GUIDE.md` (#243 notes); do not duplicate the full guide.
3. Add offline unittest ratchet
   `tests/test_issue1230_migration_243_save_guard_offline.py` scoped to the new
   section anchor string.
4. **Out of scope:** behaviour changes to `FLExProject`; live LCM (docs-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1230_migration_243_save_guard_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1230-migration-243-save-guard/evidence/offline-1230.md`