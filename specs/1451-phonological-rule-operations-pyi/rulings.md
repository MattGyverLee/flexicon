# Issue #1451 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1451 (P2) -- `PhonologicalRuleOperations.pyi` phantom GetGUID / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **P2** / **P3** bugs without an open PR: **none** (trusted open bug slices all had open PR mentions)
- Self-filed **P2 #1451** (typing stub drift; no open PR for `.pyi` alignment)

## RULING (binding)

1. Rewrite `flexicon/code/Grammar/PhonologicalRuleOperations.pyi` so public method **names** match
   `PhonologicalRuleOperations.py` (31 `@OperationsMethod` methods).
2. Remove phantom `GetGUID` and catch-all `__getattr__`; replace generic `Find` / `Create` stubs with real signatures.
3. Add offline ratchet `tests/test_issue1451_phonological_rule_operations_pyi_ratchet.py`.
4. Minimal `CHANGELOG.md` `[Unreleased]` bullet under **Fixed**.
5. **Out of scope:** live LCM (typing-only).

## Verification plan

- Offline: `python -m pytest tests/test_issue1451_phonological_rule_operations_pyi_ratchet.py -q`
- Live: N/A (typing-only)