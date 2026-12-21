# Issue #1200 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1200 (P3) -- MIGRATION_GUIDE omits #1082 CompareTo `guid_only_keys`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1200** (docs; trustworthy author app/cursor automation)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy (#984 upstream-watch from github-actions excluded).

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` documenting **#1082**:
   - `CompareTo()` can attach `guid_only_keys` on its differences mapping.
   - `DiffEngine` and `MergeOperations.update_object` ignore drift that is only
     in those keys via `compareto_has_substantive_differences()`.
   - Interaction with `translation_guid_replacements` (#1012) before the
     guid-only short-circuit.
2. Include before/after integrator mental model: false MODIFIED / spurious
   `copy_properties` when only guid-only properties drifted pre-#1082.
3. Cross-link **#1012**, **#1019**, **#1074** without duplicating their full text.
4. Add offline unittest ratchet
   `tests/test_issue1200_migration_1082_guid_only_offline.py` scoped to the new
   section anchor string.

**Out of scope:** Runtime code changes; live LCM (docs-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1200_migration_1082_guid_only_offline.py -q`
- Live: **N/A** (documentation only)