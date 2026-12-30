# Issue #1646 offline evidence

**Command:**

```
python -m pytest -m "not requires_live_project" tests/operations/test_issue1636_semanticdomain_setabbreviation_offline.py tests/operations/test_issue1646_semanticdomain_makestring_offline.py -q
```

**run_mode:** mock (from `tests/live_status.json` after offline run)

**Result:** PASS

**Live:** FAIL: unverified (no clr / FieldWorks on cron VM)