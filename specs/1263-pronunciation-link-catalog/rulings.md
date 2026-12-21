# Issue #1263 -- lex-lead ruling

**Date:** 2026-12-21  
**HEAD:** `fix/1263-pron-link-catalog` from `origin/main` @ 41721433

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1263** this run)
- Open trusted **P3** without PR: all cursor-filed doc issues already have open PRs

Issue **#984** (`app/github-actions`, upstream-watch) ignored per automation policy.

## RULING (binding)

1. **Scope:** Add `PronunciationOperations.LinkMediaFile` only -- attach an existing
   catalog **`ICmFile`** to a pronunciation via **`ICmMedia`** + `MediaFileRA` (#828).
2. Do **not** copy bytes (`Media.CopyToProject`); that remains `AddMediaFile`.
3. Idempotent when the catalog file (or existing owned `ICmMedia`) is already linked;
   use `__FindOwnedMedia` for resolution.
4. Reject `ICmMedia` handles that are not already on the target pronunciation (no
   cross-owner re-parent in this method; `MoveMediaFile` owns that).
5. **Live LCM:** REQUIRED. Offline ratchet plus
   `tests/operations/test_issue1263_pronunciation_link_media_live.py` on
   `target_sandbox`. Evidence in `specs/1263-pronunciation-link-catalog/evidence/`.

## Verdict

**GO** -- #828 parity for catalog-file linking on pronunciations.