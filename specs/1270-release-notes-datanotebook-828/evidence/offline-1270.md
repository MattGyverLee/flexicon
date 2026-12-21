# Issue #1270 — offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1270_release_notes_datanotebook_828_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (docs-only; live N/A)

**Pre-state:** RELEASE_NOTES_v4.13.1 `#828` entries named pronunciation only.

**Post-state:** RELEASE_NOTES_v4.13.1 includes `DataNotebookOperations` + `#1259` in
breaking callout and **What changed** bullet (verified by ratchet).

**Result:** PASS (2 tests)