# Issue #1403 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1403_agent_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**Result:** PASS (2 tests)

**run_mode:** mock (typing-only slice; no live LCM)

**Pre-state:** `AgentOperations.pyi` listed `GetGUID` and omitted most runtime public methods.

**Post-state:** Stub public method set matches `AgentOperations.py` AST; `GetGUID` absent.