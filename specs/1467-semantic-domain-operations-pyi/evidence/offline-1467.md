# Issue #1467 -- offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1467_semantic_domain_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (typing-only; `tests/live_status.json` unchanged)

**Pre-state (main):** `SemanticDomainOperations.pyi` listed 9 public methods including phantom `GetGUID` and `__getattr__`.

**Post-state:** 23 public methods, AST parity with `SemanticDomainOperations.py`; no `GetGUID` / `__getattr__`.

**Result:** PASS (3 tests)