# Issue #1257 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1257-datanotebook-icmmedia` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** labeled bugs without an open PR: **none**
- **Filed and selected P3 #1257** — DataNotebook `MediaFilesOS` / FUNCTION_REFERENCE
  still teach `ICmFile` after #828; pronunciation rows fixed in #1253 / PR #1254
  explicitly left notebook out of scope.

All other trusted open bugs already have open PRs. Issue #984 (upstream-watch,
`app/github-actions`) ignored per automation policy.

## RULING (binding)

1. **Scope:** `docs/FUNCTION_REFERENCE.md` DataNotebook media rows plus
   `GetMediaFiles` / `AddMediaFile` / `RemoveMediaFile` docstrings in
   `DataNotebookOperations.py` only. Do not change media linking implementation
   (no factory wrap in this task).
2. Document Category 8 / #828: `MediaFilesOS` yields **`ICmMedia`**; removal accepts
   HVO per #682; `project.Media` remains the **`ICmFile`** catalog API.
3. Add `tests/test_issue1257_datanotebook_icmmedia_ratchet.py` banning restored
   ICmFile-only membership language on these surfaces.
4. **Live LCM:** N/A (docs + docstrings only). Offline gate:
   `python -m pytest tests/test_issue1257_datanotebook_icmmedia_ratchet.py -m "not requires_live_project" -q`

## Verdict

**GO** -- minimal documentation alignment with #828.