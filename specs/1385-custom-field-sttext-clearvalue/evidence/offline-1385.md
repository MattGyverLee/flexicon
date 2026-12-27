# Issue #1385 -- offline evidence

**Command:**

```bash
python3 -m pytest tests/operations/test_issue1385_custom_field_sttext_clear_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (Linux cloud agent; no FieldWorks)

**Result:** PASS (offline ratchet)

**Live LCM:** FAIL: unverified (no FieldWorks on Linux agent)