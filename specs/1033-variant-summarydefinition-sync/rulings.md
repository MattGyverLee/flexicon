# Issue #1033 -- lex-lead ruling

**Date:** 2026-12-17  
**HEAD:** fix/1033-variant-summarydefinition from `origin/main` (`b9fe83e0`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005)
- Open **P2** bugs without an open PR: **none** (#998/#1026/#1029/#1031 each have open PRs)
- Selected **P2 #1033** (new this run): `GetSyncableProperties` on **ILexEntryRef** omits owning-entry **SummaryDefinition** -- sibling slice from **#1031** out-of-scope / **#826**.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. In **GetSyncableProperties**, emit **SummaryDefinition** as a `{ws_id: text}` dict read from the owning entry's **SummaryDefinition** IMultiString (non-empty alts only, `normalize_text`), matching **LexEntryOperations** shape.
2. In **ApplySyncableProperties**, pop **SummaryDefinition** before the base loop; after ref scalars / RS rebuild (#884) and optional **LexemeForm** / **CitationForm** (#886/#888), delegate **SummaryDefinition** to **LexEntryOperations.ApplySyncableProperties** on `_GetTypedOwner(variant)` with the same `ws_map` / `fill_gaps`. Combine with other owner-entry keys in one delegation when present.
3. Tag the **SummaryDefinition** emission block with `issue #1033` in comments.
4. Do not change **GetTypeSyncableProperties**, ILexEntryRef RS keys (#884), **Comment** / **Bibliography** (#1029), **LiteralMeaning** (#1031), or **Restrictions** in this PR.

**Out of scope:** **Restrictions** (next sibling); live proof on cloud when FieldWorks absent (`FAIL: unverified`).

## Verification plan

- Offline: `python -m pytest tests/operations/test_issue1033_variant_summarydefinition_sync_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1033_variant_summarydefinition_sync_live.py -m requires_live_project -q` on `target_sandbox`.