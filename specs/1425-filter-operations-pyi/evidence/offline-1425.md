# Issue #1425 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1425_filter_operations_pyi_ratchet.py -q
python -m pytest -m "not requires_live_project" -q
```

**Live LCM:** N/A per lex-lead ruling (typing-only).

**run_mode:** mock (no live gate required)

**Ratchet:** `3 passed` in 0.14s (`tests/test_issue1425_filter_operations_pyi_ratchet.py`).

**Full offline gate:** Not runnable on this Linux agent (115 collection errors: no FieldWorks / pythonnet). Same constraint as prior `.pyi` slices in automation memory.

**PASS:** typing slice verified by ratchet.