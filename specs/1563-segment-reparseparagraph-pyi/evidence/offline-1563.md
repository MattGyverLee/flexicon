# Offline evidence -- issue #1563

## Command

```text
python3 -m pytest tests/test_issue1563_segment_reparseparagraph_pyi_ratchet.py -m "not requires_live_project" -q
```

## run_mode

N/A (no live session; typing-only change). `tests/live_status.json` not updated.

## Result

PASS (see pytest output in PR / commit CI).