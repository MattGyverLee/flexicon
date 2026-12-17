# Issue #1029 -- lex-lead ruling

**Date:** 2026-12-16  
**HEAD:** fix/1029-variant-comment-biblio from origin/main (`b9fe83e0`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005; #1012 is enhancement)
- Open **P2** bugs without an open PR: **none** (#998 has PR #1025; #1026 has PR #1027)
- Selected **P2 #1029** (new this run): `GetSyncableProperties` on **ILexEntryRef** omits owning-entry **Comment** and **Bibliography** -- sibling slice from **#888** out-of-scope / **#826**.

Untrusted open issues (#984 upstream-watch, etc.) ignored per automation policy.

## RULING (binding)

1. In **GetSyncableProperties**, emit **Comment** and **Bibliography** as `{ws_id: text}` dicts read from the owning entry's IMultiString fields (non-empty alts only, `normalize_text`), matching **LexEntryOperations** shape.
2. In **ApplySyncableProperties**, pop **Comment** / **Bibliography** before the base loop; after ref scalars / RS rebuild (#884) and optional **LexemeForm** / **CitationForm** (#886/#888), delegate to **LexEntryOperations.ApplySyncableProperties** on `_GetTypedOwner(variant)` with the same `ws_map` / `fill_gaps`. One combined delegation with all present keys is acceptable.
3. Tag the emission block with `issue #1029` in comments.
4. Do not change **GetTypeSyncableProperties**, ILexEntryRef RS keys, or **LiteralMeaning** (next #826 slice) in this PR.

**Out of scope:** Live proof in cloud when FieldWorks absent (`FAIL: unverified`).

## Verification plan

- Offline: `python -m pytest tests/operations/test_issue1029_variant_comment_bibliography_sync_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1029_variant_comment_bibliography_sync_live.py -m requires_live_project -q` on `target_sandbox`.
- Evidence: `specs/1029-variant-comment-bibliography-sync/evidence/live-1029.md`