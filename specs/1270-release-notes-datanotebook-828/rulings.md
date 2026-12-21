# Issue #1270 -- lex-lead ruling

**Date:** 2026-12-21  
**Branch:** `cursor/issue-1270` from `origin/main` @ 8518cdf5

## Triage (cron)

- Open **P0/P1/P2** bugs without an open PR: **none**
- Open **P3** without PR: **#984** (`app/github-actions`, upstream-watch) ignored per
  automation policy; **#1265** / **#1267** have open PRs **#1266** / **#1268**
- **Filed and selected P3 #1270** — `RELEASE_NOTES_v4.13.1.md` documents #828
  pronunciation media only; omits `DataNotebookOperations` / #1259

## RULING (binding)

1. **Scope:** `RELEASE_NOTES_v4.13.1.md` only — extend the #828 breaking-change
   bullet and add one **What changed for you** bullet after the pronunciation
   media entry.
2. **Contract:** Name `DataNotebookOperations`, `IRnGenericRec`, `ICmMedia` on
   `MediaFilesOS`, `MediaFileRA`, issues **#828** and **#1259**. No code,
   `CHANGELOG.md`, or `MIGRATION_GUIDE.md`.
3. **Ratchet:** `tests/test_issue1270_release_notes_datanotebook_828_offline.py`
4. **Out of scope:** CHANGELOG slice (**#1267** / PR **#1268**), MIGRATION_GUIDE
   (**#1265** / PR **#1266**), implementation (**#1259** merged).

## Verification plan

- Offline:
  `python -m pytest tests/test_issue1270_release_notes_datanotebook_828_offline.py -m "not requires_live_project" -q`
- Live: **N/A** (documentation only)

## Verdict

**GO** — user-facing release-summary parity for notebook record media under #828.