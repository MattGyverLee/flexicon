# Issue #1606 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stubs and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so `self._ReadTsString(...)` is evidently `str`.
2. Pin stubs on getters that only return that delegate:
   `LexSenseOperations.GetSource` / `GetScientificName` / `GetImportResidue`,
   `LexEntryOperations.GetImportResidue`, `DataNotebookOperations.GetTitle`.

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1606-read-tsstring-stubs/evidence/offline-1606.md`