# Issue #1634 -- offline evidence

## Command

```
python -m pytest -m "not requires_live_project" tests/operations/test_issue1634_semanticdomain_scalar_setters_offline.py tests/test_ratchet_stub_parity.py tests/test_ratchet_stub_annotation_parity.py -q
```

## Result

PASS (offline ratchet + R2/R5 class ratchets).

## Live LCM

FAIL: unverified (Linux cloud agent; no `clr` / FieldWorks runtime).