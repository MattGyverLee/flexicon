# Evidence: issue #1369 offline

**Command:**

```text
python3 -m pytest tests/operations/test_issue1369_custom_field_shape_offline.py -m "not requires_live_project" -q
```

**Result:** 2 passed

**live_status.json run_mode:** mock (cloud Linux, no .NET/FieldWorks)

**Live gate:**

```text
FLEXLIBS_REQUIRE_LIVE=1 python3 -m pytest tests/operations/test_issue1369_custom_field_shape_live.py -m requires_live_project -q
```

**Live:** FAIL: unverified (pytest.UsageError — FLEx initialization failed, no mono/pythonnet runtime)

**PASS/FAIL:** Offline PASS; Live FAIL: unverified