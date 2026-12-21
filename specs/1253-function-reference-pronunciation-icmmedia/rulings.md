# Issue #1253 -- lex-lead ruling

**Date:** 2026-12-21  
**Branch:** fix/1253-function-reference-pronunciation-icmmedia

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (rollup #1098 has PR #1099;
  #1086 has PR #1238)
- **Filed and selected P3 #1253** — `docs/FUNCTION_REFERENCE.md` pronunciation
  media rows lacked post-#828 `ICmMedia` typing (siblings #1249/#1251 cover
  operations guides only)

## RULING (binding)

1. **Scope:** `docs/FUNCTION_REFERENCE.md` Phase 8 `PronunciationOperations`
   media entries only.
2. **Contract:** Document `ICmMedia` list/return types for `GetMediaFiles` and
   `AddMediaFile`; document `RemoveMediaFile` accepts `ICmMedia`, HVO, or
   referenced `ICmFile`; add a short #828 pointer to `MIGRATION_GUIDE.md`.
3. **Ratchet:** Offline unittest forbids pre-#828 untyped/`ICmFile`-only
   pronunciation media rows in `FUNCTION_REFERENCE.md`.
4. **Out of scope:** DataNotebook `MediaFilesOS` rows (notebook records may
   still surface `ICmFile` per LCM); code changes to `PronunciationOperations`.

## Verification plan

- Offline:
  `python -m pytest tests/test_issue1253_function_reference_pronunciation_icmmedia_ratchet.py -m "not requires_live_project" -q`
- Live: **N/A** (documentation only)