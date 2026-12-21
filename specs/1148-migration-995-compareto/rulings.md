# Issue #1148 -- lex-lead ruling

**Date:** 2026-12-19  
**HEAD:** `main` @ `41721433`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted open defects each have open PRs)
- Filed and selected **P3 #1148** (new): `docs/MIGRATION_GUIDE.md` omits 4.14.0 migration for
  `ExampleOperations.CompareTo` ``guid_only_keys`` (#995)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per
automation policy (open **#984** from `github-actions` skipped).

## RULING (binding)

1. Append **Behaviour change: `ExampleOperations.CompareTo` flags translation Guid-only drift
   (#995, 4.14.0)** to `docs/MIGRATION_GUIDE.md` after the existing 4.14.0 `MergeOperations`
   section (same anchor as other cron migration slices), documenting:
   - ``TranslationsOC`` rows that differ only by per-row GUID (same text and type per index)
   - ``CompareTo`` still returns ``is_diff=True``; property listed on
     ``differences.guid_only_keys``; ``differences.items()`` unchanged (#1007)
   - When Guid drift is explained by a prior apply/import, combine with
     ``translation_guid_replacements`` (#1012) on sync compare gates (#1082)
2. Before/after for a caller that treated every ``CompareTo`` difference as a merge update.
3. Offline ratchet: `tests/test_issue1148_migration_995_compareto_offline.py`.

**Out of scope:** Live LCM (docs-only); changing CompareTo behaviour.

## Verification plan

- `python -m unittest tests.test_issue1148_migration_995_compareto_offline -v`
- Live: N/A