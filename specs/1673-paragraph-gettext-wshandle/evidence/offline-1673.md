# Offline evidence -- issue #1673

**Command:**

```
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1673_paragraph_gettext_wshandle_offline.py
```

**Result:** 2 passed

**run_mode:** mock (no `requires_live_project` collection in this slice file)