# Issue #1249 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1249-pronunciation-usage-icmmedia` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Open **P3** without an open PR: **#1249** (filed this run -- pronunciation usage
  guide still types media as `ICmFile` after #828)

All other trusted open bugs already have open PRs.

## RULING (binding)

1. **Scope:** `docs/operations/PRONUNCIATION_OPERATIONS_USAGE.md` only. Runtime code
   and `PronunciationOperations` docstrings already match #828.
2. Align media sections with `docs/MIGRATION_GUIDE.md`: `GetMediaFiles` /
   `AddMediaFile` surface `ICmMedia`; path via `MediaFileRA`; `RemoveMediaFile`
   accepts `ICmMedia`, HVO, or `ICmFile`.
3. Correct the stale "file is NOT copied" note (implementation copies via
   `CopyToProject`).
4. Add `tests/test_issue1249_pronunciation_usage_icmmedia_ratchet.py`.
5. **Live LCM:** N/A (docs only). Offline gate:
   `python -m pytest tests/test_issue1249_pronunciation_usage_icmmedia_ratchet.py -m "not requires_live_project" -q`

## Verdict

**GO** -- documentation-only fix with ratchet.