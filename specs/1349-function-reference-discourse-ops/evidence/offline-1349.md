# Offline evidence -- issue #1349

**Command:**

```
python -m pytest tests/test_issue1349_function_reference_discourse_ops_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (offline-only ratchet; no live LCM)

**Pre-state:** Phase 9 DiscourseOperations documented `CreateChart(name, text)`, parameterless `GetAllCharts()`, and omitted row/cell/sync APIs.

**Post-state:** Ratchet passes; section documents `project.Discourse.*`, `BasedOnRA` ownership, and sync pair.

**Result:** PASS (1 test)