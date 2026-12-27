# Issue #1439 -- lex-lead ruling

## Classification

- **Kind:** typing / stub hygiene (wrong advertised API)
- **Severity:** P2 -- misleads static analysis and IDE autocomplete; phantom `GetName`/`SetName`/`GetGUID` and catch-all `__getattr__`
- **Live LCM:** N/A (`.pyi` + offline AST ratchet only)

## Scope

- Align `MediaOperations.pyi` public method **names** with runtime `MediaOperations.py`.
- Remove phantom `GetName`, `SetName`, `GetGUID`, and `__getattr__`.
- Offline ratchet in `tests/test_issue1439_media_operations_pyi_ratchet.py`.
- Minimal `[Unreleased]` CHANGELOG bullet.

## Out of scope

- Runtime behavior changes in `MediaOperations.py`
- Other Operations `.pyi` files

## Verification

- `python -m pytest -m "not requires_live_project" -q` (gate)
- `python -m pytest tests/test_issue1439_media_operations_pyi_ratchet.py -q`
- Live: N/A