# Issue #1341 -- offline evidence

**Command:**

```text
python -m pytest tests/test_issue1341_function_reference_wfi_analysis_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (docs-only; no live_status.json update)

**Pre-state:** Phase 9 rows used `project.WfiAnalysis.*` and lacked Duplicate /
GetSyncableProperties / CompareTo.

**Post-state:** Ratchet passes; section uses `project.WfiAnalyses.*` with sync and
duplicate catalog rows.

**Result:** PASS