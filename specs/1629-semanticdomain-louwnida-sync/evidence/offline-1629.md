# Issue #1629 -- offline evidence

## Command

```
python -m pytest tests/operations/test_issue1629_semanticdomain_louwnida_sync_offline.py -m "not requires_live_project" -q
```

## Result

2 passed.

## Live LCM

Not run on this agent (linux; `No module named 'clr'` with `FLEXLIBS_REQUIRE_LIVE=1`).

**Status: FAIL: unverified** for write-path live read-back. Merge gate should run `tests/operations/test_issue1629_semanticdomain_louwnida_sync_live.py` on a FieldWorks runner.