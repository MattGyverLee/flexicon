# Issue #1039 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** `fix/1039-variant-donotpublish` from `origin/fix/1037-variant-homograph` (`e164b2de`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005)
- Open **P2** bugs without an open PR: **none** (open P2 bugs each have open PRs)
- Selected **P2 #1039** (new this run): `GetSyncableProperties` on **ILexEntryRef** omits owning-entry **DoNotPublishInRC** / **DoNotShowMainEntryInRC** -- sibling slice from **#1037** out-of-scope.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. In **GetSyncableProperties**, emit **DoNotPublishInRC** and **DoNotShowMainEntryInRC** as `frozenset` of publication GUID strings from `_GetTypedOwner(variant)`, including empty frozensets when the collection is empty (match **LexEntryOperations**). Tag the block with `issue #1039` in comments.
2. In **ApplySyncableProperties**, pop both keys from `remaining_props` before the ref-level base loop; after other owner-entry keys (#886–#1037), include each RC key in `owner_entry_props` when present in `props` (use `"Key" in props` so empty frozensets round-trip) and delegate to **LexEntryOperations.ApplySyncableProperties** with the same `ws_map` / `fill_gaps`.
3. Do not change **GetTypeSyncableProperties**, ILexEntryRef RS keys (#884), or **ImportResidue** on the owning entry in this PR.

**Out of scope:** **ImportResidue** and any further LexEntry-only sync keys not yet mirrored on variant refs; live proof on cloud when FieldWorks absent (`FAIL: unverified`).

## Verification plan

- Offline: `python3 -m pytest tests/operations/test_issue1039_variant_donotpublish_sync_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1039_variant_donotpublish_sync_live.py -m requires_live_project -q` on `target_sandbox`.