# Issue #1507 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1507_scr_section_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**`tests/live_status.json` run_mode:** mock (Linux VM; typing-only slice -- no live LCM required)

**Result:** PASS (4 tests)

**Live LCM:** N/A per lex-lead ruling (typing-only).