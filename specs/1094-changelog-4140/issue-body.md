## Problem

`[Unreleased]` in `CHANGELOG.md` (4.14.0) still has three release-note gaps on `main` after merged sync work:

1. **#1076** — `MergeOperations.update_object` CompareTo `ws_map` reconciliation (merged #1077) is not documented under **Fixed** (only the diff-path **#1074** bullet is present).
2. **#1084** — merge apply CompareTo `translation_guid_replacements` gate (merged #1085) is missing under **Fixed** (adjacent **#1082** bullet does not cover remap-aware apply).
3. **#1012 Added** bullet — duplicated/stacked paragraphs for `HierarchicalImporter` / `MergeOperations` / `#1046`–`#1047` plus an orphan ``payload ``Guid``` fragment (lines ~104–121).

## Expected

One coherent **Fixed** coverage for #1076 and #1084, and a single **Added** bullet for #1012 without duplicate paragraphs.

## Priority

**P3** — documentation / release hygiene only; runtime behaviour is already on `main`.

## Related

#1076, #1077, #1084, #1085, #1074, #1082, #1012