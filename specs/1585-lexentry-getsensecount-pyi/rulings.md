# Issue #1585 -- lex-lead ruling

## Classification

- **Size:** simple (typing-only `.pyi` + offline ratchet + CHANGELOG line)
- **Live LCM:** N/A per typing-only slice

## Scope

- `LexEntryOperations.pyi`: `GetSenseCount` → `int`
- Offline ratchet in `tests/test_issue1585_lexentry_getsensecount_pyi_ratchet.py`
- Minimal `[Unreleased]` **Fixed** `CHANGELOG.md` entry

## Out of scope

- Runtime behaviour changes; R5 `_shape` extension for `.Count` attribute reads; other Lexicon count stubs still on `-> Any` (LexSense, Variant).

## Verification

1. `python -m pytest tests/test_issue1585_lexentry_getsensecount_pyi_ratchet.py -m "not requires_live_project" -q`
2. `python -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
3. Live: N/A (typing-only)