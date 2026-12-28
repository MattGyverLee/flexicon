# Issue #1559 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `origin/main` @ `bf286a2a`

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (open bug label queue empty;
  doc slices #1549/#1553/#1555/#1557 have open PRs)
- Filed and selected **P2 #1559**: `SegmentOperations.pyi` `ValidateSegments`
  return type `-> None` contradicts runtime dict return.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor
ignored per automation policy.

## RULING (binding)

1. Change `ValidateSegments` in `SegmentOperations.pyi` to
   `-> Dict[str, Any]` (keys documented in runtime docstring).
2. Offline ratchet: `tests/test_issue1559_segment_validatesegments_pyi_ratchet.py`.
3. Minimal `[Unreleased]` → **Fixed** `CHANGELOG.md` entry.

**Out of scope:** `CompareTo` tuple refinement, runtime behaviour, live LCM.

## Verification plan

- `python3 -m pytest tests/test_issue1559_segment_validatesegments_pyi_ratchet.py -m "not requires_live_project" -q`
- Live LCM: N/A (typing-only).