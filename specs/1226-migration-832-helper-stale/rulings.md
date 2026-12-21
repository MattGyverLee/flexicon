# Issue #1226 -- lex-lead ruling

**Date:** 2026-12-21  
**Branch:** fix/1226-migration-832-helper-stale

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1226**: `MIGRATION_GUIDE` #832 section still promises a 4.14.0 dependent-clause helper that did not ship

## RULING (binding)

1. Remove the "until the 4.14.0 helper arrives" wording; state explicitly that 4.14.0 adds no helper API.
2. Document the shipped contract: `DependentClausesRS` only, `[WARN]` on `ClauseType` Normal, row fields via raw LCM.
3. Add a short migration snippet (raw LCM row fields) under the existing #832 section; do not add a new top-level heading.
4. Align the Category-8 table row in `docs/API_ISSUES_CATEGORIZED.md` with the same facts.
5. Offline ratchet on required fragments in `docs/MIGRATION_GUIDE.md`.
6. Live LCM: **N/A** (docs-only).

**Out of scope:** Implementing a row-field helper on `ConstChartClauseMarkerOperations` (feature request, not this doc fix).

## Verification

```text
python -m pytest tests/test_issue1226_migration_832_dependent_clause_helper_offline.py -m "not requires_live_project" -q
```

Evidence: `specs/1226-migration-832-helper-stale/evidence/offline-1226.md`