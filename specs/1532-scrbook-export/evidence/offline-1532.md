# Issue #1532 offline evidence

## Command

```bash
python3 -m pytest tests/test_issue1532_scrbook_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q
```

## run_mode

N/A (offline-only ratchet; `tests/live_status.json` not required for import-only change).

## Result

PASS — 6 passed in 0.14s (`test_issue1532_scrbook_export_ratchet` 3 + `test_297_init_stub_parity` 3).

## Live LCM

N/A per lex-lead ruling (import-only).