# Issue #1631 offline evidence

## Command

```
python3 -m pytest tests/operations/test_issue1631_getlouwnida_offline.py tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

## Result

1596 passed (includes R5 ratchet suite).

## Live

**FAIL: unverified** — `FLEXLIBS_REQUIRE_LIVE=1` aborts with `No module named 'clr'` on this cron agent (no FieldWorks/.NET).