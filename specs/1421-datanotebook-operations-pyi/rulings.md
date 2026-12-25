# Issue #1421 -- lex-lead ruling

## Classification

- **Kind:** typing / stub hygiene (wrong advertised API)
- **Severity:** P2 -- misleads static analysis and IDE autocomplete; runtime calls to phantom names fail or hit wrong helpers
- **Live LCM:** N/A (`.pyi` + offline AST ratchet only)

## Scope

- Align `DataNotebookOperations.pyi` public method **names** with runtime `DataNotebookOperations.py`.
- Remove phantom `GetName`, `SetName`, `GetGUID`; document `GetTitle`, `SetTitle`, `GetGuid` and the rest of the notebook surface.
- Offline ratchet in `tests/test_issue1421_datanotebook_operations_pyi_ratchet.py`.
- Minimal `[Unreleased]` CHANGELOG bullet.

## Out of scope

- Runtime behavior changes in `DataNotebookOperations.py`
- Other Operations `.pyi` files

## Verification

- `python -m pytest -m "not requires_live_project" -q` (gate)
- `python -m pytest tests/test_issue1421_datanotebook_operations_pyi_ratchet.py -q`
- Live: N/A