# Issue #1627 -- lex-lead ruling

**Date:** 2026-12-29  
**Issue:** #1627 (P2) -- `SemanticDomainOperations.GetOcmCodes` stub `List[str]` vs runtime `str`

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (filed **#1627** this run; #1548 is ready-for-human CI decision)

## RULING (binding)

1. Set `SemanticDomainOperations.pyi` `GetOcmCodes` to `-> str` to match runtime (`domain.OcmCodes or ""`) and docstring.
2. Add `OcmCodes` to `_LCM_MEMBER_SHAPES` in `tests/test_ratchet_stub_annotation_parity.py` as scalar String (`str`, may coalesce via `or ""`).
3. Minimal `[Unreleased]` CHANGELOG entry for #1627.

**Out of scope:** Runtime behaviour changes; live LCM (typing-only slice).

## Verification plan

- Offline: `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)