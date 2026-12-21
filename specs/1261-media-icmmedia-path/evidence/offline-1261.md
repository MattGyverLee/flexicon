# Issue #1261 -- offline evidence

**Command:**

```
python -m pytest tests/operations/test_issue1261_media_icmmedia_path_offline.py -m "not requires_live_project" -q
```

**Result:** PASS — `2 passed` (source ratchet + live gate presence)

**run_mode:** mock (no FieldWorks / no `clr` on Linux cloud VM)

**Notes:** Mock unit imports deferred to Windows CI; this run validates
`_ResolveCatalogFile` and call sites in `MediaOperations.py`.