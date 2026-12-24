# Issue #1399 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1399_annotation_def_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**Result:** PASS (2 tests)

**run_mode:** mock (typing-only slice; no live LCM)

**Pre-state:** `AnnotationDefOperations.pyi` listed `GetGUID` and omitted most runtime public methods.

**Post-state:** Stub public method set matches `AnnotationDefOperations.py` AST; `GetGUID` absent; `GetGuid` present.