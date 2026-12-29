# Issue #1614 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stubs and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so verified LCM scalar attribute reads on resolved
   objects are evidently typed: `HomographNumber` → `int`,
   `DoNotUseForParsing` / `ExcludeAsHeadword` → `bool` (same discipline as
   existing `.Count` → `int`).
2. Pin `LexEntryOperations.GetHomographNumber` → `int`,
   `GetDoNotUseForParsing` / `GetExcludeAsHeadword` → `bool`.

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1614-lcm-scalar-getters/evidence/offline-1614.md`