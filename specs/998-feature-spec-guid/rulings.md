# Issue #998 -- lex-lead ruling

**Date:** 2026-12-16  
**Issue:** #998 (P2) -- C4 feature-spec GUIDs not preserved on apply  
**Parent context:** GramTrans #317 acceptance; related sync GUID work (#990, #1012)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none** (#997 has PR #1005; #1012 is enhancement)
- Selected **P2 #998** (no open PR; #987/#1019/#992 have PRs #1022/#1021/#1023)

## RULING (binding)

1. **`_GetFeatureStruc`** must emit each `IFsClosedValue` / `IFsComplexValue` spec's own GUID:
   - Closed: `specs[featGuid] = {"ValueGuid": ..., "SpecGuid": ...}` (not a bare value GUID string).
   - Complex: add `"SpecGuid"` on the nested C4 dict (alongside `TypeGuid` / `Guid` / `specs`) for the `IFsComplexValue` row; nested `Guid` remains the `ValueOA` struct identity.
2. **`_ApplyFeatureStrucSpecMap`** must accept **both** wire shapes for backward compatibility:
   - Closed: bare `str` value GUID (legacy) **or** `{"ValueGuid": ..., "SpecGuid": optional}`.
   - Complex: nested dict unchanged; honor optional `SpecGuid` via `_CreateWithGuid` on `IFsComplexValueFactory`.
   - Create closed specs with `_CreateWithGuid(cv_factory, guid=spec_guid, ...)` when `SpecGuid` is present.
3. **`c4_to_feat_struc_spec`** strips `SpecGuid` / closed envelopes when converting to `MakeFeatStruc` input (public shape unchanged).
4. Do not widen `GetAll()` writing systems or change legacy flat-list `FeatureGuid`/`ValueGuid` rows in this PR.
5. Tag issue **#998** in comments on the closed-spec wire parser / apply branch.

## Verification plan

- Offline: `tests/operations/test_issue998_feature_spec_guid_offline.py`
- Live: `tests/operations/test_issue998_feature_spec_guid_live.py`
- Evidence: `specs/998-feature-spec-guid/evidence/live-998.md`