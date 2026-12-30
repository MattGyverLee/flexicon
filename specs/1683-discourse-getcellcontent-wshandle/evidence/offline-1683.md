# Offline evidence -- issue #1683

**Command:**

```
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1683_discourse_getcellcontent_wshandle_offline.py
```

**run_mode:** mock (offline slice only)

**Result:** PASS (3 passed, 2026-12-30)