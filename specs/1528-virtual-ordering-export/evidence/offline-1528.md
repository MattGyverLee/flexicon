# Issue #1528 -- offline evidence

**Date:** 2026-12-27  
**run_mode:** offline (no live session; import-only slice)

## Command

```
python3 -m pytest tests/test_issue1528_virtual_ordering_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q
```

## Result

PASS (ratchet 3 tests + init stub parity 3 tests).

## Live LCM

N/A per lex-lead ruling (import surface only).