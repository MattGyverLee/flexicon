# Issue #1228 -- lex-lead ruling

**Date:** 2026-12-21  
**Branch:** fix/1228-migration-831-audio-api

## Triage (cron)

- Open **P0/P1** bugs without an open PR: **none**
- Open **P2** bugs without an open PR: **none**
- Filed and selected **P3 #1228**: `MIGRATION_GUIDE` #831 still promises 4.14.0
  dedicated example-audio Operations methods that did not ship

## RULING (binding)

1. Replace the "planned for 4.14.0" sentence in the #831 migration section with
   the current contract: no dedicated audio API in 4.14.0; use
   `Examples.SetExample` on the audio writing system (still not live-tested in
   flexicon fixtures).
2. Update `_EXAMPLE_MEDIA_WITHDRAWN` so raised/warned messages do not promise
   a forthcoming 4.14.0 API; keep removal-in-5.0 wording.
3. Adjust `test_issue831_example_media_offline.py::test_withdrawal_message_content`
   to match the new message facts.
4. Offline ratchet on required fragments in `docs/MIGRATION_GUIDE.md` #831.
5. Live LCM: **N/A** (docs + constant string only).

**Out of scope:** Implementing new example-audio Operations methods (feature
request, not this doc/message fix).

## Verification

```text
python -m pytest tests/test_issue1228_migration_831_audio_api_offline.py tests/operations/test_issue831_example_media_offline.py -m "not requires_live_project" -q
```

Evidence: `specs/1228-migration-831-audio-api/evidence/offline-1228.md`