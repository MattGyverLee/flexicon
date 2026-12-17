# Issue #1068 -- lex-lead ruling

**Date:** 2026-12-17  
**Issue:** #1068 (P2) -- C4a `Features` list omits `SpecGuid` on export

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open labeled **P2** bugs without an open PR: **none** (#998 has PR #1025; #1064/#1066 have PRs)
- **Selected:** code-read **#1068** (filed this run) -- C4a emit gap in Grammar sync export

## RULING (binding)

1. In `NaturalClassOperations.GetSyncableProperties` and `PhonemeOperations.GetSyncableProperties`, each C4a `Features` row dict MUST include `SpecGuid: str(closed_value.Guid)` when the closed-value row has a GUID.
2. Keep `FeatureGuid` / `ValueGuid` unchanged. Do not migrate these classes to the C4 recursive dict shape in this change.
3. Do not change `_ApplyFeatureStruc` here (#1026 / PR #1027 owns C4a apply).

**Out of scope:** `_GetFeatureStruc` C4 envelope (#998 / PR #1025); NaturalClass/Phoneme apply beyond docstring notes.

## Verification plan

- Offline AST ratchet: `tests/operations/test_issue1068_c4a_emit_spec_guid_offline.py`
- Live: optional; read-only serialize -- **FAIL: unverified** on cloud agent
- Evidence: `specs/1068-c4a-emit-spec-guid/evidence/offline-1068-cron.md`