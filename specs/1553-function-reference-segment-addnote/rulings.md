# Issue #1553 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `bf286a2a`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (open bug label queue empty; #1549 has PR #1550)
- Self-filed **P3 #1553**: `FUNCTION_REFERENCE.md` **SegmentOperations** stale on segment-note write API (#1278)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Correct the `GetNotes` catalog row; add `AddNote` and `CreateNote` rows under **SegmentOperations**.
2. Offline ratchet: `tests/test_issue1553_function_reference_segment_addnote_offline.py`.
3. Minimal `[Unreleased]` **Documentation** `CHANGELOG.md` entry.

**Out of scope:** `MIGRATION_GUIDE` (no breaking API change); live LCM.

## Verification plan

- `python3 -m pytest tests/test_issue1553_function_reference_segment_addnote_offline.py tests/test_ratchet_function_reference_parity.py -m "not requires_live_project" -q`
- Live LCM: N/A (documentation only)