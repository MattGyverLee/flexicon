# Issue #1575 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `4f1131b6`  
**Issue:** #1575 (P2 bug) -- SegmentOperations.pyi SplitSegment return type

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** issues without PR: **none** on tracker (prior slices #1559–#1573
  all have open PRs; none lacked bug label on list)
- Filed **P2 bug #1575** (`SplitSegment` stub `-> Any` vs runtime
  `(seg, new_seg)` tuple)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Change `flexicon/code/TextsWords/SegmentOperations.pyi` so `SplitSegment`
   annotates `Tuple[Any, Any]`.
2. Add offline ratchet `tests/test_issue1575_segment_splitsegment_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG **Fixed** bullet only.
4. **Out of scope:** runtime behaviour; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1575_segment_splitsegment_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)