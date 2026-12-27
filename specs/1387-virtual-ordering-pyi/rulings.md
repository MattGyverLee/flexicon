# Issue #1387 -- lex-lead ruling

**Date:** 2026-12-24  
**HEAD:** `main` @ `61ee97f6` + merged `cursor/issue-1383` (includes #1373/#1377/#1379/#1381/#1383)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (no open `bug`-labeled issues)
- Filed **P2 enhancement #1387** (umbrella **#1276** ``FLExProject.pyi`` accessor slice)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Add `VirtualOrderingOperations` import and `VirtualOrdering` property to `flexicon/code/FLExProject.pyi` matching the runtime lazy accessor on `FLExProject`.
2. No separate `VirtualOrderingOperations.pyi` in this slice.
3. Offline ratchet pins pyi tokens and runtime property presence.
4. Branch stacks on merged #1373–#1383 surface (not yet on `main` alone).

**Out of scope:** `FUNCTION_REFERENCE.md` catalog, method-level stubs.

## Verification plan

- Offline: `python -m pytest tests/test_issue1387_virtual_ordering_pyi_ratchet.py tests/test_docstring_example_ratchet.py::TestStaticAuthorityIsIntact::test_accessor_map_is_populated -m "not requires_live_project" -q`
- Live: **N/A** (typing-only per lex-lead ruling).