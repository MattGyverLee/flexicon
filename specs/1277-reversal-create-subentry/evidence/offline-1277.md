# Issue #1277 offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1277_create_subentry_ratchet.py -q
```

**run_mode:** mock (`tests/live_status.json`)

**Result:** PASS -- 1 ratchet (CreateSubentry uses SubentriesOS.Add, not index.EntriesOC)

**Note:** `tests/operations/test_issue1277_reversal_create_subentry.py` mock tests require
pythonnet/FLEx (Windows); not runnable on Linux cloud agent.

**Live LCM:** FAIL: unverified (Linux cloud agent, no clr/FLEx)