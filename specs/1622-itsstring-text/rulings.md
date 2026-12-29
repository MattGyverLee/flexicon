# Issue #1622 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stubs and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so `ITsString(<expr>).Text` is evidently `str`
   (LCM single-string read; distinct from `_ReadTsString` helper in #1606).
2. Pin fifteen stubs to `-> str` (eight former `-> Any`; seven former
   `Optional[str]` where runtime always returns `str` via `... or ""`).

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1622-itsstring-text/evidence/offline-1622.md`