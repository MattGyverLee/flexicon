# Issue #1247 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1247_example_ops_docstrings_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (no FLEx; docstring ratchet only)

**Pre-state:** `ExampleOperations` class docstring claimed examples have
"associated media files"; `Create` Notes said "References and media can also be
added separately" (withdrawn #831 media API).

**Post-state:** Class and `Create` docstrings document the audio writing-system
alternative via `SetExample` with `wsHandle` and #831 withdrawal; ratchet passes.

**Result:** PASS — 1 passed in 0.04s (`pytest -m "not requires_live_project"`)