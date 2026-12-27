# Issue #1511 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1511_scr_annotations_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (typing-only; no FLEx session required)

**Pre-state:** No `ScrAnnotationsOperations.pyi` on `main`.

**Post-state:** Stub exists; AST ratchet confirms public methods
`Create`, `Delete`, `GetForBook`, `GetNotes` match runtime module exactly.

**Result:** PASS (4 tests)

**Live LCM:** N/A per lex-lead ruling (typing-only).