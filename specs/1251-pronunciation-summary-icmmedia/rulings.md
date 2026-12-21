# Issue #1251 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1251-pronunciation-summary-icmmedia` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** without an open PR: **#1251** (filed this run -- pronunciation
  operations **summary** still types media as `ICmFile`-only after #828)

All other trusted open bugs already have open PRs.

## RULING (binding)

1. **Scope:** `docs/operations/PRONUNCIATION_OPERATIONS_SUMMARY.md` only. Runtime
   code, `PronunciationOperations` docstrings, and `PRONUNCIATION_OPERATIONS_USAGE.md`
   are handled elsewhere (#1249 / #1250).
2. Align media bullets and import verification with `docs/MIGRATION_GUIDE.md`
   (#828): `MediaFilesOS` elements are `ICmMedia`; factory is `ICmMediaFactory`;
   `ICmFile` is the LinkedFiles path via `MediaFileRA`.
3. Add `tests/test_issue1251_pronunciation_summary_icmmedia_ratchet.py`.
4. **Live LCM:** N/A (docs only). Offline gate:
   `python -m pytest tests/test_issue1251_pronunciation_summary_icmmedia_ratchet.py -m "not requires_live_project" -q`

## Verdict

**GO** -- documentation-only fix with ratchet.