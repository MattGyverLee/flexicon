# Issue #1401 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1401_overlay_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (no live FLEx session; typing-only slice)

**Result:** PASS — 2 passed

**Live LCM:** N/A (typing-only per lex-lead ruling)