# Issue #1565 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1565_media_renamemediafile_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (typing-only; no live session)

**Pre-state:** `MediaOperations.pyi` `RenameMediaFile` annotated `-> None`.

**Post-state:** `MediaOperations.pyi` `RenameMediaFile` annotated `-> str`; ratchet reads runtime docstring `Returns: str` and `return new_internal`.

**Result:** PASS (see pytest exit 0 in CI/local run).