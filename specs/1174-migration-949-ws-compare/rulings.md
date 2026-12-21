# Issue #1174 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `417214338a989d21443fe0dc4c7449e891ed5674`  
**Issue:** #1174 (P3) -- MIGRATION_GUIDE omits #949 / #976 cross-project writing-system compare

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (code fixes have open PRs)
- Filed and selected **P3 #1174** (#949 / #976 behaviour on `main`; trustworthy author cursor)

Untrusted issues (for example **#984** from github-actions) ignored per automation policy.

## RULING (binding)

**Problem:** Callers upgrading to 4.14.0 may not know diff fallback and
`FieldMatchStrategy` compare multistrings per writing-system handle (#949),
not via each project's default WS, and that ``ws_map`` remaps ws Ids when the
same tag uses different handles (#976 on `main`). This is the read/compare
foundation before **#1064** / **#1074** engine plumbing.

**Fix:**

1. Append **Behaviour Change: cross-project multistring compare (issues #949 / #976, 4.14.0)**
   to `docs/MIGRATION_GUIDE.md` with before/after narrative and `ws_map` example.
2. Offline ratchet `tests/test_issue1174_migration_949_ws_compare_offline.py`
   pinning required fragments.
3. Evidence `specs/1174-migration-949-ws-compare/evidence/offline-1174.md`.

**Out of scope:** Live LCM; duplicating full **#1114** API surface list (pointer
only); **#1074** CompareTo reconciliation detail (pointer only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1174_migration_949_ws_compare_offline.py -m "not requires_live_project" -q`
- Live: **N/A** (docs-only)