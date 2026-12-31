# Offline evidence -- issue #1681

**Command:**

```
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1681_datanotebook_gettitle_wshandle_offline.py
```

**run_mode:** mock (offline slice only)

**Result:** PASS (2 passed, 2026-12-30)