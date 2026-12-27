# Offline evidence -- issue #1475

**Command:**

```
python -m pytest tests/test_issue1475_stratum_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (expected; typing-only slice)

**run_mode (tests/live_status.json):** mock

**Result:** 4 passed in 0.09s

**Live LCM:** N/A per lex-lead ruling (typing-only).