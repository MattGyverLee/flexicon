# Offline evidence -- issue #1561

**Command:**

```text
python3 -m pytest tests/test_issue1561_wfi_remove_human_eval_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** N/A (no live_status.json collection; typing-only)

**Pre-state (stub):** `RemoveAllHumanEvaluations(...) -> None: ...`

**Post-state (stub):** `RemoveAllHumanEvaluations(...) -> int: ...`

**Result:** PASS

```text
2 passed in 0.12s
```