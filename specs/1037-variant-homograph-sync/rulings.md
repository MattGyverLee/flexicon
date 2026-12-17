# Issue #1037 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** fix/1037-variant-homograph from `origin/fix/1035-variant-restrictions` (`8da0d811`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005)
- Open **P2** bugs without an open PR: **none** (#998/#1026/#1029/#1031/#1033/#1035 each have open PRs)
- Selected **P2 #1037** (new this run): `GetSyncableProperties` on **ILexEntryRef** omits owning-entry **HomographNumber** -- sibling slice from **#1035** out-of-scope / **#826**.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. In **GetSyncableProperties**, when the typed owner entry has **HomographNumber**, emit the scalar int matching **LexEntryOperations** (`item.HomographNumber`). Tag the block with `issue #1037` in comments.
2. In **ApplySyncableProperties**, treat **HomographNumber** like other owner-entry keys: exclude it from `remaining_props` and from the ref-level base loop; after ref scalars / RS rebuild (#884) and optional multistring owner keys (#886/#888/#1029/#1031/#1033/#1035), include **HomographNumber** in the combined `owner_entry_props` delegation to **LexEntryOperations.ApplySyncableProperties** on `_GetTypedOwner(variant)` with the same `ws_map` / `fill_gaps`. Use `"HomographNumber" in props` so **0** round-trips.
3. Do not change **GetTypeSyncableProperties**, ILexEntryRef RS keys (#884), or **DoNotPublishInRC** / **DoNotShowMainEntryInRC** on the owning entry in this PR.

**Out of scope:** **DoNotPublishInRC** / **DoNotShowMainEntryInRC** (next siblings); live proof on cloud when FieldWorks absent (`FAIL: unverified`).

## Verification plan

- Offline: `python -m pytest tests/operations/test_issue1037_variant_homograph_sync_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1037_variant_homograph_sync_live.py -m requires_live_project -q` on `target_sandbox`.