# Issue #1188 -- lex-lead ruling

**Date:** 2026-12-20  
**Branch:** fix/1188-migration-937

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1188** (`#937` AdhocProhibition wrapper surface absent from MIGRATION_GUIDE)

## RULING (binding)

1. Append one 4.14.0 **Behaviour change** section to `docs/MIGRATION_GUIDE.md` for **#937**:
   document the real LCM-backed wrapper properties, the removed fictional members,
   and the supported `ProhibitionCollection` / `items` read pattern.
2. Cross-reference **#967** in the same section: `MorphRuleOperations.GetName` /
   `SetName` / `GetDescription` / `SetDescription` no longer raise on morpheme or
   allomorph prohibitions (empty string / no-op).
3. Point to `docs/USAGE_PROHIBITIONS.md` and `tests/test_adhoc_prohibition_contract.py`
   as the contract lock; do not duplicate the full member table.
4. Offline ratchet: `tests/test_issue1188_migration_937_adhoc_prohibition_offline.py`.

**Out of scope:** Reopening #937 code paths; live LCM (docs-only); #967-only section.

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1188_migration_937_adhoc_prohibition_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1188-migration-937-adhoc-prohibition/evidence/offline-1188.md`