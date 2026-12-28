# Issue #1540 -- offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1540_scrnote_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q
```

**run_mode:** mock (no live project collection; import-only change)

**Pre-state:** `ScrNoteOperations` absent from `flexicon/__init__.py` / `__init__.pyi` `__all__` and eager imports (AST ratchet would fail).

**Post-state:** Eager import from `flexicon.code.Scripture.ScrNoteOperations`; runtime and stub `__all__` list `ScrNoteOperations`.

**Result:** PASS (see pytest output in PR / CI).

**Live LCM:** N/A per lex-lead ruling.