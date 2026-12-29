# Issue #1604 -- offline evidence

## Command

```
python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

## Result

PASS -- 1590 passed (run_mode: offline; no `requires_live_project` collection).

## Live LCM

N/A per lex-lead ruling (typing-only).