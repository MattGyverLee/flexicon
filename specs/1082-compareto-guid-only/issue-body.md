## Problem

`Operations.CompareTo()` marks properties whose only drift is nested translation-row
Guids via ``CompareToDifferences.guid_only_keys`` (``ExampleOperations`` since #1007).
Sync callers are supposed to ignore those properties when deciding whether to merge.

``DiffEngine._compare_objects`` only suppresses guid-only ``TranslationsOC`` drift when
``translation_guid_replacements`` explains the row-identity change (#1012). With no
remap map, compare still reports **MODIFIED** even though every non-Guid field matches.

``MergeOperations.update_object`` ignores ``guid_only_keys`` entirely: when CompareTo
returns differences that are only guid-only, it still runs ``copy_properties``, which
can regenerate translation rows and churn Guids unnecessarily.

## Expected

Treat a CompareTo payload with only ``guid_only_keys`` entries as unchanged for merge
and diff reporting (same semantics as #1012 when remaps explain the drift).

## Priority

**P2** -- spurious merge work on a sync apply path; narrower than #1074/#1076 ws_map
false positives but same symptom class (unnecessary ``copy_properties``).

Sibling to **#1007**, **#1012**, **#1076**. Lex-lead cron discovery 2026-12-18.