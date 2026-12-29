# Issue #1640 offline verification

## Command

```
python -m pytest -m "not requires_live_project" tests/operations/test_issue1640_semanticdomain_setquestions_offline.py tests/test_ratchet_stub_parity.py tests/test_ratchet_stub_annotation_parity.py -q
```

## Result

PASS (1683 collected in focused ratchet run; stub parity suites included).

## Live LCM

FAIL: unverified on this VM (no FieldWorks / `clr`).