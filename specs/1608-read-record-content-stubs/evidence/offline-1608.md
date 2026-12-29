# Issue #1608 -- offline evidence

**run_mode:** N/A (typing-only; no `requires_live_project` collection)

## Command

```bash
python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

## Result

**PASS** -- 1590 passed in 2.32s (`tests/test_results.json` recorded).

## LCM read-back

N/A per lex-lead ruling (stub/ratchet only; runtime `GetContent` already documented as `str`).