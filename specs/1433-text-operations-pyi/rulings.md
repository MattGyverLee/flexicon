# Issue #1433 -- lex-lead ruling

## Classification

- **Kind:** typing / stub hygiene (wrong advertised API)
- **Severity:** P2 -- misleads static analysis; phantom `GetGUID` and incomplete text API surface
- **Live LCM:** N/A (`.pyi` + offline AST ratchet only)

## Scope

- Align `TextOperations.pyi` public method **names** with runtime `TextOperations.py`.
- Remove phantom `GetGUID` and catch-all `__getattr__`.
- Offline ratchet in `tests/test_issue1433_text_operations_pyi_ratchet.py`.
- Minimal `[Unreleased]` CHANGELOG bullet.

## Out of scope

- Runtime behavior changes in `TextOperations.py`
- Other Operations `.pyi` files

## Verification

- `python -m pytest tests/test_issue1433_text_operations_pyi_ratchet.py -q`
- `python -m pytest -m "not requires_live_project" -q` when FieldWorks/pythonnet available
- Live: N/A