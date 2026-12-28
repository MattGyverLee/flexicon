# Issue #1587 -- lex-lead ruling

## Classification

- **Size:** simple (typing-only `.pyi` + offline ratchet + CHANGELOG line)
- **Live LCM:** N/A per typing-only slice

## Scope

- `VariantOperations.pyi`: `GetVariantCount` → `int`
- Offline ratchet in `tests/test_issue1587_variant_getvariantcount_pyi_ratchet.py`
- Minimal `[Unreleased]` **Fixed** `CHANGELOG.md` entry

## Out of scope

- Runtime behaviour changes; R5 `_shape` extension for loop-accumulated counts; other Lexicon count stubs still on `-> Any` (LexSense `Get*Count` family).

## Verification

1. `python3 -m pytest tests/test_issue1587_variant_getvariantcount_pyi_ratchet.py -m "not requires_live_project" -q`
2. `python3 -m pytest tests/test_ratchet_stub_annotation_parity.py -m "not requires_live_project" -q`
3. Live: N/A (typing-only)