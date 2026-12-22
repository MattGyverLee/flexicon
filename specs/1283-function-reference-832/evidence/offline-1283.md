# Issue #1283 -- offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1283_function_reference_832_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only ratchet)

**Pre-state:** Phase 9 listed `DiscourseOperations` only; no `ConstChartClauseMarkerOperations` heading in `FUNCTION_REFERENCE.md`.

**Post-state:** Phase 9 includes `ConstChartClauseMarkerOperations` with #832 `IConstChartRow` / no 4.14.0 row-fields helper contract and dependent-clause method entries.

**Result:** PASS (pytest)