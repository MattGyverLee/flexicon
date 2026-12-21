# Issue #1154 -- lex-lead ruling

**Date:** 2026-12-19  
**Issue:** #1154 (P3) -- document 4.14.0 `LCMObjectWrapper` assignment write-through (#968)

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Selected **P3 #1154** (filed this run; no open PR)

## RULING (binding)

1. Append a **Behaviour change** section at the bottom of
   `docs/MIGRATION_GUIDE.md` describing #968: wrapper assignment writes through,
   shadow assignment was a silent data-loss trap, unknown public names raise
   `AttributeError`, `_`-prefixed wrapper state unchanged.
2. Include before/after examples using a concrete wrapper property (adjacency /
   disabled pattern from architecture docs).
3. **CHANGELOG:** no edit required (Already documents #968 under `[Unreleased]`).
4. Offline ratchet: `tests/test_issue1154_migration_968_wrapper_setattr_offline.py`
   asserts required anchors in the migration section.
5. **Out of scope:** behaviour changes; live LCM (docs-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1154_migration_968_wrapper_setattr_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)