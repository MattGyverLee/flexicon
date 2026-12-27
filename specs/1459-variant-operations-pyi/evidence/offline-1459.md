# Offline evidence -- issue #1459

**Command:**

```
python -m pytest tests/test_issue1459_variant_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (typing-only; no LCM)

**Result:** PASS -- 3 passed

**Pre-state:** `VariantOperations.pyi` listed phantom `GetGUID`/`Find`/`Exists`/`GetName`/`SetName` and `__getattr__`; 22 runtime public methods mostly absent.

**Post-state:** AST public-method name sets match between `.py` and `.pyi`; phantom names absent.