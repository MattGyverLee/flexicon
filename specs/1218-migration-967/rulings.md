# Issue #1218 -- lex-lead ruling

**Date:** 2026-12-20  
**Branch:** fix/1218-migration-967 @ main 41721433

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** from untrusted authors without an open PR: **none** (#984 upstream-watch ignored)
- Filed and selected **P3 #1218** (`#967` ad hoc prohibition Name/Description semantics absent from MIGRATION_GUIDE)

## RULING (binding)

1. Append one 4.14.0 **Behaviour change** section to `docs/MIGRATION_GUIDE.md` for **#967**:
   document empty-string getters and no-op setters on morpheme/allomorph ad hoc
   prohibitions; note grammatical `MoAdhocProhibGr` is unchanged.
2. Cross-reference **#937** briefly for wrapper `name` / `description` alignment;
   do not duplicate the full AdhocProhibition member table (that is **#1188**).
3. Point to existing behaviour tests and live evidence:
   `tests/operations/test_issue967_adhoc_prohibition_name_offline.py`,
   `specs/issue-967/evidence/live-967.md`.
4. Offline ratchet: `tests/test_issue1218_migration_967_adhoc_prohibition_name_offline.py`.

**Out of scope:** Reopening #967 code; live LCM (docs-only); #937-only migration (open PR #1189).

## Verification plan

- Offline: `python -m pytest tests/test_issue1218_migration_967_adhoc_prohibition_name_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A
- Evidence: `specs/1218-migration-967/evidence/offline-1218.md`