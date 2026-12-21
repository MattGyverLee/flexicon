# Offline evidence: #1272

**Command:**

```
python -m pytest tests/test_issue1272_api_issues_datanotebook_828_offline.py -m "not requires_live_project" -q
```

**run_mode:** mock (from `tests/live_status.json` on Linux VM without FieldWorks)

**Pre-state:** Category 8 `MediaFilesOS` **Correct access** named only
`PronunciationOperations.AddMediaFile`.

**Post-state:** Same row documents `DataNotebookOperations` / `IRnGenericRec` (#1259).

**Result:** PASS (1 test).

**Live LCM:** N/A per lex-lead ruling (documentation only).