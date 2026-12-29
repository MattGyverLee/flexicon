# Issue #1638 offline verification

## Command

```
python3 -m pytest -m "not requires_live_project" tests/operations/test_issue1638_semanticdomain_questions_apply_offline.py tests/test_ratchet_sync_completeness.py tests/test_ratchet_stub_parity.py tests/test_ratchet_stub_annotation_parity.py -q
```

## Result

PASS (1733 collected in focused ratchet run; full offline gate PASS).

## Live LCM

FAIL: unverified on this VM (no FieldWorks / `clr`).