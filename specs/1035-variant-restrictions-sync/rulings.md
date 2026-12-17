# Issue #1035 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** fix/1035-variant-restrictions from `origin/fix/1033-variant-summarydefinition` (`44c135fc`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005)
- Open **P2** bugs without an open PR: **none** (#998/#1026/#1029/#1031/#1033 each have open PRs)
- Selected **P2 #1035** (new this run): `GetSyncableProperties` on **ILexEntryRef** omits owning-entry **Restrictions** -- sibling slice from **#1033** out-of-scope / **#826**.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. In **GetSyncableProperties**, emit **Restrictions** as a `{ws_id: text}` dict read from the owning entry's **Restrictions** IMultiString (non-empty alts only, `normalize_text`), matching **LexEntryOperations** shape.
2. In **ApplySyncableProperties**, pop **Restrictions** before the base loop; after ref scalars / RS rebuild (#884) and optional **LexemeForm** / **CitationForm** (#886/#888) / **SummaryDefinition** (#1033), delegate **Restrictions** to **LexEntryOperations.ApplySyncableProperties** on `_GetTypedOwner(variant)` with the same `ws_map` / `fill_gaps`. Combine with other owner-entry keys in one delegation when present.
3. Tag the **Restrictions** emission block with `issue #1035` in comments.
4. Do not change **GetTypeSyncableProperties**, ILexEntryRef RS keys (#884), **Comment** / **Bibliography** (#1029), **LiteralMeaning** (#1031), **SummaryDefinition** (#1033), or publication RC fields in this PR.

**Out of scope:** **HomographNumber** and **DoNotPublishInRC** / **DoNotShowMainEntryInRC** on the owning entry (next siblings); live proof on cloud when FieldWorks absent (`FAIL: unverified`).

## Verification plan

- Offline: `python -m pytest tests/operations/test_issue1035_variant_restrictions_sync_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1035_variant_restrictions_sync_live.py -m requires_live_project -q` on `target_sandbox`.