# Offline evidence -- issue #1536

## Command

```text
python -m pytest tests/test_issue1536_scrsection_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q
```

## run_mode

`tests/live_status.json`: not collected (offline-only slice; no live marker).

## Live LCM

N/A per lex-lead ruling (import-only export; no Operations write path).

## Result

PASS (offline ratchet + init stub parity).