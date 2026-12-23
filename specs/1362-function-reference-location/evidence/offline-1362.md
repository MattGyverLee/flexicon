# Issue #1362 offline evidence

## Command

```
python -m pytest tests/test_issue1362_function_reference_location_offline.py -m "not requires_live_project" -q
```

## run_mode

N/A (documentation-only change; no live project fixture)

## Result

PASS (1/1): `python3 -c` imported `test_function_reference_location_operations_catalog` and ran it successfully on the Cloud Agent VM (no FieldWorks; no `pytest` module installed).