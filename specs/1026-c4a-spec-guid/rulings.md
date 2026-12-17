# Issue #1026 -- lex-lead ruling

**Date:** 2026-12-16  
**Issue:** #1026 (P2) -- C4a legacy list ignores optional `SpecGuid` on apply  
**Parent context:** #998 C4 recursive spec GUID preservation (PR #1025)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005)
- Open **P2/P3** bugs without an open PR: **#1026** filed this run (#998/#987/#1019 have PRs)

## RULING (binding)

1. In `_ApplyFeatureStruc` legacy flat-list (C4a) branch, when a row dict includes
   optional `SpecGuid`, create the closed value with `_CreateWithGuid(..., kind="closed feature spec")`.
2. Rows with only `FeatureGuid`/`ValueGuid` keep calling `cv_factory.Create()` (unchanged).
3. Do not change C4 recursive wire shape or `_GetFeatureStruc` emission in this PR.
4. Tag **#1026** in the C4a apply branch comment.

## Verification plan

- Offline: `tests/operations/test_issue1026_c4a_spec_guid_offline.py`
- Live: `tests/operations/test_issue1026_c4a_spec_guid_live.py`
- Evidence: `specs/1026-c4a-spec-guid/evidence/live-1026.md`