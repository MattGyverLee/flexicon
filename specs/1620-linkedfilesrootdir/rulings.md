# Issue #1620 -- lex-lead ruling

## Classification

- **Priority:** P2 (typing / stub precision; runtime behaviour already correct)
- **Live LCM:** N/A -- `.pyi` stub and static ratchet only; no Operations
  body, factory, or `FLExProject` write-path change.

## Scope

1. Extend R5 `_shape` so verified `ILangProject.LinkedFilesRootDir`
   attribute reads are evidently `str` (issue #226).
2. Pin `FLExProject.GetLinkedFilesDir` -> `str`.

## Verification

- `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
- Evidence: `specs/1620-linkedfilesrootdir/evidence/offline-1620.md`