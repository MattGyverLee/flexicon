# Issue #1596 -- offline evidence

## Command

```text
python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -q
```

## Result

PASS (1590 parametrized rows including R5 extension for `self.Senses.GetSenseNumber`).

## `tests/live_status.json`

`run_mode`: not collected (ratchet-only run; live N/A per lex-lead ruling).

## Pre/post LCM readback

N/A (stub + static ratchet only).

## Pass/fail

**PASS** offline; live verification **N/A**.