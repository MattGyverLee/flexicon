# Issue #1128 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1128** (new): `docs/MIGRATION_GUIDE.md` omits **4.14.0**
  guidance for C4 grammar **`SpecGuid`** export/apply (#998, #1026, #1068).

Untrusted open issues ignored per automation policy. **#1126** / PR **#1127**
covers the same runtime slice in `API_ISSUES_CATEGORIZED.md`; this fix targets
integrator-facing migration text only.

## RULING (binding)

1. Append a **4.14.0** section to `MIGRATION_GUIDE.md` documenting optional
   `SpecGuid` on legacy flat-list `Features` export and apply via
   `_ApplyFeatureStrucSpecMap` (#998, #1026, #1068).
2. Include a before/after payload example (do not strip `SpecGuid` when
   round-tripping).
3. Offline ratchet: `tests/test_issue1128_migration_spec_guid_offline.py` scoped
   to the new section heading.

**Out of scope:** API_ISSUES (#1126); live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1128_migration_spec_guid_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)