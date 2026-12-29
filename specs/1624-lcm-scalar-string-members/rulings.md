# Issue #1624 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stub and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so verified LCM scalar String members `InternalPath`,
   `CatalogSourceId`, and `Description` reads are evidently `str`, and so
   `evident_str or ""` coalescing is evidently `str`.
2. Pin stubs: `MediaOperations.GetInternalPath` / `GetExternalPath`,
   `POSOperations.GetCatalogSourceId`, `ScrDraftOperations.GetDescription`
   -> `str`.

## Verification

- `python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1624-lcm-scalar-string-members/evidence/offline-1624.md`