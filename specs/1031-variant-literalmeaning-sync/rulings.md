# Issue #1031 -- lex-lead ruling

**Date:** 2026-12-16  
**HEAD:** fix/1031-variant-literalmeaning from origin/main

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005; #1012 is enhancement)
- Open **P2** bugs without an open PR: **none** on main (#998/#1026/#1029 each have open PRs)
- Selected **P2 #1031** (new this run): `GetSyncableProperties` on **ILexEntryRef** omits owning-entry **LiteralMeaning** -- sibling slice from **#1029** out-of-scope / **#826**.

Untrusted open issues (#984 upstream-watch, etc.) ignored per automation policy.

## RULING (binding)

1. In **GetSyncableProperties**, emit **LiteralMeaning** as a `{ws_id: text}` dict read from the owning entry's **LiteralMeaning** IMultiString (non-empty alts only, `normalize_text`), matching **LexEntryOperations** shape.
2. In **ApplySyncableProperties**, pop **LiteralMeaning** before the base loop; after ref scalars / RS rebuild, include **LiteralMeaning** in the `owner_entry_props` batch delegated to **LexEntryOperations.ApplySyncableProperties** on `_GetTypedOwner(variant)` with the same `ws_map` / `fill_gaps`.
3. Tag the **LiteralMeaning** emission block with `issue #1031` in comments.
4. Do not change Comment/Bibliography (#1029 / PR #1030), CitationForm (#888), or RS keys (#884) in this PR.

**Out of scope:** SummaryDefinition, Restrictions (remaining #826 entry multistrings on variants); live proof in cloud when FieldWorks absent (`FAIL: unverified`).

## Verification plan

- Offline: `python -m pytest tests/operations/test_issue1031_variant_literalmeaning_sync_offline.py -m "not requires_live_project" -q`
- Live: `FLEXLIBS_REQUIRE_LIVE=1 python -m pytest tests/operations/test_issue1031_variant_literalmeaning_sync_live.py -m requires_live_project -q` on `target_sandbox`.