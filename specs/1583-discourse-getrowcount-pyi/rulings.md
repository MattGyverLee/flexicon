# Issue #1583 -- lex-lead ruling

## Classification

- **Size:** simple (typing-only `.pyi` + offline ratchet + CHANGELOG line)
- **Live LCM:** N/A per typing-only slice

## Scope

- `DiscourseOperations.pyi`: `GetRowCount` → `int`
- Offline ratchet in `tests/test_issue1583_discourse_getrowcount_pyi_ratchet.py`
- Minimal `[Unreleased]` **Fixed** `CHANGELOG.md` entry

## Out of scope

- Runtime behaviour changes; R5 `_shape` extension for `.Count` attribute reads; full `DiscourseOperations.pyi` resweep (#1423).

## Verification

1. `python -m pytest tests/test_issue1583_discourse_getrowcount_pyi_ratchet.py -m "not requires_live_project" -q`
2. Live: N/A (typing-only)