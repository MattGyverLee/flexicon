# Issue #1435 -- lex-lead ruling

## Classification

- **Size:** simple (typing-only `.pyi` + offline ratchet + CHANGELOG line)
- **Live LCM:** N/A per typing-only slice

## Scope

- Align `ParagraphOperations.pyi` public method names with `ParagraphOperations.py`.
- Remove phantom `Find`, `Exists`, `GetName`, `SetName`, `GetGUID`, and `__getattr__`.
- Offline ratchet in `tests/test_issue1435_paragraph_operations_pyi_ratchet.py`.

## Out of scope

- Runtime behaviour changes, `allow_blank` paragraph create (#1280), `ApplySyncableProperties`.

## Verification

1. `python -m pytest tests/test_issue1435_paragraph_operations_pyi_ratchet.py -q`
2. `python -m pytest -m "not requires_live_project" -q` if full gate feasible on host.