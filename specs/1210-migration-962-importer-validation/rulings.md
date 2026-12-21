# Issue #1210 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1210 (P3) -- MIGRATION_GUIDE omits #962 importer default validation

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1086/#1096/#1098 have open fix PRs)
- Open **P3** bugs without an open PR: **none** (#984 upstream-watch excluded)
- Filed and selected **P3 #1210** (docs; #962 shipped, documented in CHANGELOG /
  API_ISSUES but absent from MIGRATION_GUIDE)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` documenting **#962**:
   - Default `validate_references=True` passes `importing_guids` from the
     importer dependency graph.
   - Validator checks POS behind the sense MSA, not the owned MSA object.
   - Note morph types still require pre-existing target objects.
   - Migration guidance to re-enable default validation and mention #953
     owner-chain import in passing.
2. Add offline unittest ratchet
   `tests/test_issue1210_migration_962_importer_validation_offline.py`.

**Out of scope:** Runtime code (#962 landed previously); live LCM (docs-only).

## Verification plan

- Offline: `python -m unittest tests.test_issue1210_migration_962_importer_validation_offline -v`
- Live: **N/A** (documentation only)