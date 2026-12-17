## Problem

`HierarchicalImporter` treats a source lexeme-form `MoForm` as a copy onto the target entry's existing `LexemeFormOA` instead of calling `MergeOperations.create_object` (#939). That path calls `copy_properties` directly.

`MergeOperations.create_object` and `update_object` reset `_last_update_translation_guid_replacements` and discard lingering per-apply remap state on the target ops before any copy (#1071). The lexeme-form shortcut does not, so `GetLastUpdateTranslationGuidReplacements()` can still hold the **previous** imported object's remaps when the lexeme copy is a no-op (target already matches) or does not mint new translation rows.

Downstream: per-create `SyncChange.details["translation_guid_replacements"]` (#1071 / #1078 sibling) and any consumer of the last-update bucket can attribute the wrong object's remaps to the lexeme-form create.

## Expected

Lexeme-form import uses the same per-object remap capture prelude as `create_object` / `update_object`.

## Priority

**P2** -- wrong remap metadata on a narrower import path; run-level cumulative map from `_record_translation_guid_replacements` is unaffected when no apply runs.

Part of the translation-Guid thread (#1012, #1071).