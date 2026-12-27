# Issue #1423 -- lex-lead ruling

## Classification

- **Kind:** typing / stub hygiene (wrong advertised API)
- **Severity:** P2 -- misleads static analysis and IDE autocomplete; phantom CRUD names do not exist on the runtime class
- **Live LCM:** N/A (`.pyi` + offline AST ratchet only)

## Scope

- Align `DiscourseOperations.pyi` public method **names** with runtime `DiscourseOperations.py`.
- Remove phantom generic `Find`, `Exists`, `Create`, `Delete`, `GetName`, `SetName`, `GetGUID`; document chart/row/cell APIs and `GetGuid`.
- Offline ratchet in `tests/test_issue1423_discourse_operations_pyi_ratchet.py`.
- Minimal `[Unreleased]` CHANGELOG bullet.

## Out of scope

- Runtime behavior changes in `DiscourseOperations.py`
- Other Operations `.pyi` files

## Verification

- `python -m pytest -m "not requires_live_project" -q` (gate)
- `python -m pytest tests/test_issue1423_discourse_operations_pyi_ratchet.py -q`
- Live: N/A