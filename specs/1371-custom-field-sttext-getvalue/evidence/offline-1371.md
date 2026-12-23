# Issue #1371 offline evidence

**Command:**

```
python3 -m pytest tests/operations/test_issue1371_custom_field_sttext_offline.py -m "not requires_live_project" -q
```

**Environment:** Cloud Linux agent (no FieldWorks / pythonnet).

**Result:** PASS (3 tests).

**Live LCM:** FAIL: unverified (FieldWorks not available on this host).