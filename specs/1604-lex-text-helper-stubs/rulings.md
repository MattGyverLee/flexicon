# Issue #1604 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stubs and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so `best_analysis_text` / `normalize_text` /
   `best_vernacular_text` / `best_text` and `self._NormalizeMultiString(...)`
   are evidently `str`.
2. Pin LexEntry/LexSense text-field getter stubs and the matching
   `FLExProject` legacy facades that delegate to them.

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1604-lex-text-helper-stubs/evidence/offline-1604.md`