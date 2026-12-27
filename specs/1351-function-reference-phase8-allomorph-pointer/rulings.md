# Issue #1351 -- lex-lead ruling

**Date:** 2026-12-23  
**Issue:** #1351 (P3) -- Phase 8 `AllomorphOperations` stub points integrators at Phase 11

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (no open `bug` issues; P2 items #1275-#1280 are enhancements)
- Filed and selected **P3 #1351** (FUNCTION_REFERENCE Phase 8 allomorph stub)

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Replace the Phase 8 `### AllomorphOperations` placeholder (the *file not fully read* line) with a single pointer to **Phase 11** and `project.Allomorphs`.
2. Do **not** expand Phase 11 rows in this slice (open PRs already cover Allomorph catalog work).
3. Offline ratchet: `tests/test_issue1351_function_reference_phase8_allomorph_pointer_offline.py`.

**Out of scope:** Operations code; live LCM (documentation-only).

## Verification plan

- `python -m pytest tests/test_issue1351_function_reference_phase8_allomorph_pointer_offline.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (docs-only)