# Issue #1337 -- lex-lead ruling

## Selection

- **No open trusted P0/P1/P2 bug issues** without an open PR (cron 2026-12-23).
- **Filed and selected P3 #1337** (new): `FUNCTION_REFERENCE.md` Phase 1 lacks
  `ParagraphOperations` / `SegmentOperations` catalogs.

Part of **#251** (sync export/compare on paragraphs and segments). Cross-ref **#242**
(paragraph `Create` whitespace contract).

## Scope

1. **Docs:** Phase 1 subsections for `ParagraphOperations` and `SegmentOperations`.
2. **Ratchet:** `tests/test_issue1337_function_reference_paragraph_segment_offline.py`.
3. **CHANGELOG:** one `[Unreleased]` Added bullet.

## Verification

- Offline: `python -m pytest tests/test_issue1337_function_reference_paragraph_segment_offline.py -m "not requires_live_project" -q`
- Live LCM: N/A (docs-only per lex-lead ruling)