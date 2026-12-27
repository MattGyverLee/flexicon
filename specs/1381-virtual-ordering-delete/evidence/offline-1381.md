# Issue #1381 -- offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1381_virtual_ordering_delete_ratchet.py tests/operations/test_issue1381_virtual_ordering_delete_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (no live session)

**Result:** PASS