# Issue #1477 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1477_ststyle_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live pytest session; typing-only slice)

**Result:** PASS (4 tests)

**Live LCM:** N/A per lex-lead ruling (documentation/typing only).