# Issue #1553 -- offline evidence

## Command

```text
python3 -m pytest tests/test_issue1553_function_reference_segment_addnote_offline.py tests/test_ratchet_function_reference_parity.py -m "not requires_live_project" -q
```

## run_mode

N/A (no live collection; docs-only change).

## Result

PASS: 1105 passed (issue #1553 ratchet + R4 function-reference parity).

## Live LCM

N/A per lex-lead ruling (documentation only).