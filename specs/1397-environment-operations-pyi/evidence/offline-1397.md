# Issue #1397 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1397_environment_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (no FieldWorks; typing-only change)

**Pre-state (main @ 61ee97f6):** `EnvironmentOperations.pyi` listed `Find`, `Exists`, `GetGUID` not defined on runtime class.

**Post-state:** `.pyi` public methods match `EnvironmentOperations.py`; phantom names absent.

**Result:** PASS (2 tests)

**Live LCM:** N/A (typing-only per lex-lead ruling)