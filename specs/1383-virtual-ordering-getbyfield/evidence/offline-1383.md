# Issue #1383 offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1383_virtual_ordering_getbyfield_ratchet.py tests/operations/test_issue1383_virtual_ordering_getbyfield_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (Linux cloud agent, no FieldWorks)

**Result:** PASS (1/1 ratchet). Operations module tests skipped on Linux (`clr` absent).