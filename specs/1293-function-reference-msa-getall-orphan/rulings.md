# Issue #1293 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1293** (new): `FUNCTION_REFERENCE.md` `MSAOperations`
  omits `GetAll` and `RemoveOrphaned` (#206).

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add two catalog entries at the top of the `MSAOperations` method list (before
   `CreateStem`), matching existing **Replaces:** style: `GetAll` →
   `MorphoSyntaxAnalysesOC` / `MSACollection`; `RemoveOrphaned` → sense +
   morph-bundle retention and `RemoveOrphanedResult`.
2. Offline ratchet: `tests/test_issue1293_function_reference_msa_getall_orphan_offline.py`.

**Out of scope:** Live LCM (docs-only); `CHANGELOG.md` / `MIGRATION_GUIDE.md`.

## Verification plan

- `python -m pytest tests/test_issue1293_function_reference_msa_getall_orphan_offline.py -m "not requires_live_project" -q`
- Live: N/A