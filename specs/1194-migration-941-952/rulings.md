# Issue #1194 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1194 (P3) -- MIGRATION_GUIDE omits #941/#952 `copy_properties` behaviour

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1096/#1098 have open fix PRs)
- Selected **#1194** (P3, no open PR; filed this run for trusted gap)

## RULING (binding)

1. Append a **Behaviour change** section to `docs/MIGRATION_GUIDE.md` at the bottom
   documenting 4.14.0 `MergeOperations.copy_properties`:
   - Routes source `GetSyncableProperties` through target `ApplySyncableProperties`
     with `fill_gaps=False` and optional `ws_map` (#941).
   - Allomorph `MorphTypeRA` from GUID strings (#952); stem/affix class mismatch
     skipped with WARNING.
   - Intentional skips: `HomographNumber`, `None` and `""` (no clearing target).
   - `ApplySyncableProperties` errors propagate; `create_object` deletes on failure.
2. Add offline ratchet `tests/test_issue1194_migration_941_952_copy_properties_offline.py`
   anchoring on the section heading and key phrases.
3. Evidence file `specs/1194-migration-941-952/evidence/offline-1194.md` with offline command.

**Out of scope:** Re-running live LCM tests; editing `API_ISSUES_CATEGORIZED.md` (#1116+ track);
duplicating #1114 `ws_map` / translation Guid sections beyond a one-line cross-reference.

## Verification plan

- Offline: `python -m pytest tests/test_issue1194_migration_941_952_copy_properties_offline.py -q`
- Live: N/A (docs only)
- Evidence: `specs/1194-migration-941-952/evidence/offline-1194.md`