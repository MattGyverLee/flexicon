# Issue #1579 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1579 (P2 bug) -- `possibility_item_base.pyi` `CompareTo` `-> Any` vs runtime `int`

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** / **P3** **bug** issues without an open PR: **none** (#1575 closed on
  main via **#1578**; open PR **#1576** superseded)
- Self-filed **#1579** (post-R5 typing precision; R5 residual allows `-> Any` on LCM
  shapes but here every return is `-1` / `0` / `1`)

## RULING (binding)

1. `flexicon/code/Lists/possibility_item_base.pyi`: `CompareTo` → `int`
   (aligned with `OverlayOperations.CompareTo`).
2. Offline ratchet: `tests/test_issue1579_possibility_item_compareto_pyi_ratchet.py`
3. Minimal `[Unreleased]` → **Fixed** `CHANGELOG.md` bullet only.

**Out of scope:** Runtime changes; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1579_possibility_item_compareto_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A (typing-only per lex-lead ruling)