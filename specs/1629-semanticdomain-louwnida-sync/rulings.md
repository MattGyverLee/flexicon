# Issue #1629 -- lex-lead ruling

**Date:** 2026-12-29  
**Issue:** #1629 (P2) -- SemanticDomainOperations omits LouwNidaCodes in GetSyncableProperties and Duplicate  
**Parent triage:** #352 scalar-field inventory (`OcmCodes` sibling on `ICmSemanticDomain`)

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **#1548** (`ready-for-human` CI runner decision; not agent-actionable)
- **#1627** has open PR #1628 (OcmCodes pyi slice)
- Self-filed **#1629** this run (LouwNidaCodes sync/duplicate gap)

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Export `LouwNidaCodes` in `GetSyncableProperties` as `item.LouwNidaCodes or ""` (scalar String; no `hasattr` guard).
2. Copy `LouwNidaCodes` in `Duplicate` adjacent to the existing `OcmCodes` assignment.
3. Do not add `GetLouwNidaCodes` public getter or other SemanticDomain API in this slice.

**Out of scope:** `ApplySyncableProperties` (SemanticDomain has none), catalog import changes, pyi/R5 work.

## Verification plan

- Offline: `tests/operations/test_issue1629_semanticdomain_louwnida_sync_offline.py`
- Live: `tests/operations/test_issue1629_semanticdomain_louwnida_sync_live.py` (`target_sandbox`, write + LCM re-query)
- Evidence: `specs/1629-semanticdomain-louwnida-sync/evidence/`