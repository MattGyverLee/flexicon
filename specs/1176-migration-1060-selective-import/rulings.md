# Issue #1176 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ worktree creation  
**Issue:** #1176 (P3) -- document 4.14.0 #1060 `SelectiveImport` sync_engine remap hand-off

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (code fixes have open PRs)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1176** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for **#1060**:
   optional ``sync_engine`` on ``SelectiveImport.__init__``; default pair-scoped
   ``SyncEngine`` when omitted; ``SyncResult.translation_guid_replacements`` and
   cumulative ``sync_engine.translation_guid_replacements`` updated after both
   public import methods via ``_finalize_translation_guid_replacements``.
2. Before/after examples: import then ``compare()`` on the same engine; passing a
   shared ``SyncEngine`` across selective import and sync (#1046).
3. Cross-link sibling slices **#1114**, **#1166** / **#1046**, **#1168** / **#1078**.
4. Offline ratchet: `tests/test_issue1176_migration_1060_selective_sync_engine_offline.py`.

**Out of scope:** Live LCM (docs-only); CHANGELOG dedupe (#1092).

## Verification plan

- `python -m pytest tests/test_issue1176_migration_1060_selective_sync_engine_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)