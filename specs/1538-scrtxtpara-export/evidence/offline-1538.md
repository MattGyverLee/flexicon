# Issue #1538 offline evidence

**Command:**

```text
python -m pytest tests/test_issue1538_scrtxtpara_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q
```

**run_mode:** mock (see `tests/live_status.json` after run; import-only change)

**Pre-state:** `from flexicon import ScrTxtParaOperations` would fail before `__init__` / `__all__` export.

**Post-state:** Ratchet asserts `ScrTxtParaOperations` in `flexicon/__init__.py` import binding and both `__all__` tuples; runtime import succeeds when flexicon is importable.

**Result:** PASS (see pytest output in CI / local run)

**Live LCM:** N/A per lex-lead ruling (import-only).