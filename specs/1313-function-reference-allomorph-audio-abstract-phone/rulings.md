# Issue #1313 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `cursor/issue-1313` from `main` (`61ee97f6`)

## Triage (cron)

- Open **P0** bugs without an open PR: **none**
- Open **P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none** (trusted P2 items are enhancements #1274–#1280, not bugs)
- Filed and selected **P3 #1313** (new): Phase 11 `FUNCTION_REFERENCE` missing `GetFormAudio` / `SetFormAudio`, `GetIsAbstract` / `SetIsAbstract`, and `GetPhoneEnv` / `AddPhoneEnv` / `RemovePhoneEnv` catalog rows.

Untrusted open issues from users other than MattGyverLee, Claude, and Cursor ignored per automation policy.

## RULING (binding)

1. Extend Phase 11 `AllomorphOperations` in `docs/FUNCTION_REFERENCE.md` with contract notes and method entries for the six APIs (audio WS on `Form`, `IsAbstract`, `PhoneEnvRC` on concrete allomorph types).
2. Do **not** change Operations code in this PR.
3. Add offline ratchet `tests/test_issue1313_function_reference_allomorph_audio_abstract_phone_offline.py`.

**Out of scope:** Overlapping Allomorph slices on open PRs (#1285, #1305, #1307, #1309, #1311); live LCM.

## Verification plan

- Offline: `python -m pytest tests/test_issue1313_function_reference_allomorph_audio_abstract_phone_offline.py -m "not requires_live_project" -q`
- Live: N/A (docs-only)
- Evidence: `specs/1313-function-reference-allomorph-audio-abstract-phone/evidence/offline-1313.md`