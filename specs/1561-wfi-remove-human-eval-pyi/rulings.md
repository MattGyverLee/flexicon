# Issue #1561 -- lex-lead ruling

**Date:** 2026-12-28  
**HEAD:** `main` @ `bf286a2a`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2/P3** bugs without an open PR: **none** (open bug queue empty)
- **#1559** has open PR **#1560** (ValidateSegments); not selected.
- Filed and selected **P2 #1561** (new): `WfiAnalysisOperations.pyi`
  `RemoveAllHumanEvaluations` annotated `-> None` but runtime returns `int`.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Change `RemoveAllHumanEvaluations` stub to `-> int`.
2. Offline ratchet: `tests/test_issue1561_wfi_remove_human_eval_pyi_ratchet.py`.
3. Append one line under `[Unreleased]` **Fixed** in `CHANGELOG.md`.

**Out of scope:** runtime behavior change; live LCM (typing-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1561_wfi_remove_human_eval_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A (typing-only)