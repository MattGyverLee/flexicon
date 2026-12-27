# Issue #1387 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1387_virtual_ordering_pyi_ratchet.py tests/test_docstring_example_ratchet.py::TestStaticAuthorityIsIntact::test_accessor_map_is_populated -m "not requires_live_project" -q
```

**run_mode:** mock (Linux cloud agent; no FieldWorks)

**Result:** PASS (see pytest output in commit workflow)

**Live LCM:** N/A (typing-only per lex-lead ruling)

**PASS**