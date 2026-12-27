# Issue #1425 -- lex-lead ruling

## Classification

- **Kind:** typing / stub hygiene (wrong advertised API)
- **Severity:** P2 -- misleads static analysis and IDE autocomplete; phantom `GetGUID` and wrong `BaseOperations` subclass
- **Live LCM:** N/A (`.pyi` + offline AST ratchet only)

## Scope

- Align `FilterOperations.pyi` public method **names** with runtime `FilterOperations.py`.
- Remove phantom `GetGUID`, catch-all `__getattr__`, and incorrect `BaseOperations` subclassing.
- Offline ratchet in `tests/test_issue1425_filter_operations_pyi_ratchet.py`.
- Minimal `[Unreleased]` CHANGELOG bullet.

## Out of scope

- Runtime behavior changes in `FilterOperations.py`
- Other Operations `.pyi` files

## Verification

- `python -m pytest -m "not requires_live_project" -q` (gate)
- `python -m pytest tests/test_issue1425_filter_operations_pyi_ratchet.py -q`
- Live: N/A