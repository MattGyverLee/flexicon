# Issue #1469 -- offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1469_pos_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (typing-only; `tests/live_status.json` unchanged)

**Pre-state (main):** `POSOperations.pyi` listed 21 public methods including phantom `GetGUID`, `GetDescription`/`SetDescription`, and stale `GetSubPOS`/`CreateSubPOS`.

**Post-state:** 35 public methods, AST parity with `POSOperations.py`; no phantom/stale names.

**Result:** PASS (4 tests)