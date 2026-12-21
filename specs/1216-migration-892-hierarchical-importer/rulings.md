# Issue #1216 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1216 (P3) -- MIGRATION_GUIDE omits #892 HierarchicalImporter construction

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** bugs without an open PR: **none** (#984 upstream-watch excluded;
  other open doc issues paired with open PRs)
- Filed and selected **P3 #1216** (docs; #892 shipped, documented in CHANGELOG
  but absent from MIGRATION_GUIDE)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` for **#892**:
   - Construction no longer raises `TypeError` (`MergeOperations` takes only
     the target project).
   - GUID resolution uses `FLExProject.Object(guid)`; unknown GUIDs surface as
     importer result errors, not silent `None`.
   - `import_related` honours `validate_references` like `import_with_dependencies`.
   - Short pointer that non-dry-run owned-object creation still has gaps (#932).
2. Add offline unittest ratchet
   `tests/test_issue1216_migration_892_hierarchical_importer_offline.py`.

**Out of scope:** Runtime code (landed with #892); live LCM (docs-only).

## Verification plan

- Offline: `python -m unittest tests.test_issue1216_migration_892_hierarchical_importer_offline -v`
- Live: **N/A** (documentation only)