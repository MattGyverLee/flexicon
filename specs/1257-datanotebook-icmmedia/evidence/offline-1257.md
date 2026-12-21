# Issue #1257 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1257_datanotebook_icmmedia_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live session; docs + docstrings only)

**Pre-state:**

- `FUNCTION_REFERENCE` `DataNotebook.GetMediaFiles` row said "returns `ICmFile` objects"
- `DataNotebookOperations` media docstrings described ICmFile attachments throughout

**Post-state (read back from repo files after edit):**

- FUNCTION_REFERENCE DataNotebook section documents `ICmMedia` on `MediaFilesOS`
- `GetMediaFiles` docstring returns ICmMedia; Add/Remove describe ICmMedia / HVO / catalog ICmFile

**Result:** PASS (ratchet 2/2)