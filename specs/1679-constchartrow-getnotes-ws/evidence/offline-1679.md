# Issue #1679 -- offline evidence

**Command:**

```
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1679_constchartrow_getnotes_ws_offline.py
```

**Result:** PASS (2 tests)

**run_mode:** offline gate (no live_status.json required for ratchet-only)

**Pre/post LCM readback:** N/A (source ratchet)