# Offline evidence -- issue #1333

**Command:**

```
python -m pytest tests/test_issue1333_function_reference_reversal_offline.py -m "not requires_live_project" -q
```

**run_mode:** offline (no live session; docs-only slice)

**Pre-state:** Phase 3 listed v3.0 `project.Reversal` removal pointers only; no method catalog.

**Post-state:** Ratchet asserts required phrases present in Phase 3 reversal blocks after edit.

**Result:** PASS (1 passed)