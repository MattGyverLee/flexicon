# Issue #1526 -- lex-lead ruling

**Date:** 2026-12-27  
**Issue:** #1526 (P2) -- missing `VirtualOrderingOperations.pyi` hand-written stub

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none** (bug label queue empty)
- Open **P2** bugs without an open PR: **none** (trusted slices through #1523 merged)
- Self-filed **#1526** (sole `*Operations.py` without a sibling `.pyi`; no open PR)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add `flexicon/code/Shared/VirtualOrderingOperations.pyi` with every public runtime
   method on `VirtualOrderingOperations` (read, create, delete, sync pair).
2. No phantom BaseOperations template members (`Find`, `Exists`, `GetGUID`, etc.) and
   no `__getattr__` catch-all.
3. Offline ratchet: `tests/test_issue1526_virtual_ordering_operations_pyi_ratchet.py`.
4. Minimal `[Unreleased]` CHANGELOG bullet under **Fixed**.
5. **Umbrella:** #1276 (VirtualOrdering operations); typing slice only.
6. **Out of scope:** `FUNCTION_REFERENCE.md`, runtime behaviour changes.
7. **Live LCM:** N/A (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1526_virtual_ordering_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)