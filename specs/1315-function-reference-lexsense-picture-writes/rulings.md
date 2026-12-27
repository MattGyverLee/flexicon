# Issue #1315 -- lex-lead ruling

**Date:** 2026-12-22  
**HEAD:** `main` @ `61ee97f6`

## Triage (cron)

- Open **P0** / **P1** / **P2** bugs without an open PR: **none** (trusted).
- Open **P3** bugs without PR: **none** labeled `bug`.
- Filed and selected **P3 #1315** (new): `FUNCTION_REFERENCE.md` omits
  `LexSenseOperations` picture write/move/caption APIs; Phase 6
  `PictureOperations` stub misstates the surface.

Untrusted open issues ignored per automation policy.

## RULING (binding)

1. Under Phase 7 **LexSenseOperations**, document `AddPicture`, `RemovePicture`,
   `MovePicture`, `GetCaption`, `SetCaption`, and `RenamePicture` with HVO
   membership notes (#688 / #690) and `Media.CopyToProject` path.
2. Replace the Phase 6 `PictureOperations` placeholder with a pointer to
   `project.Senses` (no separate operations class).
3. Offline ratchet: `tests/test_issue1315_function_reference_lexsense_picture_writes_offline.py`.

**Out of scope:** Operations code; live LCM (docs-only).

## Verification plan

- `python -m pytest tests/test_issue1315_function_reference_lexsense_picture_writes_offline.py -m "not requires_live_project" -q`
- Live: N/A