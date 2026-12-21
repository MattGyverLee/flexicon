# Issue #1126 -- lex-lead ruling

**Date:** 2026-12-18  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1126** (new): `docs/API_ISSUES_CATEGORIZED.md` **#955 / #956 / #957**
  section omits **#998 / #1026 / #1068** C4 `SpecGuid` export and apply on grammar
  feature-structure sync wire.

Untrusted open issues ignored per automation policy. **#1106** / PR **#1107**
covers CHANGELOG `[Unreleased]` bullets for the same runtime slice; this fix
updates the categorized behaviour ledger only.

## RULING (binding)

1. Add one bullet under **Issues #955 / #956 / #957** documenting C4 `SpecGuid`
   on closed/complex feature-spec rows and flat-list `Features` export (#998,
   #1026, #1068).
2. Offline ratchet: `tests/test_issue1126_api_issues_spec_guid_offline.py` scoped
   to the `#955 / #956 / #957` section.

**Out of scope:** CHANGELOG (#1106); live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1126_api_issues_spec_guid_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)