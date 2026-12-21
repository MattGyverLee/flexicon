# Issue #1265 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `main` @ `ed6ceb53`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted #828 media defects each have open PRs)
- Filed and selected **P3 #1265** (new): `docs/MIGRATION_GUIDE.md` #828 section omits
  DataNotebook / `IRnGenericRec.MediaFilesOS` `ICmMedia` contract

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored
per automation policy (open **#984** from `github-actions` skipped). Stale trusted issues
**#1126**, **#1128**, **#1132** already fixed on `main` with merged PRs and offline ratchets.

## RULING (binding)

1. Extend the existing **#828** migration section with a **Notebook records
   (`IRnGenericRec`)** subsection:
   - `MediaFilesOS` holds **`ICmMedia`**; `MediaFileRA` points at LinkedFiles **`ICmFile`**.
   - `project.DataNotebook.GetMediaFiles` returns **`ICmMedia`** elements (not catalog files).
   - `AddMediaFile(record, icmfile)` wraps a catalog **`ICmFile`** in **`ICmMedia`** (#1259).
   - `RemoveMediaFile` accepts **`ICmMedia`**, HVO, or referenced **`ICmFile`** (same family as pronunciations).
   - Short pointer to `docs/API_ISSUES_CATEGORIZED.md` Category 8.
2. Do not duplicate the full #1259 implementation narrative; migration guide only.
3. Offline ratchet: `tests/test_issue1265_migration_datanotebook_828_offline.py`.

**Out of scope:** Code changes in `DataNotebookOperations` (PR **#1260** for #1259);
`LinkMediaFile` on pronunciations (PR **#1264** for #1263).

## Verification plan

- `python3 -m pytest tests/test_issue1265_migration_datanotebook_828_offline.py -m "not requires_live_project" -q`
- Live: N/A (documentation only)