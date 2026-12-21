## Problem

`docs/MIGRATION_GUIDE.md` has no 4.14.0 guidance for **#1060**: `SelectiveImport` now accepts an optional ``sync_engine``, always owns a pair-scoped engine when omitted, and copies ``MergeOperations`` translation-row Guid remaps onto both ``SyncResult.translation_guid_replacements`` and the engine's cumulative map after ``import_new_objects`` / ``import_by_filter``.

Before **#1060**, selective import dropped merger remaps, so a follow-on ``SyncEngine.compare()`` could still report unexplained ``TranslationsOC`` Guid drift even when the import had regenerated identities (#1046 / #1012).

Sibling **#1114** / PR **#1115** covers ``ws_map`` and remap surfaces broadly; **#1168** / PR **#1169** covers per-create ``SyncChange.details`` (#1078). Neither explains the **#1060** selective-import engine hand-off and default ``sync_engine`` construction (#1051 parity for hierarchical import is a separate slice).

## Expected

Append a 4.14.0 section at the bottom of `MIGRATION_GUIDE.md` with before/after examples for sharing ``sync_engine`` across import and compare, reading ``result.translation_guid_replacements``, and an offline ratchet so the section cannot disappear silently.

## Priority

**P3** — documentation only; no runtime behaviour change.

## Related

#1046, #1051, #1060, #1078, #1114, #1168