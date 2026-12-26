# Offline evidence -- issue #1465

**Command:**

```
python -m pytest tests/test_issue1465_lex_reference_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

(on Linux agent without pytest: inline exec of the three `test_*` functions)

**run_mode:** mock (typing-only; no LCM)

**Result:** PASS -- 3 passed

**Pre-state:** `LexReferenceOperations.pyi` listed phantom `GetGUID`/`Find`/`Exists`/`GetName`/`SetName` and `__getattr__`; 23 runtime public methods mostly absent.

**Post-state:** AST public-method name sets match between `.py` and `.pyi`; phantom names absent.