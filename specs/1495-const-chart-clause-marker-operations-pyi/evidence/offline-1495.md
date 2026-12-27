# Offline verification -- issue #1495

**Command:**

```
python3 -m pytest tests/test_issue1495_const_chart_clause_marker_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (typing-only; no `tests/live_status.json` write)

**Pre-state:** No `flexicon/code/Discourse/ConstChartClauseMarkerOperations.pyi` on `main`.

**Post-state:** Stub exists; AST ratchet confirms public method parity with runtime module.

**Result:** PASS (4 tests)