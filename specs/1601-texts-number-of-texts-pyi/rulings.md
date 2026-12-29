# Issue #1601 -- lex-lead ruling

**Date:** 2026-12-29  
**HEAD:** `cursor/issue-1601` from `origin/main`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **#1601** (filed this run)
- Open **P3** without an open PR: **none** eligible (#1548 `ready-for-human`)

## RULING (binding)

1. **Scope:** Typing-only. `FLExProject.pyi` plus R5 ratchet extension in
   `tests/test_ratchet_stub_annotation_parity.py`. No runtime behaviour changes.
2. Pin `TextsNumberOfTexts` -> `int` to match `sum(1 for _ in
   self.Texts.GetAll())`.
3. Extend `_shape` so `sum(<generator/list comp whose elements are evidently
   int>)` is evidently `int`; conservative (no `sum` over unknown iterables).
4. Smallest CHANGELOG `[Unreleased]` Fixed bullet under the R5 family.

**Umbrella:** R5 stub annotation parity (#1559+; #1600 delegate/reflection exhaust).

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Live: **N/A** (typing-only). Report `live: N/A`, not PASS.