# Issue #1471 -- offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1471_natural_class_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (typing-only; `tests/live_status.json` unchanged)

**Pre-state (main):** `NaturalClassOperations.pyi` listed 10 public methods including phantom `GetGUID` and `__getattr__`, with generic `Find`/`Exists`/`Create` signatures.

**Post-state:** 22 public methods, AST name parity with `NaturalClassOperations.py`; no phantom/stale names.

**Result:** PASS (3 tests)