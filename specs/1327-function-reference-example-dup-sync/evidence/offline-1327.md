# Issue #1327 offline evidence

**Command:**

```
python -m pytest tests/test_issue1327_function_reference_example_dup_sync_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (docs-only ratchet; no `tests/live_status.json` write)

**Pre-state:** Phase 6 `ExampleOperations` ended at `GetGuid` with no Duplicate/sync rows.

**Post-state:** Ratchet fragments present under `### ExampleOperations` through
`CompareTo` / `guid_only_keys` / issue **#995** pins.

**Result:** PASS (1 test)