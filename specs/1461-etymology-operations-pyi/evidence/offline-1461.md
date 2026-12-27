# Issue #1461 -- offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1461_etymology_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live session; typing-only per lex-lead ruling)

**Pre-state:** `EtymologyOperations.pyi` listed phantom `Find`/`Exists`/`GetGUID`/`GetName`/`SetName` and `__getattr__`.

**Post-state:** AST ratchet confirms stub public method set equals runtime module; phantom names absent; no `__getattr__`.

**Result:** PASS

**Live LCM:** N/A per lex-lead ruling (documentation/typing-only).