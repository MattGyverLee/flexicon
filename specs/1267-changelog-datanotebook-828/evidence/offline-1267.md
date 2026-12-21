# Issue #1267 — offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1267_changelog_datanotebook_828_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (docs-only; live N/A)

**Pre-state:** CHANGELOG 4.13.1 `#828` entries named pronunciation only.

**Post-state:** CHANGELOG 4.13.1 includes `DataNotebookOperations` + `#1259` in callout
and fixed bullet (verified by ratchet).

**Result:** PASS (2 tests)