# Issue #1549 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `bf286a2a`

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (open bug label queue empty)
- Filed and selected **P3 #1549** (`docs/MIGRATION_GUIDE.md` omits #1369
  `GetFieldShape` migration under umbrella #1274)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a **New: custom field shape metadata (`GetFieldShape`, 4.14.0)** section
   at the end of `docs/MIGRATION_GUIDE.md` covering pairing
   `GetAllFields` + `GetFieldShape` vs raw `GetDstClsId` / `GetFieldListRoot`.
2. Offline ratchet: `tests/test_issue1549_migration_guide_getfieldshape_offline.py`.
3. Minimal `CHANGELOG.md` entry under `[Unreleased]` → **Documentation**.

**Out of scope:** `CreateField` destination class (#1274); live LCM (docs-only).

## Verification plan

- `python3 -m pytest tests/test_issue1549_migration_guide_getfieldshape_offline.py -m "not requires_live_project" -q`
- Live: N/A