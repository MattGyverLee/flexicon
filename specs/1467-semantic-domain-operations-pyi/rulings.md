# Issue #1467 -- lex-lead ruling

**Date:** 2026-12-26  
**Issue:** #1467 (P2 bug) -- SemanticDomainOperations.pyi phantom GetGUID / incomplete surface

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** label queue without PR: **none** (self-filed slice)
- Selected **new P2 #1467** (`SemanticDomainOperations.pyi` drift; no open PR)

## RULING (binding)

1. Rewrite `flexicon/code/Lexicon/SemanticDomainOperations.pyi` so public method names
   match `SemanticDomainOperations.py`; drop phantom `GetGUID` and `__getattr__`;
   declare real `Find`/`Exists`/`GetName`/`SetName` with accurate signatures.
2. Add offline ratchet `tests/test_issue1467_semantic_domain_operations_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG bullet only.
4. **Out of scope:** runtime behaviour changes; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1467_semantic_domain_operations_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)