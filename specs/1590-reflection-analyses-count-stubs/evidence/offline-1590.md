# Issue #1590 -- offline evidence

## Command

```text
python -m pytest tests/test_ratchet_stub_annotation_parity.py -q
```

## Result

PASS (1590 parametrized rows including R5 extension for reflection `*Count`).

## `tests/live_status.json`

`run_mode`: not collected (ratchet-only run; live N/A per lex-lead ruling).

## Pre/post LCM readback

N/A (stub + static ratchet only).

## Pass/fail

**PASS** offline; live verification **N/A**.