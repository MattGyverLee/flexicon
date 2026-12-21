# Issue #1212 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1212 (P3) -- MIGRATION_GUIDE omits #926 / #932 owned-object creation

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync/doc backlog items have open PRs)
- Open **P3** bugs without an open PR: **none** (#984 upstream-watch excluded; #1086-#1210 paired with open PRs)
- Filed and selected **P3 #1212** (docs; #926 / #932 shipped, documented in CHANGELOG /
  API_ISSUES but absent from MIGRATION_GUIDE)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` documenting **#926** and **#932**:
   - Owned types are created with `parent_obj` from the dependency graph.
   - `CREATE_STRATEGIES` replaces guessed `Create()` arguments; unsupported
     types and owned types without a parent raise `FP_ParameterError`.
   - Graph type names map to FLExProject accessors; GUID lookups use
     `cast_to_concrete`.
   - Lexeme form maps onto the entry's `LexemeFormOA`, not a duplicate
     allomorph; `create_blank_sense=False` when senses import with the entry.
   - `SyncEngine` / `SelectiveImport` callers that invoked owned `create_object`
     without a parent now get a clear error instead of an LCM failure.
2. Add offline unittest ratchet
   `tests/test_issue1212_migration_926_owned_create_offline.py`.

**Out of scope:** Runtime code (landed with #926 / #932); live LCM (docs-only).

## Verification plan

- Offline: `python -m unittest tests.test_issue1212_migration_926_owned_create_offline -v`
- Live: **N/A** (documentation only)