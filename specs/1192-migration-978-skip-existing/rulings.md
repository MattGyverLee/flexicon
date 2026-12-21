# Issue #1192 -- lex-lead ruling

**Date:** 2026-12-20  
**Issue:** #1192 (P3) -- document #978 `skip_existing=False` owned-child idempotency

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** bugs without an open PR: **none** (trusted issues all claimed by open PRs)
- Filed and selected **P3 #1192** (#978 migration gap; author app/cursor)

## RULING (binding)

1. Append a 4.14.0 **Behaviour change** section to `docs/MIGRATION_GUIDE.md` for
   **#978**: with `DependencyConfig(skip_existing=False)`, a second hierarchical
   import must not duplicate allomorphs, pronunciations, or etymologies under an
   entry already in the target.
2. Explain default `skip_existing=True` vs non-default `False`, tie to source GUID
   `Create(guid=)` (#973), and point to `flexicon/sync/tests/test_importer_978.py`.
3. **Out of scope:** code changes; CHANGELOG edits (already in #972/#973 bullet);
   live LCM (docs-only); duplicating the full #972/#973 section (sibling PR #1153).

## Verification plan

- Offline: `tests/test_issue1192_migration_978_skip_existing_offline.py` ratchet
- Live: N/A (documentation only)