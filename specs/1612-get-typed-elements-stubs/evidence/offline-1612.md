# Offline verification -- issue #1612

## Command

```
python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

## run_mode

N/A (typing-only; no `requires_live_project` collection). `tests/live_status.json` not updated.

## Result

1590 passed in 2.30s (`tests/test_results.json` recorded). Live FLEx: N/A (typing-only).

## Mutation check

Reverting `LexReferenceOperations.GetTargets` to `-> Any` must fail exactly that parametrized row after the R5 extension lands.