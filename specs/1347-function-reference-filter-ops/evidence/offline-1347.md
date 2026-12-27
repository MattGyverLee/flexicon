# Offline evidence -- issue #1347

**Command:**

```
python -m pytest tests/test_issue1347_function_reference_filter_ops_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (offline-only ratchet; no live LCM)

**Pre-state:** Phase 9 FilterOperations documented `Create(name, app_type)` and LCM `ICmFilter*` types; omitted ApplyFilter, Find, Duplicate, and sync pair.

**Post-state:** Ratchet passes; section documents dict-based `project.Filters.*`, `FilterTypes`, and sync pair.

**Result:** PASS (1 test)