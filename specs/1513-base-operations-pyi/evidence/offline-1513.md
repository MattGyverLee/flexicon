# Issue #1513 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1513_base_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (typing-only; no FLEx session required)

**Pre-state:** `BaseOperations.pyi` listed phantom generic CRUD and `GetGUID` on `BaseOperations`.

**Post-state:** Stub lists only runtime public methods (`Sort` through `CompareTo`);
AST ratchet confirms `.py` / `.pyi` parity and no phantom template members.

**Result:** PASS (4 tests)

**Live LCM:** N/A per lex-lead ruling (typing-only).