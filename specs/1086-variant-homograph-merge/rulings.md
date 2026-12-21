# Issue #1086 -- lex-lead ruling

**Date:** 2026-12-21  
**Issue:** #1086 (P2) -- merge `NOT_COPIED` drops Variant owning-entry `HomographNumber`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Selected **P2 #1086** (trusted author `app/cursor`; no open PR)

## RULING (binding)

`MergeOperations._apply_syncable` must keep skipping `HomographNumber` for
`LexEntry` (and every other ops class) via global `NOT_COPIED` (#941).

**Exception (issue #1086 / #1037):** when `target_ops` is
`VariantOperations`, `HomographNumber` in the source payload must reach
`VariantOperations.ApplySyncableProperties` so the owning entry is updated.

Detection: `type(target_ops).__name__ == "VariantOperations"` (sync always
passes the concrete ops instance).

**Out of scope:** LexEntry perpetual CompareTo MODIFIED churn (#1096);
rollup #1098; live LCM on cloud VM.

## Verification plan

- Offline: extend `flexicon/sync/tests/test_merge_ops_apply_syncable.py`
  (LexEntry-like ops still skip homograph; Variant-like ops apply it).
- Offline gate: `python -m pytest -m "not requires_live_project" -q`
  (targeted sync tests first).
- Live: **FAIL: unverified** (no FieldWorks on cloud VM).