# Issue #1222 -- lex-lead ruling

**Date:** 2026-12-20  
**Branch:** fix/1222-migration-flexlibs2 from origin/main  
**Tracks:** #240 (shipped alias shim; v5.0.0 removal documented in code; migration doc gap)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Selected **P3 #1222** (new this run): `MIGRATION_GUIDE` omits `flexlibs2` →
  `flexicon` migration before v5.0.0 alias removal

## RULING (binding)

1. Append a **v5.0.0 boundary** section to `docs/MIGRATION_GUIDE.md` explaining:
   - `flexlibs2` is inbound-only for legacy scripts; library internals must use
     `flexicon` only (#240 ratchet).
   - Submodule imports resolve to the same objects as `flexicon.*` (identity).
   - Removal timeline: v5.0.0; use `python -W error::DeprecationWarning` to find
     remaining imports.
2. Add offline ratchet `tests/test_issue1222_migration_flexlibs2_offline.py`.
3. Evidence: `specs/1222-migration-flexlibs2/evidence/offline-1222.md`.

**Out of scope:** Changing the shim, deprecation warnings, or v5 removal date.

## Verification plan

- Offline: `python -m pytest tests/test_issue1222_migration_flexlibs2_offline.py -m "not requires_live_project" -q`
- Live LCM: not required (docs-only).