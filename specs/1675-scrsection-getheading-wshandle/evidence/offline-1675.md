# Issue #1675 -- offline evidence

**Command:**

```
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1675_scrsection_getheading_wshandle_offline.py
```

**Result:** PASS (2 tests)

**run_mode:** mock (offline ratchet only)