# Issue #1530 offline evidence

**Command:**

```
python3 -m pytest tests/test_issue1530_ststyle_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q
```

**run_mode:** mock (import-only; no live project collection)

**Pre-state:** `from flexicon import StStyleOperations` would raise `ImportError` on main.

**Post-state:** Ratchet asserts `StStyleOperations` in runtime `__all__`, eager import binding, and stub `__all__`.

**Result:** PASS — 6 passed in 0.29s (3 #1530 ratchet + 3 #297 parity).