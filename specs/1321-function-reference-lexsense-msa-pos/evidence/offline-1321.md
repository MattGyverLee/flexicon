# Issue #1321 -- offline evidence

## Command

```bash
python -m pytest tests/test_issue1321_function_reference_lexsense_msa_pos_offline.py -m "not requires_live_project" -q
```

## run_mode

N/A (no live session; docs-only).

## Result

PASS — offline ratchet pins MSA/POS helper rows in `docs/FUNCTION_REFERENCE.md`.