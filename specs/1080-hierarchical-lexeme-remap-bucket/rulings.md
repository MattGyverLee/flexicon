# Issue #1080 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1080 (P2) -- lexeme-form import skips translation Guid remap bucket reset

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (#1074/#1076/#1078 each have open PRs)
- Filed and selected **P2 #1080** this run

## RULING (binding)

1. Extract the shared prelude from `create_object` / `update_object` into
   `MergeOperations.begin_per_object_translation_guid_capture(target_ops)`:
   clear `_last_update_translation_guid_replacements` and
   `_discard_ops_translation_guid_replacements`.
2. Call it on the `HierarchicalImporter` lexeme-form path immediately before
   `copy_properties`.
3. Do not change cumulative `GetTranslationGuidReplacements()` semantics.

**Out of scope:** #1078 create `SyncChange.details` wiring (open PR #1079);
live LCM on cloud agent.

## Verification plan

- Offline: `python -m pytest flexicon/sync/tests/test_hierarchical_lexeme_remap_bucket_1080.py tests/test_issue1080_hierarchical_lexeme_remap_offline.py -m "not requires_live_project" -q`
- Live: **FAIL: unverified** (no FieldWorks on cloud agent)