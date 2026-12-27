# Offline evidence -- issue #1499

**Command:**

```
python3 -m pytest tests/test_issue1499_const_chart_moved_text_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (no `FLEXLIBS_REQUIRE_LIVE`; `tests/live_status.json` not required for typing-only slice per rulings)

**Result:** PASS (4 tests)

**Live LCM:** N/A (typing-only per lex-lead ruling)