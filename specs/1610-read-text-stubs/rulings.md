# Issue #1610 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stubs and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so bare `read_text(...)` (imported from `ws_text`) is
   evidently `str`, respecting `_shadowed` when a parameter shadows the name.
2. Pin `PublicationOperations.GetHeaderFooter` to `-> str` (only paired method
   whose stub stayed `-> Any` once `read_text` is evident; siblings already
   annotate `-> str`).

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1610-read-text-stubs/evidence/offline-1610.md`