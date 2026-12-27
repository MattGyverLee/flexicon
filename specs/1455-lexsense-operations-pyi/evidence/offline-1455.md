# Offline evidence -- issue #1455 LexSenseOperations.pyi

**Command:**

```text
python -m pytest tests/test_issue1455_lexsense_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (no live gate; typing-only per lex-lead ruling)

**Pre-state (main stub):** 17 public methods; extra `Exists`, `GetGUID`, `GetName`, `SetName`, `AddSubsense`; missing 74 runtime methods including `GetGuid`, `CreateSubsense`, sync trio.

**Post-state:** AST name parity between `.py` and `.pyi`; phantom set disjoint from stub names.

**Result:** PASS (see pytest output in commit CI / local run).