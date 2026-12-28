# Issue #1563 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `bf286a2a`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (open bug queue on tracker
  was empty; slices #1559/#1561 already have open PRs)
- Filed **P2 bug #1563** (`SegmentOperations.pyi` `ReparseParagraph` `-> None`
  vs runtime `SegmentsOS` return)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Change `ReparseParagraph` on `flexicon/code/TextsWords/SegmentOperations.pyi`
   to `-> Any`, consistent with `SplitSegment` / `MergeSegments` on the same stub.
2. Offline ratchet pins the corrected annotation and a runtime readback token.
3. Minimal `[Unreleased]` **Fixed** `CHANGELOG.md` entry.

**Out of scope:** `ValidateSegments` stub (slice #1559), runtime behavior changes.

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1563_segment_reparseparagraph_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: **N/A** (typing-only per lex-lead ruling).