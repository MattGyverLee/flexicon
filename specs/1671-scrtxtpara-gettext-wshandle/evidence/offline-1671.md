# Offline evidence -- issue #1671

**Command:**

```text
python -m pytest -m "not requires_live_project" -q tests/operations/test_issue1671_scrtxtpara_gettext_wshandle_offline.py
```

**run_mode:** mock (expected on CI/cron without live collection)

**Result:** PASS (2 tests)