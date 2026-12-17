# Issue #1041 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** `fix/1041-variant-importresidue` from `origin/fix/1039-variant-donotpublish` (`6d83dbc4`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005; #1012 is enhancement)
- Open **P2** bugs without an open PR: **none** (labeled bugs #998 has PR #1025)
- Selected **P2 #1041** (new this run): `GetSyncableProperties` on **ILexEntryRef** omits owning-entry **ImportResidue** -- sibling slice from **#1039** out-of-scope.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. In **GetSyncableProperties**, emit **ImportResidue** as `{ws_id: text}` via `_ReadTsStringByWs(owner.ImportResidue)` when the owner has the field; otherwise `{}`. Match **LexEntryOperations** (#957). Tag the block with `issue #1041` in comments.
2. In **ApplySyncableProperties**, pop **ImportResidue** from `remaining_props` before the ref-level base loop; when `"ImportResidue" in props`, include it in `owner_entry_props` and delegate to **LexEntryOperations.ApplySyncableProperties** with the same `ws_map` / `fill_gaps`.
3. Do not change **GetTypeSyncableProperties**, ILexEntryRef RS keys, or other LexEntry-only keys not yet mirrored in this PR.

**Out of scope:** Comment/Bibliography/LiteralMeaning gaps if absent from the stacked branch; live proof on cloud when FieldWorks absent (`FAIL: unverified`).

## Verification plan

- Offline: `python3 -m pytest tests/operations/test_issue1041_variant_importresidue_sync_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1041_variant_importresidue_sync_live.py -m requires_live_project -q` on `target_sandbox`.