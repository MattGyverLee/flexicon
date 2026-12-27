# Issue #1339 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1339_function_reference_wordform_dup_sync_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline gate; no live LCM for docs-only slice)

**Pre-state:** Phase 1 `WordformOperations` ended at `ApproveSpelling` with no Duplicate/sync rows.

**Post-state:** Ratchet fragments present under Phase 1 `WordformOperations` for Duplicate,
GetSyncableProperties, ApplySyncableProperties, CompareTo (issue #251 cited).

**Result:** PASS