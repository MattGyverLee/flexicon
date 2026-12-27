# Issue #1279 -- lex-lead ruling

**Date:** 2026-12-23  
**Issue:** #1279 (P2) -- Text markup tag operations (`IStText.TagsOC` / `ITextTag`)

## Triage (cron)

- Open **P0** bugs without an open PR (trusted authors only): **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** without an open PR: **#1279** (MattGyverLee; #1274--#1278 have open or in-flight PRs except #1279)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add read/write text-markup tag APIs on **`TextOperations`** (`project.Texts`): `GetTags`, `GetTagDescriptor`, `GetTagDescriptors`, `AddTag` (alias `CreateTag`).
2. **Write path:** prefer `ITextTagFactory.CreateOnText` with `AnalysisOccurrence` endpoints; use `_CreateWithGuid` + manual `TagsOC` attach only when `guid=` is supplied.
3. Do not add a separate `TextTagOperations` class or new `FLExProject` property in this slice.
4. Tag `TagRA` must be resolved as `CmPossibility` (text-markup list item).

**Out of scope:** Sync export/compare for tags, paragraph-level `GetTags()` helpers, raw character-offset tagging without analysis indices.

## Verification plan

- Offline: `tests/operations/test_issue1279_text_tags_offline.py`
- Live: `tests/operations/test_issue1279_text_tags_live.py` with `FLEXLIBS_REQUIRE_LIVE=1` on Target sandbox
- Evidence: `specs/1279-text-tag-ops/evidence/offline-1279.md`, `live-1279.md`