# Issue #1391 -- offline evidence

**Command:**

```bash
python -m pytest tests/test_issue1391_project_settings_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (typing-only; no `tests/live_status.json` gate)

**Result:** PASS (2 tests)

**Live LCM:** N/A per lex-lead ruling