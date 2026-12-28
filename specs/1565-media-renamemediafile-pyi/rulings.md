# Issue #1565 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `origin/main` @ `bf286a2a`

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (open typing/doc bugs
  #1559/#1561/#1563 and doc slices already have open PRs; #1548 is
  `ready-for-human` CI infrastructure)
- Filed and selected **P2 #1565**: `MediaOperations.pyi` `RenameMediaFile`
  return type `-> None` contradicts runtime `str` return.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Change `RenameMediaFile` in `MediaOperations.pyi` to `-> str`.
2. Offline ratchet: `tests/test_issue1565_media_renamemediafile_pyi_ratchet.py`.
3. Minimal `[Unreleased]` → **Fixed** `CHANGELOG.md` entry.

**Out of scope:** runtime rename behaviour, live LCM file operations.

## Verification plan

- `python3 -m pytest -m "not requires_live_project" -q`
- `python3 -m pytest tests/test_issue1565_media_renamemediafile_pyi_ratchet.py -m "not requires_live_project" -q`
- Live LCM: N/A (typing-only).