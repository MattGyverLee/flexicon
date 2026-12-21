# Issue #1160 -- lex-lead ruling

**Date:** 2026-12-19  
**Issue:** #1160 (P3) -- document 4.14.0 collection membership centralization (#893)

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync homograph issues have PRs #1087, #1097, #1099)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1160** (this run; no open PR)

## RULING (binding)

1. Append a **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` covering #893:
   - HVO-based membership via `Shared/collection_membership.Members` /
     `BaseOperations._Members`
   - not-found semantics by collection kind (OS/OC vs RC vs RS)
   - `require` before transaction, `remove` inside (validate-before-bracket)
   - `VariantOperations.Delete` now raises when not in `EntryRefsOS`
2. **CHANGELOG:** no edit required (already under `[Unreleased]` Changed).
3. Offline ratchet: `tests/test_issue1160_migration_collection_membership_offline.py`
4. **Out of scope:** behaviour changes; live LCM (docs-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1160_migration_collection_membership_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)