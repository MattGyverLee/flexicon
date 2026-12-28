# Issue #1567 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `origin/main` @ `bf286a2a`

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (typing slices #1559/#1561/#1563/#1565
  already have open PRs; #1548 is `ready-for-human`)
- Filed and selected **P2 #1567**: `PronunciationOperations.pyi` `MoveMediaFile`
  return type `-> None` contradicts runtime `bool` return.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Change `MoveMediaFile` in `PronunciationOperations.pyi` to `-> bool`.
2. Offline ratchet: `tests/test_issue1567_pronunciation_movemediafile_pyi_ratchet.py`.
3. Minimal `[Unreleased]` → **Fixed** `CHANGELOG.md` entry.

**Out of scope:** MoveMediaFile HVO/media behaviour (#686, #828); live LCM.

## Verification plan

- `python3 -m pytest -m "not requires_live_project" -q`
- `python3 -m pytest tests/test_issue1567_pronunciation_movemediafile_pyi_ratchet.py -m "not requires_live_project" -q`
- Live LCM: N/A (typing-only).