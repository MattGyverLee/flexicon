# Issue #997 -- offline evidence

**Command:**

```bash
python3 -m pytest tests/operations/test_issue997_ws_store_offline.py \
  tests/operations/test_issue250_defects123_ws_activation.py \
  tests/write_path_transactions/test_capabilities.py \
  -m "not requires_live_project" -q
```

**Agent VM result:** FAIL -- pythonnet/mono init aborted on Linux cloud agent (no FieldWorks). Re-verify on Windows CI or MattGyverLee environment.

**Expected:** all tests in the three files pass when mock/LCM init succeeds.

**run_mode:** not recorded (session did not complete).