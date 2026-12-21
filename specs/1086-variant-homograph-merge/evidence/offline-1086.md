# Offline evidence -- issue #1086

**Command:**

```
python -m pytest flexicon/sync/tests/test_merge_ops_apply_syncable.py -m "not requires_live_project" -q
```

**run_mode:** N/A (offline only; no LCM)

**Result:** PASS (see pytest output in CI / local run)

**Behaviour verified:**

- LexEntry-like `_TargetOps`: `HomographNumber` still filtered (`test_homograph_number_is_never_copied_for_lexentry_like_ops`).
- `VariantOperations` class name: `HomographNumber` forwarded to `ApplySyncableProperties` (`test_homograph_number_is_copied_for_variant_ops`).

**Live:** FAIL: unverified (no FieldWorks on cloud VM).