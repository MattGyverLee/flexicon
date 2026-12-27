# Issue #1279 offline evidence

**Command:**

```
python -m pytest tests/operations/test_issue1279_text_tags_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (offline gate; `tests/live_status.json`)

**Result:** PASS (2/2, 2026-12-23)