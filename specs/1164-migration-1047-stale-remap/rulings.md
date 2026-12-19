# Issue #1164 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`  
**Issue:** #1164 (P3) -- document 4.14.0 #1047 stale ops translation Guid remap discard on merge

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (sync homograph issues have open PRs)
- Open **P3** bugs without an open PR: **none** trusted until this run (#984 upstream-watch ignored)
- Filed and selected **P3 #1164** (new; no open PR)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Append a 4.14.0 section to `docs/MIGRATION_GUIDE.md` for **#1047**: `MergeOperations.update_object` / `begin_per_object_translation_guid_capture` discard leftover thread-local remap state on shared `ExampleOperations` before compare/copy.
2. Document the integrator fix: call `TakeLastTranslationGuidReplacements()` (or use `SyncEngine` / import cumulative maps) before manual merge when remaps must survive a prior direct apply.
3. Cross-reference sibling **#1114** for broader ws_map / `sync_engine` migration; cross-reference live test module for regression proof.
4. Offline ratchet: `tests/test_issue1164_migration_1047_stale_remap_offline.py` pins required fragments.

**Out of scope:** Live LCM (docs-only); CHANGELOG prose (owned by #1092 / #1106 family).

## Verification plan

- `python -m pytest tests/test_issue1164_migration_1047_stale_remap_offline.py -m "not requires_live_project" -q`
- Live: N/A