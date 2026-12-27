# Issue #1530 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1530 (P2 bug) -- `StStyleOperations` missing from `flexicon` top-level export

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none** (bug label queue empty)
- Open **P2** bugs without an open PR: **none** (#1528 / #1526 have open PRs #1529 / #1527)
- Self-filed **#1530** (`from flexicon import StStyleOperations` fails; #1045 runtime + #1477 stub; #257 sweep gap)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Eager-import and list `StStyleOperations` in `flexicon/__init__.py` and `flexicon/__init__.pyi` `__all__` (alphabetical with other Operations).
2. Offline ratchet: `tests/test_issue1530_ststyle_export_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet under **Fixed**.
4. **Umbrella:** #1045 (StStyles operations); export wiring only (continues #257).
5. **Out of scope:** `MIGRATION_GUIDE.md`, `FUNCTION_REFERENCE.md`, method-level `.pyi` changes (#1477 merged).
6. **Live LCM:** N/A (import surface only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1530_ststyle_export_ratchet.py tests/test_297_init_stub_parity.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (import-only)