# Issue #1255 -- lex-lead ruling

**Date:** 2026-12-21  
**Branch:** fix/1255-function-reference-media-ops

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (all code bugs already have open PRs)
- **Filed and selected P3 #1255** — `docs/FUNCTION_REFERENCE.md` **MediaOperations**
  rows confuse LinkedFiles **`ICmFile`** catalog helpers with pronunciation
  **`ICmMedia`** wrappers (#828)

## RULING (binding)

1. **Scope:** `docs/FUNCTION_REFERENCE.md` **MediaOperations** section only
   (`GetAll`, `Create`, `GetInternalPath`, `GetLabel`, `SetLabel` rows).
2. **Contract:** Document `ICmFileRepository`, `ICmFileFactory`, `ICmFile`
   (`InternalPath`, `Description` multi-string for labels). Do **not** document
   `ICmMediaFactory` or `ICmMedia.Label` on `project.Media.*` — those belong to
   pronunciation `MediaFilesOS` (#828, #1253).
3. **Ratchet:** Offline unittest forbids `ICmMediaFactory` / `ICmMedia.Label` on
   these MediaOperations rows.
4. **Out of scope:** `PronunciationOperations` media rows (#1253 PR #1254);
   DataNotebook media (separate LCM surface); code changes to
   `MediaOperations.py`.

## Verification plan

- Offline:
  `python -m pytest tests/test_issue1255_function_reference_media_ops_ratchet.py -m "not requires_live_project" -q`
- Live: **N/A** (documentation only)