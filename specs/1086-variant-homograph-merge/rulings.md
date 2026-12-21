# Issue #1086 -- lex-lead ruling

**Date:** 2026-12-18  
**Issue:** #1086 (P2) -- merge `NOT_COPIED` drops Variant `HomographNumber`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1086** this run)

## RULING (binding)

1. Keep `HomographNumber` in `NOT_COPIED` for **LexEntry** merge copies (#941):
   target homograph numbering must not inherit source scalars blindly.
2. When `target_ops` is **`VariantOperations`**, allow `HomographNumber` through
   `_apply_syncable` so sync merge matches #1037 direct apply.
3. Implementation: type-aware skip helper keyed on ops class name (avoid
   circular imports); do not remove `NOT_COPIED` globally.
4. Tests: extend `test_merge_ops_apply_syncable` (Variant-named fake ops passes
   homograph); AST ratchet under `tests/test_issue1086_*`.

**Out of scope:** LexEntry homograph policy change; live LCM on cloud agent.

## Verification plan

- Offline: `tests/test_issue1086_variant_homograph_merge_offline.py` (AST)
- Offline: `flexicon/sync/tests/test_merge_ops_apply_syncable.py` (behavioural when `clr` available)
- Live: **FAIL: unverified** (no FieldWorks on cloud VM)