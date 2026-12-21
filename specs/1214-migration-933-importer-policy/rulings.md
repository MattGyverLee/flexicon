# Issue #1214 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1214 (P3) -- MIGRATION_GUIDE omits #933 / #934 / #927

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** bugs without an open PR: **none** (#984 upstream-watch excluded;
  #1086-#1212 paired with open PRs)
- Filed and selected **P3 #1214** (docs; #933 / #934 / #927 shipped, documented in
  CHANGELOG / API_ISSUES but absent from MIGRATION_GUIDE)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` documenting **#933**, **#934**, and **#927**:
   - Resolver map corrections (MSA vs POS, removed bogus entries, cast-before-read,
     construction-time `ValueError` on unreadable suffixes).
   - Importer records only `IMPORT_DATA_ERRORS`; programming errors propagate;
     relationship to #954 typed merge errors.
   - Dry runs use `num_would_create` / `would_create()`, not `num_skipped`.
   - `import_related(config=...)` honours `allow_cycles` / `validate_all`;
     cycle messages and logs are ASCII.
2. Add offline unittest ratchet
   `tests/test_issue1214_migration_933_importer_policy_offline.py`.

**Out of scope:** Runtime code (landed with #933-#934 / #927); live LCM (docs-only).

## Verification plan

- Offline: `python -m unittest tests.test_issue1214_migration_933_importer_policy_offline -v`
- Live: **N/A** (documentation only)