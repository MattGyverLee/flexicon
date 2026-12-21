# Issue #1267 -- lex-lead ruling

**Date:** 2026-12-21  
**Branch:** `cursor/issue-1267` from `origin/main` @ 29e203b0

## Triage (cron)

- Open **P0/P1/P2** bugs without an open PR: **none**
- Open **P3** without PR: **#984** (`app/github-actions`, upstream-watch) ignored per
  automation policy; **#1265** has open PR **#1266** (MIGRATION_GUIDE slice)
- **Filed and selected P3 #1267** — `CHANGELOG.md` 4.13.1 documents #828 pronunciation
  media only; omits `DataNotebookOperations` / #1259

## RULING (binding)

1. **Scope:** `CHANGELOG.md` 4.13.1 section only — breaking-change callout and one
   **Fixed** bullet after the existing pronunciation #828 entry.
2. **Contract:** Name `DataNotebookOperations`, `ICmMedia` on `MediaFilesOS`,
   `MediaFileRA`, issues **#828** and **#1259**. No code or other doc files.
3. **Ratchet:** `tests/test_issue1267_changelog_datanotebook_828_offline.py`
4. **Out of scope:** `MIGRATION_GUIDE` DataNotebook subsection (**#1265** / PR **#1266**),
   `FUNCTION_REFERENCE` / docstrings (**#1257**), implementation (**#1259** merged).

## Verification plan

- Offline:
  `python -m pytest tests/test_issue1267_changelog_datanotebook_828_offline.py -m "not requires_live_project" -q`
- Live: **N/A** (documentation only)

## Verdict

**GO** — minimal release-notes parity for notebook record media under #828.