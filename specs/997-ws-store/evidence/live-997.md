# Issue #997 -- live evidence

**Command:**

```bash
FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest \
  tests/operations/test_issue997_ws_store_live.py \
  -m requires_live_project -q
```

**Agent VM result:** FAIL: unverified -- no FieldWorks LCM on Linux cloud agent.

**run_mode:** not live.