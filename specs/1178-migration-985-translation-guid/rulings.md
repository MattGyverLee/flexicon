# Issue #1178 -- lex-lead ruling

**Date:** 2026-12-20  
**HEAD:** `main` @ 41721433  
**Issue:** #1178 (P3) -- document 4.14.0 #985 translation Guid-stable example apply

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (code fixes have open PRs)
- Open **P3** bugs without an open PR: **none** trusted (#984 upstream-watch ignored)
- Filed and selected **P3 #1178** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for **#985**:
   ``GetSyncableProperties`` exports per-row ``Guid`` on ``TranslationsOC``;
   ``ApplySyncableProperties`` matches by GUID (update / create / remove) instead
   of clear-and-recreate.
2. Before/after examples: cross-project sync payload shape; same-project copy
   (strip ``Guid`` keys first); ``FP_ParameterError`` when a payload ``Guid``
   is already owned elsewhere; rows without ``Guid`` still accepted.
3. Note legacy examples may show GUID-only drift until re-synced; point to
   **#995** / **#1082** for CompareTo / diff filtering siblings **#1148**,
   **#1140** / **#1008** for create-row recovery.
4. Offline ratchet: `tests/test_issue1178_migration_985_translation_guid_offline.py`.

**Out of scope:** Live LCM (docs-only); CHANGELOG dedupe (#1092).

## Verification plan

- `python -m pytest tests/test_issue1178_migration_985_translation_guid_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)