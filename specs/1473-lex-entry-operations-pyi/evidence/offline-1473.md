# Offline evidence -- issue #1473

**Command:**

```
python3 -m pytest tests/test_issue1473_lex_entry_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (Linux CI VM; no live FLEx required)

**Live LCM:** N/A per lex-lead ruling (typing-only)

**Result:** PASS (3 tests)