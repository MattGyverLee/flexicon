## Problem

`docs/MIGRATION_GUIDE.md` has no 4.14.0 guidance for **#985**: `ExampleOperations.GetSyncableProperties` now exports a ``Guid`` on each ``TranslationsOC`` row, and ``ApplySyncableProperties`` matches translations by that GUID (update in place, create missing, remove extras) instead of clearing the collection and recreating every row under new identities.

Before **#985**, every sync apply wiped translation Guids, so cross-project example sync and round-trips produced unexplained ``TranslationsOC`` drift and broke callers that assumed stable row identities.

Sibling **#1114** / PR **#1115** covers ``translation_guid_replacements`` broadly; **#1140** / PR **#1141** covers **#1008** create-row Guid recovery; **#1148** / **#1149** covers **#995** ``guid_only_keys`` on ``CompareTo``. None explains the **#985** apply contract (GUID-stable merge, clash handling, same-project copy).

## Expected

Append a 4.14.0 section at the bottom of `MIGRATION_GUIDE.md` with before/after examples for payload shape, same-project copy (strip ``Guid``), and clash errors, plus an offline ratchet so the section cannot disappear silently.

## Priority

**P3** — documentation only; no runtime behaviour change.

## Related

#985, #995, #1008, #1012, #1082, #1114, #1140, #1148