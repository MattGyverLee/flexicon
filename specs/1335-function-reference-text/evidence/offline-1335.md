# Issue #1335 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1335_function_reference_text_offline.py -m "not requires_live_project" -q
```

**run_mode:** N/A (docs-only; no live_status.json update)

**Pre-state:** Phase 1 `TextOperations` ended at `GetAbbreviation`; no `Find`, sync trio, or `Duplicate` rows.

**Post-state:** Same section contains ratchet-pinned fragments for Create GUID hooks, Find, Source (#826), Duplicate, sync trio, and `media_uris`.

**Result:** PASS (1 test).