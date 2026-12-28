# Offline verification -- #1581

## Command

```text
python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q
```

## run_mode

N/A (offline only; `tests/live_status.json` not written)

## Result

1590 passed (includes `possibility_item_base.py:PossibilityItemOperations.CompareTo` row).

## Live LCM

N/A (typing + test ratchet only per lex-lead ruling).

**PASS**