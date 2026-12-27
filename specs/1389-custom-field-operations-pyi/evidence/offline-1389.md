# Issue #1389 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1389_custom_field_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (typing-only; no `tests/live_status.json` gate)

**Result:** PASS (2 tests)

**Live LCM:** N/A per lex-lead ruling