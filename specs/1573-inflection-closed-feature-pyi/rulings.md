# Issue #1573 -- lex-lead ruling

**Date:** 2026-12-28  
**Issue:** #1573 (P2 bug) -- InflectionFeatureOperations.pyi CreateClosedFeatureWithValues return type

## Triage (cron)

- Open **P0** / **P1** bugs without an open PR: **none**
- Open **bug** issues without PR (#1559–#1571 typing/docs slices, #1274–#1276): all have open PRs
- Selected **new P2 #1573** (`CreateClosedFeatureWithValues` stub `-> Any` vs runtime/doc `(feature, created_values)` tuple)

## RULING (binding)

1. Change `flexicon/code/Grammar/InflectionFeatureOperations.pyi` so
   `CreateClosedFeatureWithValues` returns `Tuple[Any, List[Any]]`.
2. Add offline ratchet `tests/test_issue1573_inflection_closed_feature_pyi_ratchet.py`.
3. Minimal `[Unreleased]` CHANGELOG **Fixed** bullet only.
4. **Out of scope:** runtime behaviour; live LCM (typing-only).

## Verification plan

- Offline: `python3 -m pytest tests/test_issue1573_inflection_closed_feature_pyi_ratchet.py -m "not requires_live_project" -q`
- Live: N/A per lex-lead ruling (typing-only)