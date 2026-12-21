# Issue #1251 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1251_pronunciation_summary_icmmedia_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no FLEx session; docs-only change). `tests/live_status.json` unchanged.

**Pre-state:** Summary doc claimed media management "Uses ICmFile objects from LCM",
listed `ICmFile` / `ICmFileFactory` in the import sample, and verified those in the
checklist.

**Post-state:** Ratchet passes; summary doc documents `ICmMedia` on `MediaFilesOS`
and `ICmMediaFactory` in the import verification block.

**Result:** PASS (1 test)