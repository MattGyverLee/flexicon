# Issue #1528 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1528 (P2 bug) -- `VirtualOrderingOperations` missing from `flexicon` top-level export

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none** (bug label queue empty)
- Open **P2** bugs without an open PR: **none** (#1526 has open PR #1527)
- Self-filed **#1528** (`from flexicon import VirtualOrderingOperations` fails; sibling Shared ops exported per #257)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Eager-import and list `VirtualOrderingOperations` in `flexicon/__init__.py` and `flexicon/__init__.pyi` `__all__` (alphabetical with other Operations).
2. Offline ratchet: `tests/test_issue1528_virtual_ordering_export_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet under **Fixed**.
4. **Umbrella:** #1276 (VirtualOrdering operations); export wiring only.
5. **Out of scope:** `MIGRATION_GUIDE.md`, `FUNCTION_REFERENCE.md`, `.pyi` method stubs (#1526 / #1527).
6. **Live LCM:** N/A (import surface only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1528_virtual_ordering_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (import-only)