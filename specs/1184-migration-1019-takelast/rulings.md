# Issue #1184 -- lex-lead ruling

**Date:** 2026-12-20  
**HEAD:** `main` @ 41721433  
**Issue:** #1184 (P3) -- document 4.14.0 #1019 TakeLast vs GetLast translation Guid remap

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1184** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for **#1019**:
   ``TakeLastTranslationGuidReplacements`` returns and **clears** the per-apply
   remap bucket; ``GetLastTranslationGuidReplacements`` is non-destructive until
   merge paths consume it.
2. Before/after examples: read remaps immediately after a **direct**
   ``ApplySyncableProperties``; do **not** rely on ``GetLast…`` after
   ``MergeOperations`` / ``SyncEngine`` (merge calls ``TakeLast…``); read
   ``SyncResult.translation_guid_replacements`` or merger state instead.
3. Cross-reference **#1047** stale-map discard at ``update_object`` start,
   **#1050** / migration **#1134** for thread-local reads, **#1114** for
   engine-level remap wiring.
4. Offline ratchet: `tests/test_issue1184_migration_1019_takelast_offline.py`.

**Out of scope:** Live LCM (docs-only); CHANGELOG dedupe (#1092).

## Verification plan

- `python -m pytest tests/test_issue1184_migration_1019_takelast_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)