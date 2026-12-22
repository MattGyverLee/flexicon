# Offline evidence -- issue #1317

**Command:**

```
python -m pytest tests/test_issue1317_function_reference_lexsense_find_dup_sync_offline.py -m "not requires_live_project" -q
```

**run_mode:** offline (no `FLEXLIBS_REQUIRE_LIVE`; docs-only slice)

**Pre-state:** `docs/FUNCTION_REFERENCE.md` Phase 7 `LexSenseOperations` ended at
`GetAnalysesCount` with no `Find`, `Duplicate`, or sync trio rows.

**Post-state:** Same section contains ratchet fragments for all five methods (#251, #646,
`DoNotPublishInRC`, `fill_gaps`).

**Result:** PASS (1 test)