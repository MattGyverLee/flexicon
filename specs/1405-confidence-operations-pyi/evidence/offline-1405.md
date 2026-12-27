# Offline evidence -- issue #1405

**Command:**

```
python3 -m pytest tests/test_issue1405_confidence_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (no `tests/live_status.json` update required)

**Result:** PASS (2 tests)

**Live LCM:** N/A (typing-only per lex-lead ruling)