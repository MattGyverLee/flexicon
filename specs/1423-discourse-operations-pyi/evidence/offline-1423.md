# Offline evidence -- issue #1423

**Command:**

```
python -m pytest tests/test_issue1423_discourse_operations_pyi_ratchet.py -q
```

**run_mode:** N/A (no live fixture; typing-only slice)

**Pre-state:** `DiscourseOperations.pyi` listed generic CRUD plus phantom `GetName` / `SetName` / `GetGUID`.

**Post-state:** Stub public method set matches runtime (18 methods); phantom spellings absent.

**Result:** PASS (see pytest output in CI / local run).