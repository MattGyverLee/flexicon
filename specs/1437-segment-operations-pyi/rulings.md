# Issue #1437 -- lex-lead ruling

## Classification

- **Size:** simple (typing-only `.pyi` + offline ratchet + CHANGELOG line)
- **Live LCM:** N/A per typing-only slice

## Scope

- Align `SegmentOperations.pyi` public method names with `SegmentOperations.py`.
- Remove phantom `Find`, `Create`, `GetName`, `SetName`, `GetGUID`, and `__getattr__`.
- Offline ratchet in `tests/test_issue1437_segment_operations_pyi_ratchet.py`.

## Out of scope

- Runtime behaviour changes, `AddNote` for segment notes (#1278).

## Verification

1. `python -m pytest tests/test_issue1437_segment_operations_pyi_ratchet.py -q`
2. `python -m pytest -m "not requires_live_project" -q` if full gate feasible on host.