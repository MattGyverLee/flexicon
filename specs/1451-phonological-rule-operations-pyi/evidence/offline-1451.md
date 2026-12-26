# Issue #1451 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1451_phonological_rule_operations_pyi_ratchet.py -q
```

**run_mode:** mock (offline source ratchet; no FLEx session)

**Pre-state:** `PhonologicalRuleOperations.pyi` listed phantom `GetGUID`, `__getattr__`, and omitted 15 runtime public methods.

**Post-state:** AST name parity between `.py` and `.pyi`; ratchet tests pass.

**Result:** PASS (typing-only; live LCM N/A per lex-lead ruling).