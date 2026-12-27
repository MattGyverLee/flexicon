# Issue #1489 -- offline evidence

**Command:**

```
python -m pytest tests/test_issue1489_const_chart_row_operations_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** offline (typing-only; `tests/live_status.json` not required)

**Pre-state:** No `flexicon/code/Discourse/ConstChartRowOperations.pyi` on branch base.

**Post-state:** Stub exists; AST ratchet compares ten runtime `@OperationsMethod` names
(`Create`, `Delete`, `Find`, `GetAll`, `GetLabel`, `SetLabel`, `GetNotes`,
`SetNotes`, `GetWordGroups`, `MoveTo`) against the `.pyi` public method set.

**Result:** PASS — `4 passed in 0.12s`

**Live LCM:** N/A per lex-lead ruling (documentation only).