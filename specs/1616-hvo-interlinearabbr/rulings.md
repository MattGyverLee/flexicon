# Issue #1616 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stubs and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so verified LCM scalar attribute reads are evidently
   typed: `.Hvo` → `int`, `.InterlinearAbbr` → `str` (same discipline as
   existing `.Count` → `int`).
2. Pin `MediaOperations.GetHvo` → `int`,
   `LexSenseOperations.GetPartOfSpeech` and facade
   `FLExProject.LexiconGetSensePOS` → `Optional[str]`.

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1616-hvo-interlinearabbr/evidence/offline-1616.md`