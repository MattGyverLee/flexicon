# Issue #1612 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stubs and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so `self._GetTypedElements(...)` is evidently `list`
   (matches `BaseOperations._GetTypedElements` docstring contract).
2. Pin the five paired stubs still at `-> Any` whose value returns are only
   `_GetTypedElements(...)` and/or `[]` to `List[Any]`, consistent with
   neighbouring collection getters in the same `.pyi` files.

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1612-get-typed-elements-stubs/evidence/offline-1612.md`