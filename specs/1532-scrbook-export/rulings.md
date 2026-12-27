# Issue #1532 -- lex-lead ruling

**Issue:** #1532 (P2) -- `ScrBookOperations` missing from `flexicon` top-level `__init__` / `__all__`

**Umbrella:** #257 (public Operations export surface)

## Diagnosis

`ScrBookOperations` is implemented and exposed on `FLExProject.ScrBooks`, but
`flexicon/__init__.py` never re-exports the class. `from flexicon import
ScrBookOperations` therefore raises `ImportError`, unlike peer shared types
such as `MediaOperations`.

## Resolution (in scope)

1. Eager import of `ScrBookOperations` in `flexicon/__init__.py` and
   `flexicon/__init__.pyi`.
2. Add `ScrBookOperations` to both modules' `__all__`.
3. Offline AST ratchet in `tests/test_issue1532_scrbook_export_ratchet.py`.
4. Minimal `[Unreleased]` CHANGELOG bullet.

## Verification

- Offline: `python3 -m pytest tests/test_issue1532_scrbook_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q`
- Live LCM: **N/A** (import-only; no Operations write path touched).

## Out of scope

- Exporting other Scripture Operations classes (follow-up slices).