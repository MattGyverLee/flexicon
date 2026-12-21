# Issue #1261 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1261-media-icmmedia` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1261** this run)
- Open **P3** without PR: all trusted cursor-filed doc/code issues already have open PRs

Issue **#984** (`github-actions[bot]`) ignored per automation policy.

## RULING (binding)

1. **Scope:** read-only `MediaOperations` helpers that operate on the LinkedFiles
   **catalog `ICmFile`**: `GetInternalPath`, `GetExternalPath`, `GetMediaType`
   (and `IsAudio` / `IsVideo` / `IsImage`), `GetOwners`, `GetGuid`, `IsValid`
   (via paths).
2. Add **`_ResolveCatalogFile`**: unwrap owned **`ICmMedia`** through
   **`MediaFileRA`** (#828); otherwise resolve **`CmFile`** as today.
3. **Out of scope:** `Create`, `Delete`, `Duplicate`, `SetInternalPath`,
   `RenameMediaFile`, `GetLabel` / `SetLabel` (different surface on `ICmMedia`),
   DataNotebook write-path #1259 / doc-only #1257.
4. **Live LCM:** REQUIRED — pronunciation `AddMediaFile` → `Media.GetInternalPath`
   on returned `ICmMedia`. Evidence in `specs/1261-media-icmmedia-path/evidence/`.

## Verdict

**GO** — minimal #828 follow-on for catalog path reads on owned media wrappers.