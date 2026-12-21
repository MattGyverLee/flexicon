# Issue #1144 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open defects each have open PRs)
- Filed and selected **P3 #1144** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for
  `VariantOperations.Delete` raising when the ref is absent from `EntryRefsOS`

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Behaviour change: `VariantOperations.Delete` rejects orphans (4.14.0)** to
   `docs/MIGRATION_GUIDE.md` after the existing 4.14.0 `MergeOperations` section, documenting:
   - Stale or non-member `ILexEntryRef` arguments used to no-op silently; now `FP_ParameterError`
   - Valid refs in `EntryRefsOS` behave as before
2. Examples focus on stale-handle scripts and optional membership guards.
3. Offline ratchet: `tests/test_issue1144_migration_variant_delete_offline.py`.

**Out of scope:** Live LCM (docs-only); other collection Delete semantics unchanged except as already shipped.

## Verification plan

- `python3 -m unittest tests.test_issue1144_migration_variant_delete_offline -v`
- Live: N/A