# Offline evidence -- issue #1457

**Command:**

```
python -m pytest tests/test_issue1457_pronunciation_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (typing-only; no LCM)

**Result:** PASS -- 3 passed

**Pre-state:** `PronunciationOperations.pyi` listed phantom `GetGUID`/`Find`/`Exists`/`GetName`/`SetName` and `__getattr__`; 19 runtime public methods mostly absent.

**Post-state:** AST public-method name sets match between `.py` and `.pyi`; phantom names absent.