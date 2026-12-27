# Offline evidence -- issue #1493

**Command:**

```
python -m pytest tests/test_issue1493_const_chart_marker_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (typing-only slice; no LCM write path)

**Result:** PASS (4 tests)

**Live LCM:** N/A per lex-lead ruling (typing-only)