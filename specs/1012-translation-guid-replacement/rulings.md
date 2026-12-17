# Issue #1012 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** `fix/1012-sync-compare-remap` from `origin/main`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **#1012** (enhancement label; MattGyverLee reopened — sync compare dead wiring)
- Open **P2** labeled bugs without an open PR: **none** (variant #1029–#1041 each have open PRs; #998 has PR #1025)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. **`SyncEngine.sync`** accepts optional `translation_guid_replacements: Dict[str, str]` (payload translation `Guid` → target-assigned `Guid` from a prior sync / `SyncResult.translation_guid_replacements`).
2. **`sync` passes that map into `compare`** so the pre-sync diff treats `TranslationsOC` drift explained by prior remaps as unchanged (#1012 / `DiffEngine`).
3. Do not change `ExampleOperations.GetLastTranslationGuidReplacements` semantics, merger consume-after-record, or return types. Document the round-trip in `sync` docstring only.
4. Offline test: assert `sync` forwards the map to `compare` (mocked). No new live-only dependency for this slice.

**Out of scope:** HierarchicalImporter compare wiring (#1019 follow-up), private-attr consume refactor in merge_ops (QC note).

## Verification plan

- Offline: `python3 -m pytest flexicon/sync/tests/test_merge_ops_apply_syncable.py flexicon/sync/tests/test_issue1012_sync_compare_remap_offline.py -m "not requires_live_project" -q`
- Live: existing `tests/operations/test_issue1012_translation_guid_replacement_live.py` unchanged — **FAIL: unverified** on cloud agent when no FieldWorks.