# Issue #1677 -- offline evidence

**Command:**

```
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1677_constchartrow_getlabel_ws_offline.py
```

**Result:** PASS (2 tests)

**run_mode:** mock (offline ratchet only)