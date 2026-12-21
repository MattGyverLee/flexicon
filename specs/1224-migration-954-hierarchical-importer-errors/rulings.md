# Issue #1224 -- lex-lead ruling

**Date:** 2026-12-20  
**Branch:** fix/1224-migration-954-importer-errors

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (e.g. #1086/#1096/#1098 have open PRs #1087/#1097/#1099)
- Filed and selected **P3 #1224**: `MIGRATION_GUIDE` #954 section omits HierarchicalImporter error classification (#934 / #954)

## RULING (binding)

1. Extend the existing **issue #954** migration section (do not duplicate a second top-level #954 heading).
2. Document `is_import_data_error`, `IMPORT_DATA_ERRORS`, no `RuntimeError.__cause__` unwrap, and propagation of programming errors.
3. Offline ratchet on required fragments in `docs/MIGRATION_GUIDE.md`.
4. Live LCM: **N/A** (docs-only).

**Out of scope:** Changing importer or merge behaviour; #1182 homograph NOT_COPIED migration (open PR #1183).

## Verification

```text
python -m pytest tests/test_issue1224_migration_954_hierarchical_importer_errors_offline.py -m "not requires_live_project" -q
```

Evidence: `specs/1224-migration-954-hierarchical-importer-errors/evidence/offline-1224.md`