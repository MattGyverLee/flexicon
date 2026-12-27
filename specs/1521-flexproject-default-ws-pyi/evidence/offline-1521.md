# Issue #1521 offline evidence

**Command:**

```
python -m pytest tests/test_issue1521_flexproject_default_ws_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (typing-only ratchet; no `tests/live_status.json` session)

**Result:** PASS (2 tests)

**Live LCM:** N/A per lex-lead ruling (typing-only)