# Issue #1567 -- offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1567_pronunciation_movemediafile_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (typing-only; no live session)

**Pre-state:** `PronunciationOperations.pyi` `MoveMediaFile` annotated `-> None`.

**Post-state:** `PronunciationOperations.pyi` `MoveMediaFile` annotated `-> bool`; ratchet reads runtime docstring `Returns: bool` and `return True` / `return False`.

**Result:** PASS (pytest exit 0).