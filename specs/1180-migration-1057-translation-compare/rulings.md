# Issue #1180 -- lex-lead ruling

**Date:** 2026-12-20  
**HEAD:** `main` @ 41721433  
**Issue:** #1180 (P3) -- document 4.14.0 #1057 translation-row compare helpers

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted sync defects have open PRs)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1180** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for custom CompareTo /
   diff callers:
   - `CompareToDifferences.guid_only_keys` (**#995**, **#1007**);
   - `compareto_has_substantive_differences` vs cosmetic Guid drift (**#1082**);
   - public `translation_rows_equal_modulo_guid` (**#1057**, **#1048**) instead of
     ad hoc row compares or private `ExampleOperations` helpers.
2. Before/after examples: naive ``differences.items()`` loop that still works;
   filtering `guid_only_keys`; using the shared row helper when comparing raw
   `TranslationsOC` lists.
3. Point to `flexicon.sync` / migration siblings **#1148** (guid_only_keys) and
   **#1122** (merge `update_object` gates).

**Out of scope:** Live LCM; CHANGELOG #1106 bullet (separate issue / PR).

## Verification plan

- `python -m pytest tests/test_issue1180_migration_1057_translation_compare_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)