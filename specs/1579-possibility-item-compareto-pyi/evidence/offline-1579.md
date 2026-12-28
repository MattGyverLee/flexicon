# Issue #1579 offline evidence

**Command:**

```text
python3 -m pytest tests/test_issue1579_possibility_item_compareto_pyi_ratchet.py -m "not requires_live_project" -q
```

**run_mode:** mock (no live gate for this slice)

**Pre-state:** `possibility_item_base.pyi` declared `CompareTo(...) -> Any`.

**Post-state:** `CompareTo(...) -> int` on `PossibilityItemOperations`.

**Result:** PASS (2 passed)

**Live LCM:** N/A per lex-lead ruling (typing-only).