# Issue #1335 -- lex-lead ruling

## Selection

- **No open trusted P0/P1/P2 bug issues** without an open PR (cron 2026-12-23).
- **Filed and selected P3 #1335** (new): `FUNCTION_REFERENCE.md` Phase 1 `TextOperations`
  understates shipped Find / Source / Duplicate / sync APIs.

Part of **#251** (sync trio) and **#826** (`IText.Source` in sync payloads).

## Scope

1. **Docs:** Extend Phase 1 `TextOperations` with Find, title/source/genre helpers,
   translation flags, `Duplicate`, optional `Create` GUID hooks, and sync trio
   (incl. `media_uris`).
2. **Ratchet:** `tests/test_issue1335_function_reference_text_offline.py`.
3. **CHANGELOG:** one `[Unreleased]` Added bullet.

## Verification

- Offline: `python -m pytest tests/test_issue1335_function_reference_text_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A (docs-only per lex-lead ruling)