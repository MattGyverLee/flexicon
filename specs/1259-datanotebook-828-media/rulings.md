# Issue #1259 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1259-datanotebook-828-media` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1259** this run)
- Open **P3** without PR: all trusted cursor-filed doc issues already have open PRs

Issue **#984** (upstream-watch, `app/github-actions`) ignored per automation policy.

## RULING (binding)

1. **Scope:** `DataNotebookOperations` media write path only --
   `AddMediaFile`, `RemoveMediaFile`, and private helper to resolve owned
   `ICmMedia` by HVO or catalog `ICmFile` (`MediaFileRA`, issues **#828**, **#682**).
2. On `AddMediaFile` with catalog **`ICmFile`**: create **`ICmMedia`** via
   `ICmMediaFactory`, set `MediaFileRA`, append to `MediaFilesOS` (do not append bare
   `ICmFile`).
3. On `AddMediaFile` with **`ICmMedia`**: append when not already linked (HVO /
   `MediaFileRA` dedup).
4. Do not change `Duplicate` media omission, #1257 doc-only PR, or unrelated notebook
   membership sites.
5. **Live LCM:** REQUIRED. Offline guards plus
   `tests/operations/test_issue1259_datanotebook_media_828_live.py` on
   `target_sandbox`. Evidence in `specs/1259-datanotebook-828-media/evidence/`.

## Verdict

**GO** -- minimal #828 parity for notebook record media linking.